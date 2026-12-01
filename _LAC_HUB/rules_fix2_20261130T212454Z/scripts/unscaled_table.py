"""Step 5.2: unscaled_cells.csv, every workbook cell step 5 changed (model, sheet or table, cell, scenario, parameter,
set, key, year, value at the head, value now, factor at the head, rule). Cells come from the difference between the
head workbook snapshot and the working workbook (wb_snapshot.py), so nothing is listed that the workbook does not show.
The factor at the head: RD_AFOLU 0.4947 and RD_WASTE 1.0020 (NDC, and LTS through 2035 and as the start of its lines);
Ecuador the factor of the year of the LTS line (1 in 2035 to the 2050 factor). The rule names the script that wrote it.
Usage: python -I unscaled_table.py <head snapshot dir> <now snapshot dir>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import subprocess
import sys
from pathlib import Path

hd, nd = Path(sys.argv[1]), Path(sys.argv[2])
S = M.JOB / 'scripts'
FAC = {'RD_AFOLU': '0.4947', 'RD_WASTE': '1.0020'}
ecu = {}
for m in ('ECU_IPPU', 'ECU_USCUSS', 'ECU_WASTE'):
    f = M.JOB / 'work' / f'ecu_unscaled_{m}.csv'
    if f.exists():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            ecu[(m, r['sheet'], r['cell'])] = r['factor_of_year_at_head']
rule = {}
for m, files in (('RD_AFOLU', [('run_RD_AFOLU_1c.csv', 'dr_scale2.py factor 1'),
                               ('run_RD_AFOLU_lts.csv', 'dr_scale2.py --lts (NDC pace after 2035)')]),
                 ('RD_WASTE', [('run_RD_WASTE_1c.csv', 'dr_scale2.py factor 1'),
                               ('run_RD_WASTE_lts.csv', 'dr_scale2.py --lts and dr_waste_lts2.py (shares after 2035)')])):
    for fn, why in files:
        f = M.JOB / 'work' / fn
        if f.exists():
            for r in csv.DictReader(open(f, encoding='utf-8')):
                rule[(m, r['sheet'], r['cell'])] = why
f = M.JOB / 'work' / 'step6_RD_AFOLU_equal_fix55.csv'
if f.exists():
    for r in csv.DictReader(open(f, encoding='utf-8')):
        rule[('RD_AFOLU', r['sheet'], r['cell'])] = ('step 5.5 fix: chain whose LTS lines no longer balance takes the '
                                                    'NDC value after 2035 (step6_lts.py --equal --items)')
rows = []
for m in ('RD_AFOLU', 'RD_IPPU', 'RD_WASTE', 'ECU_AGR', 'ECU_IPPU', 'ECU_USCUSS', 'ECU_WASTE', 'JAM_AFOLU', 'JAM_WASTE'):
    if not (nd / f'{m}.csv').exists():
        continue
    out = M.GATES_TMP / f'diff_unscale_{m}.csv'
    subprocess.run([sys.executable, '-I', str(S / 'wb_snapshot.py'), 'diff', str(hd / f'{m}.csv'), str(nd / f'{m}.csv'),
                    str(out), m], check=True, capture_output=True)
    for r in csv.DictReader(open(out, encoding='utf-8')):
        k = (m, r['sheet'], r['cell'])
        fac = FAC.get(m) or ecu.get(k, '')
        why = rule.get(k) or ('ecu_unscale.py: value before the factor' if k in ecu else
                              'rd_measures2.py: exact measure, routes rebuilt from their parents' if m == 'RD_WASTE' else '')
        rows.append([m, r['sheet'], r['cell'], r['scenario'], r['parameter'], r['set'].strip(), r['set2'], r['year'],
                     r['before'], r['after'], fac, why])
with open(M.JOB / 'unscaled_cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'sheet', 'cell', 'scenario', 'parameter', 'set', 'set2', 'year', 'value_head', 'value_now',
                'factor_head', 'rule'])
    w.writerows(rows)
from collections import Counter  # noqa: E402
print(len(rows), 'cells', dict(Counter(r[0] for r in rows)))
