"""Workbook writes of the LAC_SECTORS_HON job: every save goes through the repository's ao_safe_save.py (openpyxl save
to a temporary copy, recalculation in Excel, check for blank formula cells, then replace) while the shared Excel lock
folder is held. The lock is a folder (creating it is atomic); another job holding it means wait 30 s and retry; a lock
older than 30 minutes is stale and is removed (the incident is appended to stale_locks.log in the job folder)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import contextlib
import datetime as dt
import os
import shutil
import sys
import time
from pathlib import Path

LOCK = Path(M._cfg.get('excel_lock', 'excel_lock'))
JOBNAME = 'LAC_SECTORS_HON'
sys.path.insert(0, str(M.ROOT))
import ao_safe_save  # noqa: E402


@contextlib.contextmanager
def excel_lock():
    while True:
        try:
            LOCK.mkdir()
            break
        except FileExistsError:
            try:
                age = time.time() - LOCK.stat().st_mtime
            except FileNotFoundError:
                continue
            if age > 1800:
                owner = ''
                try:
                    owner = (LOCK / 'owner.txt').read_text(encoding='utf-8')
                except OSError:
                    pass
                with open(M.JOB / 'stale_locks.log', 'a', encoding='utf-8', newline='\n') as fh:
                    fh.write(f'{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ} stale lock removed, age {age / 60:.0f} min, '
                             f'owner {owner.strip()}\n')
                shutil.rmtree(LOCK, ignore_errors=True)
                continue
            time.sleep(30)
    try:
        (LOCK / 'owner.txt').write_text(f'{JOBNAME} {dt.datetime.utcnow():%Y-%m-%dT%H:%M:%SZ}\n', encoding='utf-8')
        yield
    finally:
        shutil.rmtree(LOCK, ignore_errors=True)


def save(wb, path):
    with excel_lock():
        ao_safe_save.save_ao_safely(wb, Path(path))


_REF = None


def _shift_formula(f, deleted):
    """Formula text with every same-sheet row number above a deleted row moved up by the number of deleted rows
    before it; a reference to a deleted row raises ValueError."""
    import re
    global _REF
    if _REF is None:
        _REF = re.compile(r'(\$?[A-Z]{1,3}\$?)(\d+)(?![\d(])')
    dl = sorted(deleted)

    def rep(m):
        r = int(m.group(2))
        if r in deleted:
            raise ValueError(f'formula {f} refers to deleted row {r}')
        return m.group(1) + str(r - sum(1 for x in dl if x < r))
    return _REF.sub(rep, f)


def delete_rows_fixed(ws, rows):
    """Delete the given rows of a sheet and keep every formula of the sheet pointing at the same cells."""
    deleted = set(rows)
    if not deleted:
        return
    for row in ws.iter_rows():
        for c in row:
            if c.row in deleted:
                continue
            if isinstance(c.value, str) and c.value.startswith('='):
                c.value = _shift_formula(c.value, deleted)
    for r in sorted(deleted, reverse=True):
        ws.delete_rows(r)
