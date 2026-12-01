"""Workbook edits of this job: every value a step writes into a model workbook goes through this module.

An edit names the workbook, the sheet, the row (by the values of key columns read from the header row) and the
column (by its header). The current cell must equal `before` (numbers within 1e-9 relative, text equal, or both
blank); otherwise the edit is refused and the run stops. New columns are added after the last used column; new
rows after the last used row. Workbooks are saved through ao_safe_save.save_ao_safely (Excel recalculates a copy,
which replaces the file only when every formula has a value), under the shared Excel lock folder of machine.json.
Every applied edit becomes a row of value_register.csv in the job folder, in the format of the merged registers
that the check suite reads (R1, R7): model (model folder), file (relative to it), sheet, tech (Scenario|Tech_Set),
parameter (the model parameter, blank for a share the runner converts), year (or column name), before, after, unit,
source_id, page, derivation, assumption_sentence, range_low, range_high, step.
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import gc
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import openpyxl

sys_path = str(M.ROOT)
if sys_path not in _Msys.path:
    _Msys.path.insert(0, sys_path)
import ao_safe_save  # noqa: E402

LOCK = Path(M.DRIVE) / 'clw_excel_lock'
REGISTER = M.JOB / 'value_register.csv'
RFIELDS = ['model', 'file', 'sheet', 'tech', 'parameter', 'year', 'before', 'after', 'unit', 'source_id', 'page',
           'derivation', 'assumption_sentence', 'range_low', 'range_high', 'step']


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def same(cell, before):
    if before is None or str(before).strip() in ('', 'None', 'nan'):
        return cell is None or str(cell).strip() in ('', 'None', 'nan')
    a, b = _num(cell), _num(before)
    if a is not None and b is not None:
        return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    return str(cell).strip() == str(before).strip()


def acquire_lock(job='LAC_RULES_FIX'):
    while True:
        try:
            LOCK.mkdir()
            (LOCK / 'owner.txt').write_text(f'{job} {datetime.now(timezone.utc).isoformat()}\n', encoding='utf-8')
            return
        except FileExistsError:
            age = time.time() - LOCK.stat().st_mtime
            if age > 1800:
                print(f'stale Excel lock ({age / 60:.0f} min): removed (record in GAPS)', flush=True)
                for f in LOCK.iterdir():
                    f.unlink()
                LOCK.rmdir()
                continue
            time.sleep(30)


def release_lock():
    if LOCK.exists():
        for f in LOCK.iterdir():
            f.unlink()
        LOCK.rmdir()


class Book:
    def __init__(self, model, rel):
        self.model, self.rel = model, rel   # model folder and workbook path relative to it
        self.path = M.ROOT / model / rel
        self.wb = openpyxl.load_workbook(self.path)
        self.log = []

    def _hdr(self, ws):
        return {str(c.value).strip(): c.column for c in ws[1] if c.value is not None}

    def _reg(self, sheet, tech, year, before, after, reg):
        d = dict(model=self.model, file=self.rel, sheet=sheet, tech=tech, year=year,
                 before='' if before is None else before, after=after)
        for k in RFIELDS:
            d.setdefault(k, reg.get(k, ''))
        self.log.append(d)

    def add_column(self, sheet, header, default, reg):
        ws = self.wb[sheet]
        h = self._hdr(ws)
        if header in h:
            raise SystemExit(f'{self.rel} {sheet}: column {header} exists already')
        col = ws.max_column + 1
        ws.cell(row=1, column=col, value=header)
        n = 0
        for r in range(2, ws.max_row + 1):
            if any(ws.cell(row=r, column=c).value not in (None, '') for c in range(1, col)):
                ws.cell(row=r, column=col, value=default)
                n += 1
        self._reg(sheet, '(header)', header, '', f'new column; {n} rows set to {default}', reg)

    def find(self, sheet, keys):
        ws = self.wb[sheet]
        h = self._hdr(ws)
        rows = []
        for r in range(2, ws.max_row + 1):
            if all(str(ws.cell(row=r, column=h[k]).value).strip() == str(v) for k, v in keys.items()):
                rows.append(r)
        return rows

    def set(self, sheet, keys, column, before, after, reg, occurrence=None):
        ws = self.wb[sheet]
        h = self._hdr(ws)
        rows = self.find(sheet, keys)
        if occurrence is not None:
            rows = rows[occurrence:occurrence + 1]
        if len(rows) != 1:
            raise SystemExit(f'{self.rel} {sheet} {keys}: {len(rows)} rows match')
        cell = ws.cell(row=rows[0], column=h[column])
        if not same(cell.value, before):
            raise SystemExit(f'{self.rel} {sheet} {keys} {column}: cell {cell.value!r} is not the expected {before!r}')
        if same(cell.value, after) and type(cell.value) is type(after):
            return
        cell.value = after
        tech = '|'.join(str(keys[k]) for k in ('Scenario', 'Tech_Set', 'Set') if k in keys) or '|'.join(str(v) for v in keys.values())
        self._reg(sheet, tech, reg.get('year', column), before, after, reg)

    def delete_rows(self, sheet, match, reg):
        """Delete every row for which match({header: value}) is true; one register row per deleted row (its key,
        parameter and the values it held)."""
        ws = self.wb[sheet]
        h = self._hdr(ws)
        names = sorted(h, key=lambda k: h[k])
        gone = []
        for r in range(ws.max_row, 1, -1):
            d = {k: ws.cell(row=r, column=h[k]).value for k in names}
            if match(d):
                gone.append(d)
                ws.delete_rows(r, 1)
        for d in reversed(gone):
            tech = '|'.join(str(d.get(k, '')) for k in ('Scenario', 'Tech_Set'))
            self._reg(sheet, tech, 'Exact_Values', d.get('Exact_Values', ''), '(row removed)',
                      dict(reg, parameter=d.get('Parameter', '')))
        return len(gone)

    def add_row(self, sheet, values, reg_rows):
        """Append a row; reg_rows are the register rows (one per year value the row writes)."""
        ws = self.wb[sheet]
        h = self._hdr(ws)
        r = ws.max_row + 1
        while r > 2 and all(ws.cell(row=r - 1, column=c).value in (None, '') for c in h.values()):
            r -= 1
        for k, v in values.items():
            ws.cell(row=r, column=h[k], value=v)
        tech = '|'.join(str(values[k]) for k in ('Scenario', 'Tech_Set') if k in values) or str(values.get('Tech', ''))
        for rr in reg_rows:
            self._reg(sheet, tech, rr.get('year', ''), rr.get('before', ''), rr['after'], rr)

    def save(self, dry=False):
        if dry or not self.log:
            print(f'{self.rel}: {len(self.log)} edits{" (dry run)" if dry else ""}')
            return
        acquire_lock()
        try:
            ao_safe_save.save_ao_safely(self.wb, str(self.path))
        finally:
            self.wb = None
            gc.collect()
            release_lock()
        new = not REGISTER.exists()
        with open(REGISTER, 'a', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=RFIELDS, lineterminator='\n')
            if new:
                w.writeheader()
            w.writerows(self.log)
        print(f'{self.rel}: {len(self.log)} edits saved', flush=True)
