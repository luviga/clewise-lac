"""gate_counts.csv: per point (final, final --stage4, results), check, class and model, the count of findings of
LAC_RUN_FIX3 (its gate folders in its job folder) and of this run, with the change.
Usage: python -I gate_counts4.py <LAC_RUN_FIX3 job folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter
from pathlib import Path

fix3 = Path(sys.argv[1])
POINTS = [('final', 'gates_final_stage3'), ('final --stage4', 'gates_final_stage4'), ('results', 'gates_results')]


def counts(folder):
    f = folder / 'gate_results.csv'
    c = Counter()
    if f.exists():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            c[(r['check'], r['class'], r['model'])] += 1
    return c


rows = []
for label, sub in POINTS:
    a, b = counts(fix3 / sub), counts(M.JOB / sub)
    for k in sorted(set(a) | set(b)):
        rows.append(dict(point=label, check=k[0], cls=k[1], model=k[2], fix3=a.get(k, 0), now=b.get(k, 0),
                         change=b.get(k, 0) - a.get(k, 0)))
    for cls in ('FAIL', 'WARN'):
        print(label, cls, 'fix3', sum(v for k, v in a.items() if k[1] == cls), 'now',
              sum(v for k, v in b.items() if k[1] == cls))
with open(M.JOB / 'gate_counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['point', 'check', 'cls', 'model', 'fix3', 'now', 'change'], lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('gate_counts.csv', len(rows))
