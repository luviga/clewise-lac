"""Repair of the save precision of Excel: the safe save (ao_safe_save.py) lets Excel store every number with 15
significant digits, so a constant such as 35.913650000000004 comes back as 35.91365 and the B1 runner, which rounds
scenario values to 4 decimals, then writes 35.9136 instead of 35.9137. For every constant cell of the scenario sheets
that this job did not change (not in work/scaling_cells.csv or work/history_cells.csv), where the value as committed
on main and the current value round to different 4-decimal numbers, the cell takes the 4-decimal value it compiled to
on main. Writes work/precision_cells.csv. Uses the shared Excel lock.
Usage: python -I fix_precision.py"""
import csv
import io
import subprocess
import sys
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edit_workbooks as E  # noqa: E402
import jamlib as J  # noqa: E402
from ao_safe_save import save_ao_safely  # noqa: E402

done = set()
for f in ('scaling_cells.csv', 'history_cells.csv'):
    for r in csv.DictReader(open(J.JOB / 'work' / f, encoding='utf-8')):
        done.add((r['model'], r['sheet'], r['cell']))
log = []
for m, mp in J.MODELS.items():
    path = J.ROOT / mp / 'B1_Scenario_Config.xlsx'
    head = load_workbook(io.BytesIO(subprocess.run(['git', 'show', f'HEAD:{mp}/B1_Scenario_Config.xlsx'], cwd=J.ROOT,
                                                   capture_output=True, check=True).stdout))
    wb = load_workbook(path)
    changed = False
    for ws in wb.worksheets:
        if ws.title not in head.sheetnames:
            continue
        hs = head[ws.title]
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if not isinstance(c.value, float) or (m, ws.title, c.coordinate) in done:
                    continue
                h = hs[c.coordinate].value
                if isinstance(h, float) and round(h, 4) != round(c.value, 4):
                    log.append([m, ws.title, c.coordinate, repr(h), repr(c.value), round(h, 4)])
                    c.value = round(h, 4)
                    changed = True
    if changed:
        E.lock()
        try:
            save_ao_safely(wb, path)
        finally:
            E.unlock()
        print('saved', mp)
J.write_csv(J.JOB / 'work' / 'precision_cells.csv', ['model', 'sheet', 'cell', 'main value', 'value after save',
                                                    'new value'], log)
print(len(log), 'cells')
