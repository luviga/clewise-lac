"""Step 1.2: work/factor1_rerun.csv, the scaling scripts of the original job rerun at factor 1 (fx_scale.py; dry for
every model and mode except CR_IPPU lts, which was written), compared cell by cell with the workbook as it stands
now: cells planned, cells equal, cells that hold a formula (a factor-1 write would replace it by its 4-decimal number),
cells whose number differs (4-decimal rounding of an unrounded number), largest difference.
Usage: python -I fx_rerun_summary.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv

import openpyxl

out = []
for m in M.MODELS:
    wb = openpyxl.load_workbook(M.ROOT / M.MODELS[m][0] / 'B1_Scenario_Config.xlsx')
    for mode in ('ndc', 'lts'):
        n = eq = form = rnd = 0
        mx = 0.0
        for r in csv.DictReader(open(M.JOB / 'work' / f'fx_scaled_{m}_{mode}.csv', encoding='utf-8')):
            n += 1
            v = wb[r['sheet']][r['cell']].value
            if isinstance(v, str) and v.startswith('='):
                form += 1
                continue
            d = abs(float(v) - float(r['new_value']))
            if d < 1e-9:
                eq += 1
            else:
                rnd += 1
                mx = max(mx, d)
        out.append([m, mode, n, eq, form, rnd, f'{mx:.6g}'])
with open(M.JOB / 'work' / 'factor1_rerun.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'mode', 'cells_planned', 'equal_to_workbook', 'formula_in_workbook', 'number_differs',
                'largest_difference'])
    w.writerows(out)
for r in out:
    print(r)
