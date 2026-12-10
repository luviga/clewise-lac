"""Tests of steps 1 and 2 (X11; rule 8 keys left out of R14 and R4 in the files rule 8 writes; hold_base;
stage0 plant need never above the non-plant limits). Applied once to test_gates.py and test_stage4.py."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

p = M.ROOT / 'test_gates.py'
s = p.read_text(encoding='utf-8')
a = """        rows = list(start_year_identity({"model": "TEST"}, views, ctx(root=t, point="final"),
                                        {"LTS": "LTS", "LTSOPT": "LTS", "OPT": "BAU", "LTS_fuel_high": "LTS"}))
    r = found(rows, "R14", "FAIL")
    assert [x["scenario"] for x in r] == ["OPT"], rows
    assert r[0]["parameter"] == "TotalTechnologyAnnualActivityUpperLimit", r
"""
b = """        rows = list(start_year_identity({"model": "TEST"}, views,
                                        ctx(root=t, point="final", _rule8={"LTSOPT", "OPT", "LTS_fuel_high"}),
                                        {"LTS": "LTS", "LTSOPT": "LTS", "OPT": "BAU", "LTS_fuel_high": "LTS"}))
    r = found(rows, "R14", "FAIL")
    assert [x["scenario"] for x in r] == ["OPT"], rows
    assert r[0]["parameter"] == "TotalTechnologyAnnualActivityUpperLimit", r


def test_R14_rule8_build_limits_of_ndc_left_out_only_where_rule8_writes():
    \"\"\"LAC_RUN_FIX2 (F1): the build limits up to the start year (maximum and minimum investment, any technology) of a
    file rule 8 writes (an NDC FINAL file at the final point) are left out of R14; the same keys in a file rule 8 does
    not write (an NDC compiled file at the b1 point) fail.\"\"\"
    p = {"SRC": "TRVEH"}
    with tempfile.TemporaryDirectory() as tmp:
        t = _r14_root(Path(tmp))
        bau = view_of(t, _r13_spec(p), "BAU.txt")
        ndc = view_of(t, _r13_spec(p, TotalAnnualMaxCapacityInvestment={("R", "TRVEH", "2025"): 0.5},
                                   TotalAnnualMinCapacityInvestment={("R", "TRVEH", "2025"): 0.4}), "NDC.txt")
        views = {"BAU": bau, "NDC": ndc}
        held = list(start_year_identity({"model": "TEST"}, views, ctx(root=t, point="final", _rule8={"NDC"}),
                                        {"NDC": "BAU"}))
        not_held = list(start_year_identity({"model": "TEST"}, views, ctx(root=t, point="b1"), {"NDC": "BAU"}))
    assert not found(held, "R14"), held
    assert sorted(x["parameter"] for x in found(not_held, "R14", "FAIL")) == [
        "TotalAnnualMaxCapacityInvestment", "TotalAnnualMinCapacityInvestment"], not_held


def test_X11_backstop_idle():
    \"\"\"X11 fails when a backstop (a technology of the backstop activity table) runs in a solved file, one row per
    run and technology; a missing table fails; zero activity passes.\"\"\"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        rows = results_case_mc(t, [["X", "XM", "BAU", "", 2030, 100, 5, 0, 0.5]], [])
        assert found(rows, "X11", "FAIL") and "no backstop" in found(rows, "X11")[0]["message"]
        (t / "backstop_activity.csv").write_text(
            "country,model,scenario,case,technology,year,activity_pj,largest_cost\\n"
            "X,XM,BAU,,BACK,2049,0,9999999\\n"
            "X,XM,LTS,,BACK,2049,0.3,9999999\\n"
            "X,XM,LTS,,BACK,2050,3,9999999\\n"
            "X,XM,LTS,fuel_high,BACK,2050,1e-9,9999999\\n", encoding="utf-8")
        from gates.results import backstop_idle
        x = list(backstop_idle(t, t / "results_summary.csv", ctx(point="results", root=t)))
    assert [(r["scenario"], r["year"]) for r in x] == [("LTS", "2049")], x
    assert "2 years" in x[0]["values"], x
"""
assert s.count(a) == 1
s = s.replace(a, b)
p.write_bytes(s.encode('utf-8'))
print('test_gates patched')

p = M.ROOT / 'test_stage4.py'
s = p.read_text(encoding='utf-8')
marker = "\nTESTS = "
assert s.count(marker) == 1
add = '''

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
    assert abs(mi[("R", "PPX", "2025")] - (1.23456 - tol)) < 1e-12, mi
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
'''
s = s.replace(marker, add + marker)
p.write_bytes(s.encode('utf-8'))
print('test_stage4 patched')
