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
    """The LTS-OPT rule writes the solved LTS emissions of each energy_cap label in every year after history_end_year
    and nothing in history years; other labels of the output are ignored."""
    assert LT.emissions("energy_cap", "Honduras") == ["CO2e_sources"]
    with tempfile.TemporaryDirectory() as tmp:
        f = _file(tmp)
        df = S4.DataFile(f)
        n = S4.write_ltsopt_placeholders(df, "Honduras")
        df.write(f)
        assert n == 2 and any(ln.startswith("# LTSOPT") for ln in S4.DataFile(f).lines)
        out = _file(tmp, GLPK, "lts.out")
        w = S4.write_ltsopt_limits(f, out, "Honduras")
        lim = S4.DataFile(f).cells("AnnualEmissionLimit")
    assert w == {("CO2e_sources", 2025): 5.25, ("CO2e_sources", 2026): 4.75}, w
    assert lim[("HON", "CO2e_sources", "2025")][2] == 5.25 and lim[("HON", "CO2e_sources", "2024")][2] == 99999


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
    capital cost) keep their limits; TRCARELE (a vehicle type with a cost) is released; history kept."""
    with tempfile.TemporaryDirectory() as tmp:
        f = _file(tmp, OPT_DATA)
        c0 = S4.DataFile(_file(tmp, OPT_DATA.replace("PPNUC 0 99999 99999", "PPNUC 0 0 0"), "c0.txt"))
        df = S4.DataFile(f)
        m = {"model": "M", "country": "Honduras", "stage3": "no"}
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
    assert up[("HON", "TRCARELE", "2025")][2] == 99999 and lo[("HON", "TRCARELE", "2025")][2] == 0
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
