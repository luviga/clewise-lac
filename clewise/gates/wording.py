"""R11: wording of the ASSUMPTION sentences and notes in the tracked input tables.

Every cell of a tracked CSV table under inputs/ and config/ that contains the word ASSUMPTION, and every cell of a
column named note, notes, assumption, assumption_sentence or description, is scanned for the terms of
config/gates/process_words.csv (terms that name the work process, its history, its files or a failed search
instead of the reason for a value). A match is a FAIL naming the file, the row, the column and the term.
The term table itself and config/gates/checks.csv are exempt (they define the checks and their words), and so are the
records copied unchanged from earlier runs and read by the pipeline or the suite as data, not as input tables with
sentences of their own: the registers folder and the Stage 2 correction folder of config/execution/paths.csv and
config/scenarios/scenario_differences.csv (none of them was under inputs/ or config/ before the layout of OSTRAM)."""
from __future__ import annotations

import csv
import re
import subprocess
from pathlib import Path

from . import config as C
from .findings import row

FAIL = "FAIL"
SCANNED_COLUMNS = ("note", "notes", "assumption", "assumption_sentence", "description")
EXEMPT = ("config/gates/process_words.csv", "config/gates/checks.csv")
FOLDERS = ("inputs", "config")
EXEMPT_RECORDS = ("config/scenarios/scenario_differences.csv",)
EXEMPT_FOLDER_KEYS = ("registers", "stage2_corrections")


def load_terms(root: Path):
    """[(term, compiled pattern)] from config/gates/process_words.csv (case is ignored)."""
    out = []
    p = root / "config" / "gates" / "process_words.csv"
    if not p.exists():
        return out
    with open(p, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            t = r["term"]
            if not t:
                continue
            pat = re.escape(t)
            if str(r.get("whole_word", "")).strip().lower() == "yes":
                pat = r"(?<![A-Za-z0-9_])" + pat + r"(?![A-Za-z0-9_])"
            out.append((t, re.compile(pat, re.IGNORECASE)))
    return out


def tracked_tables(root: Path):
    """Tracked CSV files under inputs/ and config/ (all CSV files there when the folder is not a git work tree)."""
    try:
        r = subprocess.run(["git", "ls-files", "--", *FOLDERS], cwd=root, capture_output=True, text=True, check=True)
        files = [ln for ln in r.stdout.splitlines() if ln.lower().endswith(".csv")]
        if files:
            return sorted(files)
    except (OSError, subprocess.CalledProcessError):
        pass
    return sorted(p.relative_to(root).as_posix() for d in FOLDERS for p in (root / d).rglob("*.csv"))


def scan_table(path: Path, rel: str, terms):
    """(row number, column, term, text) for every flagged cell of one table; row 1 is the header."""
    hits = []
    with open(path, encoding="utf-8", newline="") as fh:
        rd = csv.reader(fh)
        header = next(rd, None)
        if header is None:
            return hits
        cols = [h.strip().lower() for h in header]
        for i, rec in enumerate(rd, start=2):
            for j, cell in enumerate(rec):
                name = cols[j] if j < len(cols) else ""
                if not cell or (name not in SCANNED_COLUMNS and "ASSUMPTION" not in cell):
                    continue
                for t, pat in terms:
                    if pat.search(cell):
                        hits.append((i, header[j] if j < len(header) else f"column {j + 1}", t, cell))
    return hits


def process_word_findings(root: Path, ctx):
    """R11 rows for the whole repository (no model or scenario)."""
    terms = load_terms(root)
    if not terms:
        return
    for rel in tracked_tables(root):
        if rel in EXEMPT or rel in EXEMPT_RECORDS or any(rel.startswith(C.folder_rel(k) + "/") for k in EXEMPT_FOLDER_KEYS):
            continue
        p = root / rel
        if not p.exists():
            continue
        for i, col, t, cell in scan_table(p, rel, terms):
            yield row(ctx, "R11", FAIL, parameter=rel, values=f"row {i}, column {col}, term '{t}'",
                      message=f"{rel} row {i} column {col} holds the process or history term '{t}': "
                              f"{cell[:160]}")
