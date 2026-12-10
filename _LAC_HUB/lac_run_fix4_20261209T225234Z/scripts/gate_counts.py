"""gate_counts.csv: per point, check, class, kind of file (base scenarios or Stage 4 files) and model, the count of
findings of the reviewed baseline (the 'now' column of the LAC_STAGE4_PACE gate_counts.csv, the suite at the
head of the reviewed Stage 4 clone) against this run, with the change. Only the models of this run are compared.
Each call adds or replaces the rows of the points it reads.
Usage: python -I gate_counts.py <point label> <gates folder> [<point label> <gates folder> ...]
       labels: b1, final, results (final: the gates folder of --point final --stage4)"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter
from pathlib import Path

REF = M.ROOT / '_LAC_HUB' / 'stage4_pace_20261203T024705Z' / 'gate_counts.csv'
BASE = {'BAU', 'NDC', 'LTS', ''}
MODELS = []
for r in csv.DictReader(open(M.ROOT / 'config' / 'gates' / 'models.csv', encoding='utf-8')):
    if r['kind'] in ('energy', 'transport') and r['model'] not in MODELS:
        MODELS.append(r['model'])
OUT = M.JOB / 'gate_counts.csv'
FIELDS = ['point', 'check', 'cls', 'files', 'model', 'reference', 'now', 'change']


def counts(label, folder):
    c = Counter()
    for r in csv.DictReader(open(Path(folder) / 'gate_results.csv', encoding='utf-8')):
        kind = 'base' if r['scenario'] in BASE else 'stage4'
        c[(label, r['check'], r['class'], kind, r['model'])] += 1
    return c


ref = Counter()
for r in csv.DictReader(open(REF, encoding='utf-8')):
    if r['model'] in MODELS or r['model'] == '':
        ref[(r['point'], r['check'], r['cls'], r['files'], r['model'])] += int(r['now'])
pairs = list(zip(sys.argv[1::2], sys.argv[2::2]))
now = Counter()
for label, folder in pairs:
    now += counts(label, folder)
labels = {p for p, _ in pairs}
old = [r for r in csv.DictReader(open(OUT, encoding='utf-8'))] if OUT.exists() else []
rows = [r for r in old if r['point'] not in labels]
for k in sorted(set(k for k in ref if k[0] in labels) | set(now)):
    rows.append(dict(zip(FIELDS, list(k) + [ref.get(k, 0), now.get(k, 0), now.get(k, 0) - ref.get(k, 0)])))
with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
for label in sorted(labels):
    sel = [r for r in rows if r['point'] == label]
    for cls in ('FAIL', 'WARN'):
        print(label, cls, 'reference', sum(int(r['reference']) for r in sel if r['cls'] == cls),
              'now', sum(int(r['now']) for r in sel if r['cls'] == cls))
    print(label, 'rows that moved', sum(1 for r in sel if int(r['change']) != 0))
