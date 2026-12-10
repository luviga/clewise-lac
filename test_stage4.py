"""Tests for stage4_apply.py (LAC_STAGE4_INPUTS) on tiny synthetic data files and a synthetic GLPK output; no model
of the repository is read or solved.

Run:  py -I test_stage4.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

DATA = """set REGION := HON ;
set YEAR := 2023 2024 2025 2026 ;
set TECHNOLOGY := PPHDAM PPPVT DIST_DSL ;
set TIMESLICE := S1 S2 ;
set EMISSION := CO2e_sources ;
set MODE_OF_OPERATION := 1 ;
param AnnualEmissionLimit default 99999 :=
;
param CapacityFactor default 1 :=
[HON,PPPVT,*,*]:
2023 2024 2025 2026 :=
S1 0.2 0.2 0.2 0.2
S2 0.3 0.3 0.3 0.3
;
param TotalTechnologyAnnualActivityLowerLimit default 0 :=
[HON,*,*]:
2023 2024 2025 2026 :=
PPPVT 1 1 2 3
;
param VariableCost default 0 :=
[HON,DIST_DSL,*,*]:
2023 2024 2025 2026 :=
1 10 10 11 12
;
end;
"""

GLPK = """Problem:    osemosys
Status:     OPTIMAL
Objective:  cost = 100 (MINimum)

   No. Column name  St   Activity     Lower bound   Upper bound    Marginal
------ ------------ -- ------------- ------------- ------------- -------------
     1 AnnualEmissions[HON,CO2e_sources,2024]
                    B            4.5             0
     2 AnnualEmissions[HON,CO2e_sources,2025]
                    B            5.25            0
     3 AnnualEmissions[HON,CO2e_sources,2026]
                    B            4.75            0
     4 AnnualEmissions[HON,CO2_other,2026]
                    B            9               0

Karush-Kuhn-Tucker optimality conditions:
"""


class _start_year:
    """Context: the start year of stage4_apply set to a test value (the synthetic files end in 2026 or 2028)."""

    def __init__(self, year):
        self.year = year

    def __enter__(self):
        self.old = S4.start_year
        S4.start_year = lambda: self.year
        return self

    def __exit__(self, *a):
        S4.start_year = self.old


def _file(tmp, text=DATA, name="d.txt"):
    p = Path(tmp) / name
    p.write_text(text, encoding="utf-8")
    return p


def test_datafile_cells_and_set():
    with tempfile.TemporaryDirectory() as tmp:
        df = S4.DataFile(_file(tmp))
        c = df.cells("CapacityFactor")
        assert c[("HON", "PPPVT", "S2", "2025")][2] == 0.3
        df.set("CapacityFactor", ("HON", "PPPVT", "S2", "2025"), 0.15)
        df.set("CapacityFactor", ("HON", "PPHDAM", "S1", "2026"), 0.5)  # new slice
        df.set("TotalTechnologyAnnualActivityLowerLimit", ("HON", "PPHDAM", "2025"), 4)  # new row
        df.write(Path(tmp) / "out.txt")
        d2 = S4.DataFile(Path(tmp) / "out.txt")
        c2 = d2.cells("CapacityFactor")
        assert c2[("HON", "PPPVT", "S2", "2025")][2] == 0.15 and c2[("HON", "PPHDAM", "S1", "2026")][2] == 0.5
        assert c2[("HON", "PPHDAM", "S1", "2023")][2] == 1.0  # other columns take the block default
        low = d2.cells("TotalTechnologyAnnualActivityLowerLimit")
        assert low[("HON", "PPHDAM", "2025")][2] == 4 and low[("HON", "PPPVT", "2026")][2] == 3


def test_ltsopt_limits_from_synthetic_glpk_output():
    """The LTS-OPT rule writes the solved LTS emissions of each energy_cap label in every year (also up to the start
    year, so the solve cannot move emissions there); other labels of the output are ignored."""
    assert LT.emissions("energy_cap", "Honduras") == ["CO2e_sources"]
    with tempfile.TemporaryDirectory() as tmp:
        f = _file(tmp)
        df = S4.DataFile(f)
        n = S4.write_ltsopt_placeholders(df, "Honduras")
        df.write(f)
        assert n == 2 and any(ln.startswith("# LTSOPT") for ln in S4.DataFile(f).lines)
        out = _file(tmp, GLPK, "lts.out")
        with _start_year(2024):
            w = S4.write_ltsopt_limits(f, out, "Honduras")
        lim = S4.DataFile(f).cells("AnnualEmissionLimit")
    assert w == {("CO2e_sources", 2023): 0, ("CO2e_sources", 2024): 4.50001, ("CO2e_sources", 2025): 5.25001,
                 ("CO2e_sources", 2026): 4.75001}, w
    assert lim[("HON", "CO2e_sources", "2025")][2] == 5.25001 and lim[("HON", "CO2e_sources", "2024")][2] == 4.50001


def test_classify_first_match():
    import re
    rows = [dict(model="M", parameter="TotalTechnologyAnnualActivityLowerLimit", technology_pattern="PP.*",
                 **{"class": "pin"}, basis="controller", release_to="floor_lower", _rx=re.compile("PP.*")),
            dict(model="all", parameter="all", technology_pattern=".*", **{"class": "physical"}, basis="kept",
                 release_to="", _rx=re.compile(".*"))]
    assert S4.classify(rows, "M", "TotalTechnologyAnnualActivityLowerLimit", "PPPVT")["class"] == "pin"
    assert S4.classify(rows, "M", "TotalAnnualMaxCapacity", "PPPVT")["class"] == "physical"
    assert S4.classify(rows, "X", "TotalTechnologyAnnualActivityLowerLimit", "PPPVT")["class"] == "physical"


def test_dry_hydro_only_hydro_after_history():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "inputs" / "scenarios").mkdir(parents=True)
        (t / "inputs" / "scenarios" / "dry_hydro_factors.csv").write_text(
            "country,factor\nHonduras,0.5\n", encoding="utf-8")
        df = S4.DataFile(_file(tmp))
        with _start_year(2024):
            n, hyd, no_row, f = S4.apply_dry_hydro(t, {"country": "Honduras"}, df)
        c = df.cells("CapacityFactor")
    assert hyd == ["PPHDAM"] and no_row == ["PPHDAM"] and f == 0.5 and n == 4
    assert c[("HON", "PPHDAM", "S1", "2025")][2] == 0.5 and c[("HON", "PPHDAM", "S1", "2024")][2] == 1.0
    assert c[("HON", "PPPVT", "S1", "2026")][2] == 0.2  # not hydro: unchanged


def test_fuel_case_replaces_listed_cells():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "inputs" / "scenarios").mkdir(parents=True)
        (t / "inputs" / "scenarios" / "fuel_prices_cases.csv").write_text(
            "country,model,technology,parameter,mode,year,case,value\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2024,fuel_high,10\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2025,fuel_high,13\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2026,fuel_high,14\n", encoding="utf-8")
        df = S4.DataFile(_file(tmp))
        with _start_year(2024):
            n, missing = S4.apply_fuel(t, {"model": "M", "country": "Honduras"}, df, "fuel_high", "BAU")
        c = df.cells("VariableCost")
    assert n == 2 and not missing
    assert [c[("HON", "DIST_DSL", "1", y)][2] for y in ("2023", "2024", "2025", "2026")] == [10, 10, 13, 14]


OPT_DATA = """set REGION := HON ;
set YEAR := 2024 2025 2026 ;
set TECHNOLOGY := PPHDAM PPNUC PPCHEAP TRCAR TRCARELE Techs_Car ;
set FUEL := ELE CARS ;
set TIMESLICE := S1 ;
set MODE_OF_OPERATION := 1 ;
param CapitalCost default 0 :=
[HON,*,*]:
2024 2025 2026 :=
PPHDAM 2000 2000 2000
PPNUC 5000 5000 5000
PPCHEAP 1 1 1
TRCARELE 30 30 30
;
param OutputActivityRatio default 0 :=
[HON,Techs_Car,CARS,*,*]:
2024 2025 2026 :=
1 1 1 1
;
param SpecifiedAnnualDemand default 0 :=
[HON,*,*]:
2024 2025 2026 :=
CARS 5 5 5
;
param TotalAnnualMaxCapacity default 99999 :=
[HON,*,*]:
2024 2025 2026 :=
PPNUC 0 99999 99999
Techs_Car 9 9 9
;
param TotalAnnualMaxCapacityInvestment default 99999 :=
[HON,*,*]:
2024 2025 2026 :=
PPHDAM 99999 0.05 99999
;
param TotalAnnualMinCapacityInvestment default 0 :=
[HON,*,*]:
2024 2025 2026 :=
PPHDAM 0 0 0.3
;
param TotalTechnologyAnnualActivityLowerLimit default 0 :=
[HON,*,*]:
2024 2025 2026 :=
PPCHEAP 1 1 1
TRCAR 2 2 2
TRCARELE 1 1 1
Techs_Car 3 3 3
;
param TotalTechnologyAnnualActivityUpperLimit default 99999 :=
[HON,*,*]:
2024 2025 2026 :=
PPCHEAP 2 2 2
TRCAR 3 3 3
TRCARELE 2 2 2
Techs_Car 4 4 4
;
end;
"""


def _opt_classes():
    """A class table in the form of config/scenarios/opt_limit_classes.csv: rule 2, rule 6a and rule 3 as computed
    rows, then a pin row for power plants and one for vehicles, then a catch-all physical row."""
    import re
    rows = [
        dict(model="all", parameter="TotalAnnualMaxCapacity", technology_pattern="group:power_plant_prefix",
             release_to="compiled_base", rule_id="OPT2", selection="computed", computed_set="zero_in_compiled_base",
             **{"class": "physical"}),
        dict(model="all", parameter="all", technology_pattern="rule:R09", release_to="", rule_id="OPT6a",
             selection="computed", computed_set="output_fuel_has_demand", **{"class": "kept"}),
        dict(model="all", parameter="all", technology_pattern="group:power_plant_prefix+rule:R09", release_to="",
             rule_id="OPT3", selection="computed", computed_set="capital_cost_at_or_below_placeholder",
             **{"class": "kept"}),
        dict(model="all", parameter="TotalAnnualMaxCapacityInvestment", technology_pattern=".*", release_to="",
             rule_id="R04", selection="pattern", computed_set="", **{"class": "physical"}),
        dict(model="all", parameter="TotalAnnualMinCapacityInvestment", technology_pattern=".*", release_to="",
             rule_id="R03", selection="pattern", computed_set="", **{"class": "physical"}),
        dict(model="all", parameter="all", technology_pattern="(PP|PWR).*", release_to="default", rule_id="R07",
             selection="pattern", computed_set="", **{"class": "pin"}),
        dict(model="all", parameter="all", technology_pattern="(TR|Techs_).*", release_to="default", rule_id="R09",
             selection="pattern", computed_set="", **{"class": "pin"}),
        dict(model="all", parameter="all", technology_pattern=".*", release_to="", rule_id="R10",
             selection="pattern", computed_set="", **{"class": "physical"}),
    ]
    for r in rows:
        r["basis"] = "test"
        r["_rx"] = re.compile(r["technology_pattern"]) if r["selection"] == "pattern" else None
        r["_set"] = None
    return rows


def test_opt_computed_rules():
    """Rule 2: PPNUC, 0 in the compiled base after 2024, keeps maximum capacity 0 although the base file holds 99999;
    rule 6: Techs_Car (output CARS has a demand) keeps its limits; rule 3: PPCHEAP (capital cost 1) and TRCAR (no
    capital cost) keep their limits; TRCARELE (a vehicle type with a cost) is released: its upper limit at once, its
    lower limit by the release factor (14/15 of the base value one year after the start year, set to 2024 here);
    history kept."""
    with tempfile.TemporaryDirectory() as tmp:
        f = _file(tmp, OPT_DATA)
        c0 = S4.DataFile(_file(tmp, OPT_DATA.replace("PPNUC 0 99999 99999", "PPNUC 0 0 0"), "c0.txt"))
        df = S4.DataFile(f)
        m = {"model": "M", "country": "Honduras", "stage3": "no"}
        with _start_year(2024):
            rows, sets = S4.opt_release(HERE, m, df, _opt_classes(), 4, compiled=c0)
        df.write(f)
        out = S4.DataFile(f)
        mc = out.cells("TotalAnnualMaxCapacity")
        up = out.cells("TotalTechnologyAnnualActivityUpperLimit")
        lo = out.cells("TotalTechnologyAnnualActivityLowerLimit")
    assert set(sets["OPT2"]) == {"PPNUC"} and set(sets["OPT6a"]) == {"Techs_Car"}, sets
    assert set(sets["OPT3"]) == {"PPCHEAP", "TRCAR"}, sets
    assert [mc[("HON", "PPNUC", y)][2] for y in ("2024", "2025", "2026")] == [0, 0, 0]
    assert mc[("HON", "Techs_Car", "2025")][2] == 9 and up[("HON", "Techs_Car", "2025")][2] == 4
    assert up[("HON", "PPCHEAP", "2025")][2] == 2 and lo[("HON", "TRCAR", "2026")][2] == 2
    assert up[("HON", "TRCARELE", "2025")][2] == 99999 and lo[("HON", "TRCARELE", "2025")][2] == 0.933333
    assert lo[("HON", "TRCARELE", "2024")][2] == 1  # history kept
    assert {r["cls"] for r in rows if r["technology"] in ("PPCHEAP", "TRCAR", "Techs_Car")} == {"kept"}


def test_build_limit_guards():
    """Rule 7: the record limit, the committed build where it is larger, the file's smaller maximum where it holds
    one."""
    assert S4.build_limit_value(0.2, 0.0, None) == (0.2, "")
    assert S4.build_limit_value(0.2, 0.3, None) == (0.3, "committed build above the limit")
    assert S4.build_limit_value(0.2, 0.0, 0.05) == (0.05, "file maximum below the limit kept")
    assert S4.build_limit_value(0.2, 0.0, 99999) == (0.2, "")


DRY_DATA = """set REGION := HON ;
set YEAR := 2024 2025 ;
set TECHNOLOGY := PPHDAM PPHROR PPFOI PPCOA PPPVT ;
set TIMESLICE := S1 ;
set MODE_OF_OPERATION := 1 ;
param CapacityFactor default 1 :=
[HON,*,*]:
2024 2025 :=
;
param TotalTechnologyAnnualActivityLowerLimit default 0 :=
[HON,*,*]:
2024 2025 :=
PPHDAM 10 10
PPFOI 2 2
PPPVT 1 1
;
param TotalTechnologyAnnualActivityUpperLimit default 99999 :=
[HON,*,*]:
2024 2025 :=
PPHDAM 11 11
PPHROR 99999 99999
PPFOI 2.1 2.1
PPCOA 0 0
PPPVT 1.05 1.05
;
end;
"""


def test_dry_hydro_limits_and_fossil_release():
    """After history_end_year: hydro activity limits times the factor (a no-limit upper stays), fossil upper limits
    released to the declared default except a plant of rule 2 (PPCOA here), fossil lower limits and other plants
    unchanged; history unchanged."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "inputs" / "scenarios").mkdir(parents=True)
        (t / "inputs" / "scenarios" / "dry_hydro_factors.csv").write_text(
            "country,factor\nHonduras,0.5\n", encoding="utf-8")
        df = S4.DataFile(_file(tmp, DRY_DATA))
        ch = []
        with _start_year(2024):
            S4.apply_dry_hydro(t, {"country": "Honduras", "model": "M"}, df, ch, zero={"PPCOA"})
        lo = df.cells("TotalTechnologyAnnualActivityLowerLimit")
        up = df.cells("TotalTechnologyAnnualActivityUpperLimit")
    assert lo[("HON", "PPHDAM", "2025")][2] == 5 and up[("HON", "PPHDAM", "2025")][2] == 5.5
    assert lo[("HON", "PPHDAM", "2024")][2] == 10 and up[("HON", "PPHROR", "2025")][2] == 99999
    assert up[("HON", "PPFOI", "2025")][2] == 99999 and lo[("HON", "PPFOI", "2025")][2] == 2
    assert up[("HON", "PPFOI", "2024")][2] == 2.1 and up[("HON", "PPCOA", "2025")][2] == 0
    assert up[("HON", "PPPVT", "2025")][2] == 1.05
    assert sorted((c[0], c[1]) for c in ch) == [("PPFOI", "TotalTechnologyAnnualActivityUpperLimit"),
                                                ("PPHDAM", "TotalTechnologyAnnualActivityLowerLimit"),
                                                ("PPHDAM", "TotalTechnologyAnnualActivityUpperLimit")], ch


PACE_MODEL = """set REGION; set TECHNOLOGY; set YEAR; set TIMESLICE;
param YearSplit{l in TIMESLICE, y in YEAR};
param CapacityToActivityUnit{r in REGION, t in TECHNOLOGY};
param CapacityFactor{r in REGION, t in TECHNOLOGY, l in TIMESLICE, y in YEAR};
param AvailabilityFactor{r in REGION, t in TECHNOLOGY, y in YEAR};
param ResidualCapacity{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalAnnualMaxCapacityInvestment{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalTechnologyAnnualActivityLowerLimit{r in REGION, t in TECHNOLOGY, y in YEAR};
end;
"""

# Five plant groups, one plant each; capacity factor, year split and capacity to activity unit 1, so the capacity a
# plant needs equals its activity lower limit. 2025 is the first projection year (history ends in 2024). Keys of
# PACE_LOWER are the roles of the scenarios of group in_use of the scenario catalogue (BAU, NDC, LTS).
#   PPA (record 0.5 GW): builds 1 (2025), 2 (2026), 0.5 (2027): the pathway pace 2 is above the record.
#   PPB (record 1 GW): builds 0.1 a year: the record is above the pathway pace.
#   PPC (no record): no build in BAU; NDC builds 0.4 (2027) and 0.3 (2028); its residual capacity falls 0.4 in 2028
#       in NDC, so the build of 2028 is 0.3 + 0.4 = 0.7: the pathway pace 0.7 (NDC, 2028) is the limit.
#   PPD (no record): no lower limit, no build: no limit.
#   PPE (no record): builds 5 in 2025 only, then 0.2 (2026): a year up to the start year (2025 in the test) is left
#       out (pace 0.2).
PACE_LOWER = {
    "base": {"PPA": "0 1 3 3.5 3.5", "PPB": "0 0.1 0.2 0.3 0.4", "PPC": "0 0 0 0 0", "PPE": "0 5 5.2 5.2 5.2"},
    "ndc": {"PPA": "0 1 2 2.5 2.5", "PPB": "0 0.1 0.2 0.3 0.4", "PPC": "0 0 0 0.4 0.7", "PPE": "0 5 5.2 5.2 5.2"},
    "lts": {"PPA": "0 1 2.9 3 3", "PPB": "0 0.1 0.2 0.3 0.4", "PPC": "0 0 0 0 0", "PPE": "0 5 5.2 5.2 5.2"},
}


def _pace_data(role):
    rows = "\n".join(f"{t} {v}" for t, v in PACE_LOWER[role].items())
    res = "PPC 0.4 0.4 0.4 0.4 0" if role == "ndc" else "PPC 0 0 0 0 0"
    return f"""set REGION := TL ;
set YEAR := 2024 2025 2026 2027 2028 ;
set TECHNOLOGY := PPA PPB PPC PPD PPE ;
set TIMESLICE := All ;
set MODE_OF_OPERATION := 1 ;
param YearSplit default 0 :
2024 2025 2026 2027 2028 :=
All 1 1 1 1 1
;
param CapacityToActivityUnit default 1 :=
;
param CapacityFactor default 1 :=
;
param AvailabilityFactor default 1 :=
;
param ResidualCapacity default 0 :=
[TL,*,*]:
2024 2025 2026 2027 2028 :=
{res}
;
param TotalAnnualMaxCapacityInvestment default 99999 :=
;
param TotalTechnologyAnnualActivityLowerLimit default 0 :=
[TL,*,*]:
2024 2025 2026 2027 2028 :=
{rows}
;
end;
"""


_PACE_RESULT = {}


def _pace_run():
    """Rule 7 on a synthetic root (build rate table, scenario catalogue, model file and the BAU, NDC and LTS FINAL
    files of one model M of country Testland): the details of build_rate_detail and the written OPT file."""
    if _PACE_RESULT:
        return _PACE_RESULT
    import re
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for rel in ("config/scenarios/scenario_catalogue.csv", "config/gates/thresholds.csv",
                    "config/gates/no_limit_values.csv"):
            (t / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(HERE / rel, t / rel)
        (t / "config" / "scenarios" / "rules").mkdir(parents=True, exist_ok=True)
        (t / "config" / "scenarios" / "rules" / "build_rate_limits.csv").write_text(
            "country,technology_group,technologies,largest_addition_mw,year_of_addition,years_examined,source_id,note\n"
            "Testland,a,PPA,500,2010,2000-2024,T,test\n"
            "Testland,b,PPB,1000,2010,2000-2024,T,test\n"
            "Testland,c,PPC,,,2000-2024,T,test\n"
            "Testland,d,PPD,,,2000-2024,T,test\n"
            "Testland,e,PPE,,,2000-2024,T,test\n", encoding="utf-8")
        (t / "M").mkdir()
        (t / "M" / "OSeMOSYS_Model.txt").write_text(PACE_MODEL, encoding="utf-8")
        for role in PACE_LOWER:
            f = S4.folder_of(t, LT.scenario(role))
            (t / "M" / "Executables" / f).mkdir(parents=True)
            (t / "M" / "Executables" / f / f"{f}.txt").write_text(_pace_data(role), encoding="utf-8")
        m = {"model": "M", "country": "Testland", "path": "M", "stage3": "no"}
        S4._PACE.pop((str(t), "M"), None)
        base = S4.data_path(t, m, LT.scenario("base"))
        df, c0 = S4.DataFile(base), S4.DataFile(base)
        opt7 = dict(model="all", parameter="TotalAnnualMaxCapacityInvestment",
                    technology_pattern="group:power_plant_prefix", release_to="build_rate_limit", rule_id="OPT7",
                    selection="computed", computed_set="record_or_pathway_pace", basis="test", _rx=None, _set=None, **{"class": "physical"})
        rest = dict(model="all", parameter="all", technology_pattern=".*", release_to="", rule_id="R10", basis="test",
                    selection="pattern", computed_set="", _rx=re.compile(".*"), _set=None, **{"class": "physical"})
        with _start_year(2025):  # the pathways are read after the start year (2025 here, so 2026 on)
            rows, sets = S4.opt_release(t, m, df, [opt7, rest], 4, compiled=c0)
        out = t / "opt.txt"
        df.write(out)
        _PACE_RESULT.update(sets=sets["OPT7"], mx=S4.DataFile(out).cells("TotalAnnualMaxCapacityInvestment"))
    return _PACE_RESULT


def _written(r, tech):
    return [r["mx"][("TL", tech, y)][2] if ("TL", tech, y) in r["mx"] else None for y in ("2026", "2027", "2028")]


def test_pace_above_record_is_written():
    r = _pace_run()
    d = r["sets"]["PPA"]
    assert d["limit_basis"] == "pathway" and d["pathway_pace_gw"] == 2, d
    assert d["pathway_scenario"] == LT.scenario("base"), d
    assert d["pathway_year"] == "2026" and _written(r, "PPA") == [2, 2, 2], r["mx"]


def test_record_above_pace_is_written():
    r = _pace_run()
    d = r["sets"]["PPB"]
    assert d["limit_basis"] == "record" and abs(d["pathway_pace_gw"] - 0.1) < 1e-9, d
    assert _written(r, "PPB") == [1, 1, 1]


def test_no_record_takes_pathway_pace():
    r = _pace_run()
    d = r["sets"]["PPC"]
    assert d["record_gw"] == "" and d["limit_basis"] == "pathway", d
    assert d["pathway_scenario"] == LT.scenario("ndc") and d["pathway_year"] == "2028", d
    assert abs(d["pathway_pace_gw"] - 0.7) < 1e-9, d
    assert _written(r, "PPC") == [0.7, 0.7, 0.7]


def test_neither_record_nor_pace_no_limit():
    r = _pace_run()
    assert "PPD" not in r["sets"] and _written(r, "PPD") == [None, None, None]
    assert S4.group_limit(None, None) == (None, "") and S4.group_limit(None, 0.0) == (None, "")


def test_first_projection_year_left_out():
    r = _pace_run()
    d = r["sets"]["PPE"]
    assert abs(d["pathway_pace_gw"] - 0.2) < 1e-9 and d["pathway_year"] == "2026", d
    assert _written(r, "PPE") == [0.2, 0.2, 0.2]
    assert S4.group_limit(None, 0.1234561) == (0.123457, "pathway")  # a pace is rounded up, never down


REL_DATA = """set REGION := HON ;
set YEAR := 2025 2026 2027 2028 2041 2042 ;
set TECHNOLOGY := PPHDAM PPFOI PPPVT PPWND ;
set FUEL := ELE ;
set EMISSION := CO2e_sources ;
set MODE_OF_OPERATION := 1 ;
set TIMESLICE := S1 ;
param CapitalCost default 0 :=
[HON,*,*]:
2025 2026 2027 2028 2041 2042 :=
PPHDAM 2000 2000 2000 2000 2000 2000
PPFOI 900 900 900 900 900 900
PPPVT 800 800 800 800 800 800
PPWND 1200 1200 1200 1200 1200 1200
;
param TotalAnnualMaxCapacityInvestment default 99999 :=
;
param TotalAnnualMinCapacityInvestment default 0 :=
[HON,*,*]:
2025 2026 2027 2028 2041 2042 :=
PPHDAM 0.02 0 0 0 0 0
;
param TotalTechnologyAnnualActivityLowerLimit default 0 :=
[HON,*,*]:
2025 2026 2027 2028 2041 2042 :=
PPFOI 15 15 15 15 15 15
;
param TotalTechnologyAnnualActivityUpperLimit default 99999 :=
[HON,*,*]:
2025 2026 2027 2028 2041 2042 :=
PPFOI 16 16 16 16 16 16
;
end;
"""


REL_PARAMS = """param CapitalCost{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalAnnualMinCapacityInvestment{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalTechnologyAnnualActivityUpperLimit{r in REGION, t in TECHNOLOGY, y in YEAR};
"""


def _rel_classes():
    import re
    rows = [dict(model="all", parameter="TotalAnnualMaxCapacityInvestment", technology_pattern="group:power_plant_prefix",
                 release_to="build_rate_limit", rule_id="OPT7", selection="computed",
                 computed_set="record_or_pathway_pace", **{"class": "physical"}),
            dict(model="all", parameter="TotalTechnologyAnnualActivityLowerLimit", technology_pattern="(PP|PWR).*",
                 release_to="default", rule_id="R06", selection="pattern", computed_set="", **{"class": "pin"}),
            dict(model="all", parameter="TotalTechnologyAnnualActivityUpperLimit", technology_pattern="(PP|PWR).*",
                 release_to="default", rule_id="R07", selection="pattern", computed_set="", **{"class": "pin"}),
            dict(model="all", parameter="all", technology_pattern=".*", release_to="", rule_id="R10",
                 selection="pattern", computed_set="", **{"class": "physical"})]
    for r in rows:
        r["basis"] = "test"
        r["_rx"] = re.compile(r["technology_pattern"]) if r["selection"] == "pattern" else None
        r["_set"] = None
    return rows


def _rel_run(newcap, groups="Testland,solar_wind,PPPVT|PPWND,300,2010,2000-2024,T,test\n"):
    """OPT on REL_DATA with a synthetic root (one build rate group; the BAU, NDC and LTS files are REL_DATA, so the
    pathway pace is 0 and the record 0.3 GW is the group limit) and the given solved base builds."""
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for rel in ("config/scenarios/scenario_catalogue.csv", "config/gates/thresholds.csv",
                    "config/gates/no_limit_values.csv"):
            (t / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(HERE / rel, t / rel)
        (t / "config" / "scenarios" / "rules").mkdir(parents=True, exist_ok=True)
        (t / "config" / "scenarios" / "rules" / "build_rate_limits.csv").write_text(
            "country,technology_group,technologies,largest_addition_mw,year_of_addition,years_examined,source_id,note\n"
            + groups, encoding="utf-8")
        (t / "M").mkdir()
        (t / "M" / "OSeMOSYS_Model.txt").write_text(PACE_MODEL.replace("end;", REL_PARAMS + "end;"), encoding="utf-8")
        for role in ("base", "ndc", "lts"):
            f = S4.folder_of(t, LT.scenario(role))
            (t / "M" / "Executables" / f).mkdir(parents=True)
            (t / "M" / "Executables" / f / f"{f}.txt").write_text(REL_DATA, encoding="utf-8")
        m = {"model": "M", "country": "Testland", "path": "M", "stage3": "no"}
        S4._PACE.pop((str(t), "M"), None)
        base = S4.data_path(t, m, LT.scenario("base"))
        df, c0 = S4.DataFile(base), S4.DataFile(base)
        rows, sets = S4.opt_release(t, m, df, _rel_classes(), 4, compiled=c0, newcap=newcap)
        out = t / "opt.txt"
        df.write(out)
        o = S4.DataFile(out)
        return dict(rows=rows, sets=sets, lo=o.cells("TotalTechnologyAnnualActivityLowerLimit"),
                    up=o.cells("TotalTechnologyAnnualActivityUpperLimit"),
                    mx=o.cells("TotalAnnualMaxCapacityInvestment"))


def test_release_factor_values():
    """D4: f is 1 up to the start year, 14/15 one year after, 0 from the 15th year after the start year."""
    s, n = S4.start_year(), S4.release_years()
    assert (s, n) == (2026, 15)
    assert S4.release_factor(2025) == 1.0 and S4.release_factor(2026) == 1.0
    assert abs(S4.release_factor(2027) - 14 / 15) < 1e-12 and S4.release_factor(2041) == 0.0
    assert S4.release_factor(2050) == 0.0


def test_gradual_release_lower_and_upper():
    """A pin lower limit falls by the release factor after the start year (base value through it, 0 from 2041); a
    pin upper limit keeps the base value through the start year and takes the no-limit default after it."""
    r = _rel_run({})
    lo = [r["lo"][("HON", "PPFOI", y)][2] for y in ("2025", "2026", "2027", "2028", "2041")]
    up = [r["up"][("HON", "PPFOI", y)][2] for y in ("2026", "2027")]
    assert lo == [15, 15, 14, 13, 0], lo
    assert up == [16, 99999], up


def test_no_building_in_the_past():
    """Rule 8: TotalAnnualMaxCapacityInvestment of every power plant up to the start year equals the solved new
    capacity of the base scenario, raised by the solver tolerance and rounded up at the sixth significant digit
    (solved_ceiling), and never below the committed build."""
    r = _rel_run({("PPPVT", 2025): 0.01234567, ("PPHDAM", 2025): 0.0199999, ("PPFOI", 2026): 0.0})
    mx = r["mx"]
    assert mx[("HON", "PPPVT", "2025")][2] == 0.0123557, mx[("HON", "PPPVT", "2025")]
    assert mx[("HON", "PPHDAM", "2025")][2] == 0.0200099  # the solved build, raised by the solver tolerance
    assert mx[("HON", "PPFOI", "2026")][2] == 0 and mx[("HON", "PPWND", "2026")][2] == 0
    assert {x["rule"] for x in r["rows"] if x["cls"] == "past"} == {"OPT8"}


def test_build_limit_shared_by_the_plants_of_a_group():
    """Rule 7 after the start year: the group limit (record 0.3 GW) shared by the two plants of the group on the menu
    (0.15 each), or the largest build of the plant after the start year in the solved base where it is larger."""
    r = _rel_run({("PPWND", 2030): 0.2, ("PPWND", 2026): 0.9})
    mx = r["mx"]
    assert mx[("HON", "PPPVT", "2027")][2] == 0.15 and mx[("HON", "PPPVT", "2042")][2] == 0.15
    assert mx[("HON", "PPWND", "2027")][2] == 0.20001  # the 2026 build is up to the start year and not counted
    d = r["sets"]["_plant_limits"]["PPPVT"]
    assert d["plants_on_menu"] == 2 and d["group_limit_gw"] == 0.3, d


def test_rule2_never_below_solved_base_capacity():
    """Rule 2 holds a plant at its compiled maximum capacity after the start year, but never below the capacity the
    solved base gives it (rounded up at the sixth significant digit), so the solved base stays a solution."""
    import re
    with tempfile.TemporaryDirectory() as tmp:
        f = _file(tmp, OPT_DATA.replace("2024 2025 2026", "2026 2027 2028").replace("PPNUC 0 99999 99999",
                                                                                   "PPNUC 0 99999 99999"), "o.txt")
        c0 = S4.DataFile(_file(tmp, OPT_DATA.replace("2024 2025 2026", "2026 2027 2028").replace(
            "PPNUC 0 99999 99999", "PPNUC 0 0 0"), "c0.txt"))
        df = S4.DataFile(f)
        rows = [dict(model="all", parameter="TotalAnnualMaxCapacity", technology_pattern="group:power_plant_prefix",
                     release_to="compiled_base", rule_id="OPT2", selection="computed",
                     computed_set="zero_in_compiled_base", basis="test", _rx=None, _set=None, **{"class": "physical"}),
                dict(model="all", parameter="all", technology_pattern=".*", release_to="", rule_id="R10", basis="test",
                     selection="pattern", computed_set="", _rx=re.compile(".*"), _set=None, **{"class": "physical"})]
        m = {"model": "M", "country": "Honduras", "stage3": "no"}
        S4.opt_release(HERE, m, df, rows, 4, compiled=c0, capacity={("PPNUC", 2028): 0.01234567})
        df.write(f)
        mc = S4.DataFile(f).cells("TotalAnnualMaxCapacity")
    assert [mc[("HON", "PPNUC", y)][2] for y in ("2027", "2028")] == [0, 0.0123557], mc


def test_ltsopt_limits_after_start_year_rounded_up():
    """LTS-OPT emission limits are the solved LTS emissions raised by the solver tolerance and rounded up at the
    sixth significant digit."""
    with tempfile.TemporaryDirectory() as tmp:
        f = _file(tmp)
        out = _file(tmp, GLPK.replace("5.25 ", "5.123456789 ").replace("4.75 ", "4.1234561 "), "lts.out")
        with _start_year(2025):
            w = S4.write_ltsopt_limits(f, out, "Honduras")
        lim = S4.DataFile(f).cells("AnnualEmissionLimit")
    assert w[("CO2e_sources", 2026)] == 4.12347 and w[("CO2e_sources", 2025)] == 5.12347, w
    assert lim[("HON", "CO2e_sources", "2026")][2] == 4.12347


def test_cases_change_only_after_start_year():
    """A fuel price case and the dry hydro case leave every year up to the start year at the base values."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "inputs" / "scenarios").mkdir(parents=True)
        (t / "inputs" / "scenarios" / "fuel_prices_cases.csv").write_text(
            "country,model,technology,parameter,mode,year,case,value\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2025,fuel_high,13\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2026,fuel_high,14\n", encoding="utf-8")
        (t / "inputs" / "scenarios" / "dry_hydro_factors.csv").write_text(
            "country,factor\nHonduras,0.5\n", encoding="utf-8")
        df = S4.DataFile(_file(tmp))
        with _start_year(2025):
            n, missing = S4.apply_fuel(t, {"model": "M", "country": "Honduras"}, df, "fuel_high", "BAU")
            S4.apply_dry_hydro(t, {"country": "Honduras", "model": "M"}, df, [], zero=set())
        c, cf = df.cells("VariableCost"), df.cells("CapacityFactor")
    assert n == 1 and [c[("HON", "DIST_DSL", "1", y)][2] for y in ("2025", "2026")] == [11, 14]
    assert cf[("HON", "PPHDAM", "S1", "2025")][2] == 1.0 and cf[("HON", "PPHDAM", "S1", "2026")][2] == 0.5


BASE_OUT = """Problem:    osemosys
Status:     OPTIMAL
Objective:  cost = 100 (MINimum)

   No. Column name  St   Activity     Lower bound   Upper bound    Marginal
------ ------------ -- ------------- ------------- ------------- -------------
     1 TotalTechnologyAnnualActivity[HON,PPPVT,2026]
                    B            2.5             0
     5 TotalTechnologyAnnualActivity[HON,PPPVT,2023]
                    B            1               0
     6 TotalTechnologyAnnualActivity[HON,PPPVT,2024]
                    B            1               0
     7 TotalTechnologyAnnualActivity[HON,PPPVT,2025]
                    B            2               0
     2 AnnualEmissions[HON,CO2e_sources,2026]
                    B            4.75            0

Karush-Kuhn-Tucker optimality conditions:
"""


def test_base_check_flags_a_limit_the_base_breaks():
    """base-check: an activity lower limit the solved base meets passes; one above the solved base activity and an
    emission limit below the solved emissions fail."""
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for rel in ("config/gates/thresholds.csv", "config/gates/no_limit_values.csv"):
            (t / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(HERE / rel, t / rel)
        base = _file(tmp, DATA, "base.txt")
        good = _file(tmp, DATA.replace("PPPVT 1 1 2 3", "PPPVT 1 1 2 2.5"), "good.txt")
        bad = _file(tmp, DATA.replace("PPPVT 1 1 2 3", "PPPVT 1 1 2 2.6").replace(
            "param AnnualEmissionLimit default 99999 :=", "param AnnualEmissionLimit default 99999 :=\n"
            "[HON,*,*]:\n2023 2024 2025 2026 :=\nCO2e_sources 99999 99999 99999 4.7"), "bad.txt")
        out = _file(tmp, BASE_OUT, "base_output.txt")
        thr = S4.thresholds(t)
        m = {"model": "M"}
        rg, ng, fg = S4.base_check(t, m, "OPT", good, base, out, thr)
        rb, nb, fb = S4.base_check(t, m, "OPT", bad, base, out, thr)
    assert fg == 0 and fb == 2, (rg, rb)
    assert {r["parameter"] for r in rb if r["result"] == "FAIL"} == {"TotalTechnologyAnnualActivityLowerLimit",
                                                                       "AnnualEmissionLimit"}



def test_rule8_hold_base_every_technology_min_and_max():
    """LAC_RUN_FIX2 (F1): hold_base writes, for every technology and every year up to the start year, the maximum
    investment at the solved ceiling of the base build and the minimum investment rounded down at the sixth
    significant digit less solver_abs_tol (not below 0); a year after the start year is left alone."""
    import stage4_apply as S4
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "f.txt"
        f.write_text(HOLD_FILE, encoding="utf-8")
        df = S4.DataFile(f)
        rows = S4.hold_base(df, {("PPX", 2025): 1.2345678, ("TRV", 2026): 0.0}, s=2026)
        df.write(f)
        df = S4.DataFile(f)
        ma = {k: v[2] for k, v in df.cells("TotalAnnualMaxCapacityInvestment").items()}
        mi = {k: v[2] for k, v in df.cells("TotalAnnualMinCapacityInvestment").items()}
    assert {(r[0], r[1][1], r[1][2]) for r in rows} == {
        (p, t, y) for p in S4.HOLD_BUILD for t in ("PPX", "TRV") for y in ("2025", "2026")}, rows
    tol = float(S4.thresholds(S4.ROOT)["solver_abs_tol"])
    assert ma[("R", "PPX", "2025")] == S4.solved_ceiling(1.2345678) >= 1.2345678
    assert abs(mi[("R", "PPX", "2025")] - S4.floor_sig(1.2345678 - max(5e-7, tol))) < 1e-12, mi
    assert mi[("R", "PPX", "2025")] <= 1.2345678 - tol
    # a printed value rounded up (a no-limit build printed as 1e+11) gives a floor below the true value
    assert S4.solved_floor(1e11) < 99999999999.0
    assert ma[("R", "TRV", "2026")] == 0 and ma[("R", "PPX", "2026")] == 0, ma
    assert mi.get(("R", "TRV", "2025"), 0) == 0
    assert ma[("R", "PPX", "2027")] == 99999, ma


HOLD_FILE = """set REGION := R ;
set TECHNOLOGY := PPX TRV ;
set YEAR := 2025 2026 2027 ;
param TotalAnnualMaxCapacityInvestment default 99999 :=
[R,*,*]:
2025 2026 2027 :=
PPX 99999 99999 99999
;
param TotalAnnualMinCapacityInvestment default 0 :=
;
"""


def test_stage0_plant_need_never_counts_nonplant_above_its_limit():
    """LAC_RUN_FIX2 step 1: the plant need is delivered less the smaller of the anchor-year non-plant share times
    delivered and what the non-plant supply may give by its limits; a backstop is never non-plant supply."""
    import stage0_collect_outputs as S0
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "d.txt"
        d.write_text(NEED_FILE, encoding="utf-8")
        o = Path(tmp) / "o.txt"
        o.write_text(NEED_OUT, encoding="utf-8")
        dy, _ = S0.delivery(o, d, anchor_year=2024)
    by = {r["Year"]: r for r in dy}
    assert abs(by[2024]["NonPlant_Share_Anchor"] - 0.2) < 1e-12, by
    assert abs(by[2030]["Plant_Need_Delivered_PJ"] - (100 - 5)) < 1e-9, by[2030]  # imports held at their limit 5
    assert abs(by[2024]["Plant_Need_Delivered_PJ"] - 8) < 1e-9, by[2024]  # share 0.2 of 10 below the limit
    assert abs(by[2030]["Backstop_Delivered_PJ"] - 1) < 1e-9 and by[2030]["NonPlant_Delivered_PJ"] == 0, by[2030]


NEED_FILE = """set REGION := R ;
set TECHNOLOGY := PPX IMP_ELE BACK ;
set FUEL := ELE ;
set YEAR := 2024 2030 ;
set MODE_OF_OPERATION := 1 ;
param OutputActivityRatio default 0 :=
[R,*,ELE,1,*]:
2024 2030 :=
PPX 1 1
IMP_ELE 1 1
BACK 1 1
;
param TotalTechnologyAnnualActivityUpperLimit default 99999 :=
[R,*,*]:
2024 2030 :=
IMP_ELE 5 5
;
param TotalAnnualMaxCapacity default 99999 :=
;
param CapacityToActivityUnit default 1 :=
;
param VariableCost default 0 :=
[R,*,1,*]:
2024 2030 :=
BACK 9999999 9999999
;
param FixedCost default 0 :=
;
param CapitalCost default 0 :=
;
"""

NEED_OUT = """Problem:    osemosys
Status:     OPTIMAL
Objective:  cost = 100 (MINimum)

   No. Column name  St   Activity     Lower bound   Upper bound    Marginal
------ ------------ -- ------------- ------------- ------------- -------------
     1 ProductionByTechnologyAnnual[R,PPX,ELE,2024]
                    B              8             0
     2 ProductionByTechnologyAnnual[R,IMP_ELE,ELE,2024]
                    B              2             0
     3 ProductionByTechnologyAnnual[R,PPX,ELE,2030]
                    B             99             0
     4 ProductionByTechnologyAnnual[R,BACK,ELE,2030]
                    B              1             0
"""


def test_normal_hydrology_capacity_factor_shares_and_lowest_year():
    """LAC_RUN_FIX2 (F3): the normal hydro capacity factor is the mean of the yearly factors (mid-year capacity) over
    the window, the normal share of a group its mean share of the non-hydro plant generation (imports left out), and
    the lowest factor of the whole record is given with its year."""
    import normal_hydrology as NHY
    rec = {"X": {"hydro": {2014: 876.0, 2015: 438.0, 2016: 876.0},
                 "hydro_capacity": {2014: 200.0, 2015: 200.0, 2016: 200.0},
                 "coal and petcoke": {2015: 300.0, 2016: 100.0}, "solar": {2015: 100.0, 2016: 100.0},
                 "imports": {2015: 1000.0, 2016: 1000.0}}}
    rows = {(r["item"], r["group"]): r for r in NHY.build(rec, 2015, 2016)}
    cf15, cf16 = 438.0 * 1000 / (200 * 8760), 876.0 * 1000 / (200 * 8784)
    assert abs(rows[("normal_hydro_capacity_factor", "hydro")]["value"] - round((cf15 + cf16) / 2, 6)) < 1e-9
    assert abs(rows[("normal_share", "coal and petcoke")]["value"] - (0.75 + 0.5) / 2) < 1e-9, rows
    assert ("normal_share", "imports") not in rows
    assert rows[("lowest_hydro_capacity_factor", "hydro")]["note"] == "lowest year 2015", rows


def test_normal_hydrology_shares_of_a_year():
    """LAC_RUN_FIX2 (F2): hydro plants take their freeze over the year's generation; the rest is shared among the
    groups by their normal shares and inside a group by the anchor-year proportions; a group without a plant gives
    its share to the others; a plant of no record group keeps its anchor share."""
    import normal_hydrology as NHY
    tab = {"Guatemala": {"cf": 0.5, "shares": {"coal and petcoke": 0.5, "solar": 0.3, "wind": 0.2}, "lowest": None}}
    anchor = {"PPHDAM": 0.4, "PPCOA": 0.3, "PPPVT": 0.1, "PPPVD": 0.1, "PPNUC": 0.1}
    log = []
    sh = NHY.normal_shares("Guatemala", 100.0, {"PPHDAM": 40.0}, anchor, {}, tab, log)
    assert abs(sh["PPHDAM"] - 0.4) < 1e-12 and abs(sh["PPNUC"] - 0.1) < 1e-12, sh
    rest = 1.0 - 0.4 - 0.1
    assert abs(sh["PPCOA"] - rest * 0.5 / 0.8) < 1e-12, sh  # wind has no plant: its 0.2 goes to the others
    assert abs(sh["PPPVT"] - rest * 0.3 / 0.8 / 2) < 1e-12 and abs(sh["PPPVD"] - sh["PPPVT"]) < 1e-12, sh
    assert abs(sum(sh.values()) - 1.0) < 1e-12 and log, (sh, log)


RULE_A_ANCHOR = {"PPHDAM": 30.0, "PPHROR": 10.0, "PPCOA": 20.0, "PPFOI": 10.0, "PPPVT": 20.0, "PPWND": 10.0}
RULE_A_HYDRO = ["PPHDAM", "PPHROR"]
RULE_A_FOSSIL = {"PPCOA", "PPFOI"}


def test_rule_a_hydro_down_fossil_fill():
    """LAC_RUN_FIX3 rule A, hydro below its anchor share: hydro takes its normal output split by the anchor-year
    output (3:1), the fossil plants take the difference in proportion (2:1), the other plants keep their anchor share,
    and the shares sum to 1."""
    import normal_hydrology as NHY
    sh = NHY.rule_a_shares(110.0, RULE_A_ANCHOR, RULE_A_HYDRO, 33.0, RULE_A_FOSSIL)
    assert abs(sh["PPHDAM"] - 24.75 / 110) < 1e-12 and abs(sh["PPHROR"] - 8.25 / 110) < 1e-12, sh
    delta = 0.4 - 33.0 / 110
    assert abs(sh["PPCOA"] - (0.2 + delta * 2 / 3)) < 1e-12 and abs(sh["PPFOI"] - (0.1 + delta / 3)) < 1e-12, sh
    assert abs(sh["PPPVT"] - 0.2) < 1e-12 and abs(sh["PPWND"] - 0.1) < 1e-12, sh
    assert abs(sum(sh.values()) - 1.0) < 1e-12, sh


def test_rule_a_hydro_up_fossil_gives_way():
    """Rule A, hydro above its anchor share: the fossil shares fall by the difference in proportion; the others keep
    theirs; the sum is 1."""
    import normal_hydrology as NHY
    sh = NHY.rule_a_shares(100.0, RULE_A_ANCHOR, RULE_A_HYDRO, 50.0, RULE_A_FOSSIL)
    assert abs(sh["PPHDAM"] + sh["PPHROR"] - 0.5) < 1e-12, sh
    assert abs(sh["PPCOA"] - 0.2 * (1 - 0.1 / 0.3)) < 1e-12 and abs(sh["PPFOI"] - 0.1 * (1 - 0.1 / 0.3)) < 1e-12, sh
    assert abs(sh["PPPVT"] - 0.2) < 1e-12 and abs(sum(sh.values()) - 1.0) < 1e-12, sh


def test_rule_a_delta_larger_than_fossil():
    """Rule A, hydro up by more than the fossil shares: the fossil shares go to 0 and the rest comes from the other
    non-hydro plants in proportion to their anchor shares; the sum is 1; a hydro plant with no anchor output gets 0."""
    import normal_hydrology as NHY
    anchor = dict(RULE_A_ANCHOR, PPHNEW=0.0)
    sh = NHY.rule_a_shares(100.0, anchor, RULE_A_HYDRO + ["PPHNEW"], 85.0, RULE_A_FOSSIL)
    assert sh["PPHNEW"] == 0.0 and abs(sh["PPHDAM"] + sh["PPHROR"] - 0.85) < 1e-12, sh
    assert sh["PPCOA"] == 0.0 and sh["PPFOI"] == 0.0, sh
    rest = 0.45 - 0.3
    assert abs(sh["PPPVT"] - (0.2 - rest * 2 / 3)) < 1e-12 and abs(sh["PPWND"] - (0.1 - rest / 3)) < 1e-12, sh
    assert abs(sum(sh.values()) - 1.0) < 1e-12, sh


def test_rule_a_within_output_potential():
    """Rule A within the output the capacity in service can give: a hydro plant above its potential is cut to it and
    the shortfall goes to the fossil plants; a fossil plant keeps at least its anchor share but takes fill only up to
    its potential, the rest going to the fossil plants with room, then the hydro plants with room, then the other
    plants in proportion; the shares sum to 1 and other plants keep their anchor share while the fill fits."""
    import normal_hydrology as NHY
    sh = NHY.rule_a_shares(110.0, RULE_A_ANCHOR, RULE_A_HYDRO, 33.0, RULE_A_FOSSIL)
    pot = {"PPHDAM": 20.0, "PPHROR": 30.0, "PPCOA": 40.0, "PPFOI": 11.0, "PPPVT": 0.0, "PPWND": 0.0}
    out = NHY.rule_a_capped(sh, 110.0, RULE_A_ANCHOR, RULE_A_HYDRO, RULE_A_FOSSIL, pot)
    assert abs(out["PPHDAM"] - 20.0 / 110) < 1e-12 and abs(out["PPHROR"] - sh["PPHROR"]) < 1e-12, out
    assert abs(out["PPFOI"] - 11.0 / 110) < 1e-12, out  # its anchor share 0.1 is above its potential share 0.1
    assert abs(out["PPPVT"] - 0.2) < 1e-12 and abs(out["PPWND"] - 0.1) < 1e-12, out
    assert abs(sum(out.values()) - 1.0) < 1e-12, out
    tight = dict(pot, PPCOA=0.0, PPFOI=0.0, PPHROR=12.0)
    out = NHY.rule_a_capped(sh, 110.0, RULE_A_ANCHOR, RULE_A_HYDRO, RULE_A_FOSSIL, tight)
    assert abs(out["PPCOA"] - 0.2) < 1e-12 and abs(out["PPFOI"] - 0.1) < 1e-12, out  # anchor shares kept
    assert abs(out["PPHROR"] - 12.0 / 110) < 1e-12, out  # hydro room filled
    assert out["PPPVT"] > 0.2 and abs(out["PPPVT"] / out["PPWND"] - 2.0) < 1e-9, out  # the rest by anchor shares
    assert abs(sum(out.values()) - 1.0) < 1e-12, out


def test_rule_a_correction_row_difference_to_fossil():
    """Rule A with a correction row of a plateau year (normal_hydrology.rule_a_fixed): the row sets its plants, the
    difference goes to the fossil plants, the other plants keep their share, and the sum stays 1."""
    import normal_hydrology as NHY
    base = NHY.rule_a_shares(100.0, RULE_A_ANCHOR, RULE_A_HYDRO, 40.0, RULE_A_FOSSIL)
    out = NHY.rule_a_fixed(base, {"PPHDAM": 0.33, "PPHROR": 0.11}, RULE_A_FOSSIL)
    assert out["PPHDAM"] == 0.33 and out["PPPVT"] == base["PPPVT"] and out["PPWND"] == base["PPWND"], out
    assert abs(out["PPCOA"] + out["PPFOI"] - (base["PPCOA"] + base["PPFOI"] - 0.04)) < 1e-12, out
    assert abs(sum(out.values()) - 1.0) < 1e-12, out


def test_rule_a_anchor_activity_reads_only_anchor_year_inputs_or_stage0():
    """Rule A anchor activity: the anchor-year lower limit where the inputs fix the plant (an upper limit within
    lower_to_upper_factor), else the Stage 0 BAU output of anchor_year; other years of the inputs are not read (the
    history years keep their own source)."""
    import normal_hydrology as NHY
    a = int(LT.controller("anchor_year"))
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        hdr = "PARAMETER,Scenario,REGION,TECHNOLOGY,FUEL,EMISSION,MODE_OF_OPERATION,YEAR,TIMESLICE,SEASON,DAYTYPE," \
              "DAILYTIMEBRACKET,STORAGE,Value\n"
        (d / "TotalTechnologyAnnualActivityLowerLimit.csv").write_text(
            hdr + f"L,BAU,R,PPA,,,,{a},,,,,,2.0\nL,BAU,R,PPB,,,,{a},,,,,,1.0\nL,BAU,R,PPA,,,,{a - 1},,,,,,9.0\n",
            encoding="utf-8")
        (d / "TotalTechnologyAnnualActivityUpperLimit.csv").write_text(hdr + f"U,BAU,R,PPA,,,,{a},,,,,,2.01\n",
                                                                       encoding="utf-8")
        (d / "STAGE0_SHARES.csv").write_text(
            "Country,Scenario,Year,Technology,Gen_PJ,Total_Gen_PJ,Share_Pct\n"
            f"X,BAU_S0,{a},PPA,2.5,5,50\nX,BAU_S0,{a},PPB,1.5,5,30\nX,BAU_S0,{a},PPC,1.0,5,20\n"
            f"X,BAU_S0,{a - 1},PPC,7.0,5,20\n", encoding="utf-8")
        src = {}
        out = NHY.anchor_activity("X", d, ["PPA", "PPB", "PPC", "PPD"], d, source=src)
    assert out == {"PPA": 2.0, "PPB": 1.5, "PPC": 1.0, "PPD": 0.0}, out
    assert src == {"PPA": "input", "PPB": "stage0", "PPC": "stage0", "PPD": "stage0"}, src


def _rule_k_toy(d):
    """A toy country X for rule K in folder d: B1 tables of the base scenario (and a Stage 0 generation table). Anchor
    output of every plant fixed by the inputs (lower limit = upper limit). PPFOI: capacity 1 GW in every year, capacity
    factor 0.5 in anchor_year and 0.3 after (its anchor share asks more than 0.3 gives). PPCOA: capacity 1 GW to
    anchor_year and 0.4 GW after, capacity factor 0.5 in every year. PPNGS: capacity 1 GW, capacity factor 0.6 in
    anchor_year and 0.5 after, anchor output 0.3 x 31.536 PJ (within its potential). PPHDAM: hydro."""
    a = int(LT.controller("anchor_year"))
    ys = [a - 1, a, a + 1, a + 2, a + 3]
    hdr = "PARAMETER,Scenario,REGION,TECHNOLOGY,FUEL,EMISSION,MODE_OF_OPERATION,YEAR,TIMESLICE,SEASON,DAYTYPE," \
          "DAILYTIMEBRACKET,STORAGE,Value\n"
    cf = {"PPFOI": lambda y: 0.5 if y <= a else 0.3, "PPCOA": lambda y: 0.5, "PPNGS": lambda y: 0.6 if y <= a else 0.5,
          "PPHDAM": lambda y: 0.5}
    res = {"PPFOI": lambda y: 1.0, "PPCOA": lambda y: 1.0 if y <= a else 0.4, "PPNGS": lambda y: 1.0,
           "PPHDAM": lambda y: 3.0}
    out = {"PPFOI": 0.5 * 31.536, "PPCOA": 0.5 * 31.536, "PPNGS": 0.3 * 31.536, "PPHDAM": 40.0}
    rows = {"CapacityFactor": [f"CF,BAU,X,{t},,,,{y},All,,,,,{f(y)}" for t, f in cf.items() for y in ys],
            "ResidualCapacity": [f"R,BAU,X,{t},,,,{y},,,,,,{f(y)}" for t, f in res.items() for y in ys],
            "YearSplit": [f"Y,BAU,,,,,,{y},All,,,,,1.0" for y in ys],
            "CapacityToActivityUnit": [f"C,BAU,X,{t},,,,,,,,,,31.536" for t in cf],
            "TotalTechnologyAnnualActivityLowerLimit": [f"L,BAU,X,{t},,,,{a},,,,,,{v}" for t, v in out.items()],
            "TotalTechnologyAnnualActivityUpperLimit": [f"U,BAU,X,{t},,,,{a},,,,,,{v}" for t, v in out.items()]}
    for name, rr in rows.items():
        (d / f"{name}.csv").write_text(hdr + "\n".join(rr) + "\n", encoding="utf-8")
    gen = sum(out.values())
    (d / "X").mkdir()
    (d / "X" / f"EMPIRICAL_GEN__X__{LT.scenario('base')}_S0.csv").write_text(
        "Year,Empirical_Gen_PJ\n" + "".join(f"{y},{gen}\n" for y in ys), encoding="utf-8")
    return a


def test_rule_k_floor_on_a_toy_country():
    """Rule K (normal_hydrology.fossil_capacity_factor_floor): a fossil plant whose capacity factor falls with its
    capacity unchanged, so that its anchor share asks more than its potential, gets the anchor-year factor in every
    later year; a plant whose capacity falls keeps its factors (it is under the rule, but its factor does not fall);
    a plant within its potential keeps its factors (not under the rule); the hydro plant is not touched; a plant whose
    own anchor-year output fits its potential is not under the rule. Rule A then sees the potential after the rule
    (output_potential with cf_after)."""
    import normal_hydrology as NHY
    tab = {"X": {"cf": 0.5, "shares": {"oil products": 1.0}, "lowest": None}}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        a = _rule_k_toy(d)
        techs = ["PPFOI", "PPCOA", "PPNGS", "PPHDAM"]
        kf = NHY.fossil_capacity_factor_floor("X", d, techs, d, d / "none_output.txt", tab)
        before = NHY.capacity_factor_cells(d, techs)
        pot0 = NHY.output_potential(d, techs, [a + 1], None, a)
        pot1 = NHY.output_potential(d, techs, [a + 1], None, a, cf_after=kf)
    assert {k for k in kf if k[0] == "PPFOI"} == {("PPFOI", "All", y) for y in (a + 1, a + 2, a + 3)}, kf
    assert all(v == 0.5 for k, v in kf.items() if k[0] == "PPFOI"), kf
    assert all(v == before[k] for k, v in kf.items() if k[0] == "PPCOA") and any(k[0] == "PPCOA" for k in kf), kf
    assert not any(k[0] in ("PPNGS", "PPHDAM") for k in kf), kf
    assert abs(pot1[("PPFOI", a + 1)] - 0.5 * 31.536) < 1e-9 and abs(pot0[("PPFOI", a + 1)] - 0.3 * 31.536) < 1e-9
    assert pot1[("PPCOA", a + 1)] == pot0[("PPCOA", a + 1)] and pot1[("PPNGS", a + 1)] == pot0[("PPNGS", a + 1)]
    # a plant whose own anchor-year output fits its potential is not under the rule, whatever its share of generation
    cells = {("PPX", "All", a): 0.8, ("PPX", "All", a + 1): 0.7}
    assert NHY.rule_k({"PPX": 10.0}, {"PPX"}, {("PPX", a + 1): 12.0}, cells, a, [a + 1]) == {}
    assert NHY.rule_k({"PPX": 13.0}, {"PPX"}, {("PPX", a + 1): 12.0}, cells, a, [a + 1]) == {("PPX", "All", a + 1): 0.8}


def test_stage3_final_file_holds_rule_k_values():
    """Stage 3 writes the capacity factors of rule K into a FINAL data file (stage3_apply.write_capacity_factor_floor):
    every cell of the function's result holds its value afterwards; cells already equal are not counted."""
    import stage3_apply as S3
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "f.txt"
        p.write_text(DATA, encoding="utf-8")
        floor = {("PPPVT", "S1", 2025): 0.25, ("PPPVT", "S2", 2025): 0.3, ("PPPVT", "S1", 2026): 0.4}
        n = S3.write_capacity_factor_floor(p, floor)
        cells = S4.DataFile(p).cells("CapacityFactor")
    assert n == 2, n
    for (t, sl, y), v in floor.items():
        assert cells[("HON", t, sl, str(y))][2] == v, (t, sl, y, cells[("HON", t, sl, str(y))])
    assert cells[("HON", "PPPVT", "S1", "2024")][2] == 0.2


def test_plant_need_counts_no_output_of_a_plant_without_delivery_factor():
    """LAC_RUN_FIX4 (Ecuador capital of 2025): in a year whose Stage 0 solve gives delivery factors, a plant without
    one (no output fuel the plant need counts) delivers nothing, so the plants that deliver meet the need; every plant
    keeps share x generation x k. A year without factors counts every plant with factor 1 as before."""
    import stage2_apply_v2 as S2
    sh = {"PA": 0.5, "PB": 0.3, "PI": 0.2}
    need = {("X", "BAU", 2025): 60.0, ("X", "BAU", 2026): 60.0}
    fac = {("X", "BAU", 2025): {"PA": 0.8, "PB": 1.0}}
    lo = S2.needed_lower("X", "BAU", 2025, sh, 100.0, need, fac)
    assert abs(0.8 * lo["PA"] + 1.0 * lo["PB"] - 60.0) < 1e-9, lo
    assert abs(lo["PI"] - 20.0 * 60.0 / 70.0) < 1e-9 and abs(lo["PA"] / lo["PB"] - 5.0 / 3.0) < 1e-12, lo
    lo = S2.needed_lower("X", "BAU", 2026, sh, 100.0, need, fac)
    assert abs(sum(lo.values()) - 60.0) < 1e-9, lo


def test_dry_factor_operator_needs_ten_years():
    """LAC_RUN_FIX3 step 4: the operator dry factor is used where the operator record has at least
    dry_factor_min_operator_years years; otherwise the Ember factor (factor_used_record Ember)."""
    import csv
    import normal_hydrology as NHY
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "dry.csv"
        p.write_text("country,ember_factor,factor,factor_used_record\nLong,0.70,0.70,Ember\nShort,0.60,0.60,Ember\n",
                     encoding="utf-8")
        rows = []
        for c, yrs, lo in (("Long", list(range(2010, 2022)), 0.4), ("Short", list(range(2021, 2025)), 0.45)):
            rows.append(dict(country=c, item="normal_hydro_capacity_factor", value="0.5",
                             years_used="|".join(map(str, yrs)), note=""))
            rows.append(dict(country=c, item="lowest_hydro_capacity_factor", value=str(lo),
                             years_used="|".join(map(str, yrs)), note=f"lowest year {yrs[0]}"))
        NHY.write_dry_factors({}, rows, p)
        with open(p, encoding="utf-8") as fh:
            out = {r["country"]: r for r in csv.DictReader(fh)}
    assert out["Long"]["factor_used_record"] == "operator" and float(out["Long"]["factor"]) == 0.8, out
    assert out["Short"]["factor_used_record"] == "Ember" and float(out["Short"]["factor"]) == 0.6, out
    assert float(out["Short"]["operator_factor"]) == 0.9, out


def test_route_rule_b_sets_upper_limit_zero_and_clears_floors():
    """LAC_RUN_FIX2 step 3, rule B: a technology of the route rules table gets activity upper limit 0 in every year and
    its activity lower limits removed; other technologies are left alone."""
    import scenario_rules as SR
    text = ROUTE_FILE
    old = SR.route_rules
    SR.route_rules = lambda mp: [{"model": mp, "technology": "PRO_COA", "rule": "B"}]
    try:
        out, log = SR.apply_routes(text, "M")
    finally:
        SR.route_rules = old
    up = [ln for ln in out.split("\n") if ln.startswith("PRO_COA")]
    assert up[0].split()[1:] == ["0", "0"] and up[1].split()[1:] == ["0", "0"], out
    assert "DIST_COA 5 5" in out and "DIST_COA 1 1" in out, out
    assert {(r, p) for r, p, n in log} == {("routes", "TotalTechnologyAnnualActivityUpperLimit"),
                                           ("routes", "TotalTechnologyAnnualActivityLowerLimit")}


ROUTE_FILE = """set REGION := R ;
set TECHNOLOGY := PRO_COA DIST_COA ;
set YEAR := 2024 2025 ;
param TotalTechnologyAnnualActivityUpperLimit default 99999 :=
[R,*,*]:
2024 2025 :=
PRO_COA 3 3
DIST_COA 5 5
;
param TotalTechnologyAnnualActivityLowerLimit default 0 :=
[R,*,*]:
2024 2025 :=
PRO_COA 2 2
DIST_COA 1 1
;
"""


def test_free_output_plants_are_those_without_cost_or_input():
    """LAC_RUN_FIX2 step 5: a plant whose output costs nothing in a year (no VariableCost above 0, no input fuel) is
    free; a plant with a variable cost or an input fuel in that year is not."""
    import stage3_apply as S3
    costly = S3.free_output_plants(FREE_FILE)
    assert ("PPPVT", 2030) not in costly and ("PPWND", 2030) in costly and ("PPCOA", 2030) in costly, costly
    assert ("PPWND", 2025) not in costly, costly


FREE_FILE = """set REGION := R ;
set TECHNOLOGY := PPPVT PPWND PPCOA ;
set YEAR := 2025 2030 ;
param VariableCost default 0 :=
[R,PPWND,*,*]:
2025 2030 :=
1 0 2.5
;
param InputActivityRatio default 0 :=
[R,PPCOA,E1COA,*,*]:
2025 2030 :=
1 2.6 2.6
;
"""

TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]

if __name__ == "__main__":
    failed = 0
    for t in TESTS:
        try:
            t()
            print(f"PASS {t.__name__}")
        except Exception as exc:  # report every test, then fail
            failed += 1
            print(f"FAIL {t.__name__}: {exc!r}"[:600])
    sys.exit(1 if failed else 0)
