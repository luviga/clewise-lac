"""Step 3 of LAC_SECTORS_GUA_FIX (rule N2): the LTS never emits more than the NDC after 2035.
  check <emissions.csv> <out.csv>
      every CO2e label (emission name containing co2e, any case) of every model and every year after
      lts_equals_ndc_until (stage controller table): NDC, LTS and whether LTS exceeds NDC by more than rel_tol
      (config/gates/thresholds.csv) times the absolute NDC value. Prints the label-years that exceed.
  values <model> [--dry]
      rule N2 step 3: every LTS input cell of a year after 2035 that lies closer to the BAU value of that year than the
      NDC cell does takes the NDC value of that year; where such a cell belongs to a group of rows that must balance
      (lts_ndc_groups.csv), every row of the group takes the NDC values of that year.
  equal <model> [--dry]
      rule N2 step 4: every LTS row takes the NDC values in every year after 2035.
Cells written are appended to work/lts_ndc_cells_raw.csv (model, scenario, workbook, sheet, cell, parameter, key,
year, bau, ndc, before, after, action, group).
Cells: GUA_IPPU and GUA_WASTE B1_Scenario_Config.xlsx LTS rows with Method Exact (cost rows never touched), BAU from
the compiled BAU; GUA_AFOLU ModeloSuelo_LTS.xlsx, the two activity limit sheets, BAU and NDC from their workbooks."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import machine as M  # noqa: E402
import csv
import sys

import openpyxl

import gua_scale_b1 as SB
import gua_afolu_scale as SA

T1, LAST = 2035, 2050
TOL = 1e-12
RAW = M.WORK / 'lts_ndc_cells_raw.csv'


def table(path):
    for r in csv.DictReader(open(path, encoding='utf-8')):
        yield r


def rel_tol():
    for r in csv.reader(open(M.ROOT / 'config' / 'gates' / 'thresholds.csv', encoding='utf-8')):
        if r and r[0] == 'rel_tol':
            return float(r[1])
    raise SystemExit('rel_tol not in thresholds.csv')


def lts_until():
    sys.path.insert(0, str(M.ROOT))
    import lac_tables
    return int(lac_tables.controller('lts_equals_ndc_until', '1'))


def check(em, out):
    tol = rel_tol()
    until = lts_until()
    E = {}
    for r in table(em):
        if 'co2e' in r['emission'].lower():
            E[(r['model'], r['emission'], r['scenario'], int(r['year']))] = float(r['value'])
    rows, bad = [], []
    for (m, e, s, y), v in sorted(E.items()):
        if s != 'NDC' or y <= until:
            continue
        lt = E.get((m, e, 'LTS', y))
        exc = lt is not None and lt - v > tol * abs(v)
        rows.append([m, e, y, v, lt, 'yes' if exc else 'no'])
        if exc:
            bad.append((m, e, y, v, lt))
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'label', 'year', 'ndc', 'lts', 'lts_above_ndc'])
        w.writerows(rows)
    print('rel_tol', tol, 'lts_equals_ndc_until', until, 'label-years above NDC', len(bad))
    for b in bad:
        print(' ', *b)


def groups():
    g = {}
    for r in table(M.JOB / 'lts_ndc_groups.csv'):
        g[(r['model'], r['parameter'], r['key'])] = r['group']
    return g


def log(rows):
    new = not RAW.exists()
    with open(RAW, 'a', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        if new:
            w.writerow(['model', 'scenario', 'workbook', 'sheet', 'cell', 'parameter', 'key', 'year', 'bau', 'ndc', 'before',
                        'after', 'action', 'group'])
        w.writerows(rows)


def cells(model):
    """[(ws, coord, parameter, key, year, bau, ndc, lts)] of the LTS cells after 2035, and the workbooks to save."""
    out = []
    if model in M.B1_MODELS:
        src = M.ROOT / M.B1_MODELS[model][0] / 'B1_Scenario_Config.xlsx'
        wb = openpyxl.load_workbook(src)
        bau = SB.bau_table(model)
        for ws in wb.worksheets:
            h, nrows = SB.rows_of(ws, 'NDC')
            if not nrows:
                continue
            _, lrows = SB.rows_of(ws, 'LTS')
            nd = {SB.key_of(ws, h, r): r for r in nrows}
            for rl in lrows:
                k = SB.key_of(ws, h, rl)
                rn = nd.get(k)
                if rn is None:
                    continue
                for y in range(T1 + 1, LAST + 1):
                    if y not in h:
                        continue
                    b = bau.get((k[0], k[1], k[2], y))
                    c = ws.cell(rl, h[y])
                    out.append((ws, c.coordinate, k[0], f'{k[1]}={k[2]}', y, b, ws.cell(rn, h[y]).value, c.value))
        return out, [(wb, src)], 'B1_Scenario_Config.xlsx'
    paths = {s: SA.D / s / f'ModeloSuelo_{s}.xlsx' for s in ('BAU', 'NDC', 'LTS')}
    wbb, wbn, wbl = (openpyxl.load_workbook(paths[s]) for s in ('BAU', 'NDC', 'LTS'))
    for blk in SA.BLOCKS:
        sh = SA.SHEET[blk]
        wl, wn, wbx = wbl[sh], wbn[sh], wbb[sh]
        yc = {c.value: c.column for c in wl[2] if isinstance(c.value, int)}

        def rowmap(ws):
            return {ws.cell(r, 3).value: r for r in range(3, ws.max_row + 1) if ws.cell(r, 1).value}
        rl, rn, rb = rowmap(wl), rowmap(wn), rowmap(wbx)
        for t, r in rl.items():
            for y in range(T1 + 1, LAST + 1):
                c = wl.cell(r, yc[y])
                out.append((wl, c.coordinate, blk, f'TECHNOLOGY={t}', y, wbx.cell(rb[t], yc[y]).value,
                            wn.cell(rn[t], yc[y]).value, c.value))
    return out, [(wbl, paths['LTS'])], 'ModeloSuelo_LTS.xlsx'


def apply(model, mode, dry):
    cs, wbs, wbname = cells(model)
    g = groups()
    grp = lambda c: g.get((model, c[2], c[3]), c[3])  # noqa: E731
    take = set()
    if mode == 'equal':
        take = {(grp(c), c[4]) for c in cs}
    else:
        for c in cs:
            ws, coord, p, k, y, b, n, lt = c
            if b is None or n is None or lt is None:
                continue
            if abs(lt - b) < abs(n - b) - TOL:
                take.add((grp(c), y))
    rows = []
    for c in cs:
        ws, coord, p, k, y, b, n, lt = c
        if (grp(c), y) not in take or n is None or lt == n:
            continue
        rows.append([model, 'LTS', wbname, ws.title, coord, p, k, y, b, n, lt, n,
                     'equal to NDC' if mode == 'equal' else 'values', grp(c)])
        ws[coord].value = n
    if not dry and rows:
        xl = fix_env.xl()
        for wb, path in wbs:
            xl.save(wb, path)
    if not dry:
        log(rows)
    print(model, mode, len(rows), 'cells', 'in', len({(r[13], r[7]) for r in rows}), 'group-years', 'dry' if dry else 'written')
    for gy in sorted({(r[13], r[7]) for r in rows}):
        print(' ', *gy)


if __name__ == '__main__':
    a = sys.argv[1:]
    dry = '--dry' in a
    a = [x for x in a if x != '--dry']
    if a[0] == 'check':
        check(a[1], a[2])
    else:
        apply(a[1], a[0], dry)
