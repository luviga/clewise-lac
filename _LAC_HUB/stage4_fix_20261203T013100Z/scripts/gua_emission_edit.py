"""Step 1.2: set the EmissionActivityRatio of three CO2e_sources rows of the Guatemala emissions workbook (sheet GHGs)
to the value of their own fuel, under the Excel lock, saved with ao_safe_save.save_ao_safely. Writes
gua_emission_cells.csv (sheet, cell, technology, label, before, after, source id) in the job folder.
Values: the IPCC 2006 order (Volume 2 chapter 2 Table 2.2) puts residual fuel oil above motor gasoline above LPG; the
sheet holds the three values in rotated order (DIST_FOI has the gasoline value, DIST_GSL the LPG value, DIST_LPG the
fuel oil value). DIST_FLEXFUEL is not changed.
Usage: python -I gua_emission_edit.py [--dry-run]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
from ao_safe_save import save_ao_safely  # noqa: E402

WB = ROOT / "Guatemala" / "GUA_ENERGY" / "A2_Extra_Inputs" / "A-Xtra_Emissions.xlsx"
SHEET, LABEL, SRC = "GHGs", "CO2e_sources", "IPCC2006-V2-CH2"
# new value of each technology: the value the sheet holds now on the row of the fuel whose value it should carry
SWAP = {"DIST_FOI": "DIST_LPG", "DIST_GSL": "DIST_FOI", "DIST_LPG": "DIST_GSL"}
LOCK = Path(M._cfg["excel_lock"])  # the Excel lock folder of this machine (machine.json)
BEFORE = Path(M.TMP or JOB / "work") / "gua_workbook_before" / WB.name


def lock():
    while True:
        try:
            LOCK.mkdir()
            break
        except FileExistsError:
            age = time.time() - LOCK.stat().st_mtime
            if age > 1800:
                print("stale lock removed, age", round(age), "s")
                shutil.rmtree(LOCK)
                continue
            time.sleep(30)
    (LOCK / "owner.txt").write_text("LAC_STAGE4_FIX " + datetime.now(timezone.utc).isoformat(), encoding="utf-8")


def main():
    wb = load_workbook(WB)
    ws = wb[SHEET]
    head = [c.value for c in ws[1]]
    ct, ce, cv = head.index("Tech") + 1, head.index("Emission") + 1, head.index("EmissionActivityRatio") + 1
    rows = {}
    for r in range(2, ws.max_row + 1):
        t, e = ws.cell(r, ct).value, ws.cell(r, ce).value
        if e == LABEL and t in SWAP or e == LABEL and t == "DIST_FLEXFUEL":
            rows[t] = (r, ws.cell(r, cv).value)
    old = {t: v for t, (r, v) in rows.items()}
    out = []
    for t, src in SWAP.items():
        r, v = rows[t]
        new = old[src]
        ws.cell(r, cv).value = new
        out.append(dict(sheet=SHEET, cell=ws.cell(r, cv).coordinate, technology=t, label=LABEL, before=v, after=new,
                        source_id=SRC))
    for o in out:
        print(o)
    print("DIST_FLEXFUEL unchanged:", old["DIST_FLEXFUEL"])
    if "--dry-run" in sys.argv:
        return
    BEFORE.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(WB, BEFORE)
    lock()
    try:
        save_ao_safely(wb, WB)
    finally:
        shutil.rmtree(LOCK, ignore_errors=True)
    with open(JOB / "gua_emission_cells.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    # check: every cell of every sheet against the copy taken before the save (formulas and cached values)
    diffs = []
    for data_only in (False, True):
        a, b = load_workbook(BEFORE, data_only=data_only), load_workbook(WB, data_only=data_only)
        for s in a.sheetnames:
            va = {c.coordinate: c.value for row in a[s].iter_rows() for c in row if c.value is not None}
            vb = {c.coordinate: c.value for row in b[s].iter_rows() for c in row if c.value is not None}
            for k in set(va) | set(vb):
                if va.get(k) != vb.get(k):
                    diffs.append((data_only, s, k, va.get(k), vb.get(k)))
    print("cells that differ from the copy before the save:", diffs)


if __name__ == "__main__":
    main()
