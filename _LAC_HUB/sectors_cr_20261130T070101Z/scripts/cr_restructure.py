"""Step 2: scenario names in B1_Scenario_Config.xlsx of a Costa Rica sector model.

Scenarios sheet: BAU stays, NDCcond becomes NDC, LTS is added (Reference LTS), every other row (NDCincond, DCC) is
removed. The DCC values that rule 4a needs are read in step 6 from the base snapshot of the workbook.
Every sheet with a Scenario column is rebuilt: BAU rows and NDCcond rows (relabelled NDC) are kept in their order,
rows of removed scenarios (NDCincond, DCC, and the LTS and LTSNZ rows of a sheet) are dropped, and a copy of every NDC row,
labelled LTS, is appended (LTS equals NDC through 2035; step 6 changes the years after 2035). Formula references
are remapped row by row (a formula only refers to rows of its own scenario), so a copied formula refers to the
copied rows. Styles are kept. The workbook is written through ao_safe_save under the Excel lock.
Writes work/removed_rows_<model>.csv (sheet, scenario, rows removed).
Usage: python -I cr_restructure.py <model>"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_wb  # noqa: E402
import copy
import csv
import re
import sys
from collections import Counter

name = sys.argv[1]
path = M.ROOT / M.MODELS[name][0] / 'B1_Scenario_Config.xlsx'
RENAME = {'BAU': 'BAU', 'NDCcond': 'NDC'}
LTS_TEXT = {m: ('LTS: equals NDC through 2035; after 2035 each measure runs on a straight line to its 2050 value in the higher-ambition scenario of this model, scaled to the 2050 sector levels of the National Decarbonization Plan.') for m in ('CR_AFOLU', 'CR_IPPU', 'CR_WASTE')}
REF = re.compile(r"(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\d(])")
removed = Counter()


def remap(formula, mapping):
    def sub(m):
        r = int(m.group(4))
        if r not in mapping:
            raise ValueError(f'formula {formula} refers to row {r} outside its scenario')
        return f'{m.group(1)}{m.group(2)}{m.group(3)}{mapping[r]}'
    return REF.sub(sub, formula)


def rebuild(ws):
    h = [c.value for c in ws[1]]
    si = h.index('Scenario')
    maxc = ws.max_column
    rows = []
    for r in range(2, ws.max_row + 1):
        vals = [ws.cell(r, c) for c in range(1, maxc + 1)]
        if all(c.value is None for c in vals):
            continue
        rows.append((r, vals))
    keep = [(r, v) for r, v in rows if v[si].value in RENAME]
    for r, v in rows:
        if v[si].value not in RENAME:
            removed[(ws.title, v[si].value)] += 1
    ndc = [(r, v) for r, v in keep if v[si].value == 'NDCcond']
    new = []                                  # (target row, source cells, scenario label, mapping)
    keep_map = {r: i + 2 for i, (r, v) in enumerate(keep)}
    lts_map = {r: len(keep) + 2 + i for i, (r, v) in enumerate(ndc)}
    for r, v in keep:
        new.append((keep_map[r], v, RENAME[v[si].value], keep_map))
    for r, v in ndc:
        new.append((lts_map[r], v, 'LTS', lts_map))
    snap = [[(c.value, copy.copy(c._style), c.number_format) for c in v] for _, v, _, _ in new]
    for r in range(2, ws.max_row + 1):
        for c in range(1, maxc + 1):
            ws.cell(r, c).value = None
    for (tr, v, lab, mp), cells in zip(new, snap):
        for c, (val, style, nf) in enumerate(cells, start=1):
            cell = ws.cell(tr, c)
            if isinstance(val, str) and val.startswith('='):
                val = remap(val, mp)
            cell.value = val
            cell._style = style
        ws.cell(tr, si + 1).value = lab


def fix_scenarios(ws):
    h = [c.value for c in ws[1]]
    rows = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value}
    out = [['BAU'] + [ws.cell(rows['BAU'], c).value for c in range(2, len(h) + 1)]]
    nd = [ws.cell(rows['NDCcond'], c).value for c in range(1, len(h) + 1)]
    nd[h.index('Name')] = 'NDC'
    nd[h.index('Reference')] = 'NDC'
    nd[h.index('Activated')] = 'YES'
    nd[h.index('Description')] = 'NDC: the nationally determined contribution in force (NDC 3.0, 2025), conditional part included.'
    out.append(nd)
    lt = list(nd)
    lt[h.index('Name')] = 'LTS'
    lt[h.index('Reference')] = 'LTS'
    lt[h.index('Description')] = LTS_TEXT[name]
    out.append(lt)
    for k in rows:
        if k not in ('BAU', 'NDCcond'):
            removed[('Scenarios', k)] += 1
    for r in range(2, ws.max_row + 1):
        for c in range(1, len(h) + 1):
            ws.cell(r, c).value = None
    for i, vals in enumerate(out, start=2):
        for c, v in enumerate(vals, start=1):
            ws.cell(i, c).value = v


def fn(wb):
    fix_scenarios(wb['Scenarios'])
    for ws in wb.worksheets:
        if ws.title == 'Scenarios' or ws.max_row < 1:
            continue
        h = [c.value for c in ws[1]]
        if 'Scenario' in h:
            rebuild(ws)


cr_wb.edit_values(path, fn)
(M.JOB / 'work').mkdir(exist_ok=True)
with open(M.JOB / 'work' / f'removed_rows_{name}.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'sheet', 'scenario', 'rows_removed'])
    for (sh, sc), n in sorted(removed.items(), key=lambda x: (x[0][0], str(x[0][1]))):
        w.writerow([name, sh, sc, n])
print(dict(removed))
