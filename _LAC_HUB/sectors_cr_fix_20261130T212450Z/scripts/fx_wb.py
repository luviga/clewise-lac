"""Workbook writes of this job, always under the shared Excel lock and always through ao_safe_save.save_ao_safely.

with excel_lock(): ...      the lock folder (creating a folder is atomic); waits 30 s while another job holds it;
                            a lock older than 30 minutes is stale: it is recorded in incidents.csv and removed.
edit_values(path, fn)       openpyxl load (formulas kept), fn(wb) changes cells, save_ao_safely(wb, path).
edit_rows(path, ops)        structural row edits done by Excel itself (so formula references move with the rows):
                            ops = [('delete', sheet, [row numbers]), ('copy', sheet, [row numbers], {col: value})]
                            on a temporary copy, Excel recalculates and saves it, then the copy is loaded with
                            openpyxl and written to the target through save_ao_safely."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import contextlib
import csv
import os
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

sys_path_root = str(M.ROOT)
if sys_path_root not in _s.path:
    _s.path.insert(0, sys_path_root)
import ao_safe_save  # noqa: E402

LOCK = M.EXCEL_LOCK
JOBNAME = 'LAC_SECTORS_CR_FIX'


def _now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def incident(kind, text):
    f = M.JOB / 'incidents.csv'
    new = not f.exists()
    with open(f, 'a', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        if new:
            w.writerow(['time_utc', 'kind', 'detail'])
        w.writerow([_now(), kind, text])


@contextlib.contextmanager
def excel_lock():
    while True:
        try:
            LOCK.mkdir()
            break
        except FileExistsError:
            try:
                age = time.time() - LOCK.stat().st_mtime
                owner = (LOCK / 'owner.txt').read_text(encoding='utf-8', errors='replace').strip()
            except OSError:
                age, owner = 0, ''
            if age > 1800:
                incident('stale lock', f'lock older than 30 minutes removed ({round(age / 60)} min, owner: {owner})')
                shutil.rmtree(LOCK, ignore_errors=True)
                continue
            time.sleep(30)
    try:
        (LOCK / 'owner.txt').write_text(f'{JOBNAME} {_now()}\n', encoding='utf-8')
        yield
    finally:
        shutil.rmtree(LOCK, ignore_errors=True)


def edit_values(path, fn):
    from openpyxl import load_workbook
    with excel_lock():
        wb = load_workbook(path)
        out = fn(wb)
        ao_safe_save.save_ao_safely(wb, path)
    return out


def edit_rows(path, ops):
    import pythoncom
    import win32com.client
    from openpyxl import load_workbook
    path = Path(path)
    tmp = M.TMP / ('rows_' + path.name)
    with excel_lock():
        shutil.copy2(path, tmp)
        pythoncom.CoInitialize()
        excel = wb = None
        try:
            excel = win32com.client.DispatchEx('Excel.Application')
            excel.Visible = False
            excel.DisplayAlerts = False
            excel.EnableEvents = False
            wb = excel.Workbooks.Open(str(tmp.resolve()), 0, False)
            for op in ops:
                ws = wb.Worksheets(op[1])
                if op[0] == 'delete':
                    for r in sorted(op[2], reverse=True):
                        ws.Rows(r).Delete()
                elif op[0] == 'copy':
                    last = ws.UsedRange.Row + ws.UsedRange.Rows.Count - 1
                    for i, r in enumerate(op[2]):
                        ws.Rows(r).Copy(ws.Rows(last + 1 + i))
                    for i in range(len(op[2])):
                        for col, val in op[3].items():
                            ws.Cells(last + 1 + i, col).Value = val
            excel.CalculateFullRebuild()
            wb.Save()
            wb.Close(False)
            wb = None
        finally:
            try:
                if wb is not None:
                    wb.Close(False)
            except Exception:
                pass
            try:
                if excel is not None:
                    excel.Quit()
            except Exception:
                pass
            pythoncom.CoUninitialize()
        wb2 = load_workbook(tmp)
        ao_safe_save.save_ao_safely(wb2, path)
        tmp.unlink()
