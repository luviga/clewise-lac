"""Steps 5 and 6 on the scenario workbooks of GUA_IPPU and GUA_WASTE (B1_Scenario_Config.xlsx, rows with Method
Exact). Values are computed from the rows as they stood after step 4 (a copy kept in the job's temporary folder,
<tmp>/pre_scaling/<model>.xlsx, made on the first call) and the compiled BAU of the clone (B1_Output_Params/BAU),
so every call is repeatable. Cost rows (CapitalCost, FixedCost, VariableCost) and EmissionsPenalty are never touched.
  ndc <model> <f>          rule 1c: every NDC cell from 2025 to 2050 whose row differs from BAU takes
                           BAU + f x (NDC - BAU), f the same in every year (one target year, 2035).
  lts <model> <fL>         rule 4b then 4c: every LTS cell from 2036 to 2050 takes BAU(y) + g(y) x d(y), where
                           d(y) = d(2035) + (d(2035) - d(2030)) / 5 x (y - 2035) continues the NDC minus BAU difference
                           of the scaled NDC on its 2030 to 2035 straight line, and g(y) = 1 + (fL - 1) x (y - 2035) / 15
                           (linear in the factor between the target years 2035, where LTS equals NDC, and 2050).
                           LTS cells up to 2035 take the NDC cells.
  bound <model> <mode>     the largest factor that keeps every scaled value at or above 0 (mode ndc or lts).
Every written value is rounded to 4 decimals (the runners' rounding). Cells written: work/scaling_cells_<model>_<mode>.csv.
Usage: python -I gua_scale_b1.py ndc|lts|bound <model> <factor or mode> [--dry]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import shutil
import sys

import openpyxl

import gua_lib as L
import gua_xl

COST = {'CapitalCost', 'FixedCost', 'VariableCost', 'EmissionsPenalty'}
SETCOL = {'t': 'TECHNOLOGY', 'f': 'FUEL', 'e': 'EMISSION'}
FIRST, T1, LAST = 2025, 2035, 2050


def pre_copy(model):
    rel = M.B1_MODELS[model][0]
    src = M.ROOT / rel / 'B1_Scenario_Config.xlsx'
    dst = M.TMP / 'pre_scaling' / f'{model}.xlsx'
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    return src, dst


def bau_table(model):
    rel = M.B1_MODELS[model][0]
    out = {}
    for (p, key), v in L.read_folder(M.ROOT / rel / 'B1_Output_Params' / 'BAU').items():
        d = dict(key)
        for c in ('TECHNOLOGY', 'FUEL', 'EMISSION'):
            if c in d and 'YEAR' in d:
                out[(p, c, d[c], int(d['YEAR']))] = v
    return out


def rows_of(ws, scen):
    h = {c.value: c.column for c in ws[1] if c.value is not None}
    if 'Scenario' not in h or 'Set_Index' not in h:
        return h, []
    out = []
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, h['Scenario']).value == scen and ws.cell(r, h['Method']).value == 'Exact' \
                and ws.cell(r, h['Parameter']).value not in COST and 'Set2' not in h:
            out.append(r)
    return h, out


def key_of(ws, h, r):
    return (ws.cell(r, h['Parameter']).value, SETCOL[str(ws.cell(r, h['Set_Index']).value).strip()], str(ws.cell(r, h['Set']).value))


def plan(model, mode, f):
    """[(sheet, row, year, bau, old, new_unrounded, ramp)] for the cells the mode writes, from the pre-scaling copy."""
    src, pre = pre_copy(model)
    wb = openpyxl.load_workbook(pre)
    bau = bau_table(model)
    cells = []
    for ws in wb.worksheets:
        h, ndc_rows = rows_of(ws, 'NDC')
        if not ndc_rows:
            continue
        yc = {v: c for v, c in h.items() if isinstance(v, int)}
        ndc = {key_of(ws, h, r): r for r in ndc_rows}
        _, lts_rows = rows_of(ws, 'LTS')
        lts = {key_of(ws, h, r): r for r in lts_rows}
        for k, r in ndc.items():
            p, col, item = k
            b = {y: bau.get((p, col, item, y)) for y in yc}
            n = {y: ws.cell(r, c).value for y, c in yc.items()}
            if not any(b[y] is not None and n[y] is not None and abs(n[y] - b[y]) > 1e-4 for y in yc if y >= FIRST):
                continue   # row equal to BAU within the runners' rounding: not a measure
            fn = lambda y, ff: b[y] + ff * (n[y] - b[y])  # noqa: E731  scaled NDC value
            if mode == 'ndc':
                for y in yc:
                    if y >= FIRST and b[y] is not None:
                        cells.append((ws.title, r, y, b[y], n[y], fn(y, f), 1.0, k))
            else:
                rl = lts.get(k)
                if rl is None:
                    continue
                ndc_f = NDC_F[model]
                for y in yc:
                    if FIRST <= y <= T1 and b[y] is not None:
                        cells.append((ws.title, rl, y, b[y], ws.cell(rl, yc[y]).value, round(fn(y, ndc_f), 4), 0.0, k))
                d30, d35 = fn(2030, ndc_f) - b[2030], fn(T1, ndc_f) - b[T1]
                for y in yc:
                    if T1 < y <= LAST and b[y] is not None:
                        d = d35 + (d35 - d30) / 5 * (y - T1)
                        ramp = (y - T1) / (LAST - T1)
                        cells.append((ws.title, rl, y, b[y], ws.cell(rl, yc[y]).value, b[y] + (1 + (f - 1) * ramp) * d, ramp, k))
    return src, cells


def bound(model, mode):
    """Largest factor with every value at or above 0 (value = BAU + factor x diff for NDC; ramped for LTS)."""
    src, cells = plan(model, mode, 1.0)
    lim, where = float('inf'), None
    for sh, r, y, b, old, v1, ramp, k in cells:
        if mode == 'ndc':
            d = v1 - b
            if d < -1e-12 and b > 0:
                fl = b / -d
            else:
                continue
        else:
            if ramp == 0:
                continue
            d = v1 - b          # continued difference at factor 1
            if d >= -1e-12:
                continue
            # b + (1 + (f - 1) ramp) d >= 0  ->  f <= 1 + (b / -d - 1) / ramp
            fl = 1 + (b / -d - 1) / ramp
        if fl < lim:
            lim, where = fl, (sh, k, y, b, d)
    return lim, where


def write(model, mode, f, dry):
    src, cells = plan(model, mode, f)
    wb = openpyxl.load_workbook(src)
    rows = []
    for sh, r, y, b, old, new, ramp, k in cells:
        ws = wb[sh]
        h = {c.value: c.column for c in ws[1] if c.value is not None}
        v = round(new, 4)
        flag = ''
        if v < 0:
            v, flag = 0.0, 'set to 0 (physical bound)'
        cell = ws.cell(r, h[y])
        rows.append([model, 'B1_Scenario_Config.xlsx', sh, cell.coordinate, k[0], f'{k[1]}={k[2]}', y, b, old, f if mode == 'ndc' else (1 + (f - 1) * ramp if ramp else NDC_F[model]), v, flag])
        cell.value = v
    if not dry:
        gua_xl.save(wb, src)
    with open(M.JOB / 'work' / f'scaling_cells_{model}_{mode}.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'workbook', 'sheet', 'cell', 'parameter', 'key', 'year', 'bau_value', 'old_value', 'factor', 'new_value', 'bound'])
        w.writerows(rows)
    print(model, mode, f, len(rows), 'cells', 'dry' if dry else 'written')


NDC_F = {}
_f = M.JOB / 'work' / 'ndc_factors.csv'
if _f.exists():
    for r in csv.DictReader(open(_f, encoding='utf-8')):
        NDC_F[r['model']] = float(r['factor'])

if __name__ == '__main__':
    a = sys.argv[1:]
    dry = '--dry' in a
    a = [x for x in a if x != '--dry']
    if a[0] == 'bound':
        print(a[1], a[2], bound(a[1], a[2]))
    else:
        write(a[1], a[0], float(a[2]), dry)
