"""Markdown tables for REPORT from the final runs: solved emissions per model, scenario and year (kt CO2e; CR_AFOLU
as the sum of its CO2E_ category labels, with its agriculture and land parts), solve status and objectives, and the
gate counts (baseline and final). Printed to the console; REPORT copies them.
Usage: python -I cr_report_tables.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv
from collections import defaultdict

J = M.JOB
em, part = defaultdict(float), defaultdict(float)
for r in csv.DictReader(open(J / 'emissions_final.csv', encoding='utf-8')):
    k = (r['model'], r['scenario'], int(r['year']))
    em[k] += float(r['kt_CO2e'])
    if r['model'] == 'CR_AFOLU':
        part[k + ('agriculture' if r['emission'] in M.AFOLU_AGRI else 'land',)] += float(r['kt_CO2e'])
print('| model | year | BAU | NDC | LTS |\n|---|---|---|---|---|')
for m in M.MODELS:
    for y in (2024, 2030, 2035, 2040, 2050):
        print(f'| {m} | {y} | ' + ' | '.join(f'{em[(m, s, y)]:,.1f}' for s in ('BAU', 'NDC', 'LTS')) + ' |')
print('\n| CR_AFOLU part | year | BAU | NDC | LTS |\n|---|---|---|---|---|')
for p in ('agriculture', 'land'):
    for y in (2030, 2035, 2050):
        print(f'| {p} | {y} | ' + ' | '.join(f'{part[("CR_AFOLU", s, y, p)]:,.1f}' for s in ('BAU', 'NDC', 'LTS')) + ' |')
st = {(r['model'], r['scenario']): r for r in csv.DictReader(open(J / 'solve_status.csv', encoding='utf-8'))}
print('\n| model | BAU | NDC | LTS |\n|---|---|---|---|')
for m in M.MODELS:
    print(f'| {m} | ' + ' | '.join(f'{st[(m, s)]["status"]} {float(st[(m, s)]["objective"]):,.2f}' for s in ('BAU', 'NDC', 'LTS'))
          + ' |')
