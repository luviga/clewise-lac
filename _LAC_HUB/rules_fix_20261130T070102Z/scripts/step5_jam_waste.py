"""Step 5.2 (D5): JAM_WASTE LTS limits that leave the NDC value (equal to BAU) only from 2036 run on a straight line
from the NDC 2035 value to the model's own LTS 2050 value, held after 2050 (the model ends in 2050).
A row is changed when it is an LTS activity limit of the Waste sheet, equals the NDC row in 2035 and differs from it in
some year after 2035; each year 2036 to 2049 takes v(2035) + (v(2050) - v(2035)) x (y - 2035) / 15, rounded to 4
decimals, the digits the JAM runners keep (the 2050 cell keeps its value). Edits go through wb_edit.Book (Excel lock,
ao_safe_save, value_register.csv) and are listed in jam_waste_cells.csv.
Usage: py -I step5_jam_waste.py [--dry-run]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

from wb_edit import Book

dry = '--dry-run' in sys.argv
STEP = '5 Jamaica waste LTS after 2035 (D5)'
bk = Book('Jamaica/JAM_WASTE', 'B1_Scenario_Config.xlsx')
ws = bk.wb['Waste']
h = bk._hdr(ws)
years = {int(k): v for k, v in h.items() if k.isdigit()}
rows = {}
for r in range(2, ws.max_row + 1):
    sc = ws.cell(r, h['Scenario']).value
    par, st = ws.cell(r, h['Parameter']).value, ws.cell(r, h['Set']).value
    if sc in ('NDC', 'LTS'):
        rows.setdefault((sc, par, st), r)
ndc_tab = {}  # the NDC values of the limits come from the compiled NDC tables (the sheet holds no NDC limit rows)
for par in ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit'):
    with open(M.ROOT / 'Jamaica/JAM_WASTE/B1_Output_Params/NDC' / f'{par}.csv', encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            ndc_tab[(par, r['TECHNOLOGY'], int(float(r['YEAR'])))] = float(r['Value'])
cells = []
for (sc, par, st), rl in rows.items():
    if sc != 'LTS' or 'Limit' not in str(par):
        continue
    ys = [y for y in years if (par, st, y) in ndc_tab]
    if 2035 not in ys or 2050 not in ys:
        continue
    val = {y: ws.cell(rl, years[y]).value for y in ys}
    ndc = {y: ndc_tab[(par, st, y)] for y in ys}
    if not all(isinstance(val[y], (int, float)) for y in ys):
        continue
    if abs(val[2035] - ndc[2035]) > 1e-4 or all(abs(val[y] - ndc[y]) <= 1e-4 for y in ys if y > 2035):
        continue
    v35, v50 = val[2035], val[2050]
    for y in range(2036, 2050):
        new = round(v35 + (v50 - v35) * (y - 2035) / 15, 4)
        if abs(new - val[y]) <= 1e-12:
            continue
        der = (f'straight line from the NDC 2035 value ({v35:.4f}, equal to BAU) to the LTS 2050 value of the model '
               f'({v50:.4f}), rounded to 4 decimals as the runner rounds')
        bk.set('Waste', {'Scenario': 'LTS', 'Parameter': par, 'Set': st}, str(y), val[y], new,
               dict(parameter=par, unit='Mt of waste or wastewater flow (model units)', step=STEP, derivation=der))
        cells.append(dict(model='JAM_WASTE', sheet='Waste', row=rl, parameter=par, set=st, year=y, before=val[y], after=new))
print(len(cells), 'cells', len({(c['parameter'], c['set']) for c in cells}), 'rows')
bk.save(dry)
if not dry:
    with open(M.JOB / 'jam_waste_cells.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['model', 'sheet', 'row', 'parameter', 'set', 'year', 'before', 'after'],
                           lineterminator='\n')
        w.writeheader()
        w.writerows(cells)
