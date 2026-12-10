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
  technology_activity.csv every power plant, every year: activity (PJ), new capacity (GW) and capital cost of the
                         data file (default applied, with a column saying whether the file holds a value); read by
                         checks X5 and X12
  build_limit_binding.csv for the scenarios of roles opt and lts_optimal and the cases on opt: every power plant and
                         year after history_end_year where new capacity reaches TotalAnnualMaxCapacityInvestment
                         (above 0) within the suite's tolerance, with its plant group of the pace table (--pace)
  results_runs.csv       every run read: model, scenario, case, output, status, objective
  fuel_balance.csv       every fuel that power plants produce, every run and year: production, use by technologies
                         and demand (SpecifiedAnnualDemand plus AccumulatedAnnualDemand of the data file), PJ; read by
                         check X9
  capacity_left_out.csv  the power plants left out of the new capacity columns and indicators: a plant whose capital
                         cost is absent from the data file or at or below placeholder_cost_at_or_below in some year
                         after history_end_year (the plants check X5 reads), with its new capacity and activity
  smoothness.csv         per model and scenario without a case, the three largest year-to-year changes of energy
                         emissions and of generation by plant group whose later year is after history_end_year
  backstop_activity.csv  every technology whose VariableCost, FixedCost or CapitalCost in the data file is at or above
                         backstop_cost_at_or_above in some year (a backstop), every run and year: its activity (PJ)
                         and its largest such cost; read by check X11
  capacity_use.csv       every model, the base scenario without a case, every technology and every year from
                         history_end_year to scenario_start_year: TotalCapacityAnnual, NewCapacity,
                         TotalTechnologyAnnualActivity, CapitalCost and TotalAnnualMinCapacityInvestment of the data
                         file (defaults applied) and the cost group; read by check X13 (LAC_RUN_FIX4)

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

import sys as _sys, os as _os  # noqa: E401
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))  # the repository root
import clewise  # noqa: E402,F401  (puts clewise/pipeline, results and workbooks on the import path)
import lac_tables as LT  # noqa: E402
import solve as SV  # noqa: E402
import stage4_apply as S4  # noqa: E402
import stage4_run as R4  # noqa: E402

ROOT = LT.ROOT
VARS = ['AnnualEmissions', 'TotalTechnologyAnnualActivity', 'NewCapacity', 'ProductionByTechnologyAnnual',
        'UseByTechnologyAnnual', 'TotalDiscountedCost', 'DiscountedCapitalInvestment', 'DiscountedSalvageValue',
        'DiscountedOperatingCost', 'AnnualFixedOperatingCost', 'AnnualVariableOperatingCost',
        'DiscountedTechnologyEmissionsPenalty', 'TotalDiscountedStorageCost', 'TotalCapacityAnnual']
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
DATA_PICKS = ('CapitalCost', 'TotalAnnualMaxCapacityInvestment', 'SpecifiedAnnualDemand', 'AccumulatedAnnualDemand',
              'VariableCost', 'FixedCost', 'TotalAnnualMinCapacityInvestment')


def data_picks(data):
    """The data-file values the tables need: {data: {parameter: (cells, default)}, years, region}."""
    df = S4.DataFile(data)
    pick = {}
    for p in DATA_PICKS:
        pick[p] = ({k: v[2] for k, v in df.cells(p).items()}, df.default(p))
    return dict(data=pick, years=[int(y) for y in df.years], region=df.region)


def extract(args):
    """{variable: [(indices, value)]} of one output and the data-file values the tables need, cached beside it."""
    output, data = Path(args[0]), Path(args[1])
    cache = Path(str(output) + '.extract.pkl')
    stamp = (output.stat().st_mtime_ns, output.stat().st_size, data.stat().st_mtime_ns)
    if cache.exists():
        try:
            with open(cache, 'rb') as fh:
                c = pickle.load(fh)
            if c.get('stamp') == stamp and all(v in c['res'] for v in VARS):  # a cache without a variable: read again
                if not all(p in c['data'] for p in DATA_PICKS):  # a cache of an older version: add the data values
                    c.update(data_picks(data))
                    with open(cache, 'wb') as fh:
                        pickle.dump(c, fh)
                return c
        except Exception:
            pass
    from stage3_results import parse_glpk_output
    res = parse_glpk_output(output, VARS)
    status, obj = SV.header_of(output)
    c = dict(stamp=stamp, res=res, status=status, objective=obj)
    c.update(data_picks(data))
    with open(cache, 'wb') as fh:
        pickle.dump(c, fh)
    return c


# ------------------------------------------------------------------------------------------------ tables of one run
def backstop_rows(m, scen, case, ex, act, cost_hi):
    """Rows of backstop_activity.csv of one solved run: every technology with a VariableCost, FixedCost or
    CapitalCost of the data file at or above cost_hi in some year, every year of the run (LAC_RUN_FIX2 step 1)."""
    top = defaultdict(float)
    for p in ('VariableCost', 'FixedCost', 'CapitalCost'):
        cells, _ = ex['data'].get(p, ({}, None))
        for k, v in cells.items():
            if v is not None and v >= cost_hi:
                top[k[1]] = max(top[k[1]], v)
    return [dict(country=m['country'], model=m['model'], scenario=scen, case=case, technology=t, year=y,
                 activity_pj=act.get((t, y), 0.0), largest_cost=top[t]) for t in sorted(top) for y in ex['years']]


def capacity_use_rows(root, m, scen, case, ex, ctx):
    """Rows of capacity_use.csv of one solved run (check X13, LAC_RUN_FIX4): every technology and every year from
    history_end_year to scenario_start_year, with TotalCapacityAnnual, NewCapacity, TotalTechnologyAnnualActivity
    (PJ), CapitalCost and TotalAnnualMinCapacityInvestment of the data file (defaults applied) and the cost group."""
    costg = classifier(group_rows(root, 'cost_group'), m['country'])
    res = ex['res']
    years = [y for y in ex['years'] if ctx['last'] <= y <= ctx['start']]
    val = {n: defaultdict(float) for n in ('TotalCapacityAnnual', 'NewCapacity', 'TotalTechnologyAnnualActivity')}
    for n, d in val.items():
        for (r, t, y), v in res.get(n, []):
            d[(t, int(y))] += v
    cc_cells, cc_def = ex['data']['CapitalCost']
    mi_cells, mi_def = ex['data']['TotalAnnualMinCapacityInvestment']
    techs = sorted({t for d in val.values() for (t, y) in d} | {k[1] for k in cc_cells} | {k[1] for k in mi_cells})
    out = []
    for t in techs:
        for y in years:
            k = (ex['region'], t, str(y))
            out.append(dict(country=m['country'], model=m['model'], scenario=scen, case=case, technology=t,
                            cost_group=costg(t), year=y,
                            total_capacity=round(val['TotalCapacityAnnual'].get((t, y), 0.0), 6),
                            new_capacity=round(val['NewCapacity'].get((t, y), 0.0), 6),
                            activity_pj=round(val['TotalTechnologyAnnualActivity'].get((t, y), 0.0), 6),
                            capital_cost=cc_cells.get(k, cc_def if cc_def is not None else 0.0),
                            min_capacity_investment=mi_cells.get(k, mi_def if mi_def is not None else 0.0)))
    return out


def run_tables(root, m, scen, case, ex, ctx):
    """(summary rows, indicator rows, activity rows, binding rows, fuel balance rows, left-out rows, backstop rows)
    of one solved run."""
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
    # power plants left out of the new capacity columns: capital cost absent or a placeholder after history_end_year
    cc_cells, cc_def = ex['data']['CapitalCost']
    lim_cc = ctx['placeholder_cost']
    left = {}
    for t in {k[1] for k in cc_cells if is_pp(k[1])} | {t for (t, y) in act if is_pp(t)} | \
            {t for (r, t, y), v in res['NewCapacity'] if is_pp(t)}:
        vals = [cc_cells.get((ex['region'], t, str(y))) for y in years if y > last]
        if all(v is None for v in vals):
            left[t] = 'capital cost absent from the data file'
            continue
        low = min(v if v is not None else (cc_def or 0.0) for v in vals)
        if low <= lim_cc:
            left[t] = f'capital cost {low:g} at or below placeholder_cost_at_or_below'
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
    newcap_left = defaultdict(float)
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
    pps = sorted({t for (t, y) in act if is_pp(t)} | {k[1] for k in cc_cells if is_pp(k[1])}
                 | {t for (r, t, y), v in res['NewCapacity'] if is_pp(t)})
    acts = []
    newc_all = defaultdict(float)  # new capacity of every power plant (check X12, LAC_RUN_FIX3)
    for (r, t, y), v in res['NewCapacity']:
        newc_all[(t, int(y))] += v
    for t in pps:
        for y in years:
            k = (ex['region'], t, str(y))
            acts.append(dict(country=c, model=m['model'], scenario=scen, case=case, technology=t, year=y,
                             plant_group=plant(t), activity_pj=act.get((t, y), 0.0),
                             capital_cost=cc_cells.get(k, cc_def if cc_def is not None else 0.0),
                             capital_cost_in_file='yes' if k in cc_cells else 'no',
                             new_capacity_gw=round(newc_all.get((t, y), 0.0), 6)))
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
    return summ, ind, acts, bind, fbal, lout, backstop_rows(m, scen, case, ex, act, ctx['backstop_cost'])


def smoothness(summ, last, floor, base_scenarios):
    """Per model and scenario without a case (of base_scenarios), the three largest year-to-year changes of energy
    emissions (by share of the earlier year) and of generation by plant group (by share of the earlier year, among the
    pairs where the earlier or later value is at least floor PJ) whose later year is after last."""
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
               start=int(LT.controller('scenario_start_year')),
               placeholder_cost=float(thr['placeholder_cost_at_or_below']),
               backstop_cost=float(thr['backstop_cost_at_or_above']),
               abs_tol=float(thr['abs_tol']), print_rel=5e-6, no_limit=no_limit, pace=pace,
               roles={r['scenario']: r['role'] for r in _csv(root / 'config' / 'scenarios' / 'scenario_catalogue.csv')})
    todo, info = [], []
    for m, s, case, data in runs(root):
        o = R4.output_of(data)
        st = SV.header_of(o)[0] if o.exists() else 'no output'
        info.append(dict(model=m['model'], scenario=s, case=case, output=o.relative_to(root / LT.folder_rel('areas')).as_posix(), status=st,
                         objective=SV.header_of(o)[1] if o.exists() else ''))
        if st == 'OPTIMAL':
            todo.append((m, s, case, data, o))
    write(out / 'results_runs.csv', info)
    with ProcessPoolExecutor(max(1, a.jobs)) as ex:
        exs = list(ex.map(extract, [(str(o), str(d)) for _, _, _, d, o in todo]))
    summ, ind, acts, bind, fbal, lout, back, cuse = [], [], [], [], [], [], [], []
    for (m, s, case, d, o), e in zip(todo, exs):
        if s == LT.scenario('base') and not case:
            cuse += capacity_use_rows(root, m, s, case, e, ctx)
        a_, b_, c_, d_, e_, f_, g_ = run_tables(root, m, s, case, e, ctx)
        back += g_
        summ += a_
        ind += b_
        acts += c_
        bind += d_
        fbal += e_
        lout += f_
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
                                                  'plant_group', 'activity_pj', 'capital_cost', 'capital_cost_in_file',
                                                  'new_capacity_gw'])
    write(out / 'build_limit_binding.csv', bind, ['country', 'model', 'scenario', 'case', 'group', 'technology',
                                                  'year', 'limit_gw', 'new_capacity_gw', 'group_limit_gw',
                                                  'limit_basis'])
    write(out / 'fuel_balance.csv', fbal, ['country', 'model', 'scenario', 'case', 'fuel', 'year', 'production', 'use',
                                           'demand'])
    write(out / 'capacity_left_out.csv', lout, ['country', 'model', 'scenario', 'case', 'technology', 'plant_group',
                                                'reason', 'new_capacity_gw_after_history', 'largest_new_capacity_gw',
                                                'activity_pj_after_history', 'largest_activity_pj'])
    write(out / 'backstop_activity.csv', back, ['country', 'model', 'scenario', 'case', 'technology', 'year',
                                                'activity_pj', 'largest_cost'])
    write(out / 'capacity_use.csv', cuse, ['country', 'model', 'scenario', 'case', 'technology', 'cost_group', 'year',
                                           'total_capacity', 'new_capacity', 'activity_pj', 'capital_cost',
                                           'min_capacity_investment'])
    cat = _csv(root / 'config' / 'scenarios' / 'scenario_catalogue.csv')
    base_sc = LT.scenarios() + [r['scenario'] for r in cat if r['role'] in ('opt', 'lts_optimal')]
    write(out / 'smoothness.csv', smoothness(summ, ctx['last'], float(thr['x1_generation_floor']), base_sc),
          ['country', 'model', 'scenario', 'series', 'rank', 'from_year', 'to_year', 'from_value', 'to_value',
           'change', 'change_share'])


if __name__ == '__main__':
    main()
