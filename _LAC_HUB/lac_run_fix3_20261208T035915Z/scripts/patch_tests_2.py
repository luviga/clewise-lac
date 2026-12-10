"""Tests of steps 3 to 5 (route rule B, normal hydrology, free output upper factor). Applied once to test_stage4.py."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

p = M.ROOT / 'test_stage4.py'
s = p.read_text(encoding='utf-8')
marker = "\nTESTS = "
assert s.count(marker) == 1
add = '''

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
    up = [ln for ln in out.split("\\n") if ln.startswith("PRO_COA")]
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
'''
s = s.replace(marker, add + marker)
p.write_bytes(s.encode('utf-8'))
print('test_stage4 patched')
