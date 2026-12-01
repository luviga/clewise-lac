"""Step 5: write the rule 1c scaling of one model into its scenario workbook. The factors per group come from the
command line (found by hon_scale.py); every compiled value they move (hon_scale.scaled_values on the compiled BAU and
unscaled NDC tables) is written into the NDC row of the policy sheet that sets it (years 2025 to 2050) and into the
LTS row (years 2025 to 2035, where LTS equals NDC; after 2035 step 6 writes LTS).
Before writing, every formula cell of a year after 2024 in the NDC and LTS rows of the sheets written is replaced by
its stored result, so no formula follows a scaled cell (formulas up to 2024 stay). Written values are rounded to the
4 decimals the runners use.
Writes scaling_cells.csv rows (model, workbook, sheet, cell, scenario, parameter, key, year, BAU value, old NDC value,
factor of the year, new value, bound) and work/scaling_keys.csv rows; a moved value with no workbook row stops the
script before saving.
Usage: python -I step5_write.py <model> <group:f30:f35> [...] [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

import openpyxl

import hon_lib as L
import hon_scale as SC
import hon_xl

m = sys.argv[1]
DRY = '--dry' in sys.argv
fx = {}
for a in sys.argv[2:]:
    if a.startswith('--'):
        continue
    g, x30, x35 = a.split(':')
    fx[g] = (float(x30), float(x35))
SET_COL = {'t': 'TECHNOLOGY', 'f': 'FUEL', 'e': 'EMISSION'}
md = SC.Model(m)
ch, notes = md.changes(fx)
todo = {k: v for k, v in ch.items() if not L.same(round(v, 4), md.pol.get(k)) and L.year_of(k) > SC.HIST}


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
        si = str(g('Set_Index')).strip()
        if si not in SET_COL:
            return g('Parameter'), None
        out.append((SET_COL[si], str(g('Set'))))
        if 'Set2' in h and g('Set2'):
            out.append((SET_COL[str(g('Set_Index2')).strip()], str(g('Set2'))))
    return g('Parameter'), out


f = L.mdir(M.ROOT, m) / 'B1_Scenario_Config.xlsx'
wb = openpyxl.load_workbook(f)
wv = openpyxl.load_workbook(f, data_only=True)
by_par = {}
for k, v in todo.items():
    by_par.setdefault(k[0], []).append((k, v))
cells, keys, used, frozen = [], [], set(), 0
for ws in wb.worksheets:
    h = headers(ws)
    if 'Scenario' not in h or 'Parameter' not in h or 'Method' not in h:
        continue
    ycols = {v: c for v, c in h.items() if isinstance(v, int)}
    rows = []
    for r in range(2, ws.max_row + 1):
        sc = ws.cell(r, h['Scenario']).value
        if sc not in ('NDC', 'LTS') or 'Multiplier' in str(ws.cell(r, h['Method']).value or ''):
            continue
        p, idn = ident(ws, h, r)
        if idn is None or p not in by_par:
            continue
        hits = [(k, v) for k, v in by_par[p] if all(dict(k[1]).get(c) == x for c, x in idn)]
        if hits:
            rows.append((r, sc, p, hits))
    if not rows:
        continue
    # freeze formula cells after 2024 of the NDC and LTS rows of this sheet
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, h['Scenario']).value not in ('NDC', 'LTS'):
            continue
        for y, c in ycols.items():
            cell = ws.cell(r, c)
            if y > SC.HIST and isinstance(cell.value, str) and cell.value.startswith('='):
                cell.value = wv[ws.title].cell(r, c).value
                frozen += 1
    for r, sc, p, hits in rows:
        for k, v in hits:
            y = L.year_of(k)
            if sc == 'LTS' and y > 2035:
                continue
            c = ws.cell(r, ycols[y])
            new = round(v, 4)
            cells.append([m, 'B1_Scenario_Config.xlsx', ws.title, c.coordinate, sc, p, L.key_text(k), y,
                          md.bau.get(k), md.pol.get(k), round(SC.factor(y, *fx[SC.group_of(m, k)]), 6), new,
                          notes.get(k, '')])
            if sc == 'NDC':
                keys.append([m, p, L.key_text(k), y])
            c.value = new
            used.add(k)
missing = [k for k in todo if k not in used]
print(m, fx, 'values moved', len(todo), 'cells written', len(cells), 'formula cells frozen', frozen,
      'without a workbook row', len(missing))
for k in missing[:10]:
    print('  no row:', k[0], L.key_text(k), L.year_of(k))
if missing:
    sys.exit(1)
if not DRY:
    hon_xl.save(wb, f)
for name, head, data in (('scaling_cells.csv', ['model', 'workbook', 'sheet', 'cell', 'scenario', 'parameter', 'key',
                                                 'year', 'bau_value', 'old_ndc_value', 'factor', 'new_value', 'bound'],
                          cells),
                         ('work/scaling_keys.csv', ['model', 'parameter', 'key', 'year'], keys)):
    p = M.JOB / name
    old = [r for r in csv.reader(open(p, encoding='utf-8'))][1:] if p.exists() else []
    old = [r for r in old if r[0] != m]
    if not DRY:
        L.write_csv(p, head, old + data)
