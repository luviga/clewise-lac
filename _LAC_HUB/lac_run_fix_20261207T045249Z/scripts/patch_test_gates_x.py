"""One-off patch of test_gates.py for LAC_RUN_FIX step 5 (tests of X6 to X10; X1 test on a pair X8 does not read).
Run once: python -I patch_test_gates_x.py <repo root>."""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / 'test_gates.py'
s = p.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)


rep('''def test_X1_jump():
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), [["X", "BAU", 2035, 100, 5, 0, 0.5], ["X", "BAU", 2036, 60, 5, 0, 0.5]], "")
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), [["X", "BAU", 2035, 100, 5, 0, 0.5], ["X", "BAU", 2036, 95, 5, 0, 0.5]], "")
    assert found(bad, "X1", "WARN") and not found(good, "X1")''', '''def test_X1_jump():
    """X1 lists a jump of energy emissions in a pair X8 does not read (a later year up to scenario_start_year)."""
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), [["X", "BAU", 2020, 100, 5, 0, 0.5], ["X", "BAU", 2021, 60, 5, 0, 0.5]], "")
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), [["X", "BAU", 2020, 100, 5, 0, 0.5], ["X", "BAU", 2021, 95, 5, 0, 0.5]], "")
    assert found(bad, "X1", "WARN") and not found(good, "X1")


def test_X6_start_year_results_equal_bau():
    """X6 fails when a scenario differs from BAU by more than x6_identity_rel_tol up to scenario_start_year (2026);
    within the tolerance and after the start year it passes."""
    rows = [["X", "BAU", 2026, 100, 5, 0, 0.5], ["X", "NDC", 2026, 101, 5, 0, 0.5],
            ["X", "BAU", 2027, 100, 5, 0, 0.5], ["X", "NDC", 2027, 90, 5, 0, 0.5]]
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), rows, "")
    rows[1][3] = 100.3
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), rows, "")
    x = found(bad, "X6", "FAIL")
    assert len(x) == 1 and x[0]["year"] == "2026", bad
    assert not found(good, "X6"), good


def test_X7_ndc_not_above_bau_after_start_year():
    rows = [["X", "BAU", 2030, 100, 5, 0, 0.5], ["X", "NDC", 2030, 101, 5, 0, 0.5], ["X", "LTS", 2030, 99, 5, 0, 0.5]]
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), rows, "")
    rows[1][3] = 100.4
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), rows, "")
    assert [r["scenario"] for r in found(bad, "X7", "FAIL")] == ["NDC"] and not found(good, "X7")


def test_X8_no_cliff_after_start_year():
    """X8 fails on a jump above x1_emissions_jump whose later year is after the start year in a scenario without a
    case; a case (column case) is left to the X1 list."""
    rows = [["X", "XM", "BAU", "", 2030, 100, 5, 0, 0.5], ["X", "XM", "BAU", "", 2031, 80, 5, 0, 0.5],
            ["X", "XM", "BAU", "fuel_high", 2030, 100, 5, 0, 0.5], ["X", "XM", "BAU", "fuel_high", 2031, 80, 5, 0, 0.5]]
    with tempfile.TemporaryDirectory() as tmp:
        out = results_case_mc(Path(tmp), rows, [])
    x8 = found(out, "X8", "FAIL")
    assert [r["scenario"] for r in x8] == ["BAU"], x8
    assert [r["scenario"] for r in found(out, "X1", "WARN")] == ["BAU_fuel_high"], found(out, "X1")


def test_X9_unused_production():
    """X9 fails when the production of a fuel power plants produce exceeds demand plus use by more than
    x9_unused_share of production after history_end_year; history years and cases are not read."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        rows = results_case_mc(t, [["X", "XM", "BAU", "", 2030, 100, 5, 0, 0.5]], [])
        assert found(rows, "X9", "FAIL") and "no fuel balance" in found(rows, "X9")[0]["message"]
        (t / "fuel_balance.csv").write_text(
            "country,model,scenario,case,fuel,year,production,use,demand\\n"
            "X,XM,BAU,,ELE,2024,100,90,0\\n"
            "X,XM,BAU,,ELE,2030,100,98,0\\n"
            "X,XM,BAU,,ELE,2031,100,95,4.5\\n"
            "X,XM,BAU,fuel_high,ELE,2030,100,90,0\\n", encoding="utf-8")
        from gates.results import unused_production
        x = list(unused_production(t, t / "results_summary.csv", ctx(point="results", root=t)))
    assert [r["year"] for r in x] == ["2030"], x


def test_X10_no_limit_value_in_results():
    """X10 fails on a result at or above no_limit_at_or_above (a new capacity of 99999); money is left out."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        rows = results_case_mc(t, [["X", "XM", "BAU", "", 2030, 100, 5, 99999.0, 0.5]], [])
        (t / "paper_indicators.csv").write_text(
            "country,model,scenario,case,year,indicator,value,unit\\n"
            "X,XM,BAU,,2030,discounted_cost_cumulative,150000,M US$\\n"
            "X,XM,BAU,,2030,generation:solar,5,PJ\\n", encoding="utf-8")
        from gates.results import no_limit_values
        x = list(no_limit_values(t, t / "results_summary.csv", ctx(point="results", root=t)))
    assert [r["parameter"] for r in x] == ["newcap_gw_solar"], x''')
p.write_bytes(s.encode('utf-8'))
print('patched')
