"""gate_counts.csv: the count of every check, class and model at each point of this job's suite runs beside the
reference (the #32 job folder, or the LAC_RUN_FIX3 folder for the b1 point). Usage: python -I gate_counts.py <out.csv>
<point>=<this summary>=<reference summary> ..."""
import csv
import sys


def read(p):
    d = {}
    for r in csv.DictReader(open(p, encoding='utf-8')):
        d[(r['check'], r['class'], r['model'])] = d.get((r['check'], r['class'], r['model']), 0) + int(r['count'])
    return d


rows = []
for arg in sys.argv[2:]:
    point, now, ref = arg.split('=')
    a, b = read(now), read(ref)
    for k in sorted(set(a) | set(b)):
        rows.append(dict(point=point, check=k[0], cls=k[1], model=k[2], reference=b.get(k, 0), now=a.get(k, 0),
                         change=a.get(k, 0) - b.get(k, 0)))
with open(sys.argv[1], 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
for r in rows:
    if r['change'] or r['cls'] == 'FAIL':
        print(r)
print(len(rows), 'rows,', sum(1 for r in rows if r['change']), 'changed')
