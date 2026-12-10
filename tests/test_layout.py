"""Tests of the repository layout (LAC_STRUCTURE_LAYOUT): the folder table, the reproduction comparison, the published
totals comparison and the step list of run.py. Run: py tests/test_layout.py"""
import csv
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]  # the repository root
sys.path.insert(0, str(HERE))
import clewise  # noqa: E402,F401
import lac_tables as LT  # noqa: E402


def test_every_folder_of_the_paths_table_is_under_the_root():
    """Every folder of config/execution/paths.csv is relative and lies inside the repository; the area folder holds
    the model folder of every country of the country table."""
    for r in csv.DictReader(open(HERE / "config" / "execution" / "paths.csv", encoding="utf-8")):
        p = LT.folder(r["key"]).resolve()
        assert not Path(r["path"]).is_absolute() and HERE in p.parents, r
    for c in LT.countries():
        assert LT.area(LT.model_path(c)).is_dir(), c


def _write(p, rows):
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def test_reproduction_compares_by_key_and_value():
    """A row equal within reproduction_rel_tol counts as equal; a larger difference, a missing row and an added row
    are reported; a column the results table lacks is listed and not compared."""
    import reproduction as RP
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        _write(t / "ref.csv", [dict(model="M", year="2030", value="1.0", old="x"),
                               dict(model="M", year="2031", value="2.0", old="x"),
                               dict(model="M", year="2032", value="3.0", old="x")])
        _write(t / "new.csv", [dict(model="M", year="2031", value="2.0000000000001"),
                               dict(model="M", year="2030", value="1.5"), dict(model="M", year="2040", value="9.0")])
        s, d = RP.compare(t / "new.csv", t / "ref.csv", 1e-9)
    assert (s["rows_compared"], s["rows_equal"], s["rows_missing"], s["rows_added"]) == (2, 1, 1, 1), s
    assert s["columns_not_compared"] == "old" and abs(s["largest_difference"] - 0.5) < 1e-12, s


def test_published_total_cut_against_bau():
    """A published cut against BAU is compared with BAU minus the scenario, in kt; a share has no model value."""
    import sector_tables as ST
    r = ST._comparison("V", "X", "waste", "M", "L", "cut against BAU", "NDC", "2030", 0.1, "Mt CO2e", 120.0)
    assert (r["published_kt"], r["difference_kt"]) == (100.0, 20.0) and abs(r["difference_percent"] - 20.0) < 1e-9, r
    r = ST._comparison("V", "X", "waste", "M", "L", "level", "NDC", "2030", 0.5, "fraction", None)
    assert r["model_kt"] == "" and r["difference_kt"] == "", r


def test_run_lists_its_steps():
    """py -I run.py --steps lists the steps from the compile to the run record."""
    r = subprocess.run([sys.executable, "-I", str(HERE / "run.py"), "--steps"], capture_output=True, text=True)
    steps = r.stdout.split()
    assert r.returncode == 0 and steps[0] == "compile_energy" and steps[-1] == "record", r.stdout


if __name__ == "__main__":
    fails = 0
    for name, fn in sorted((k, v) for k, v in dict(globals()).items() if k.startswith("test_") and callable(v)):
        try:
            fn()
            print("PASS", name)
        except Exception as e:  # noqa: BLE001
            fails += 1
            print("FAIL", name, repr(e))
            traceback.print_exc()
    sys.exit(1 if fails else 0)
