"""Test of the R9 change (a published renewable share is a floor; a scenario above it passes where the base implies
that much). Applied once to test_gates.py."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

p = M.ROOT / 'test_gates.py'
s = p.read_text(encoding='utf-8')
marker = "\n\ndef test_R10_lts_not_below_ndc():"
assert s.count(marker) == 1
add = '''

def test_R9_renewable_share_floor_kept_by_base():
    """LAC_RUN_FIX2: at the final point a scenario whose implied renewable share is above its published share passes
    where the base scenario implies that share in the year (the scenario keeps the base share); above it without
    such a base, and below it, it fails."""
    path = "CostaRica/CR_ENERGY/t1_confection"
    res = {}
    for case, ndc_ren, bau_ren in (("kept base", 7, 7), ("above base", 7, 5), ("published", 5, 3), ("below", 4, 3)):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _targets_root(t, [])
            (t / "inputs" / "scenarios" / "scenario_values.csv").write_text(
                "country,scenario,lever,lever_kind,year,value,unit,source_id,value_id,note\\n"
                "CostaRica,NDC,renewable_share,share of generation,2025,0.5,fraction,S,S-T1,test\\n",
                encoding="utf-8")
            names = {"SRC": "PPHYD", "CONV": "PPDSL"}
            vb = view_of(t, _r13_spec(names, TotalTechnologyAnnualActivityLowerLimit={
                ("R", "PPHYD", "2025"): bau_ren, ("R", "PPDSL", "2025"): 10 - bau_ren}), "BAU.txt")
            vn = view_of(t, _r13_spec(names, TotalTechnologyAnnualActivityLowerLimit={
                ("R", "PPHYD", "2025"): ndc_ren, ("R", "PPDSL", "2025"): 10 - ndc_ren}), "NDC.txt")
            res[case] = [r for r in published_values_compiled({"path": path}, {"BAU": vb, "NDC": vn},
                                                               ctx(root=t, point="final"), t)
                         if r["parameter"] == "renewable share"]
    assert not res["kept base"] and not res["published"], res
    assert found(res["above base"], "R9", "FAIL") and found(res["below"], "R9", "FAIL"), res
'''
s = s.replace(marker, add + marker)
p.write_bytes(s.encode('utf-8'))
print('added')
