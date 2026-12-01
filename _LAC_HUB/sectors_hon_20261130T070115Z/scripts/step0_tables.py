"""Step 0 and final tables: sector_baseline.csv (status and objective of every baseline scenario, each data file solved
on its own, beside LAC_ALIGN's sector_baseline.csv) and emissions_<name>.csv (solved CO2e per model, scenario, group
of rule 1b and year: agriculture and land of HON_AFOLU, CO2e_IPPU, CO2e_WASTE; every year 2018 to 2050).
Usage: python -I step0_tables.py <status csv> <emissions csv> <name> [--baseline]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

import hon_lib as L
import hon_scale as SC

st_f, em_f, name = sys.argv[1], sys.argv[2], sys.argv[3]
em = defaultdict(list)
for r in csv.DictReader(open(em_f, encoding='utf-8')):
    em[(r['model'], r['scenario'])].append((r['emission'], int(r['year']), float(r['value'])))
rows = []
for (m, s), rr in sorted(em.items()):
    for (mm, g), labels in SC.LABELS.items():
        if mm != m:
            continue
        unit = 'Mt CO2e' if m == 'HON_AFOLU' else 'kt CO2e'
        for y in range(2018, 2051):
            rows.append([m, s, g, '+'.join(labels), y, round(SC.label_value(rr, labels, y), 6), unit])
L.write_csv(M.JOB / f'emissions_{name}.csv', ['model', 'scenario', 'group', 'labels', 'year', 'value', 'unit'], rows)
if '--baseline' in sys.argv:
    align = {}
    for r in csv.DictReader(open(M.ROOT / '_LAC_HUB' / 'align_20261124T021708Z' / 'sector_baseline.csv',
                                 encoding='utf-8')):
        vals = list(r.values())
        align[(vals[0], vals[1])] = (vals[2], vals[3])
    out = []
    for r in csv.DictReader(open(st_f, encoding='utf-8')):
        a = align.get((L.MODELS[r['model']], r['scenario']), ('', ''))
        out.append([r['model'], r['scenario'], r['status'], r['objective'], r['seconds'], a[0], a[1]])
    L.write_csv(M.JOB / 'sector_baseline.csv', ['model', 'scenario', 'status', 'objective', 'seconds',
                                                'align_status', 'align_objective'], out)
print(len(rows), 'emission rows')
