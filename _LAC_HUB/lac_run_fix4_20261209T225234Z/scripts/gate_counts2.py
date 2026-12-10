"""gate_counts.csv of LAC_RUN_FIX2: per point, check and class, the count of findings of LAC_RUN_FIX (its gate folders)
against this run, with the change. Points: b1, final (base scenarios), final --stage4, results.
Usage: python -I gate_counts2.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv  # noqa: E402
from collections import Counter  # noqa: E402

REF = M.ROOT / '_LAC_HUB' / 'lac_run_fix_20261207T045249Z'
POINTS = [('b1', 'gates_b1'), ('final', 'gates_final_stage3'), ('final --stage4', 'gates_final_stage4'),
          ('results', 'gates_results')]


def counts(folder):
    p = folder / 'gate_results.csv'
    if not p.exists():
        return None
    return Counter((r['check'], r['class']) for r in csv.DictReader(open(p, encoding='utf-8')))


rows = []
for label, sub in POINTS:
    ref, now = counts(REF / sub), counts(M.JOB / sub)
    if now is None:
        continue
    ref = ref or Counter()
    for k in sorted(set(ref) | set(now)):
        rows.append(dict(point=label, check=k[0], cls=k[1], lac_run_fix=ref.get(k, 0), now=now.get(k, 0),
                         change=now.get(k, 0) - ref.get(k, 0)))
with open(M.JOB / 'gate_counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['point', 'check', 'cls', 'lac_run_fix', 'now', 'change'], lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
for label, _ in POINTS:
    for cls in ('FAIL', 'WARN'):
        sel = [r for r in rows if r['point'] == label and r['cls'] == cls]
        if sel:
            print(label, cls, 'LAC_RUN_FIX', sum(r['lac_run_fix'] for r in sel), 'now', sum(r['now'] for r in sel))
