"""Tables for the REPORT of this job, from runs/head (the original job's final run, copied) and runs/<tag>:
emissions_final.csv   solved emissions of every CO2e label (kt CO2e) of the run <tag>, every year;
solve_status.csv      status and objective of the nine solves of <tag>;
work/em_report.md     markdown table of every CO2e label, BAU, NDC and LTS, 2030, 2035, 2040 and 2050, head and now.
Usage: python -I fx_report_tables.py <tag>"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv
import shutil
import sys

tag = sys.argv[1]
J = M.JOB


def load(t):
    d = {}
    for r in csv.DictReader(open(J / 'runs' / t / 'emissions.csv', encoding='utf-8')):
        if 'CO2E' in r['emission'].upper():
            d[(r['model'], r['scenario'], r['emission'], int(r['year']))] = float(r['value']) * M.KT_PER_UNIT[r['model']]
    return d


H, N = load('head'), load(tag)
with open(J / 'emissions_final.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'scenario', 'emission', 'year', 'kt_CO2e'])
    for k in sorted(N):
        w.writerow([*k, round(N[k], 3)])
shutil.copy2(J / 'runs' / tag / 'solve_status.csv', J / 'solve_status.csv')
labels = sorted({(m, e) for (m, s, e, y) in N})
lines = ['| model | label | year | BAU head | BAU now | NDC head | NDC now | LTS head | LTS now |', '|---|---|---|---|---|---|---|---|---|']
for m, e in labels:
    for y in (2030, 2035, 2040, 2050):
        v = [H.get((m, s, e, y)) for s in ('BAU',)] + [N.get((m, 'BAU', e, y))]
        v += [H.get((m, 'NDC', e, y)), N.get((m, 'NDC', e, y)), H.get((m, 'LTS', e, y)), N.get((m, 'LTS', e, y))]
        lines.append(f'| {m} | {e} | {y} | ' + ' | '.join(f'{x:,.1f}' if x is not None else '' for x in v) + ' |')
(J / 'work' / 'em_report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
diff = [(k, H.get(k), N[k]) for k in N if H.get(k) is None or abs(N[k] - H[k]) > 1e-6 * max(1, abs(H[k]))]
print(len(N), 'values;', len(diff), 'differ from the head')
from collections import Counter  # noqa: E402
print(Counter((k[0], k[1], k[2]) for k, a, b in diff).most_common(30))
