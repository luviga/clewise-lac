"""GUA_AFOLU gates of steps 1 and 5 on the dry-run copies of gua_afolu_dry_run.py: every tracked file of the model
folder in copy A equals the file of copy B byte for byte (two hash seeds), and equals the committed file by value
(data files read by parameter and key with the model file's dimensions; tables as a multiset of rows, numbers within
1e-9 relative). Appends the rows to gua_afolu_gate.csv in the job folder.

    python -I gua_afolu_compare.py <copy A model folder> <copy B model folder>
"""
import csv
import subprocess
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clewise.gates import gmpl  # noqa: E402
import order_gate as OG  # noqa: E402

REL = 1e-9


def data_equal(a, b, dims):
    da, db = gmpl.read_data(str(a), dims), gmpl.read_data(str(b), dims)
    for name in sorted(set(da.sets) | set(db.sets)):
        if set(da.sets.get(name, [])) != set(db.sets.get(name, [])):
            return False, f"set {name}"
    for name in sorted(set(da.params) | set(db.params)):
        pa, pb = da.params.get(name), db.params.get(name)
        if (pa.default if pa else None) != (pb.default if pb else None):
            return False, f"{name} default"
        va, vb = (pa.values if pa else {}), (pb.values if pb else {})
        if set(va) != set(vb):
            return False, f"{name} keys"
        for k in va:
            x, y = va[k], vb[k]
            if not (x == y or abs(x - y) <= REL * max(abs(x), abs(y))):
                return False, f"{name} {k}: {x} against {y}"
    return True, ""


def main():
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    steps = list(csv.DictReader(open(ROOT / "config" / "execution" / "model_scripts.csv", encoding="utf-8")))
    path = steps[0]["path"]
    mf = next(r["model_file"] for r in steps if r["model_file"])
    dims = gmpl.model_dims(str(ROOT / "areas" / path / mf))
    tracked = subprocess.run(["git", "ls-files", f"areas/{path}"], cwd=ROOT, capture_output=True,
                             text=True).stdout.split()
    rows = []
    for t in tracked:
        rel = t[len(f"areas/{path}/"):]
        fa, fb, fm = a / rel, b / rel, ROOT / t
        beq = fa.exists() and fb.exists() and fa.read_bytes() == fb.read_bytes()
        same_main = fa.read_bytes() == fm.read_bytes()
        if same_main:
            veq, why = True, ""
        elif rel.endswith("data_land.txt"):
            veq, why = data_equal(fa, fm, dims)
        elif rel.endswith(".csv"):
            veq, why = OG.equal_by_value(fa.read_bytes(), fm.read_bytes())
        else:
            veq, why = False, "bytes differ"
        rows.append(dict(file=t, bytes_equal_under_both_seeds=beq, bytes_equal_to_main=same_main,
                         values_equal_to_main=veq, note=why))
    with open(JOB / "gua_afolu_gate.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("tracked", len(rows), "bytes equal under both seeds", sum(r["bytes_equal_under_both_seeds"] for r in rows),
          "bytes equal to main", sum(r["bytes_equal_to_main"] for r in rows), "values equal to main",
          sum(r["values_equal_to_main"] for r in rows))
    for r in rows:
        if not (r["bytes_equal_under_both_seeds"] and r["values_equal_to_main"]):
            print("  ", r)


if __name__ == "__main__":
    main()
