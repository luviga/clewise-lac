"""Step 3.2: check X9 on the LAC_RUN outputs (before the rerun). For every solved run without a case, every fuel that
power plants produce and every year after history_end_year: production, use and demand (the data file of the run as
LAC_RUN left it, copied to the job tmp folder `before`), and the lower-limit forced production: the sum over the
technologies that produce the fuel of TotalTechnologyAnnualActivityLowerLimit x OutputActivityRatio (mode 1 and any
other mode, the largest ratio of the technology for the fuel). A row is written when production exceeds demand plus use
by more than x9_unused_share of production.

The solved values come from the extracts results_tables.py keeps beside each output (<output>.extract.pkl), read
without the stamp check (the JAM_ENERGY outputs were deleted after extraction).

Usage: python -I excess_before.py <before folder> <out.csv> [<fuel_balance_out.csv>]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import pickle
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402
import stage4_run as R4  # noqa: E402
from gates import config as GC  # noqa: E402

before = Path(sys.argv[1])
out = Path(sys.argv[2])
fb_out = Path(sys.argv[3]) if len(sys.argv) > 3 else None
root = M.ROOT
thr = GC.thresholds(root)
share_max = float(thr.get('x9_unused_share', 0.01))
last = int(LT.controller('history_end_year'))
pre = tuple(LT.techs('power_plant_prefix'))
cat = {r['role']: r['scenario'] for r in S4._csv(root / 'config' / 'scenarios' / 'scenario_catalogue.csv')}
runs = []
for m in S4.models(root):
    for s in LT.scenarios() + [cat['opt'], cat['lts_optimal']]:
        if s in LT.scenarios():
            d = S4.data_path(root, m, s)
        else:
            d = S4.out_path(root, m, s)
        runs.append((m, s, d))
rows, fbal = [], []
for m, s, data in runs:
    o = R4.output_of(data)
    pk = Path(str(o) + '.extract.pkl')
    if not pk.exists():
        print('no extract', m['model'], s)
        continue
    with open(pk, 'rb') as fh:
        ex = pickle.load(fh)
    if ex.get('status') != 'OPTIMAL':
        continue
    res = ex['res']
    bd = before / data.relative_to(root)
    df = S4.DataFile(bd)
    prod, use = defaultdict(float), defaultdict(float)
    prod_t = defaultdict(lambda: defaultdict(float))
    fuels = set()
    for (r, t, f, y), v in res['ProductionByTechnologyAnnual']:
        prod[(f, int(y))] += v
        prod_t[(f, int(y))][t] += v
        if t.upper().startswith(pre):
            fuels.add(f)
    for (r, t, f, y), v in res['UseByTechnologyAnnual']:
        use[(f, int(y))] += v
    dem = defaultdict(float)
    for p in ('SpecifiedAnnualDemand', 'AccumulatedAnnualDemand'):
        for k, (_, _, v) in df.cells(p).items():
            dem[(k[1], int(k[2]))] += v
    oar = defaultdict(float)  # (tech, fuel, year) -> largest output ratio
    for k, (_, _, v) in df.cells('OutputActivityRatio').items():
        oar[(k[1], k[2], int(k[4]))] = max(oar[(k[1], k[2], int(k[4]))], v)
    lo = {(k[1], int(k[2])): v for k, (_, _, v) in df.cells('TotalTechnologyAnnualActivityLowerLimit').items()}
    for f in sorted(fuels):
        producers = sorted({t for (t, ff, y) in oar if ff == f})
        for y in [int(x) for x in df.years]:
            p_, u_, d_ = prod.get((f, y), 0.0), use.get((f, y), 0.0), dem.get((f, y), 0.0)
            fbal.append(dict(model=m['model'], scenario=s, case='', fuel=f, year=y, production=round(p_, 6),
                             use=round(u_, 6), demand=round(d_, 6)))
            if y <= last:
                continue
            excess = p_ - (d_ + u_)
            if excess > share_max * p_ and p_ > 0:
                forced = sum(lo.get((t, y), 0.0) * oar.get((t, f, y), 0.0) for t in producers)
                top = sorted(((lo.get((t, y), 0.0) * oar.get((t, f, y), 0.0), t) for t in producers), reverse=True)[:4]
                rows.append(dict(model=m['model'], scenario=s, fuel=f, year=y, production=round(p_, 4),
                                 use=round(u_, 4), demand=round(d_, 4), excess=round(excess, 4),
                                 excess_share=round(excess / p_, 4), forced_by_lower_limits=round(forced, 4),
                                 forced_above_need=round(forced - (d_ + u_), 4),
                                 largest_lower_limits='|'.join(f'{t}={v:.4f}' for v, t in top if v > 0)))
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['model', 'scenario', 'fuel', 'year', 'production', 'use', 'demand', 'excess',
                            'excess_share', 'forced_by_lower_limits', 'forced_above_need', 'largest_lower_limits'],
                       lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
if fb_out:
    with open(fb_out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, list(fbal[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(fbal)
print(out, len(rows), 'rows')
