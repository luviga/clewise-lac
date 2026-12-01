"""Compare a dry run of dr_scale2.py (work/dry_<model>.csv) with the head workbook snapshot: how many cells the factor
1 run would change, by rule and scenario, and whether the value at factor 1 equals the before column of the wave 1
scaling_cells.csv (old_NDC_value) for rule 1c cells. Usage: python -I dry_compare.py <model> <head snapshot csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter

name, snapf = sys.argv[1], sys.argv[2]
snap = {(r['sheet'], r['cell']): r for r in csv.DictReader(open(snapf, encoding='utf-8'))}
wave = {}
for src in (M.ROOT / '_LAC_HUB' / 'sectors_dr_20261129T231051Z' / 'scaling_cells.csv',):
    for r in csv.DictReader(open(src, encoding='utf-8')):
        if r['model'] == name and r['rule'] == 'rule 1c':
            wave[(r['sheet'], r['cell'])] = r
c = Counter()
mism = []
for r in csv.DictReader(open(M.JOB / 'work' / f'dry_{name}.csv', encoding='utf-8')):
    s = snap.get((r['sheet'], r['cell']))
    try:
        hv = float(s['value'])
    except (TypeError, ValueError):
        hv = None
    nv = float(r['new_value'])
    changed = hv is None or abs(hv - nv) > 1e-9 * max(1.0, abs(nv))
    c[(r['rule'], r['scenario'], 'changes' if changed else 'same')] += 1
    w = wave.get((r['sheet'], r['cell']))
    if r['rule'] == 'rule 1c' and w is not None and abs(float(w['old_NDC_value']) - nv) > 1e-9 * max(1.0, abs(nv)):
        mism.append((r['sheet'], r['cell'], r['scenario'], r['parameter'], r['set'], r['year'], w['old_NDC_value'], nv))
for k, n in sorted(c.items()):
    print(k, n)
print('rule 1c cells whose factor 1 value differs from the wave 1 before column:', len(mism))
for m in mism[:10]:
    print('  ', m)
