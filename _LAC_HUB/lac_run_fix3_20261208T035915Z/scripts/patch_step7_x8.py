"""Step 7 patch: X8 reads config/gates/published_steps.csv; a pair of years of a model and scenario listed there (a
step a published value dates) is a WARN, not a FAIL. checks.csv row X8 says so. A test. Applied once."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402


def patch(path, pairs):
    p = M.ROOT / path
    s = p.read_bytes().decode('utf-8')
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:100])
        s = s.replace(a, b)
    p.write_bytes(s.encode('utf-8'))
    print('patched', path)


patch('gates/results.py', [
    ("""    after scenario_start_year, energy emissions change by at most x1_emissions_jump of the earlier year.\"\"\"
    thr = ctx["thr"]
    jump = float(thr["x1_emissions_jump"])
    start = int(float(C.controller(root, "scenario_start_year")))
    scen = _x8_scenarios(root)""", """    after scenario_start_year, energy emissions change by at most x1_emissions_jump of the earlier year. A pair listed
    in config/gates/published_steps.csv (a step that a published value dates; LAC_RUN_FIX2) is a WARN.\"\"\"
    thr = ctx["thr"]
    jump = float(thr["x1_emissions_jump"])
    start = int(float(C.controller(root, "scenario_start_year")))
    scen = _x8_scenarios(root)
    pf = root / "config" / "gates" / "published_steps.csv"
    steps = {(r["model"], r["scenario"], int(r["from_year"]), int(r["to_year"])): r["value_id"] or r["source_id"]
             for r in (C.read_csv(pf) if pf.exists() else [])}"""),
    ("""                if abs(y - x) > jump * abs(x):
                    yield row(c2, "X8", FAIL, parameter=col, year=str(b), values=f"{a} {x:g} -> {b} {y:g}",
                              message=f"energy emissions change by {100 * (y - x) / x if x else float('inf'):.1f} "
                                      f"percent in one year after the start year {start}")""",
     """                if abs(y - x) > jump * abs(x):
                    pub = steps.get((mo, sc, a, b))
                    yield row(c2, "X8", WARN if pub else FAIL, parameter=col, year=str(b),
                              values=f"{a} {x:g} -> {b} {y:g}",
                              message=f"energy emissions change by {100 * (y - x) / x if x else float('inf'):.1f} "
                                      f"percent in one year after the start year {start}"
                                      + (f" (published step {pub}, config/gates/published_steps.csv)" if pub else ""))"""),
])
p = M.ROOT / 'config' / 'gates' / 'checks.csv'
s = p.read_text(encoding='utf-8')
a = 'energy emissions change by at most x1_emissions_jump of the earlier year (decision D2 of 6 December 2026); X1 lists the other pairs"'
assert s.count(a) == 1
s = s.replace(a, a[:-1] + '; a pair of the published steps table of the check suite (a step a published value dates) '
              'is a WARN"')
p.write_bytes(s.encode('utf-8'))
print('checks.csv X8')

p = M.ROOT / 'test_gates.py'
s = p.read_text(encoding='utf-8')
marker = "\n\ndef test_X11_backstop_idle():"
assert s.count(marker) == 1
s = s.replace(marker, '''

def test_X8_published_step_is_a_warning():
    """LAC_RUN_FIX2: X8 reads config/gates/published_steps.csv; a jump of a listed model, scenario and pair of years is
    a WARN, the same jump in another pair a FAIL."""
    from gates.results import no_emission_cliff
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "config" / "scenarios" / "rules").mkdir(parents=True)
        (t / "config" / "gates").mkdir(parents=True)
        for f in ("rules/stage_controller.csv", "scenario_catalogue.csv"):
            shutil.copy(HERE / "config" / "scenarios" / f, t / "config" / "scenarios" / f)
        (t / "config" / "gates" / "published_steps.csv").write_text(
            "model,scenario,from_year,to_year,source_id,value_id,description\\n"
            "XM,NDC,2026,2027,S,S-T1,test\\n", encoding="utf-8")
        yrs = {2026: {"energy_emissions_kt": "100"}, 2027: {"energy_emissions_kt": "70"},
               2028: {"energy_emissions_kt": "40"}}
        x = list(no_emission_cliff(t, {(("X", "XM"), "NDC"): yrs}, ["energy_emissions_kt"],
                                   ctx(point="results", root=t)))
    assert [(r["year"], r["class"]) for r in x] == [("2027", "WARN"), ("2028", "FAIL")], x
''' + marker)
p.write_bytes(s.encode('utf-8'))
print('test added')
