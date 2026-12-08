"""Step 6: guatemala_join_bridge.csv, BAU of GUA_ENERGY in two years (default 2024 and 2025) from a solved FINAL output:
every item of the balance of the electricity fuels (the fuels power plants produce and the fuels the transmission and
distribution technologies carry), with the change of each, so that
  plant generation = electricity used by other technologies + storage (charge less discharge) + network losses
                     + exports + unused production - imports - backstop
closes; the closing difference is a row of its own. The demand rows of the electricity end uses (SpecifiedAnnualDemand
of the fuels with an electricity token) are given beside, with the ratio of electricity used to them.
Usage: python -I guatemala_bridge.py <root with the solved output> <out csv> [--label NAME] [years]"""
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
import results_tables as RTB  # noqa: E402


def main(root, out, label, years):
    root = Path(root)
    m = next(x for x in S4.models(M.ROOT) if x['model'] == 'GUA_ENERGY')
    data = root / S4.data_path(M.ROOT, m, 'BAU').relative_to(M.ROOT)
    outp = Path(str(data).replace('.txt', '_output.txt'))
    pk = Path(str(outp) + '.extract.pkl')
    ex = pickle.load(open(pk, 'rb')) if pk.exists() and not outp.exists() else RTB.extract((str(outp), str(data)))
    res = ex['res']
    pre = tuple(LT.techs('power_plant_prefix'))
    td = [t.upper() for t in LT.techs('transmission_distribution_token')]
    imp = [t.upper() for t in LT.techs('import_token')]
    etok = [t.upper() for t in LT.fuels('electricity_fuel_token')]
    thr = S4.thresholds(M.ROOT)
    df = S4.DataFile(data)
    back = set()
    for p in ('VariableCost', 'FixedCost', 'CapitalCost'):
        for k, (_, _, v) in df.cells(p).items():
            if v >= float(thr['backstop_cost_at_or_above']):
                back.add(k[1])
    sto = set()
    for p in ('TechnologyToStorage', 'TechnologyFromStorage'):
        if p in df.blocks:
            sto |= {k[1] for k, (_, _, v) in df.cells(p).items() if v > 0}
    is_pp = lambda t: t.upper().startswith(pre)  # noqa: E731
    is_td = lambda t: any(x in t.upper() for x in td) and not is_pp(t)  # noqa: E731
    efuels = {f for (r, t, f, y), v in res['ProductionByTechnologyAnnual'] if is_pp(t) or is_td(t)}
    it = defaultdict(float)
    for (r, t, f, y), v in res['ProductionByTechnologyAnnual']:
        y = int(y)
        if f not in efuels or y not in years:
            continue
        if is_pp(t):
            it[('plant generation', y)] += v
        elif is_td(t):
            it[('network output', y)] += v
        elif t in back:
            it[('backstop', y)] += v
        elif t in sto:
            it[('storage discharge', y)] += v
        else:
            it[('imports', y)] += v
        it[('production', y)] += v
    for (r, t, f, y), v in res['UseByTechnologyAnnual']:
        y = int(y)
        if f not in efuels or y not in years:
            continue
        if is_td(t):
            it[('network input', y)] += v
        elif t in sto:
            it[('storage charge', y)] += v
        elif any(x in t.upper() for x in imp) or 'EXP' in t.upper():
            it[('exports', y)] += v
        else:
            it[('electricity used by other technologies', y)] += v
        it[('use', y)] += v
    dem_e = defaultdict(float)
    for (rr, f, y), v in ex['data']['SpecifiedAnnualDemand'][0].items():
        if int(y) in years:
            if f in efuels:
                it[('demand of the electricity fuels', int(y))] += v
            if any(x in f.upper() for x in etok):
                dem_e[int(y)] += v
    rows = []
    for y in years:
        it[('network losses', y)] = it[('network input', y)] - it[('network output', y)]
        it[('storage, charge less discharge', y)] = it[('storage charge', y)] - it[('storage discharge', y)]
        it[('unused production', y)] = it[('production', y)] - it[('use', y)] - it[('demand of the electricity fuels', y)]
        it[('demand rows of the electricity end uses (SpecifiedAnnualDemand, fuels with an electricity token)', y)] = \
            dem_e[y]
        rhs = (it[('electricity used by other technologies', y)] + it[('demand of the electricity fuels', y)]
               + it[('storage, charge less discharge', y)] + it[('network losses', y)] + it[('exports', y)]
               + it[('unused production', y)] - it[('imports', y)] - it[('backstop', y)])
        it[('closing difference (plant generation less the right side)', y)] = it[('plant generation', y)] - rhs
    order = ['demand rows of the electricity end uses (SpecifiedAnnualDemand, fuels with an electricity token)',
             'electricity used by other technologies', 'demand of the electricity fuels',
             'storage, charge less discharge', 'network losses', 'exports', 'unused production', 'imports', 'backstop',
             'plant generation', 'closing difference (plant generation less the right side)']
    y0, y1 = years
    for k in order:
        a, b = it[(k, y0)], it[(k, y1)]
        rows.append(dict(run=label, model='GUA_ENERGY', scenario='BAU', item=k, **{f'pj_{y0}': round(a, 6),
                         f'pj_{y1}': round(b, 6)}, change_pj=round(b - a, 6),
                         change_share=round((b - a) / a, 6) if a else ''))
    new = not Path(out).exists()
    with open(out, 'a', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
        if new:
            w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == '__main__':
    a = _Msys.argv[1:]
    lab = a[a.index('--label') + 1] if '--label' in a else 'this run'
    a = [x for i, x in enumerate(a) if x != '--label' and (i == 0 or a[i - 1] != '--label')]
    ys = [int(x) for x in a[2:]] or [2024, 2025]
    main(a[0], a[1], lab, ys)
