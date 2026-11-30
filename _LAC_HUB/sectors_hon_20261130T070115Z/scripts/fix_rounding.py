"""A formula cell written as its stored result can sit on the 4-decimal rounding edge of the runner (Excel stores 15
significant digits): 0.47975 rounded to 0.4798 where the formula gave 0.4797. For each key of
compile_diff_unexplained.csv of this kind (NDC, a value 0.0001 away from the baseline compile), the NDC cell of the
workbook takes the baseline compiled value. Writes work/rounding_cells.csv. Usage: python -I fix_rounding.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

import openpyxl

import hon_lib as L
import hon_xl

todo = [r for r in csv.DictReader(open(M.JOB / 'compile_diff_unexplained.csv', encoding='utf-8'))
        if r['scenario'] in ('NDC', 'LTS') and abs(float(r['new_value']) - float(r['baseline_value'])) < 1.5e-4]
out = []
for m in sorted({r['model'] for r in todo}):
    f = L.mdir(M.ROOT, m) / 'B1_Scenario_Config.xlsx'
    wb = openpyxl.load_workbook(f)
    for r in [x for x in todo if x['model'] == m]:
        tech = dict(p.split('=') for p in r['key'].split(';'))['TECHNOLOGY']
        for ws in wb.worksheets:
            h = {c.value: c.column for c in ws[1] if c.value is not None}
            if 'Tech_Set' not in h or int(r['year']) not in h:
                continue
            for i in range(2, ws.max_row + 1):
                if ws.cell(i, h['Scenario']).value == r['scenario'] and ws.cell(i, h['Parameter']).value == \
                        r['parameter'] and str(ws.cell(i, h['Tech_Set']).value) == tech:
                    c = ws.cell(i, h[int(r['year'])])
                    out.append([m, ws.title, c.coordinate, r['scenario'], r['parameter'], tech, r['year'], c.value,
                                float(r['baseline_value'])])
                    c.value = float(r['baseline_value'])
    hon_xl.save(wb, f)
L.write_csv(M.JOB / 'work' / 'rounding_cells.csv', ['model', 'sheet', 'cell', 'scenario', 'parameter', 'technology',
                                                    'year', 'before', 'after'], out)
for r in out:
    print(r)
