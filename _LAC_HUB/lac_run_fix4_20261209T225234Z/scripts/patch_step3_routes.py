"""Step 3 patch (route rule B): scenario_rules.py gives every technology of config/scenarios/rules/route_rules.csv
(a domestic production route with no production in the national energy balance in any history year) an activity
upper limit of 0 in every year of every scenario and removes its activity lower limits; the suite names that rule as
the origin of those limits (R7 provenance). Applied once to the tracked files."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402


def patch(path, pairs):
    p = M.ROOT / path
    s = p.read_bytes().decode('utf-8')
    crlf = '\r\n' in s
    if crlf:
        s = s.replace('\r\n', '\n')
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:100])
        s = s.replace(a, b)
    if crlf:
        s = s.replace('\n', '\r\n')
    p.write_bytes(s.encode('utf-8'))
    print('patched', path)


patch('scenario_rules.py', [
    ("""  history    every value of a policy scenario""", """  routes     every technology of config/scenarios/rules/route_rules.csv (rule B of LAC_RUN_FIX2: a domestic
             production route of a fuel with no production in the national energy balance in any history year; the
             table gives the balance and its locator) gets an activity upper limit of 0 in every year, and every
             activity lower limit it has is set to 0 (removed), in every scenario.
  history    every value of a policy scenario"""),
    ("""def apply_history(content, base_content, last_year, keep=None):""", """def route_rules(model_path):
    \"\"\"Rows of config/scenarios/rules/route_rules.csv of a model (column model: the model folder path).\"\"\"
    f = Path(LT.__file__).resolve().parent / 'config' / 'scenarios' / 'rules' / 'route_rules.csv'
    if not f.exists():
        return []
    with open(f, encoding='utf-8', newline='') as fh:
        return [r for r in csv.DictReader(fh) if r['model'] == model_path]


def apply_routes(content, model_path):
    \"\"\"Route rule B: the technologies of the route rules table get activity upper limit 0 in every year and their
    activity lower limits set to 0.\"\"\"
    ts = {r['technology'] for r in route_rules(model_path) if r['rule'] == 'B'} & techs_in_file(content)
    if not ts:
        return content, []
    yrs, reg = years_of(content), region_of(content)
    zero = {t: {y: 0.0 for y in yrs} for t in sorted(ts)}
    content, nu = set_rows(content, 'TotalTechnologyAnnualActivityUpperLimit', zero, yrs, reg)
    content, nl = set_rows(content, 'TotalTechnologyAnnualActivityLowerLimit', zero, yrs, reg, only_existing=True)
    return content, [('routes', 'TotalTechnologyAnnualActivityUpperLimit', nu),
                     ('routes', 'TotalTechnologyAnnualActivityLowerLimit', nl)]


def apply_history(content, base_content, last_year, keep=None):"""),
    ("""        bcontent, lg = apply_hydrogen(bcontent, c)
        _write(bpath, bcontent, bcrlf)""", """        bcontent, lg = apply_hydrogen(bcontent, c)
        bcontent, lgr = apply_routes(bcontent, LT.model_path(c))
        lg += lgr
        _write(bpath, bcontent, bcrlf)"""),
    ("""            content, lg1 = apply_hydrogen(content, c)
            exc =""", """            content, lg1 = apply_hydrogen(content, c)
            content, lgr = apply_routes(content, LT.model_path(c))
            lg1 += lgr
            exc ="""),
])

patch('gates/standard.py', [
    ("""    hyd = {r["technology"] for r in C.read_csv(root / "config" / "scenarios" / "technology_types.csv")
           if r["group"] == "hydrogen"}
    reg_idx = defaultdict(list)""", """    hyd = {r["technology"] for r in C.read_csv(root / "config" / "scenarios" / "technology_types.csv")
           if r["group"] == "hydrogen"}
    rf = root / "config" / "scenarios" / "rules" / "route_rules.csv"
    routes = {r["technology"] for r in (C.read_csv(rf) if rf.exists() else []) if r["model"] == path}
    reg_idx = defaultdict(list)"""),
    ("""                        if t in hyd and name.startswith("TotalTechnologyAnnualActivity"):
                            kind, origin = "rule", "scenario_rules.py hydrogen rule"
""", """                        if t in hyd and name.startswith("TotalTechnologyAnnualActivity"):
                            kind, origin = "rule", "scenario_rules.py hydrogen rule"
                        elif t in routes and name.startswith("TotalTechnologyAnnualActivity"):
                            kind, origin = "rule", "scenario_rules.py route rule (config/scenarios/rules/route_rules.csv)"
"""),
])
