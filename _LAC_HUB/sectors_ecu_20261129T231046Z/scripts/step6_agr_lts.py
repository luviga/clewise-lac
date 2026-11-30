"""Step 6, rule 4 for ECU_AGR: LTS equals NDC through 2035 in every value. ECU_AGR's values stay as they are except
what the standing rules require; its workbook LTS rows (SmartGrid, EmissionActivityRatio) differ from NDC from 2027.
Every LTS cell of years after the history end year up to 2035 whose compiled value differs from the NDC compile takes
the NDC value; after 2035 the LTS rows keep their values. Each changed cell is a row of lts_ndc_cells.csv.
Usage: python -I step6_agr_lts.py [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

import openpyxl

import ecu_lib as L
import ecu_xl

DRY = '--dry' in sys.argv
m = 'ECU_AGR'
d = M.ROOT / 'Ecuador' / m
ndc = {}
for (p, key), v in L.read_folder(d / 'B1_Output_Params' / 'NDC').items():
    ndc.setdefault((p, L.year_of((p, key))), []).append((dict(key), v))
wb = openpyxl.load_workbook(d / 'B1_Scenario_Config.xlsx')
ws = wb['SmartGrid']
h = {c.value: c.column for c in ws[1] if c.value is not None}
ycols = {v: c for v, c in h.items() if isinstance(v, int)}
rows = []
for r in range(2, ws.max_row + 1):
    if ws.cell(r, h['Scenario']).value != 'LTS':
        continue
    p = ws.cell(r, h['Parameter']).value
    ident = [('TECHNOLOGY', str(ws.cell(r, h['Tech_Set']).value))]
    if ws.cell(r, h['Emission_Set']).value:
        ident.append(('EMISSION', str(ws.cell(r, h['Emission_Set']).value)))
    for y, c in sorted(ycols.items()):
        if y <= L.HISTORY_END or y > 2035:
            continue
        vals = sorted({v for dk, v in ndc.get((p, y), []) if all(dk.get(a) == b for a, b in ident)})
        cell = ws.cell(r, c)
        if len(vals) != 1:
            rows.append([m, 'SmartGrid', cell.coordinate, p, ';'.join(f'{a}={b}' for a, b in ident), y, cell.value, '',
                         f'{len(vals)} NDC values; cell left'])
            continue
        if cell.value is None or not L.same(round(float(cell.value), 4), float(vals[0])):
            rows.append([m, 'SmartGrid', cell.coordinate, p, ';'.join(f'{a}={b}' for a, b in ident), y, cell.value,
                         vals[0], 'set to the NDC value (LTS equals NDC through 2035)'])
            cell.value = vals[0]
if not DRY:
    ecu_xl.save(wb, d / 'B1_Scenario_Config.xlsx')
with open(M.JOB / 'lts_ndc_cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'sheet', 'cell', 'parameter', 'key', 'year', 'before', 'after', 'action'])
    w.writerows(rows)
print(len(rows), 'cells', sum(1 for x in rows if x[-1].startswith('set')), 'set')
