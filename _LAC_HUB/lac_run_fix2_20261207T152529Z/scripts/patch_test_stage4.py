"""One-off patch of test_stage4.py for LAC_RUN_FIX step 4.8. Run once: python -I patch_test_stage4.py <repo root>."""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / 'test_stage4.py'
s = p.read_text(encoding='utf-8')


def rep(a, b, count=1):
    global s
    assert s.count(a) == count, (s.count(a), a[:90])
    s = s.replace(a, b)


rep('''def _file(tmp, text=DATA, name="d.txt"):''', '''class _start_year:
    """Context: the start year of stage4_apply set to a test value (the synthetic files end in 2026 or 2028)."""

    def __init__(self, year):
        self.year = year

    def __enter__(self):
        self.old = S4.start_year
        S4.start_year = lambda: self.year
        return self

    def __exit__(self, *a):
        S4.start_year = self.old


def _file(tmp, text=DATA, name="d.txt"):''')

# LTS-OPT limits: start year 2024 for the synthetic file
rep('''        out = _file(tmp, GLPK, "lts.out")
        w = S4.write_ltsopt_limits(f, out, "Honduras")''', '''        out = _file(tmp, GLPK, "lts.out")
        with _start_year(2024):
            w = S4.write_ltsopt_limits(f, out, "Honduras")''')
rep('''    """The LTS-OPT rule writes the solved LTS emissions of each energy_cap label in every year after history_end_year
    and nothing in history years; other labels of the output are ignored."""''',
    '''    """The LTS-OPT rule writes the solved LTS emissions of each energy_cap label in every year after the start year
    (set to 2024 here) and nothing before; other labels of the output are ignored."""''')

rep('''        df = S4.DataFile(_file(tmp))
        n, hyd, no_row, f = S4.apply_dry_hydro(t, {"country": "Honduras"}, df)''',
    '''        df = S4.DataFile(_file(tmp))
        with _start_year(2024):
            n, hyd, no_row, f = S4.apply_dry_hydro(t, {"country": "Honduras"}, df)''')
rep('''        df = S4.DataFile(_file(tmp))
        n, missing = S4.apply_fuel(t, {"model": "M", "country": "Honduras"}, df, "fuel_high", "BAU")''',
    '''        df = S4.DataFile(_file(tmp))
        with _start_year(2024):
            n, missing = S4.apply_fuel(t, {"model": "M", "country": "Honduras"}, df, "fuel_high", "BAU")''')
rep('''        rows, sets = S4.opt_release(HERE, m, df, _opt_classes(), 4, compiled=c0)
        df.write(f)''', '''        with _start_year(2024):
            rows, sets = S4.opt_release(HERE, m, df, _opt_classes(), 4, compiled=c0)
        df.write(f)''')
rep('''    capital cost) keep their limits; TRCARELE (a vehicle type with a cost) is released; history kept."""''',
    '''    capital cost) keep their limits; TRCARELE (a vehicle type with a cost) is released: its upper limit at once, its
    lower limit by the release factor (14/15 of the base value one year after the start year, set to 2024 here);
    history kept."""''')
rep('''    assert up[("HON", "TRCARELE", "2025")][2] == 99999 and lo[("HON", "TRCARELE", "2025")][2] == 0''',
    '''    assert up[("HON", "TRCARELE", "2025")][2] == 99999 and lo[("HON", "TRCARELE", "2025")][2] == 0.933333''')
rep('''        S4.apply_dry_hydro(t, {"country": "Honduras", "model": "M"}, df, ch, zero={"PPCOA"})''',
    '''        with _start_year(2024):
            S4.apply_dry_hydro(t, {"country": "Honduras", "model": "M"}, df, ch, zero={"PPCOA"})''')
rep('''        rows, sets = S4.opt_release(t, m, df, [opt7, rest], 4, compiled=c0)
        out = t / "opt.txt"''', '''        with _start_year(2025):  # the pathways are read after the start year (2025 here, so 2026 on)
            rows, sets = S4.opt_release(t, m, df, [opt7, rest], 4, compiled=c0)
        out = t / "opt.txt"''')
rep('''    return [r["mx"][("TL", tech, y)][2] if ("TL", tech, y) in r["mx"] else None for y in ("2025", "2026", "2028")]''',
    '''    return [r["mx"][("TL", tech, y)][2] if ("TL", tech, y) in r["mx"] else None for y in ("2026", "2027", "2028")]''')
rep('''#   PPE (no record): builds 5 in 2025 only, then 0.2 (2026): the first projection year is left out (pace 0.2).''',
    '''#   PPE (no record): builds 5 in 2025 only, then 0.2 (2026): a year up to the start year (2025 in the test) is left
#       out (pace 0.2).''')

# ------------------------------------------------------------------ new tests
rep('''TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]''', '''REL_DATA = """set REGION := HON ;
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


def _rel_run(newcap, groups="Testland,solar_wind,PPPVT|PPWND,300,2010,2000-2024,T,test\\n"):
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
            "country,technology_group,technologies,largest_addition_mw,year_of_addition,years_examined,source_id,note\\n"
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
    capacity of the base scenario, rounded up at the sixth significant digit, and never below the committed build."""
    r = _rel_run({("PPPVT", 2025): 0.01234567, ("PPHDAM", 2025): 0.0199999, ("PPFOI", 2026): 0.0})
    mx = r["mx"]
    assert mx[("HON", "PPPVT", "2025")][2] == 0.0123457, mx[("HON", "PPPVT", "2025")]
    assert mx[("HON", "PPHDAM", "2025")][2] == 0.02  # the committed build of the file is larger
    assert mx[("HON", "PPFOI", "2026")][2] == 0 and mx[("HON", "PPWND", "2026")][2] == 0
    assert {x["rule"] for x in r["rows"] if x["cls"] == "past"} == {"OPT8"}


def test_build_limit_shared_by_the_plants_of_a_group():
    """Rule 7 after the start year: the group limit (record 0.3 GW) shared by the two plants of the group on the menu
    (0.15 each), or the largest build of the plant after the start year in the solved base where it is larger."""
    r = _rel_run({("PPWND", 2030): 0.2, ("PPWND", 2026): 0.9})
    mx = r["mx"]
    assert mx[("HON", "PPPVT", "2027")][2] == 0.15 and mx[("HON", "PPPVT", "2042")][2] == 0.15
    assert mx[("HON", "PPWND", "2027")][2] == 0.2  # the 2026 build is up to the start year and not counted
    d = r["sets"]["_plant_limits"]["PPPVT"]
    assert d["plants_on_menu"] == 2 and d["group_limit_gw"] == 0.3, d


def test_ltsopt_limits_after_start_year_rounded_up():
    """LTS-OPT emission limits after the start year are the solved LTS emissions rounded up at the sixth significant
    digit; none up to the start year."""
    with tempfile.TemporaryDirectory() as tmp:
        f = _file(tmp)
        out = _file(tmp, GLPK.replace("5.25 ", "5.123456789 ").replace("4.75 ", "4.1234561 "), "lts.out")
        with _start_year(2025):
            w = S4.write_ltsopt_limits(f, out, "Honduras")
        lim = S4.DataFile(f).cells("AnnualEmissionLimit")
    assert w == {("CO2e_sources", 2026): 4.12346}, w
    assert lim[("HON", "CO2e_sources", "2025")][2] == 99999 and lim[("HON", "CO2e_sources", "2026")][2] == 4.12346


def test_cases_change_only_after_start_year():
    """A fuel price case and the dry hydro case leave every year up to the start year at the base values."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "inputs" / "scenarios").mkdir(parents=True)
        (t / "inputs" / "scenarios" / "fuel_prices_cases.csv").write_text(
            "country,model,technology,parameter,mode,year,case,value\\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2025,fuel_high,13\\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2026,fuel_high,14\\n", encoding="utf-8")
        (t / "inputs" / "scenarios" / "dry_hydro_factors.csv").write_text(
            "country,factor\\nHonduras,0.5\\n", encoding="utf-8")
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
            "param AnnualEmissionLimit default 99999 :=", "param AnnualEmissionLimit default 99999 :=\\n"
            "[HON,*,*]:\\n2023 2024 2025 2026 :=\\nCO2e_sources 99999 99999 99999 4.7"), "bad.txt")
        out = _file(tmp, BASE_OUT, "base_output.txt")
        thr = S4.thresholds(t)
        m = {"model": "M"}
        rg, ng, fg = S4.base_check(t, m, "OPT", good, base, out, thr)
        rb, nb, fb = S4.base_check(t, m, "OPT", bad, base, out, thr)
    assert fg == 0 and fb == 2, (rg, rb)
    assert {r["parameter"] for r in rb if r["result"] == "FAIL"} == {"TotalTechnologyAnnualActivityLowerLimit",
                                                                       "AnnualEmissionLimit"}


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]''')
p.write_bytes(s.encode('utf-8'))
print('patched')
