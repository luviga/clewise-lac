"""Result tables of a solved run: Stage 3 (BAU, NDC and LTS of the Stage 3 models, from their FINAL files), the
models without Stage 3 (their compiled files) and Stage 4 (OPT, LTSOPT and the stress cases).

    py -I results_tables.py <out folder> [--root DIR] [--jobs N] [--pace <pace limits by group table>]

Writes in <out folder>:
  results_summary.csv    one row per model, scenario, case (empty for the base scenarios) and year, in the format
                         the results point of the check suite reads: total discounted cost (M US$), energy emissions
                         per label of group energy_report and their total (kt CO2 eq), renewable share of power
                         plant generation, generation by plant group (PJ), new capacity by plant group (GW)
  paper_indicators.csv   long format: country, model, scenario, case, year, indicator, value, unit; every indicator
                         also as its difference from BAU of the same model and case; the rows of model
                         "country total" sum the models that config/results/country_totals.csv puts in the total
                         of their country
  technology_activity.csv every power plant, every year: activity (PJ) and capital cost of the data file (default
                         applied, with a column saying whether the file holds a value); read by check X5
  build_limit_binding.csv for the scenarios of roles opt and lts_optimal and the cases on opt: every power plant and
                         year after history_end_year where new capacity reaches TotalAnnualMaxCapacityInvestment
                         (above 0) within the suite's tolerance, with its plant group of the pace table (--pace)
  results_runs.csv       every run read: model, scenario, case, output, status, objective

Groups come from config/scenarios/technology_types.csv: plant_group (generation and new capacity by plant group, by
token, first matching row), cost_group (discounted cost by technology group, by prefix, first matching row),
power_plant_prefix, hydro_token and renewable_token (renewable share: a power plant with a hydro or renewable
token), transmission_distribution_token. Emission labels: group energy_report of
config/scenarios/emission_labels.csv. Outputs are read with stage3_results.parse_glpk_output; each read is kept
beside the output (<output>.extract.pkl) and used again while the output is unchanged.
"""
from __future__ import annotations

import argparse
import csv

import pickle
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # run with -I: the repository root holds lac_tables.py
import lac_tables as LT  # noqa: E402
import solve as SV  # noqa: E402
import stage4_apply as S4  # noqa: E402
import stage4_run as R4  # noqa: E402

ROOT = Path(__file__).resolve().parent
VARS = ['AnnualEmissions', 'TotalTechnologyAnnualActivity', 'NewCapacity', 'ProductionByTechnologyAnnual',
        'UseByTechnologyAnnual', 'TotalDiscountedCost', 'DiscountedCapitalInvestment', 'DiscountedSalvageValue',
        'DiscountedOperatingCost', 'AnnualFixedOperatingCost', 'AnnualVariableOperatingCost',
        'DiscountedTechnologyEmissionsPenalty', 'TotalDiscountedStorageCost']
COUNTRY_TOTAL = 'country total'
FUEL_GROUP = 'fuel supply and imports'


# ------------------------------------------------------------------------------------------------ tables
def _csv(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def group_rows(root, group):
    return [r for r in _csv(root / 'config' / 'scenarios' / 'technology_types.csv') if r['group'] == group]


def classifier(rows, country, default='other'):
    """A function technology -> value of the first row (table order) of the group that matches the name."""
    rows = [r for r in rows if r['country'] in ('all', country)]

    def f(t):
        u = t.upper()
        for r in rows:
            tok = r['technology'].upper()
            if (r['match'] == 'prefix' and u.startswith(tok)) or (r['match'] == 'token' and tok in u) or \
                    (r['match'] == 'name' and u == tok):
                return r['value']
        return default
    return f


def runs(root):
    """[(model row, scenario, case, data file)]: the base scenarios of every energy-chain model, then Stage 4."""
    out = []
    for m in S4.models(root):
        for s in LT.scenarios():
            out.append((m, s, '', S4.data_path(root, m, s)))
    for step, m, s, case, data in R4.plan(root, ['opt', 'ltsopt', 'cases'], []):
        out.append((m, s, case, data))
    return out


# ------------------------------------------------------------------------------------------------ reading
def extract(args):
    """{variable: [(indices, value)]} of one output and the data-file values the tables need, cached beside it."""
    output, data = Path(args[0]), Path(args[1])
    cache = Path(str(output) + '.extract.pkl')
    stamp = (output.stat().st_mtime_ns, output.stat().st_size, data.stat().st_mtime_ns)
    if cache.exists():
        try:
            with open(cache, 'rb') as fh:
                c = pickle.load(fh)
            if c.get('stamp') == stamp:
                return c
        except Exception:
            pass
    from stage3_results import parse_glpk_output
    res = parse_glpk_output(output, VARS)
    df = S4.DataFile(data)
    pick = {}
    for p in ('CapitalCost', 'TotalAnnualMaxCapacityInvestment'):
        pick[p] = ({k: v[2] for k, v in df.cells(p).items()}, df.default(p))
    status, obj = SV.header_of(output)
    c = dict(stamp=stamp, res=res, data=pick, years=[int(y) for y in df.years], region=df.region, status=status,
             objective=obj)
    with open(cache, 'wb') as fh:
        pickle.dump(c, fh)
    return c


# ------------------------------------------------------------------------------------------------ tables of one run
def run_tables(root, m, scen, case, ex, ctx):
    """(summary rows, indicator rows, activity rows, binding rows) of one solved run."""
    c = m['country']
    pre = tuple(LT.techs('power_plant_prefix'))
    hyd, ren = LT.techs('hydro_token'), LT.techs('renewable_token')
    td = LT.techs('transmission_distribution_token')
    plant = classifier(group_rows(root, 'plant_group'), c)
    costg = classifier(group_rows(root, 'cost_group'), c)
    labels = LT.emissions('energy_report', c)
    last = ctx['last']
    res = ex['res']
    years = ex['years']

    def is_pp(t):
        return t.upper().startswith(pre)

    def is_re(t):
        u = t.upper()
        return any(k in u for k in hyd) or any(k in u for k in ren)

    by = defaultdict(float)  # (indicator, year) -> value
    units = {}

    def add(ind, y, v, unit):
        by[(ind, int(y))] += v
        units[ind] = unit

    act = defaultdict(float)
    for (r, t, y), v in res['TotalTechnologyAnnualActivity']:
        act[(t, int(y))] += v
    em_any = False
    for (r, e, y), v in res['AnnualEmissions']:
        if e in labels:
            em_any = True
            add(f'energy_emissions:{e}', y, 1000 * v, 'kt CO2 eq')
            add('energy_emissions_total', y, 1000 * v, 'kt CO2 eq')
    gen_tot, gen_re = defaultdict(float), defaultdict(float)
    for (t, y), v in act.items():
        if is_pp(t):
            add(f'generation:{plant(t)}', y, v, 'PJ')
            gen_tot[y] += v
            if is_re(t):
                gen_re[y] += v
    for (r, t, y), v in res['NewCapacity']:
        if is_pp(t):
            add(f'new_capacity:{plant(t)}', y, v, 'GW')
    # final fuel use: use of a fuel that a fuel supply or import technology, or a transmission or distribution
    # technology, produces, by the technologies outside power plants, fuel supply and transmission or distribution
    def is_td(t):
        return any(k in t.upper() for k in td)
    supply_fuels = {f for (r, t, f, y), v in res['ProductionByTechnologyAnnual'] if costg(t) == FUEL_GROUP or is_td(t)}
    for (r, t, f, y), v in res['UseByTechnologyAnnual']:
        if f in supply_fuels and not is_pp(t) and costg(t) != FUEL_GROUP and not is_td(t):
            add(f'final_fuel_use:{f}', y, v, 'PJ')
    # discounted cost and its parts by cost group
    for (r, y), v in res['TotalDiscountedCost']:
        add('discounted_cost_total', y, v, 'M US$')
    fix, var = defaultdict(float), defaultdict(float)
    for (r, t, y), v in res['AnnualFixedOperatingCost']:
        fix[(t, int(y))] += v
    for (r, t, y), v in res['AnnualVariableOperatingCost']:
        var[(t, int(y))] += v
    for (r, t, y), v in res['DiscountedCapitalInvestment']:
        add(f'discounted_cost:{costg(t)}:capital', y, v, 'M US$')
    for (r, t, y), v in res['DiscountedSalvageValue']:
        add(f'discounted_cost:{costg(t)}:capital', y, -v, 'M US$')
    for (r, t, y), v in res['DiscountedOperatingCost']:
        f_, v_ = fix[(t, int(y))], var[(t, int(y))]
        tot = f_ + v_
        g = costg(t)
        if tot:
            add(f'discounted_cost:{g}:fixed', y, v * f_ / tot, 'M US$')
            add(f'discounted_cost:{g}:{"fuel" if g == FUEL_GROUP else "variable"}', y, v * v_ / tot, 'M US$')
        else:
            add(f'discounted_cost:{g}:variable', y, v, 'M US$')
    for (r, t, y), v in res['DiscountedTechnologyEmissionsPenalty']:
        add(f'discounted_cost:{costg(t)}:emission penalty', y, v, 'M US$')
    for idx, v in res['TotalDiscountedStorageCost']:
        add('discounted_cost:other:storage', idx[-1], v, 'M US$')
    for y in years:
        if gen_tot.get(y):
            add('renewable_share', y, gen_re[y] / gen_tot[y], 'share')
    run_cum = 0.0
    for y in sorted(years):
        run_cum += by.get(('discounted_cost_total', y), 0.0)
        add('discounted_cost_cumulative', y, run_cum, 'M US$')
    # summary rows (the format of the results point)
    summ = []
    groups_gen = sorted({k.split(':', 1)[1] for k, _ in by if k.startswith('generation:')})
    groups_new = sorted({k.split(':', 1)[1] for k, _ in by if k.startswith('new_capacity:')})
    for y in years:
        r = dict(country=c, model=m['model'], scenario=scen, case=case, year=y,
                 total_discounted_cost_musd=round(by.get(('discounted_cost_total', y), 0.0), 4),
                 energy_emissions_kt=round(by.get(('energy_emissions_total', y), 0.0), 1) if em_any else '',
                 energy_labels='+'.join(labels) if em_any else '',
                 renewable_share=round(gen_re[y] / gen_tot[y], 4) if gen_tot.get(y) else '')
        for lab in labels:
            if em_any:
                r[f'emissions_kt_{lab}'] = round(by.get((f'energy_emissions:{lab}', y), 0.0), 1)
        for g in groups_gen:
            r[f'gen_pj_{g}'] = round(by.get((f'generation:{g}', y), 0.0), 4)
        for g in groups_new:
            r[f'newcap_gw_{g}'] = round(by.get((f'new_capacity:{g}', y), 0.0), 5)
        summ.append(r)
    ind = [dict(country=c, model=m['model'], scenario=scen, case=case, year=y, indicator=k, value=v, unit=units[k])
           for (k, y), v in sorted(by.items(), key=lambda kv: (kv[0][0], kv[0][1]))]
    # technology activity and capital cost of every power plant (check X5)
    cc_cells, cc_def = ex['data']['CapitalCost']
    pps = sorted({t for (t, y) in act if is_pp(t)} | {k[1] for k in cc_cells if is_pp(k[1])}
                 | {t for (r, t, y), v in res['NewCapacity'] if is_pp(t)})
    acts = []
    for t in pps:
        for y in years:
            k = (ex['region'], t, str(y))
            acts.append(dict(country=c, model=m['model'], scenario=scen, case=case, technology=t, year=y,
                             plant_group=plant(t), activity_pj=act.get((t, y), 0.0),
                             capital_cost=cc_cells.get(k, cc_def if cc_def is not None else 0.0),
                             capital_cost_in_file='yes' if k in cc_cells else 'no'))
    # build limits reached (OPT, LTSOPT and the cases on OPT)
    bind = []
    if ctx['roles'].get(scen) in ('opt', 'lts_optimal'):
        mi_cells, mi_def = ex['data']['TotalAnnualMaxCapacityInvestment']
        newc = {(t, int(y)): v for (r, t, y), v in res['NewCapacity']}
        for t in pps:
            for y in years:
                if y <= last:
                    continue
                lim = mi_cells.get((ex['region'], t, str(y)), mi_def)
                if lim is None or lim <= 0 or lim >= ctx['no_limit'].get((m['model'], 'TotalAnnualMaxCapacityInvestment'), float('inf')):
                    continue
                b = newc.get((t, y), 0.0)
                tol = ctx['rel_tol'] * lim + ctx['abs_tol'] + ctx['print_rel'] * max(abs(lim), abs(b))
                if b >= lim - tol:
                    pg = ctx['pace'].get((m['model'], t), {})
                    bind.append(dict(country=c, model=m['model'], scenario=scen, case=case,
                                     group=pg.get('group', ''), technology=t, year=y, limit_gw=lim, new_capacity_gw=b,
                                     group_limit_gw=pg.get('limit_written_gw', ''),
                                     limit_basis=pg.get('limit_basis', 'no plant group of the pace table')))
    return summ, ind, acts, bind


def differences(ind):
    """Every indicator also as its difference from BAU of the same model and case."""
    base = LT.scenario('base')
    ref = {(r['model'], r['case'], r['year'], r['indicator']): r['value'] for r in ind if r['scenario'] == base}
    keys = {(r['model'], r['case'], r['scenario'], r['year'], r['indicator']) for r in ind}
    out = []
    for r in ind:
        if r['scenario'] == base:
            continue
        b = ref.get((r['model'], r['case'], r['year'], r['indicator']), 0.0)
        out.append(dict(r, indicator=r['indicator'] + ' minus BAU', value=r['value'] - b))
    # indicators BAU holds and the scenario does not (value 0 in the scenario)
    for (mo, case, yr, k), b in ref.items():
        for r in {(x['country'], x['scenario']) for x in ind if x['model'] == mo and x['case'] == case
                  and x['scenario'] != base}:
            if (mo, case, r[1], yr, k) not in keys:
                out.append(dict(country=r[0], model=mo, scenario=r[1], case=case, year=yr,
                                indicator=k + ' minus BAU', value=-b, unit=''))
    return out


def country_totals(root, ind):
    """Rows of model 'country total': the sum of the models of a country that the country totals table puts in its
    total (the renewable share is computed again by the caller from the summed generation), and the summed
    generation {(country, scenario, case, year): PJ}."""
    tab = {r['model']: r for r in _csv(root / 'config' / 'results' / 'country_totals.csv')}
    agg = defaultdict(float)
    unit = {}
    for r in ind:
        t = tab.get(r['model'])
        if not t or t['in_country_total'] != 'yes' or r['indicator'] == 'renewable_share':
            continue
        agg[(r['country'], r['scenario'], r['case'], r['year'], r['indicator'])] += r['value']
        unit[r['indicator']] = r['unit']
    out = [dict(country=c, model=COUNTRY_TOTAL, scenario=s, case=k, year=y, indicator=i, value=v, unit=unit[i])
           for (c, s, k, y, i), v in agg.items()]
    gen = defaultdict(float)
    for (c, s, k, y, i), v in agg.items():
        if i.startswith('generation:'):
            gen[(c, s, k, y)] += v
    return out, gen


def write(path, rows, fields=None):
    fields = fields or (list(rows[0]) if rows else [])
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    print(Path(path).name, len(rows), flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out')
    ap.add_argument('--root', default=str(ROOT))
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--pace', default='', help='pace limits by group table of the run (plant groups of OPT rule 7)')
    a = ap.parse_args(argv)
    root, out = Path(a.root).resolve(), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    thr = S4.thresholds(root)
    no_limit = {}
    for r in _csv(root / 'config' / 'gates' / 'no_limit_values.csv'):
        try:
            k, v = (r.get('model', ''), r.get('parameter', '')), float(r.get('value', ''))
        except ValueError:
            continue
        no_limit[k] = min(v, no_limit.get(k, v))  # the smallest declared no-limit value of the model
    pace = {}
    if a.pace:
        for r in _csv(a.pace):
            for t in r['technologies'].split('|'):
                pace[(r['model'], t)] = r
    ctx = dict(last=int(LT.controller('history_end_year')), rel_tol=float(thr['rel_tol']),
               abs_tol=float(thr['abs_tol']), print_rel=5e-6, no_limit=no_limit, pace=pace,
               roles={r['scenario']: r['role'] for r in _csv(root / 'config' / 'scenarios' / 'scenario_catalogue.csv')})
    todo, info = [], []
    for m, s, case, data in runs(root):
        o = R4.output_of(data)
        st = SV.header_of(o)[0] if o.exists() else 'no output'
        info.append(dict(model=m['model'], scenario=s, case=case, output=o.relative_to(root).as_posix(), status=st,
                         objective=SV.header_of(o)[1] if o.exists() else ''))
        if st == 'OPTIMAL':
            todo.append((m, s, case, data, o))
    write(out / 'results_runs.csv', info)
    with ProcessPoolExecutor(max(1, a.jobs)) as ex:
        exs = list(ex.map(extract, [(str(o), str(d)) for _, _, _, d, o in todo]))
    summ, ind, acts, bind = [], [], [], []
    for (m, s, case, d, o), e in zip(todo, exs):
        a_, b_, c_, d_ = run_tables(root, m, s, case, e, ctx)
        summ += a_
        ind += b_
        acts += c_
        bind += d_
    # country totals
    tab = {r['model']: r for r in _csv(root / 'config' / 'results' / 'country_totals.csv')}
    tot_rows, gen = country_totals(root, ind)
    gre = defaultdict(float)
    # renewable generation of the totals: renewable share x generation of each model in the total
    gtot = defaultdict(float)
    for r in ind:
        t = tab.get(r['model'])
        if t and t['in_country_total'] == 'yes' and r['indicator'].startswith('generation:'):
            gtot[(r['model'], r['scenario'], r['case'], r['year'])] += r['value']
    for r in ind:
        t = tab.get(r['model'])
        if t and t['in_country_total'] == 'yes' and r['indicator'] == 'renewable_share':
            gre[(r['country'], r['scenario'], r['case'], r['year'])] += r['value'] * gtot[(r['model'], r['scenario'],
                                                                                          r['case'], r['year'])]
    for k, g in gen.items():
        if g:
            tot_rows.append(dict(country=k[0], model=COUNTRY_TOTAL, scenario=k[1], case=k[2], year=k[3],
                                 indicator='renewable_share', value=gre.get(k, 0.0) / g, unit='share'))
    allind = ind + tot_rows
    allind += differences(allind)
    allind.sort(key=lambda r: (r['country'], r['model'], r['scenario'], r['case'], r['indicator'], r['year']))
    for r in allind:
        r['value'] = round(r['value'], 6)
    cols = ['country', 'model', 'scenario', 'case', 'year']
    extra = sorted({k for r in summ for k in r if k not in cols})
    first = ['total_discounted_cost_musd', 'energy_emissions_kt', 'energy_labels', 'renewable_share']
    write(out / 'results_summary.csv', summ, cols + first + [k for k in extra if k not in first])
    write(out / 'paper_indicators.csv', allind, cols[:4] + ['year', 'indicator', 'value', 'unit'])
    write(out / 'technology_activity.csv', acts, ['country', 'model', 'scenario', 'case', 'technology', 'year',
                                                  'plant_group', 'activity_pj', 'capital_cost', 'capital_cost_in_file'])
    write(out / 'build_limit_binding.csv', bind, ['country', 'model', 'scenario', 'case', 'group', 'technology',
                                                  'year', 'limit_gw', 'new_capacity_gw', 'group_limit_gw',
                                                  'limit_basis'])


if __name__ == '__main__':
    main()
