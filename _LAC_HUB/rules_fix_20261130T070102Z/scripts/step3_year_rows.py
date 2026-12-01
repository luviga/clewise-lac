"""Step 3 (D1) for rows with one column per year (sheets Efficiency and SmartGrid): an LTS row whose values differ
from the NDC row of the same parameter and set in a year up to 2035 takes the NDC values through 2035; from 2036 to
2049 a straight line from the NDC 2035 value to the row's own 2050 value; 2050 keeps its value (the models end in
2050). Rows are matched by Parameter and Set (first row of each). Only numeric cells change; a formula cell stops the
run. Every edit goes through wb_edit.Book (Excel lock, ao_safe_save, value_register.csv) and lts_ndc_cells.csv.
Usage: py -I step3_year_rows.py [--dry-run] <model path> [<model path> ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

from wb_edit import Book

dry = '--dry-run' in sys.argv
paths = [a for a in sys.argv[1:] if not a.startswith('--')]
STEP = '3 LTS equals NDC through 2035 (D1)'
UNTIL, LAST = 2035, 2050
OUT = M.JOB / 'lts_ndc_cells.csv'
cells = []
for path in paths:
    bk = Book(path, 'B1_Scenario_Config.xlsx')
    for sheet in ('Efficiency', 'SmartGrid'):
        if sheet not in bk.wb.sheetnames:
            continue
        ws = bk.wb[sheet]
        h = bk._hdr(ws)
        if not {'Scenario', 'Parameter', 'Set'} <= set(h):
            continue
        years = {int(k): c for k, c in h.items() if k.isdigit()}
        rows = {}
        for r in range(2, ws.max_row + 1):
            sc = ws.cell(r, h['Scenario']).value
            if sc in ('NDC', 'LTS'):
                rows.setdefault((sc, str(ws.cell(r, h['Parameter']).value), str(ws.cell(r, h['Set']).value)), r)
        for (sc, par, st), rl in sorted(rows.items(), key=lambda x: x[1]):
            if sc != 'LTS' or ('NDC', par, st) not in rows:
                continue
            rn = rows[('NDC', par, st)]
            lv = {y: ws.cell(rl, c).value for y, c in years.items()}
            nv = {y: ws.cell(rn, c).value for y, c in years.items()}
            early = [y for y in years if y <= UNTIL and isinstance(nv[y], (int, float))
                     and isinstance(lv[y], (int, float)) and abs(nv[y] - lv[y]) > 1e-12 * max(1, abs(nv[y]))]
            if not early:
                continue
            if any(isinstance(v, str) and v.startswith('=') for v in list(lv.values()) + list(nv.values())):
                raise SystemExit(f'{path} {sheet} {par} {st}: formula cells')
            v35, v50 = nv[UNTIL], lv[LAST]
            target = {y: nv[y] for y in years if y <= UNTIL}
            target.update({y: v35 + (v50 - v35) * (y - UNTIL) / (LAST - UNTIL) for y in years if UNTIL < y < LAST})
            der = (f'LTS equals NDC through 2035; from 2036 a straight line from the NDC 2035 value ({v35:.6g}) to the '
                   f'LTS 2050 value of the row ({v50:.6g})')
            for y, v in target.items():
                if isinstance(lv[y], (int, float)) and abs(lv[y] - v) <= 1e-12 * max(1, abs(v)):
                    continue
                bk.set(sheet, {'Scenario': 'LTS', 'Parameter': par, 'Set': st}, str(y), lv[y], v,
                       dict(parameter=par, step=STEP, derivation=der))
                cells.append(dict(model=path, sheet=sheet, row=rl, column=y, tech=st, before=lv[y], after=v))
    print(path, len(bk.log), 'cells', flush=True)
    bk.save(dry)
if not dry and cells:
    new = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['model', 'sheet', 'row', 'column', 'tech', 'before', 'after'], lineterminator='\n')
        if new:
            w.writeheader()
        w.writerows(cells)
