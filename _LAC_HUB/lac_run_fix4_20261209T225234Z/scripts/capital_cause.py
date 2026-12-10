"""Step 1: the technologies that hold the discounted capital of 2025 and 2026 in one solved run (read only).
For every technology whose DiscountedCapitalInvestment of 2025 or 2026 is at least <min> M US$ (or, with --other-top N,
the N largest of cost group other in those years): cost group, NewCapacity, TotalCapacityAnnual and
TotalTechnologyAnnualActivity 2023 to 2027 from the output; CapitalCost, ResidualCapacity, CapacityFactor,
AvailabilityFactor, CapacityToActivityUnit, OperationalLife, every capacity and activity limit of 2024 to 2026 and the
fuels used and produced from the data file. The sum of cost group other (capital less salvage) per year is printed.
Usage: python -I capital_cause.py <data file> <output file> <country> <out.csv> [--min 50] [--other-top N]
       [--model <OSeMOSYS_Model.txt>, default three folders above the data file]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import results_tables as RT  # noqa: E402
import stage4_apply as S4  # noqa: E402
from stage3_results import parse_glpk_output  # noqa: E402
from gates import gmpl  # noqa: E402

data, output, country, out = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
mn = float(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 50.0
top = int(sys.argv[sys.argv.index('--other-top') + 1]) if '--other-top' in sys.argv else 0
VARS = ['DiscountedCapitalInvestment', 'DiscountedSalvageValue', 'NewCapacity', 'TotalCapacityAnnual',
        'TotalTechnologyAnnualActivity', 'CapitalInvestment']
res = parse_glpk_output(output, VARS)
costg = RT.classifier(RT.group_rows(M.ROOT, 'cost_group'), country)
v = {n: defaultdict(float) for n in VARS}
for n in VARS:
    for idx, x in res[n]:
        v[n][(idx[1], int(idx[2]))] += x
other = defaultdict(float)
for (t, y), x in v['DiscountedCapitalInvestment'].items():
    if costg(t) == 'other':
        other[y] += x
for (t, y), x in v['DiscountedSalvageValue'].items():
    if costg(t) == 'other':
        other[y] -= x
print('cost group other, capital less salvage:', {y: round(other[y], 1) for y in (2023, 2024, 2025, 2026, 2027)})
YS = (2025, 2026)
sel = {t for (t, y), x in v['DiscountedCapitalInvestment'].items() if y in YS and x >= mn}
if top:
    oth = sorted({t for (t, y) in v['DiscountedCapitalInvestment'] if costg(t) == 'other'},
                 key=lambda t: -max(v['DiscountedCapitalInvestment'].get((t, y), 0.0) for y in YS))
    sel |= set(oth[:top])
df = S4.DataFile(data)
reg = df.region


MODEL = Path(sys.argv[sys.argv.index('--model') + 1]) if '--model' in sys.argv else data.parents[2] / 'OSeMOSYS_Model.txt'
GM = gmpl.read_data(str(data), gmpl.model_dims(str(MODEL)))


def cell(p, *k):
    key = (reg,) + tuple(str(x) for x in k)
    par = GM.params.get(p)
    return par.get(key) if par is not None else None


def by_tech(p):
    """{technology: {rest of key: value}} of a block."""
    out_ = defaultdict(dict)
    for k, (_, _, x) in df.cells(p).items():
        out_[k[1]][k[2:]] = x
    return out_


cf, iar, oar = by_tech('CapacityFactor'), by_tech('InputActivityRatio'), by_tech('OutputActivityRatio')
LIM = ['TotalAnnualMaxCapacity', 'TotalAnnualMinCapacity', 'TotalAnnualMaxCapacityInvestment',
       'TotalAnnualMinCapacityInvestment', 'TotalTechnologyAnnualActivityLowerLimit',
       'TotalTechnologyAnnualActivityUpperLimit']
rows = []
for t in sorted(sel, key=lambda t: -sum(v['DiscountedCapitalInvestment'].get((t, y), 0.0) for y in YS)):
    r = dict(technology=t, cost_group=costg(t))
    for y in range(2023, 2028):
        r[f'disc_capital_{y}'] = round(v['DiscountedCapitalInvestment'].get((t, y), 0.0), 3)
        r[f'disc_salvage_{y}'] = round(v['DiscountedSalvageValue'].get((t, y), 0.0), 3)
        r[f'capital_investment_{y}'] = round(v['CapitalInvestment'].get((t, y), 0.0), 3)
    for y in range(2023, 2028):
        r[f'new_capacity_{y}'] = round(v['NewCapacity'].get((t, y), 0.0), 6)
    for y in range(2023, 2028):
        r[f'total_capacity_{y}'] = round(v['TotalCapacityAnnual'].get((t, y), 0.0), 6)
    for y in range(2023, 2028):
        r[f'activity_{y}'] = round(v['TotalTechnologyAnnualActivity'].get((t, y), 0.0), 6)
    for y in range(2023, 2028):
        r[f'capital_cost_{y}'] = cell('CapitalCost', t, y)
    for y in range(2023, 2028):
        r[f'residual_capacity_{y}'] = cell('ResidualCapacity', t, y)
    for y in range(2023, 2028):
        vals = [x for k, x in cf.get(t, {}).items() if k[-1] == str(y)]
        r[f'capacity_factor_{y}'] = (min(vals) if vals else df.default('CapacityFactor'))
    for y in range(2023, 2028):
        r[f'availability_factor_{y}'] = cell('AvailabilityFactor', t, y)
    r['capacity_to_activity_unit'] = cell('CapacityToActivityUnit', t)
    r['operational_life'] = cell('OperationalLife', t)
    for p in LIM:
        for y in (2024, 2025, 2026):
            c = df.cells(p)
            key = (reg, t, str(y))
            r[f'{p}_{y}'] = c[key][2] if key in c else ''
    r['fuels_in'] = ' '.join(sorted({k[0] for k in iar.get(t, {})}))
    r['fuels_out'] = ' '.join(sorted({k[0] for k in oar.get(t, {})}))
    rows.append(r)
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
oth25 = sum(r['disc_capital_2025'] - r['disc_salvage_2025'] for r in rows if r['cost_group'] == 'other')
print(len(rows), 'technologies; other rows sum 2025', round(oth25, 1))
for r in rows:
    print(r['technology'], r['cost_group'], r['disc_capital_2025'], r['disc_capital_2026'],
          r['new_capacity_2024'], r['new_capacity_2025'], r['new_capacity_2026'], r['fuels_in'], '->', r['fuels_out'])
