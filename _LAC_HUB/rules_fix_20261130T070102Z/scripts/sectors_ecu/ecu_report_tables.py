"""Markdown tables for the REPORT, from the job's result files: solve status and objectives (baseline and final),
CO2e emissions of each model in 2024, 2030, 2035 and 2050 (final BAU, NDC, LTS), targets check, gate counts and WARN
groups. Usage: python -I ecu_report_tables.py <final gate_results.csv>  (writes work/report_tables.md)"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter, defaultdict

J = M.JOB
out = []


def table(head, rows):
    out.append('| ' + ' | '.join(head) + ' |')
    out.append('|' + '---|' * len(head))
    for r in rows:
        out.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    out.append('')


base = list(csv.DictReader(open(J / 'sector_baseline.csv', encoding='utf-8')))
fin = list(csv.DictReader(open(J / 'solve_status.csv', encoding='utf-8')))
out += ['### Solve status and objective', '']
table(['model', 'run', 'scenario', 'status', 'objective'],
      [[r['model'], 'baseline', r['scenario'], r['status'], r['objective']] for r in base] +
      [[r['model'], 'final', r['scenario'], r['status'], r['objective']] for r in fin])
em = defaultdict(dict)
for r in csv.DictReader(open(J / 'emissions_final.csv', encoding='utf-8')):
    if int(r['year']) in (2024, 2030, 2035, 2050):
        em[(r['model'], r['emission'], int(r['year']))][r['scenario']] = float(r['value_model_unit'])
out += ['### Solved CO2e emissions, final (ECU_IPPU and ECU_WASTE in Mt CO2e, ECU_USCUSS and ECU_AGR in kt CO2e)', '']
rows = []
for (m, e, y), v in sorted(em.items()):
    if all(abs(v.get(s, 0)) < 1e-9 for s in ('BAU', 'NDC', 'LTS')):
        continue
    rows.append([m, e, y] + [f"{v.get(s, float('nan')):.4g}" for s in ('BAU', 'NDC', 'LTS')])
table(['model', 'label', 'year', 'BAU', 'NDC', 'LTS'], rows)
out += ['### Published figures and solved values', '']
tc = list(csv.DictReader(open(J / 'sector_targets_check.csv', encoding='utf-8')))
table(list(tc[0].keys()), [list(r.values()) for r in tc])
gc = list(csv.DictReader(open(J / 'gate_counts.csv', encoding='utf-8')))
out += ['### Check suite at b1', '']
table(['run', 'model', 'check', 'class', 'count'], [[r['run'], r['model'], r['check'], r['class'], r['count']] for r in gc])
wg, ex = Counter(), {}
for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')):
    if r['class'] == 'WARN':
        k = (r['check'], r['model'])
        wg[k] += 1
        ex.setdefault(k, r.get('message', '')[:140])
out += ['### WARN groups, final', '']
table(['check', 'model', 'count', 'example message'], [[c, m, n, ex[(c, m)].replace('|', '/')] for (c, m), n in sorted(wg.items())])
with open(J / 'work' / 'report_tables.md', 'w', encoding='utf-8', newline='\n') as fh:
    fh.write('\n'.join(out))
print('written')
