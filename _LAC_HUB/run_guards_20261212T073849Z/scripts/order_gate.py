"""Gates 1a and 1b of step 1.

1a: every compiled file of clone A equals, byte for byte, the file of the same path in clone B (compiled under
    another hash seed). Compiled files: under each model folder of config/gates/models.csv, A2_Output_Params/**,
    B1_Output_Params/** and the data files Executables/<scenario>_0/<scenario>_0.txt.
1b: every compiled file that Git tracks equals the committed file of the reference commit by value: the same rows
    as a multiset, a number equal within 1e-9 relative (0 equal to 0.0), any other cell equal as text.
Writes order_gate.csv (file, bytes_equal_under_both_seeds, tracked, values_equal_to_main, note) in the job folder and
prints the counts.

    python -I order_gate.py <clone A> <clone B> <reference commit>
"""
import csv
import io
import subprocess
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
REL_TOL = 1e-9


def compiled(clone):
    rows = list(csv.DictReader(open(clone / "config" / "gates" / "models.csv", encoding="utf-8")))
    out = []
    for m in rows:
        d = clone / "areas" / m["path"]
        for sub in ("A2_Output_Params", "B1_Output_Params"):
            out += [p for p in (d / sub).rglob("*") if p.is_file()]
        for s in m["scenarios"].split("|"):
            f = d / "Executables" / f"{s}_0" / f"{s}_0.txt"
            if f.exists():
                out.append(f)
    return sorted(p.relative_to(clone).as_posix() for p in out)


def cell(v):
    try:
        return float(v)
    except ValueError:
        return v


def same_cell(a, b):
    if isinstance(a, float) and isinstance(b, float):
        return a == b or abs(a - b) <= REL_TOL * max(abs(a), abs(b))
    return a == b


def rows_of(data):
    text = data.decode("utf-8", errors="replace").replace("\r\n", "\n")
    return [tuple(cell(c) for c in r) for r in csv.reader(io.StringIO(text))]


def key(r):
    return tuple(("%.8g" % c) if isinstance(c, float) else c for c in r)


def equal_by_value(a, b):
    ra, rb = rows_of(a), rows_of(b)
    if len(ra) != len(rb):
        return False, f"{len(ra)} rows against {len(rb)}"
    if not ra:
        return True, ""
    if ra[0] != rb[0] and not all(same_cell(x, y) for x, y in zip(ra[0], rb[0])):
        return False, "header differs"
    sa, sb = sorted(ra[1:], key=key), sorted(rb[1:], key=key)
    for x, y in zip(sa, sb):
        if len(x) != len(y) or not all(same_cell(p, q) for p, q in zip(x, y)):
            return False, f"row {x[:8]} against {y[:8]}"
    return True, ""


def main():
    a, b, ref = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    fa, fb = compiled(a), compiled(b)
    tracked = set(subprocess.run(["git", "ls-files", "areas"], cwd=a, capture_output=True, text=True).stdout.split())
    out = []
    for f in sorted(set(fa) | set(fb)):
        pa, pb = a / f, b / f
        beq = pa.exists() and pb.exists() and pa.read_bytes() == pb.read_bytes()
        note = "" if (pa.exists() and pb.exists()) else ("only in the first clone" if pa.exists() else
                                                         "only in the second clone")
        veq = ""
        if f in tracked:
            r = subprocess.run(["git", "show", f"{ref}:{f}"], cwd=a, capture_output=True)
            if r.returncode != 0:
                veq, note = False, (note + "; " if note else "") + "not in the reference commit"
            elif pa.exists():
                if pa.read_bytes() == r.stdout:
                    veq = True
                else:
                    veq, why = equal_by_value(pa.read_bytes(), r.stdout)
                    if why:
                        note = (note + "; " if note else "") + why
        out.append(dict(file=f, bytes_equal_under_both_seeds=beq, tracked=f in tracked,
                        values_equal_to_main=veq, note=note))
    with open(JOB / "order_gate.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    n_t = [r for r in out if r["tracked"]]
    print("compiled files", len(out), "bytes equal under both seeds", sum(r["bytes_equal_under_both_seeds"] for r in out))
    print("tracked", len(n_t), "values equal to the reference", sum(r["values_equal_to_main"] is True for r in n_t))
    for r in out:
        if not r["bytes_equal_under_both_seeds"] or r["values_equal_to_main"] is False:
            print("  ", r)


if __name__ == "__main__":
    main()
