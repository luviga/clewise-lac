"""Step 0 tables: sector_baseline.csv (status and objective of every scenario of the baseline compile, each data file
solved on its own, beside LAC_ALIGN's sector_baseline.csv where it has the scenario) and emissions_baseline.csv (solved
emissions per model, scenario, CO2e label and year). Labels written: the CO2e labels of each model (ECU_USCUSS
CO2e_CUT, ECU_WASTE CO2e_WASTE, ECU_IPPU CO2e_CEM, CO2e_IPPU and CO2e_HFC, ECU_AGR its CO2e_ category labels; the
models have no other single CO2e label). Gas labels (CH4_, N2O_) and externality labels are not written.
Usage: python -I step0_tables.py <status.csv> <emissions.csv> <out prefix: sector|final>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

st_f, em_f, kind = sys.argv[1], sys.argv[2], sys.argv[3]
align = {}
for r in csv.DictReader(open(M.ROOT / '_LAC_HUB' / 'align_20261124T021708Z' / 'sector_baseline.csv', encoding='utf-8')):
    if r['model'].startswith('Ecuador/'):
        align[(r['model'].split('/')[1], r['scenario'])] = (r['status'], r['objective'])
rows = []
for r in csv.DictReader(open(st_f, encoding='utf-8')):
    a = align.get((r['model'], r['scenario']), ('', ''))
    same = '' if not a[1] else ('yes' if abs(float(a[1]) - float(r['objective'] or 'nan')) <= 1e-6 * abs(float(a[1])) else 'no')
    rows.append([r['model'], r['scenario'], r['status'], r['objective'], a[0], a[1], same])
name = 'sector_baseline.csv' if kind == 'sector' else 'solve_status.csv'
with open(M.JOB / name, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'scenario', 'status', 'objective', 'align_status', 'align_objective', 'same_objective'])
    w.writerows(rows)
er = [r for r in csv.DictReader(open(em_f, encoding='utf-8')) if r['emission'].startswith('CO2e')]
name = 'emissions_baseline.csv' if kind == 'sector' else 'emissions_final.csv'
with open(M.JOB / name, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'scenario', 'emission', 'year', 'value_model_unit'])
    for r in sorted(er, key=lambda r: (r['model'], r['scenario'], r['emission'], int(r['year']))):
        w.writerow([r['model'], r['scenario'], r['emission'], r['year'], r['value']])
print(len(rows), 'scenarios,', len(er), 'emission rows')
