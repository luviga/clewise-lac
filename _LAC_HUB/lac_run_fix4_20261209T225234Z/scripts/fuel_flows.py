"""Read only: production and use of the named fuels by technology, years 2022 to 2028, from one solved output, with the
activity limits of the data file for the technologies found (2023 to 2027).
Usage: python -I fuel_flows.py <data file> <output file> <fuel> [<fuel> ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import stage4_apply as S4  # noqa: E402
from stage3_results import parse_glpk_output  # noqa: E402

data, output, fuels = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
res = parse_glpk_output(output, ['ProductionByTechnologyAnnual', 'UseByTechnologyAnnual', 'TotalCapacityAnnual',
                                 'NewCapacity'])
YS = range(2022, 2029)
techs = set()
for kind in ('ProductionByTechnologyAnnual', 'UseByTechnologyAnnual'):
    tab = defaultdict(float)
    for (r, t, f, y), v in res[kind]:
        if f in fuels and int(y) in YS:
            tab[(f, t, int(y))] += v
            techs.add(t)
    for f in fuels:
        print(f'== {kind} {f}')
        for t in sorted({k[1] for k in tab if k[0] == f}):
            print(f'  {t:14s}', ' '.join(f'{tab.get((f, t, y), 0.0):9.3f}' for y in YS))
cap = defaultdict(float)
for (r, t, y), v in res['TotalCapacityAnnual']:
    cap[(t, int(y))] += v
nc = defaultdict(float)
for (r, t, y), v in res['NewCapacity']:
    nc[(t, int(y))] += v
df = S4.DataFile(data)
print('== capacity, new capacity and limits', list(YS))
for t in sorted(techs):
    print(f'  {t:14s} cap', ' '.join(f'{cap.get((t, y), 0.0):9.3f}' for y in YS))
    print(f'  {t:14s} new', ' '.join(f'{nc.get((t, y), 0.0):9.3f}' for y in YS))
    for p in ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit',
              'TotalAnnualMaxCapacity', 'TotalAnnualMaxCapacityInvestment', 'ResidualCapacity', 'CapacityFactor',
              'AvailabilityFactor'):
        c = df.cells(p)
        vals = []
        for y in YS:
            ks = [k for k in c if k[1] == t and k[-1] == str(y)]
            vals.append(min(c[k][2] for k in ks) if ks else None)
        if any(v is not None for v in vals):
            print(f'  {t:14s} {p[:22]:22s}', ' '.join('        .' if v is None else f'{v:9.3f}' for v in vals))
