"""Step 4.1: lts_ndc_cells.csv of _LAC_HUB/rules_fix_20261130T070102Z regenerated as the cell-by-cell difference between
main and the working workbooks (B1_Scenario_Config.xlsx) of the seven energy-chain models, in the sheets Tech_Adoption,
Efficiency, Electrical and Mode_Shift: one row per cell whose stored value differs (model, sheet, row, column,
technology, before, after). Rows are matched by Scenario, Parameter and technology (and their order), columns by
header, so an added column or a removed row shows only its own cells; row is the row of the working workbook. Stored values are compared (a formula as its text); numbers within 1e-12 are equal.
Usage: python -I lts_ndc_cells2.py <main ref>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import io
import subprocess
import sys

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

ref = sys.argv[1]
MODELS = {'CR_ENERGY': 'CostaRica/CR_ENERGY/t1_confection', 'RD_ENERGY': 'DominicanRepublic/RD_ENERGY',
          'ECU_Energy': 'Ecuador/ECU_Energy', 'GUA_ENERGY': 'Guatemala/GUA_ENERGY', 'HON_ENERGY': 'Honduras/HON_ENERGY',
          'JAM_ENERGY': 'Jamaica/JAM_ENERGY', 'JAM_TRANSPORT': 'Jamaica/JAM_TRANSPORT'}
SHEETS = ('Tech_Adoption', 'Efficiency', 'Electrical', 'Mode_Shift')
TECH_COLS = ('Tech_Set', 'Set', 'Tech', 'Technology', 'Fuel_Set')


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= 1e-12 * max(1.0, abs(a))
    return a == b


rows = []
for model, path in MODELS.items():
    rel = f'{path}/B1_Scenario_Config.xlsx'
    blob = subprocess.run(['git', 'show', f'{ref}:{rel}'], cwd=M.ROOT, capture_output=True).stdout
    wa = load_workbook(io.BytesIO(blob))
    wb = load_workbook(M.ROOT / rel)
    for sh in SHEETS:
        if sh not in wa.sheetnames and sh not in wb.sheetnames:
            continue
        sides = {}
        for tag, w in (('a', wa), ('b', wb)):
            if sh not in w.sheetnames:
                sides[tag] = ([], {})
                continue
            ws = w[sh]
            head = [c.value for c in ws[1]]
            kcols = [head.index(c) for c in ('Scenario', 'Parameter') if c in head]
            tcol = next((head.index(c) for c in TECH_COLS if c in head), None)
            if tcol is not None:
                kcols.append(tcol)
            rowsd, seen = {}, {}
            for r in range(2, ws.max_row + 1):
                vals = [ws.cell(r, c + 1).value for c in range(len(head))]
                if all(v is None for v in vals):
                    continue
                k = tuple(vals[i] for i in kcols)
                seen[k] = seen.get(k, 0) + 1
                rowsd[k + (seen[k],)] = (r, dict(zip(head, vals)))
            sides[tag] = (head, rowsd)
        ha, ra = sides['a']
        hb, rb = sides['b']
        cols = list(hb) + [c for c in ha if c not in hb]
        for k in list(rb) + [k for k in ra if k not in rb]:
            rna, va = ra.get(k, (None, {}))
            rnb, vb = rb.get(k, (None, {}))
            for c in cols:
                x, y = va.get(c), vb.get(c)
                if not same(x, y):
                    tech = (vb or va).get(next((t for t in TECH_COLS if t in (vb or va)), ''), '')
                    row = rnb if rnb is not None else f'{rna} (row of main, removed)'
                    rows.append([model, sh, row, c, tech, '' if x is None else x, '' if y is None else y])
out = M.ROOT / '_LAC_HUB' / 'rules_fix_20261130T070102Z' / 'lts_ndc_cells.csv'
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'sheet', 'row', 'column', 'technology', 'before', 'after'])
    w.writerows(rows)
print(len(rows), 'cells')
from collections import Counter  # noqa: E402
for k, n in sorted(Counter((r[0], r[1]) for r in rows).items()):
    print(' ', k, n)
