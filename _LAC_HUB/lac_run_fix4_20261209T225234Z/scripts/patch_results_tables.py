"""One-off patch of results_tables.py for LAC_RUN_FIX step 3.1 and step 5 (fuel balance, capacity left out,
smoothness). Run once from the job scripts folder: python -I patch_results_tables.py <repo root>."""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / 'results_tables.py'
s = p.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)


# --- docstring
rep("""  results_runs.csv       every run read: model, scenario, case, output, status, objective
""", """  results_runs.csv       every run read: model, scenario, case, output, status, objective
  fuel_balance.csv       every fuel that power plants produce, every run and year: production, use by technologies
                         and demand (SpecifiedAnnualDemand plus AccumulatedAnnualDemand of the data file), PJ; read by
                         check X9
  capacity_left_out.csv  the power plants left out of the new capacity columns and indicators: a plant whose capital
                         cost is absent from the data file or at or below placeholder_cost_at_or_below in some year
                         after history_end_year (the plants check X5 reads), with its new capacity and activity
  smoothness.csv         per model and scenario without a case, the three largest year-to-year changes of energy
                         emissions and of generation by plant group whose later year is after history_end_year
""")

# --- extract: demands from the data file too; an older cache gets them added
rep("""# ------------------------------------------------------------------------------------------------ reading
def extract(args):""", """# ------------------------------------------------------------------------------------------------ reading
DATA_PICKS = ('CapitalCost', 'TotalAnnualMaxCapacityInvestment', 'SpecifiedAnnualDemand', 'AccumulatedAnnualDemand')


def data_picks(data):
    \"\"\"The data-file values the tables need: {data: {parameter: (cells, default)}, years, region}.\"\"\"
    df = S4.DataFile(data)
    pick = {}
    for p in DATA_PICKS:
        pick[p] = ({k: v[2] for k, v in df.cells(p).items()}, df.default(p))
    return dict(data=pick, years=[int(y) for y in df.years], region=df.region)


def extract(args):""")
rep("""            if c.get('stamp') == stamp:
                return c
""", """            if c.get('stamp') == stamp:
                if not all(p in c['data'] for p in DATA_PICKS):  # a cache of an older version: add the data values
                    c.update(data_picks(data))
                    with open(cache, 'wb') as fh:
                        pickle.dump(c, fh)
                return c
""")
rep("""    res = parse_glpk_output(output, VARS)
    df = S4.DataFile(data)
    pick = {}
    for p in ('CapitalCost', 'TotalAnnualMaxCapacityInvestment'):
        pick[p] = ({k: v[2] for k, v in df.cells(p).items()}, df.default(p))
    status, obj = SV.header_of(output)
    c = dict(stamp=stamp, res=res, data=pick, years=[int(y) for y in df.years], region=df.region, status=status,
             objective=obj)
""", """    res = parse_glpk_output(output, VARS)
    status, obj = SV.header_of(output)
    c = dict(stamp=stamp, res=res, status=status, objective=obj)
    c.update(data_picks(data))
""")

# --- run tables: plants left out of capacity, fuel balance
rep('''    """(summary rows, indicator rows, activity rows, binding rows) of one solved run."""''',
    '''    """(summary rows, indicator rows, activity rows, binding rows, fuel balance rows, left-out rows) of one solved
    run."""''')
rep("""    act = defaultdict(float)
    for (r, t, y), v in res['TotalTechnologyAnnualActivity']:
        act[(t, int(y))] += v
""", """    act = defaultdict(float)
    for (r, t, y), v in res['TotalTechnologyAnnualActivity']:
        act[(t, int(y))] += v
    # power plants left out of the new capacity columns: capital cost absent or a placeholder after history_end_year
    cc_cells, cc_def = ex['data']['CapitalCost']
    lim_cc = ctx['placeholder_cost']
    left = {}
    for t in {k[1] for k in cc_cells if is_pp(k[1])} | {t for (t, y) in act if is_pp(t)} | \\
            {t for (r, t, y), v in res['NewCapacity'] if is_pp(t)}:
        vals = [cc_cells.get((ex['region'], t, str(y))) for y in years if y > last]
        if all(v is None for v in vals):
            left[t] = 'capital cost absent from the data file'
            continue
        low = min(v if v is not None else (cc_def or 0.0) for v in vals)
        if low <= lim_cc:
            left[t] = f'capital cost {low:g} at or below placeholder_cost_at_or_below'
""")
rep("""    for (r, t, y), v in res['NewCapacity']:
        if is_pp(t):
            add(f'new_capacity:{plant(t)}', y, v, 'GW')
""", """    newcap_left = defaultdict(float)
    for (r, t, y), v in res['NewCapacity']:
        if is_pp(t) and t in left:
            newcap_left[(t, int(y))] += v
        elif is_pp(t):
            add(f'new_capacity:{plant(t)}', y, v, 'GW')
    lout = []
    for t in sorted(left):
        nc = {y: newcap_left.get((t, y), 0.0) for y in years}
        ac = {y: act.get((t, y), 0.0) for y in years}
        later = [y for y in years if y > last]
        lout.append(dict(country=c, model=m['model'], scenario=scen, case=case, technology=t, plant_group=plant(t),
                         reason=left[t], new_capacity_gw_after_history=round(sum(nc[y] for y in later), 6),
                         largest_new_capacity_gw=round(max([nc[y] for y in later] or [0.0]), 6),
                         activity_pj_after_history=round(sum(ac[y] for y in later), 6),
                         largest_activity_pj=round(max([ac[y] for y in later] or [0.0]), 6)))
    # fuel balance of the fuels power plants produce (check X9)
    prod, use = defaultdict(float), defaultdict(float)
    pp_fuels = set()
    for (r, t, f, y), v in res['ProductionByTechnologyAnnual']:
        prod[(f, int(y))] += v
        if is_pp(t):
            pp_fuels.add(f)
    for (r, t, f, y), v in res['UseByTechnologyAnnual']:
        use[(f, int(y))] += v
    dem = defaultdict(float)
    for p in ('SpecifiedAnnualDemand', 'AccumulatedAnnualDemand'):
        cells, _ = ex['data'].get(p, ({}, None))
        for k, v in cells.items():
            dem[(k[1], int(k[2]))] += v
    fbal = [dict(country=c, model=m['model'], scenario=scen, case=case, fuel=f, year=y,
                 production=round(prod.get((f, y), 0.0), 6), use=round(use.get((f, y), 0.0), 6),
                 demand=round(dem.get((f, y), 0.0), 6)) for f in sorted(pp_fuels) for y in years]
""")
rep("""    # technology activity and capital cost of every power plant (check X5)
    cc_cells, cc_def = ex['data']['CapitalCost']
""", """    # technology activity and capital cost of every power plant (check X5)
""")
rep("""    return summ, ind, acts, bind


def differences(ind):""", """    return summ, ind, acts, bind, fbal, lout


def smoothness(summ, last, floor, base_scenarios):
    \"\"\"Per model and scenario without a case (of base_scenarios), the three largest year-to-year changes of energy
    emissions (by share of the earlier year) and of generation by plant group (by share of the earlier year, among the
    pairs where the earlier or later value is at least floor PJ) whose later year is after last.\"\"\"
    by = defaultdict(dict)
    for r in summ:
        if r['case'] or r['scenario'] not in base_scenarios:
            continue
        by[(r['country'], r['model'], r['scenario'])][int(r['year'])] = r
    out = []
    for (c, mo, sc), yrs in sorted(by.items()):
        ys = sorted(yrs)
        cols = ['energy_emissions_kt'] + sorted({k for y in ys for k in yrs[y] if k.startswith('gen_pj_')})
        for col in cols:
            ch = []
            for a, b in zip(ys, ys[1:]):
                if b <= last:
                    continue
                try:
                    x, z = float(yrs[a].get(col) or 0.0), float(yrs[b].get(col) or 0.0)
                except ValueError:
                    continue
                if col != 'energy_emissions_kt' and max(abs(x), abs(z)) < floor:
                    continue
                share = (z - x) / abs(x) if x else (float('inf') if z else 0.0)
                ch.append((abs(share), a, b, x, z, share))
            ch.sort(key=lambda t: (-t[0], t[1]))
            for rank, (_, a, b, x, z, share) in enumerate(ch[:3], 1):
                out.append(dict(country=c, model=mo, scenario=sc, series=col, rank=rank, from_year=a, to_year=b,
                                from_value=x, to_value=z, change=round(z - x, 6),
                                change_share=round(share, 6) if share != float('inf') else 'from 0'))
    return out


def differences(ind):""")

# --- main
rep("""    ctx = dict(last=int(LT.controller('history_end_year')), rel_tol=float(thr['rel_tol']),""",
    """    ctx = dict(last=int(LT.controller('history_end_year')), rel_tol=float(thr['rel_tol']),
               placeholder_cost=float(thr['placeholder_cost_at_or_below']),""")
rep("""    summ, ind, acts, bind = [], [], [], []
    for (m, s, case, d, o), e in zip(todo, exs):
        a_, b_, c_, d_ = run_tables(root, m, s, case, e, ctx)
        summ += a_
        ind += b_
        acts += c_
        bind += d_
""", """    summ, ind, acts, bind, fbal, lout = [], [], [], [], [], []
    for (m, s, case, d, o), e in zip(todo, exs):
        a_, b_, c_, d_, e_, f_ = run_tables(root, m, s, case, e, ctx)
        summ += a_
        ind += b_
        acts += c_
        bind += d_
        fbal += e_
        lout += f_
""")
rep("""    write(out / 'build_limit_binding.csv', bind, ['country', 'model', 'scenario', 'case', 'group', 'technology',
                                                  'year', 'limit_gw', 'new_capacity_gw', 'group_limit_gw',
                                                  'limit_basis'])
""", """    write(out / 'build_limit_binding.csv', bind, ['country', 'model', 'scenario', 'case', 'group', 'technology',
                                                  'year', 'limit_gw', 'new_capacity_gw', 'group_limit_gw',
                                                  'limit_basis'])
    write(out / 'fuel_balance.csv', fbal, ['country', 'model', 'scenario', 'case', 'fuel', 'year', 'production', 'use',
                                           'demand'])
    write(out / 'capacity_left_out.csv', lout, ['country', 'model', 'scenario', 'case', 'technology', 'plant_group',
                                                'reason', 'new_capacity_gw_after_history', 'largest_new_capacity_gw',
                                                'activity_pj_after_history', 'largest_activity_pj'])
    cat = _csv(root / 'config' / 'scenarios' / 'scenario_catalogue.csv')
    base_sc = LT.scenarios() + [r['scenario'] for r in cat if r['role'] in ('opt', 'lts_optimal')]
    write(out / 'smoothness.csv', smoothness(summ, ctx['last'], float(thr['x1_generation_floor']), base_sc),
          ['country', 'model', 'scenario', 'series', 'rank', 'from_year', 'to_year', 'from_value', 'to_value',
           'change', 'change_share'])
""")
p.write_bytes(s.encode('utf-8'))
print('patched')
