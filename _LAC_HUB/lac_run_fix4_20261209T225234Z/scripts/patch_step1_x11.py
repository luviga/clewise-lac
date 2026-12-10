"""Step 1.3 patch: results_tables.py writes backstop_activity.csv; gates/results.py check X11; checks.csv row X11.
Applied once to the tracked files."""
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
        assert s.count(a) == 1, (path, a[:90])
        s = s.replace(a, b)
    if crlf:
        s = s.replace('\n', '\r\n')
    p.write_bytes(s.encode('utf-8'))
    print('patched', path)


patch('results_tables.py', [
    ("""  smoothness.csv         per model and scenario without a case, the three largest year-to-year changes of energy
                         emissions and of generation by plant group whose later year is after history_end_year
""", """  smoothness.csv         per model and scenario without a case, the three largest year-to-year changes of energy
                         emissions and of generation by plant group whose later year is after history_end_year
  backstop_activity.csv  every technology whose VariableCost, FixedCost or CapitalCost in the data file is at or above
                         backstop_cost_at_or_above in some year (a backstop), every run and year: its activity (PJ)
                         and its largest such cost; read by check X11
"""),
    ("""DATA_PICKS = ('CapitalCost', 'TotalAnnualMaxCapacityInvestment', 'SpecifiedAnnualDemand', 'AccumulatedAnnualDemand')""",
     """DATA_PICKS = ('CapitalCost', 'TotalAnnualMaxCapacityInvestment', 'SpecifiedAnnualDemand', 'AccumulatedAnnualDemand',
              'VariableCost', 'FixedCost')"""),
    ("""def run_tables(root, m, scen, case, ex, ctx):
    \"\"\"(summary rows, indicator rows, activity rows, binding rows, fuel balance rows, left-out rows) of one solved
    run.\"\"\"""", """def backstop_rows(m, scen, case, ex, act, cost_hi):
    \"\"\"Rows of backstop_activity.csv of one solved run: every technology with a VariableCost, FixedCost or
    CapitalCost of the data file at or above cost_hi in some year, every year of the run (LAC_RUN_FIX2 step 1).\"\"\"
    top = defaultdict(float)
    for p in ('VariableCost', 'FixedCost', 'CapitalCost'):
        cells, _ = ex['data'].get(p, ({}, None))
        for k, v in cells.items():
            if v is not None and v >= cost_hi:
                top[k[1]] = max(top[k[1]], v)
    return [dict(country=m['country'], model=m['model'], scenario=scen, case=case, technology=t, year=y,
                 activity_pj=act.get((t, y), 0.0), largest_cost=top[t]) for t in sorted(top) for y in ex['years']]


def run_tables(root, m, scen, case, ex, ctx):
    \"\"\"(summary rows, indicator rows, activity rows, binding rows, fuel balance rows, left-out rows, backstop rows)
    of one solved run.\"\"\""""),
    ("""    return summ, ind, acts, bind, fbal, lout


""", """    return summ, ind, acts, bind, fbal, lout, backstop_rows(m, scen, case, ex, act, ctx['backstop_cost'])


"""),
    ("""               placeholder_cost=float(thr['placeholder_cost_at_or_below']),""",
     """               placeholder_cost=float(thr['placeholder_cost_at_or_below']),
               backstop_cost=float(thr['backstop_cost_at_or_above']),"""),
    ("""    summ, ind, acts, bind, fbal, lout = [], [], [], [], [], []
    for (m, s, case, d, o), e in zip(todo, exs):
        a_, b_, c_, d_, e_, f_ = run_tables(root, m, s, case, e, ctx)""",
     """    summ, ind, acts, bind, fbal, lout, back = [], [], [], [], [], [], []
    for (m, s, case, d, o), e in zip(todo, exs):
        a_, b_, c_, d_, e_, f_, g_ = run_tables(root, m, s, case, e, ctx)
        back += g_"""),
    ("""    cat = _csv(root / 'config' / 'scenarios' / 'scenario_catalogue.csv')
    base_sc =""", """    write(out / 'backstop_activity.csv', back, ['country', 'model', 'scenario', 'case', 'technology', 'year',
                                                'activity_pj', 'largest_cost'])
    cat = _csv(root / 'config' / 'scenarios' / 'scenario_catalogue.csv')
    base_sc ="""),
])

patch('gates/results.py', [
    ("""    yield from unused_production(root, results_file, ctx, models, scenarios)
    yield from no_limit_values(root, results_file, ctx)
""", """    yield from unused_production(root, results_file, ctx, models, scenarios)
    yield from no_limit_values(root, results_file, ctx)
    yield from backstop_idle(root, results_file, ctx, models, scenarios)
"""),
    ("""    \"\"\"X1 to X4 and X6 to X8 and X10 on the results summary, keyed by country, model and scenario label (scenario and
    case), X5 on the technology activity table, X9 on the fuel balance table and X10 also on the paper indicators
    table beside it.\"\"\"""", """    \"\"\"X1 to X4 and X6 to X8 and X10 on the results summary, keyed by country, model and scenario label (scenario and
    case), X5 on the technology activity table, X9 on the fuel balance table, X10 also on the paper indicators
    table and X11 on the backstop activity table beside it.\"\"\""""),
])
with open(M.ROOT / 'gates' / 'results.py', 'a', encoding='utf-8', newline='\n') as fh:
    fh.write('''

BACKSTOP_FILE = "backstop_activity.csv"  # written by results_tables.py beside the results summary (LAC_RUN_FIX2)


def backstop_idle(root, results_file, ctx, models=None, scenarios=None):
    """X11 (FAIL): every technology whose VariableCost, FixedCost or CapitalCost in the solved data file is at or above
    backstop_cost_at_or_above (a backstop) has zero activity (within abs_tol) in every year of every solved scenario
    and case (backstop activity table beside the results summary: model, scenario, case, technology, year,
    activity_pj, largest_cost). One row per model, run and technology, with the years it runs."""
    thr = ctx["thr"]
    f = results_file.parent / BACKSTOP_FILE
    if not f.exists():
        yield row(dict(ctx, model="", scenario=""), "X11", FAIL, parameter=BACKSTOP_FILE,
                  message="no backstop activity table beside the results summary")
        return
    tol = float(thr["abs_tol"])
    runs = defaultdict(list)
    for r in C.read_csv(f):
        if models and r["country"] not in models and _model(r) not in models:
            continue
        if scenarios and r["scenario"] not in scenarios:
            continue
        if (_f(r["activity_pj"]) or 0.0) > tol:
            runs[(_model(r), _label(r), r["technology"])].append(r)
    for (mo, sc, t), rs in sorted(runs.items()):
        rs.sort(key=lambda r: int(r["year"]))
        top = max(rs, key=lambda r: _f(r["activity_pj"]))
        yield row(dict(ctx, model=mo, scenario=sc), "X11", FAIL, technology=t, year=rs[0]["year"],
                  values=f"activity in {len(rs)} years ({rs[0]['year']} to {rs[-1]['year']}), at most "
                         f"{_f(top['activity_pj']):g} PJ in {top['year']}; cost {_f(top['largest_cost']):g}",
                  message="a backstop (a cost at or above backstop_cost_at_or_above) runs in a solved file")
''')
print('appended X11')

p = M.ROOT / 'config' / 'gates' / 'checks.csv'
s = p.read_text(encoding='utf-8')
assert 'X11,' not in s
line = ('X11,X,FAIL,"every technology whose VariableCost, FixedCost or CapitalCost in the solved data file is at or '
        'above backstop_cost_at_or_above (a backstop) has zero activity within abs_tol in every year of every solved '
        'scenario and case; read from the backstop activity table written beside the results summary (no backstop '
        'in any solved file, decision of 7 December 2026)",results\n')
if not s.endswith('\n'):
    s += '\n'
p.write_bytes((s + line).encode('utf-8'))
print('checks.csv X11')
