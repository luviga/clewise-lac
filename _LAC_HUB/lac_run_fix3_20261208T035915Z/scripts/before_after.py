"""before_after.csv: before_values.csv and after_values.csv side by side, with the difference (after minus before) of
energy emissions, renewable share and discounted cost. Usage: python -I before_after.py <job folder>"""
import csv
import sys
from pathlib import Path

job = Path(sys.argv[1])
b = {(r['model'], r['scenario'], r['year']): r for r in csv.DictReader(open(job / 'before_values.csv', encoding='utf-8'))}
a = {(r['model'], r['scenario'], r['year']): r for r in csv.DictReader(open(job / 'after_values.csv', encoding='utf-8'))}
cols = ['energy_emissions_kt', 'renewable_share', 'total_discounted_cost_musd']


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


rows = []
for k in sorted(set(a) | set(b), key=lambda k: (k[0], k[1], int(k[2]))):
    rb, ra = b.get(k, {}), a.get(k, {})
    r = dict(model=k[0], scenario=k[1], year=k[2], status_before=rb.get('status', 'not run'),
             status_after=ra.get('status', 'not run'))
    for c in cols:
        x, y = f(rb.get(c)), f(ra.get(c))
        r[c + '_before'] = '' if x is None else x
        r[c + '_after'] = '' if y is None else y
        r[c + '_difference'] = '' if (x is None or y is None) else round(y - x, 6)
    rows.append(r)
with open(job / 'before_after.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('before_after.csv', len(rows))
