"""Step 6: write the LTS scaling of one model into its scenario workbook. The factor comes from
work/scale_<model>_LTS.json (ecu_scale.py); every compiled value it moves (ecu_scale.scaled_values on the compiled BAU
and unscaled LTS tables) is written into the LTS row of the policy sheet that sets it, year columns after 2035.
Writes scaling_cells.csv rows (workbook, sheet, cell, BAU value, old LTS value, factor of the year, new value) and
scaling_keys.csv rows (model, parameter, key, year) for the compile comparison; a moved value with no workbook row is
reported and the script stops before saving.
Usage: python -I step6_write.py <model> [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import sys

import openpyxl

import ecu_lib as L
import ecu_scale as SC
import ecu_xl

m = sys.argv[1]
DRY = '--dry' in sys.argv
SET_COL = {'t': 'TECHNOLOGY', 'f': 'FUEL', 'e': 'EMISSION'}
res = json.load(open(M.JOB / 'work' / f'scale_{m}_LTS.json', encoding='utf-8'))
F, Y0, Y1 = res['factor'], res['from_year'], res['target_year']
d = M.ROOT / 'Ecuador' / m
bau = L.read_folder(d / 'B1_Output_Params' / 'BAU')
pol = L.read_folder(d / 'B1_Output_Params' / 'LTS')
ch, notes = SC.scaled_values(bau, pol, F, Y0, Y1)
todo = {k: v for k, v in ch.items() if not L.same(v, pol.get(k))}


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def ident(ws, h, r):
    g = lambda n: ws.cell(r, h[n]).value if n in h else None  # noqa: E731
    out = []
    if 'Tech_Set' in h:
        out.append(('TECHNOLOGY', str(g('Tech_Set'))))
        if g('Emission_Set'):
            out.append(('EMISSION', str(g('Emission_Set'))))
    else:
        out.append((SET_COL[str(g('Set_Index')).strip()], str(g('Set'))))
        if 'Set2' in h and g('Set2'):
            out.append((SET_COL[str(g('Set_Index2')).strip()], str(g('Set2'))))
    return g('Parameter'), out


wb = openpyxl.load_workbook(d / 'B1_Scenario_Config.xlsx')
cells, keys, used = [], [], set()
for ws in wb.worksheets:
    h = headers(ws)
    if 'Scenario' not in h or 'Parameter' not in h:
        continue
    ycols = {v: c for v, c in h.items() if isinstance(v, int)}
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, h['Scenario']).value != 'LTS':
            continue
        p, idn = ident(ws, h, r)
        for k, v in todo.items():
            if k[0] != p:
                continue
            dk = dict(k[1])
            if not all(dk.get(c) == x for c, x in idn):
                continue
            y = L.year_of(k)
            c = ws.cell(r, ycols[y])
            cells.append([m, 'B1_Scenario_Config.xlsx', ws.title, c.coordinate, p, L.key_text(k), y, bau.get(k),
                          c.value, round(SC.factor(y, F, Y0, Y1), 6), round(v, 6), notes.get(k, '')])
            keys.append([m, p, L.key_text(k), y])
            c.value = round(v, 6)
            used.add(k)
missing = [k for k in todo if k not in used]
print(m, 'factor', F, 'values moved', len(todo), 'cells written', len(cells), 'without a workbook row', len(missing))
for k in missing[:10]:
    print('  no row:', k[0], L.key_text(k), L.year_of(k))
if missing:
    sys.exit(1)
if not DRY:
    ecu_xl.save(wb, d / 'B1_Scenario_Config.xlsx')
for name, head, data in (('scaling_cells.csv', ['model', 'workbook', 'sheet', 'cell', 'parameter', 'key', 'year',
                                                 'bau_value', 'old_lts_value', 'factor', 'new_value', 'bound'], cells),
                         ('scaling_keys.csv', ['model', 'parameter', 'key', 'year'], keys)):
    f = M.JOB / name
    old = [r for r in csv.reader(open(f, encoding='utf-8'))][1:] if f.exists() else []
    old = [r for r in old if r[0] != m]
    with open(f, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(head)
        w.writerows(old + data)
