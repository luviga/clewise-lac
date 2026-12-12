"""Compare the tables of a results folder by value with the tables of the same name in a reference folder.

    py -I reproduction.py <results folder> <reference folder> --out <reproduction.csv>

Every CSV table that both folders hold is compared on the columns both hold. A column is a value column when a
reference cell of it is a number written with a decimal point or an exponent; the other shared columns form the key of
a row. Each reference row is matched with the first unmatched row of the same key (rows of the same key in file order).
Two numbers are equal when they differ by at most reproduction_rel_tol (config/gates/thresholds.csv) of the reference
value; texts are equal when identical. Rows the results table holds and the reference does not are counted as added.

Writes <out> (table, reference_rows, rows, rows_compared, rows_equal, rows_missing, rows_added, largest_difference,
columns_not_compared) and, beside it, reproduction_differences.csv (the first differing cells of each table). Exit 1 when a reference row is missing or differs.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

import sys as _sys, os as _os  # noqa: E401
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))  # the repository root
from clewise.gates import config as GC  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FLOAT = re.compile(r"^[-+]?(\d+\.\d*|\.\d+|\d+(\.\d*)?[eE][-+]?\d+)$")
DIFF_ROWS = 50  # differing cells listed per table in reproduction_differences.csv


def _read(p):
    with open(p, encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        return rd.fieldnames or [], list(rd)


def _num(x):
    try:
        return float(x)
    except ValueError:
        return None


def compare(new_f, ref_f, tol):
    nf, nrows = _read(new_f)
    rf, rrows = _read(ref_f)
    cols = [c for c in rf if c in nf]
    vcols = [c for c in cols if any(FLOAT.match(r.get(c) or "") for r in rrows)]
    kcols = [c for c in cols if c not in vcols]
    idx = defaultdict(deque)
    for i, r in enumerate(nrows):
        idx[tuple(r.get(c, "") for c in kcols)].append(i)
    used, equal, missing, largest, diffs = set(), 0, 0, 0.0, []
    for r in rrows:
        q = idx.get(tuple(r.get(c, "") for c in kcols))
        if not q:
            missing += 1
            if len(diffs) < DIFF_ROWS:
                diffs.append(dict(key="|".join(r.get(c, "") for c in kcols), column="(row)", reference="present",
                                  value="missing"))
            continue
        i = q.popleft()
        used.add(i)
        n = nrows[i]
        ok = True
        for c in vcols:
            a, b = r.get(c, ""), n.get(c, "")
            if a == b:
                continue
            fa, fb = _num(a), _num(b)
            if fa is None or fb is None:
                ok = False
                d = float("inf")
            else:
                d = abs(fa - fb) / abs(fa) if fa else (0.0 if fb == 0 else float("inf"))
                if d <= tol:
                    largest = max(largest, d)
                    continue
                ok = False
            largest = max(largest, d)
            if len(diffs) < DIFF_ROWS:
                diffs.append(dict(key="|".join(r.get(c2, "") for c2 in kcols), column=c, reference=a, value=b))
        equal += ok
    return dict(reference_rows=len(rrows), rows=len(nrows), rows_compared=len(rrows) - missing, rows_equal=equal,
                rows_missing=missing, rows_added=len(nrows) - len(used), largest_difference=largest,
                columns_not_compared="|".join([c for c in rf if c not in nf] + [c for c in nf if c not in rf])), diffs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("reference")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    tol = float(GC.thresholds(ROOT)["reproduction_rel_tol"])
    res, ref = Path(a.results), Path(a.reference)
    rows, alld = [], []
    for f in sorted(res.glob("*.csv")):
        r = ref / f.name
        if not r.exists():
            continue
        s, d = compare(f, r, tol)
        rows.append(dict(table=f.name, **s))
        alld += [dict(table=f.name, **x) for x in d]
        print(rows[-1], flush=True)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    fields = ["table", "reference_rows", "rows", "rows_compared", "rows_equal", "rows_missing", "rows_added",
              "largest_difference", "columns_not_compared"]
    for path, data, flds in ((out, rows, fields),
                             (out.with_name("reproduction_differences.csv"), alld,
                              ["table", "key", "column", "reference", "value"])):
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, flds, lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    bad = [r["table"] for r in rows if r["rows_missing"] or r["rows_equal"] != r["rows_compared"]]
    print("tables compared", len(rows), "with a difference", len(bad), bad, flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
