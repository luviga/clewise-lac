"""Step 3.1: route_decision.csv, one row per pair of equal_cost_routes.csv (LAC_RUN_FIX): the fuel, the two
technologies, their emission labels and factors (BAU FINAL data file of LAC_RUN_FIX, every year, as 'label value' or
'label low to high'), their combustion factors (labels that are not fugitive: config/scenarios/emission_labels.csv
group fugitive_token) and fugitive factors, their activity in the history years of the solved BAU (LAC_RUN_FIX), the
domestic production route of the pair (a technology whose name starts with a prefix of group
domestic_production_prefix of config/scenarios/technology_types.csv), and the decision by rule:
  A  same fuel, combustion factors equal in value (every year, both present) but on different labels: both booked
     on the energy_cap label of the country;
  B  a domestic production route with no production in the national energy balance in any history year (column
     balance_records_production from the balance table given): activity upper limit 0 in every scenario;
  report  neither rule (different factor values): reported, not changed.

Usage: python -I route_decision.py <before root> <equal_cost_routes.csv> <balance table csv> <out csv>
balance table: model,technology,fuel,balance_records_production (yes|no),source_id,locator
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
_Msys.path.insert(0, str(M.ROOT))
import csv  # noqa: E402
import pickle  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

PATHS = {m['model']: m for m in S4.models(M.ROOT)}


def rd(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def span(vals):
    lo, hi = min(vals), max(vals)
    return f'{lo:g}' if abs(hi - lo) <= 1e-12 * max(1, abs(hi)) else f'{lo:g} to {hi:g}'


def main(before, pairs, balance, out):
    before = Path(before)
    fug = [r['emission'].upper() for r in rd(M.ROOT / 'config' / 'scenarios' / 'emission_labels.csv')
           if r['group'] == 'fugitive_token']
    dom = [r['technology'].upper() for r in rd(M.ROOT / 'config' / 'scenarios' / 'technology_types.csv')
           if r['group'] == 'domestic_production_prefix']
    bal = {(r['model'], r['technology']): r for r in rd(balance)} if balance and Path(balance).exists() else {}
    last = int(LT.controller('history_end_year'))
    cache = {}
    rows = []
    for p in rd(pairs):
        mo = p['model']
        m = PATHS[mo]
        if mo not in cache:
            data = before / S4.data_path(M.ROOT, m, 'BAU').relative_to(M.ROOT)
            df = S4.DataFile(data)
            ear = defaultdict(lambda: defaultdict(list))
            for k, (_, _, v) in df.cells('EmissionActivityRatio').items():
                ear[k[1]][k[2]].append((int(k[4]), v))
            res = pickle.load(open(str(data).replace('.txt', '_output.txt.extract.pkl'), 'rb'))['res']
            act = defaultdict(float)
            for (r, t, y), v in res['TotalTechnologyAnnualActivity']:
                act[(t, int(y))] += v
            cache[mo] = (ear, act, sorted({int(y) for y in df.years}))
        ear, act, years = cache[mo]
        hist = [y for y in years if y <= last]

        def factors(t, combustion):
            out_ = {}
            for e, vals in ear.get(t, {}).items():
                is_fug = any(x in e.upper() for x in fug)
                if is_fug == combustion:
                    continue
                nz = [v for y, v in vals if v]
                if nz:
                    out_[e] = sorted(vals)
            return out_

        ta, tb = p['technology_a'], p['technology_b']
        ca, cb = factors(ta, True), factors(tb, True)
        fa, fb = factors(ta, False), factors(tb, False)

        def text(d):
            return '; '.join(f'{e} {span([v for _, v in vals])}' for e, vals in sorted(d.items())) or 'none'

        # rule A: one combustion label each, different labels, equal values in every year
        decision, note = 'report', ''
        if len(ca) == 1 and len(cb) == 1 and set(ca) != set(cb):
            (ea, va), (eb, vb) = next(iter(ca.items())), next(iter(cb.items()))
            da, db = dict(va), dict(vb)
            if set(da) == set(db) and all(abs(da[y] - db[y]) <= 1e-9 * max(1, abs(da[y])) for y in da):
                decision = 'A'
                note = f'combustion factors equal in value on {ea} and {eb}'
        domestic = [t for t in (ta, tb) if any(t.upper().startswith(x) for x in dom)]
        b = bal.get((mo, domestic[0])) if domestic else None
        if decision == 'report' and domestic and b and b['balance_records_production'] == 'no':
            decision = 'B'
            note = f'{domestic[0]}: the national energy balance records no production in any history year'
        if decision == 'report':
            if domestic and not b:
                note = f'{domestic[0]} is a domestic production route; no balance record checked'
            elif domestic and b and b['balance_records_production'] == 'yes':
                note = f'{domestic[0]}: the national energy balance records production; factors differ'
            else:
                note = 'different factor values (or labels on one route only); no domestic production route'
        rows.append(dict(
            model=mo, fuel=p['fuel'], technology_a=ta, technology_b=tb,
            combustion_factors_a=text(ca), combustion_factors_b=text(cb),
            fugitive_factors_a=text(fa), fugitive_factors_b=text(fb),
            history_activity_a_pj='|'.join(f'{y}:{act.get((ta, y), 0.0):.4g}' for y in hist),
            history_activity_b_pj='|'.join(f'{y}:{act.get((tb, y), 0.0):.4g}' for y in hist),
            domestic_route='|'.join(domestic),
            balance_records_production=b['balance_records_production'] if b else '',
            balance_source=f"{b['source_id']} {b['locator']}" if b else '',
            decision=decision, note=note))
    with open(out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(Counter((r['model'], r['decision']) for r in rows))


if __name__ == '__main__':
    main(*_Msys.argv[1:5])
