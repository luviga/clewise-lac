"""One-off patch of test_gates.py: tests of the suite changes for the Stage 4 files of LAC_RUN_FIX (R4 leaves out the
rule 8 build limits, R13 reads LTSOPT against LTS, P1 does not raise a floor on a print-rounding shortfall).
Run once: python -I patch_test_gates_s4.py <repo root>."""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / 'test_gates.py'
s = p.read_text(encoding='utf-8')
anchor = "def _r14_root(t: Path, exceptions=()):"
new = '''def test_R4_rule8_history_build_limits_left_out():
    """A power plant build limit of a history year in an OPT file (OPT rule 8) is not an R4 finding when the file is
    named in the rule 8 set the suite builds; any other history difference still fails."""
    p = {"SRC": "PPX"}
    with tempfile.TemporaryDirectory() as tmp:
        t = _no_limit_root(Path(tmp), [])
        bau = view_of(t, _r13_spec(p), "BAU.txt")
        opt = view_of(t, _r13_spec(p, TotalAnnualMaxCapacityInvestment={("R", "PPX", "2023"): 0.5}), "OPT.txt")
        left = list(history_identity({}, {"BAU": bau, "OPT": opt}, ctx(root=t, point="final", _rule8={"OPT"}), True))
        kept = list(history_identity({}, {"BAU": bau, "OPT": opt}, ctx(root=t, point="final"), True))
    assert not found(left, "R4") and found(kept, "R4", "FAIL"), (left, kept)


def test_R13_ltsopt_read_against_lts():
    """LTSOPT keeps the LTS limit of a plant with a placeholder cost: no R13 finding when LTS is among the files,
    although the limit differs from BAU."""
    p = {"SRC": "PPX"}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        bau = view_of(t, _r13_spec(p, TotalTechnologyAnnualActivityUpperLimit={("R", "PPX", "2025"): 5}), "BAU.txt")
        lts = view_of(t, _r13_spec(p, TotalTechnologyAnnualActivityUpperLimit={("R", "PPX", "2025"): 8}), "LTS.txt")
        ltsopt = view_of(t, _r13_spec(p, TotalTechnologyAnnualActivityUpperLimit={("R", "PPX", "2025"): 8}), "LO.txt")
        c = ctx(point="final")
        rows = list(opt_placeholder_cost_open({"BAU": bau, "LTS": lts, "LTSOPT": ltsopt}, c,
                                              {"LTS": "lts", "LTSOPT": "lts_optimal"}))
    assert not found(rows, "R13"), rows


def test_P1_print_rounding_does_not_raise_a_floor():
    """A shortfall of a fuel below p1_raise_rel_tol of its requirement (print rounding of written limits) raises no
    least activity of another producer; a real shortfall does."""
    from gates.layers import propagate
    base = dict(sets={"TECHNOLOGY": ["SRC", "CONV", "ALT"]},
                OutputActivityRatio={("R", "ALT", "DEM", "1", y): 1 for y in YEARS},
                InputActivityRatio={("R", "ALT", "F1", "1", y): 1.5 for y in YEARS})
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        tiny = view_of(t, spec_with(**base, TotalTechnologyAnnualActivityUpperLimit={("R", "CONV", "2024"): 9.99995}),
                       "a.txt")
        real = view_of(t, spec_with(**base, TotalTechnologyAnnualActivityUpperLimit={("R", "CONV", "2024"): 9.9}),
                       "b.txt")
        lo1 = propagate(tiny, "2024", tiny.own_activity_bounds())[0]
        lo2 = propagate(real, "2024", real.own_activity_bounds())[0]
    assert lo1["ALT"] == 0 and abs(lo2["ALT"] - 0.1) < 1e-6, (lo1["ALT"], lo2["ALT"])


'''
assert s.count(anchor) == 1
s = s.replace(anchor, new + anchor)
p.write_bytes(s.encode('utf-8'))
print('patched')
