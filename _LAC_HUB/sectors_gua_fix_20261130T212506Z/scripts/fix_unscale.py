"""Step 1 of LAC_SECTORS_GUA_FIX (rule N1): every scaling factor back to 1.

Inputs, per model, are the values as the model held them before any factor was applied: the pre-scaling copies the
original job kept in its temporary folder after its steps 2 to 4 (<tmp>/pre_scaling/<model>.xlsx for GUA_IPPU and
GUA_WASTE, <tmp>/afolu_pre_scaling/<scenario>/data_land.txt for GUA_AFOLU), and the compiled BAU of the clone.

GUA_IPPU, GUA_WASTE (B1_Scenario_Config.xlsx, rows with Method Exact, cost rows never touched):
  NDC  every cell from 2025 that the scaling wrote takes the pre-scaling value (the model's own NDC).
  LTS  through 2035 the NDC cell; from 2036 to 2050 rule 4b with no factor: BAU(y) + d(2035) + (d(2035) - d(2030)) / 5
       x (y - 2035), d = model NDC minus BAU, rounded to the runners' 4 decimals, no value below 0.
GUA_AFOLU (ModeloSuelo_<scenario>.xlsx, the two activity limit sheets, years 2025 to 2050):
  NDC  Deforestacion keeps the published measure (GUA-M01); every other limit takes the model's own NDC value.
  LTS  through 2035 the NDC cell; after 2035 rule 4a with no factor: a straight line from the NDC 2035 value to the
       2050 value of the model's own LTS (values of gua_afolu_scale.values with both factors 1, rounded to 6 decimals
       as the original job wrote them).
Every cell of scaling_cells_head.csv gets a row in unscaled_cells.csv, with the value at the head, the value now, the
model's own value, the value of the original scaling rerun with factor 1, and why the two agree or differ.
Usage: python -I fix_unscale.py [--dry]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import machine as M  # noqa: E402
import csv
import sys

import openpyxl

import gua_scale_b1 as SB
import gua_afolu_scale as SA

DRY = '--dry' in sys.argv
XL = fix_env.xl()
FIRST, T1, LAST = 2025, 2035, 2050
HEAD = {}
for r in csv.DictReader(open(M.JOB / 'scaling_cells_head.csv', encoding='utf-8')):
    HEAD[(r['model'], r['scenario'], r['parameter'], r['key'], int(r['year']))] = r
OUT = []


def b1(model):
    SB.NDC_F[model] = 1.0
    src, pre = SB.pre_copy(model)
    wp = openpyxl.load_workbook(pre)
    wb = openpyxl.load_workbook(src)
    bau = SB.bau_table(model)
    targets = {}   # (sheet, row, year) -> (value, scenario, key, own, rerun, reason)
    for ws in wp.worksheets:
        h, ndc_rows = SB.rows_of(ws, 'NDC')
        if not ndc_rows:
            continue
        yc = {v: c for v, c in h.items() if isinstance(v, int)}
        _, lts_rows = SB.rows_of(ws, 'LTS')
        lts = {SB.key_of(ws, h, r): r for r in lts_rows}
        for r in ndc_rows:
            k = SB.key_of(ws, h, r)
            b = {y: bau.get((k[0], k[1], k[2], y)) for y in yc}
            n = {y: ws.cell(r, c).value for y, c in yc.items()}
            if not any(b[y] is not None and n[y] is not None and abs(n[y] - b[y]) > 1e-4 for y in yc if y >= FIRST):
                continue
            for y in yc:
                if y >= FIRST and b[y] is not None:
                    rerun = round(b[y] + 1.0 * (n[y] - b[y]), 4)
                    targets[(ws.title, r, y)] = (n[y], 'NDC', k, n[y], rerun,
                                                 'model NDC value' if rerun == n[y] else 'model NDC value; the factor 1 rerun differs by its 4-decimal rounding')
            rl = lts.get(k)
            if rl is None:
                continue
            d30, d35 = n[2030] - b[2030], n[T1] - b[T1]
            for y in yc:
                if FIRST <= y <= T1 and b[y] is not None:
                    targets[(ws.title, rl, y)] = (n[y], 'LTS', k, n[y], round(b[y] + (n[y] - b[y]), 4), 'LTS equal to the model NDC through 2035')
                elif T1 < y <= LAST and b[y] is not None:
                    v = round(b[y] + d35 + (d35 - d30) / 5 * (y - T1), 4)
                    why = 'rule 4b with no factor: model NDC difference from BAU continued on its 2030 to 2035 line'
                    if v < 0:
                        v, why = 0.0, why + '; below 0, set to 0 (physical bound)'
                    targets[(ws.title, rl, y)] = (v, 'LTS', k, v, v, why)
    for (sh, r, y), (v, sc, k, own, rerun, why) in sorted(targets.items(), key=lambda x: (x[0][0], x[0][1], x[0][2])):
        ws = wb[sh]
        h = {c.value: c.column for c in ws[1] if c.value is not None}
        cell = ws.cell(r, h[y])
        hk = (model, sc, k[0], f'{k[1]}={k[2]}', y)
        head = cell.value
        if hk not in HEAD and head == v:
            continue
        hr = HEAD.get(hk)
        OUT.append([model, sc, 'B1_Scenario_Config.xlsx', sh, cell.coordinate, k[0], f'{k[1]}={k[2]}', y, head, v, own, rerun,
                    hr['factor'] if hr else '', hr['old_value'] if hr else '', 'yes' if hr else 'no', why])
        cell.value = v
    if not DRY:
        XL.save(wb, src)
    print(model, sum(1 for o in OUT if o[0] == model), 'cells', 'dry' if DRY else 'written', flush=True)


def afolu():
    ndc, lts = SA.values(1.0, 1.0)
    _, N = SA.read_blocks(SA.pre('NDC'))
    _, T = SA.read_blocks(SA.pre('LTS'))
    wbs = {}
    for scen, vals in (('NDC', ndc), ('LTS', lts)):
        path = SA.D / scen / f'ModeloSuelo_{scen}.xlsx'
        wb = openpyxl.load_workbook(path)
        wbs[scen] = wb
        for blk in SA.BLOCKS:
            ws = wb[SA.SHEET[blk]]
            yc = {c.value: c.column for c in ws[2] if isinstance(c.value, int)}
            rows = {ws.cell(r, 3).value: r for r in range(3, ws.max_row + 1) if ws.cell(r, 1).value}
            for (bk, t), v in vals.items():
                if bk != blk:
                    continue
                own_pre = (N if scen == 'NDC' else T)[blk][t][1]
                for y in range(FIRST, LAST + 1):
                    j = y - SA.Y0
                    cell = ws.cell(rows[t], yc[y])
                    head = cell.value
                    if scen == 'NDC':
                        if t == 'Deforestacion':
                            continue   # published measure GUA-M01, not touched
                        new, why = own_pre[j], 'model NDC value'
                        rerun = v[j]
                        if abs(rerun - new) > 1e-12:
                            why += '; the factor 1 rerun differs'
                    elif y <= T1:
                        new = wbs['NDC'][SA.SHEET[blk]].cell(rows[t], yc[y]).value
                        rerun, why = v[j], 'LTS equal to NDC through 2035'
                    else:
                        new = round(v[j], 6)
                        rerun, why = new, 'rule 4a with no factor: straight line from NDC 2035 to the 2050 value of the model LTS'
                    hk = ('GUA_AFOLU', scen, blk, f'TECHNOLOGY={t}', y)
                    hr = HEAD.get(hk)
                    if hr is None and head == new:
                        continue
                    if hr is None and isinstance(head, (int, float)) and abs(head - new) < 5e-7 and scen == 'LTS':
                        continue   # unchanged within the 6-decimal write rounding
                    if hr is None and isinstance(head, (int, float)) and abs(head - new) <= 1e-12 * max(abs(head), 1e-9):
                        continue   # never scaled; the data file prints 15 significant digits of the workbook value
                    OUT.append(['GUA_AFOLU', scen, f'ModeloSuelo_{scen}.xlsx', SA.SHEET[blk], cell.coordinate, blk,
                                f'TECHNOLOGY={t}', y, head, new, new, rerun, hr['factor'] if hr else '',
                                hr['old_value'] if hr else '', 'yes' if hr else 'no', why])
                    cell.value = new
        if not DRY:
            XL.save(wb, path)
    print('GUA_AFOLU', sum(1 for o in OUT if o[0] == 'GUA_AFOLU'), 'cells', 'dry' if DRY else 'written', flush=True)


if __name__ == '__main__':
    for m in ('GUA_IPPU', 'GUA_WASTE'):
        b1(m)
    afolu()
    seen = {(o[0], o[1], o[5], o[6], o[7]) for o in OUT}
    missing = [k for k in HEAD if k not in seen]
    for k in missing:
        hr = HEAD[k]
        OUT.append([k[0], k[1], hr['workbook'], hr['sheet'], hr['cell'], k[2], k[3], k[4], hr['new_value'], '', '', '',
                    hr['factor'], hr['old_value'], 'yes', 'NOT REWRITTEN'])
    with open(M.WORK / ('unscaled_cells_dry.csv' if DRY else 'unscaled_cells_raw.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'scenario', 'workbook', 'sheet', 'cell', 'parameter', 'key', 'year', 'value_head', 'value_now',
                    'model_own_value', 'factor_1_rerun', 'factor_head', 'before_head', 'in_scaling_cells_head', 'reason'])
        w.writerows(OUT)
    print('rows', len(OUT), 'head cells not rewritten', len(missing))
