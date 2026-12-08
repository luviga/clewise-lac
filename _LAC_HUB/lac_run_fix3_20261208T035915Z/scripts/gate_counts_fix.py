"""gate_counts.csv: per point, check and class, the count of findings of LAC_RUN (its gate folders) and of this run,
with the change. Points: b1, final (base scenarios), final --stage4, results. Usage: python -I gate_counts_fix.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
from collections import Counter

JOB, ROOT = M.JOB, M.ROOT
PREV = ROOT / '_LAC_HUB' / 'lac_run_20261206T022530Z'
POINTS = [('b1', 'gates_b1'), ('final', 'gates_final_stage3'), ('final --stage4', 'gates_final_stage4'),
          ('results', 'gates_results')]


def count(folder):
    f = folder / 'gate_results.csv'
    if not f.exists():
        return None
    return Counter((r['check'], r['class']) for r in csv.DictReader(open(f, encoding='utf-8')))


rows = []
for label, name in POINTS:
    a, b = count(PREV / name), count(JOB / name)
    keys = sorted(set(a or {}) | set(b or {}))
    for k in keys:
        x = a.get(k, 0) if a is not None else ''
        y = b.get(k, 0) if b is not None else ''
        rows.append(dict(point=label, check=k[0], cls=k[1], lac_run=x, now=y,
                         change=(y - x) if (a is not None and b is not None) else ''))
    for c in ('FAIL', 'WARN'):
        rows.append(dict(point=label, check='all', cls=c, lac_run=sum(v for k, v in (a or {}).items() if k[1] == c)
                         if a is not None else '', now=sum(v for k, v in (b or {}).items() if k[1] == c)
                         if b is not None else '', change=''))
with open(JOB / 'gate_counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['point', 'check', 'cls', 'lac_run', 'now', 'change'], lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
for r in rows:
    if r['check'] == 'all':
        print(r)
