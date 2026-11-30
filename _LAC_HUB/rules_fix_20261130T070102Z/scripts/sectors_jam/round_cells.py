"""Rounds to 4 decimals every workbook cell this job wrote for a measure, a band or LTS equals NDC (work/scaling_cells.csv,
work/history_cells.csv). The B1 runner writes scenario values rounded to 4 decimals, so the compiled inputs do not
change; the workbook then holds the value the model uses, which the check suite can trace to its cell (R7).
Updates the new value column of the two logs. Uses the shared Excel lock.
Usage: python -I round_cells.py"""
import csv
import sys
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edit_workbooks as E  # noqa: E402
import jamlib as J  # noqa: E402
from ao_safe_save import save_ao_safely  # noqa: E402

logs = {f: list(csv.reader(open(J.JOB / 'work' / f, encoding='utf-8'))) for f in ('scaling_cells.csv', 'history_cells.csv')}
for m, mp in J.MODELS.items():
    path = J.ROOT / mp / 'B1_Scenario_Config.xlsx'
    wb = load_workbook(path)
    n = 0
    for f, rows in logs.items():
        hdr = rows[0]
        for r in rows[1:]:
            if r[0] != m:
                continue
            c = wb[r[hdr.index('sheet')]][r[hdr.index('cell')]]
            if isinstance(c.value, float) and round(c.value, 4) != c.value:
                c.value = round(c.value, 4)
                r[hdr.index('new value')] = repr(c.value)
                n += 1
    if n:
        E.lock()
        try:
            save_ao_safely(wb, path)
        finally:
            E.unlock()
    print(mp, n, 'cells rounded')
for f, rows in logs.items():
    J.write_csv(J.JOB / 'work' / f, rows[0], rows[1:])
