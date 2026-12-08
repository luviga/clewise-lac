"""Test of the R13 change (rule 8 build limits up to the start year are not a release). Applied once."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

p = M.ROOT / 'test_gates.py'
s = p.read_text(encoding='utf-8')
marker = "\n\ndef test_D1_large_values_that_differ_are_flagged():"
assert s.count(marker) == 1
add = '''

def test_R13_rule8_build_limit_up_to_start_year_is_not_a_release():
    """LAC_RUN_FIX2: a maximum investment that rule 8 writes up to scenario_start_year (the solved base build, here a
    no-limit build of 99999 written 99999.1) on a technology without a capital cost is not a released limit; the same
    key after the start year is (control: R13 fails)."""
    v = {"SRC": "TRVEH"}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        s = _r13_spec(v)
        s["params"]["CapitalCost"] = {k: x for k, x in s["params"]["CapitalCost"].items() if k[1] != "TRVEH"}
        s["params"]["TotalAnnualMaxCapacityInvestment"] = {("R", "TRVEH", "2025"): 99999}
        bau = view_of(t, s, "BAU.txt")
        s8 = copy.deepcopy(s)
        s8["params"]["TotalAnnualMaxCapacityInvestment"] = {("R", "TRVEH", "2025"): 99999.1}
        held = view_of(t, s8, "OPT.txt")
        c = ctx(point="final")
        good = list(opt_placeholder_cost_open({"BAU": bau, "OPT": held}, c, {"OPT": "opt"}))
        import gates.standard as GS
        old = GS.C.controller
        GS.C.controller = lambda root, key: "2024" if key == "scenario_start_year" else old(root, key)
        try:
            bad = list(opt_placeholder_cost_open({"BAU": bau, "OPT": held}, c, {"OPT": "opt"}))
        finally:
            GS.C.controller = old
    assert not found(good, "R13"), good
    assert found(bad, "R13", "FAIL"), bad
'''
s = s.replace(marker, add + marker)
p.write_bytes(s.encode('utf-8'))
print('added')
