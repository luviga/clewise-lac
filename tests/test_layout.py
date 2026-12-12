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


def test_published_energy_totals_compared_by_kind():
    """A published energy level is set beside the scenario in the year, a cut against BAU beside BAU minus the
    scenario in the year, a cumulative cut beside the sum of BAU minus the scenario from from_year to the year; a year
    the model lacks gives no model value."""
    import sector_tables as ST
    head = ["value_id", "country", "sector", "model", "labels", "comparison", "scenario", "year", "published_value",
            "unit", "document", "page", "quantity_as_printed", "basis", "from_year"]
    base = LT.scenario("base")
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "inputs" / "scenarios").mkdir(parents=True)
        (t / "config" / "results").mkdir(parents=True)
        rows = [dict(value_id=v, country="X", sector="energy", model="M", labels="E", comparison=c, scenario="NDC",
                     year=y, published_value="1", unit="kt CO2 eq", from_year=f)
                for v, c, y, f in (("L", "level", "2031", ""), ("C", "cut against BAU", "2031", ""),
                                   ("S", "cumulative cut against BAU", "2031", "2030"), ("N", "level", "2029", ""))]
        _write(t / "inputs" / "scenarios" / "published_energy_totals.csv", [{k: r.get(k, "") for k in head}
                                                                            for r in rows])
        (t / "inputs" / "scenarios" / "published_sector_totals.csv").write_text(",".join(head[:-1]) + "\n",
                                                                               encoding="utf-8")
        _write(t / "config" / "results" / "model_emission_units.csv", [dict(model="M", kt_per_unit="1")])
        ind = [dict(country="X", model="M", scenario=s, case="", year=y, indicator="energy_emissions:E", value=v,
                    unit="kt CO2 eq") for s, y, v in ((base, "2030", "10"), (base, "2031", "12"), ("NDC", "2030", "7"),
                                                      ("NDC", "2031", "8"))]
        _write(t / "paper_indicators.csv", ind)
        got = {r["value_id"]: r["model_kt"] for r in ST.published_totals(t, t, [])}
    assert got == {"L": 8.0, "C": 4.0, "S": 7.0, "N": ""}, got


def _code(line):
    """The part of a line before a # that is outside a string literal."""
    q = None
    for i, ch in enumerate(line):
        if q:
            if ch == q and line[i - 1] != "\\":
                q = None
        elif ch in "'\"":
            q = ch
        elif ch == "#":
            return line[:i]
    return line


def test_compilers_and_runners_sort_the_lists_they_build_from_sets():
    """No A2 compiler or B1 runner of the models table, and no script of the script table, builds a list from a set in
    Python's hash order: every list(set(...)) is sorted(set(...)), apart from a membership test (x in list(set(...))),
    whose order reaches no file. So the compiled rows come in the order of their names whatever the hash seed of the
    process."""
    import re
    built = re.compile(r"\blist\s*\(\s*set\s*\(")
    member = re.compile(r"\bin\s+list\s*\(\s*set\s*\(")
    files = [(m["model"], m["path"], m[col]) for m in csv.DictReader(open(HERE / "config" / "gates" / "models.csv",
                                                                         encoding="utf-8"))
             for col in ("a2_compiler", "b1_runner") if m[col]]  # a model of kind scripts has neither
    files += [(r["model"], r["path"], r["script"]) for r in csv.DictReader(open(
        HERE / "config" / "execution" / "model_scripts.csv", encoding="utf-8"))]  # its script steps
    bad = []
    for model, path, script in files:
        for n, line in enumerate(LT.area(path, script).read_text(encoding="utf-8", errors="replace").splitlines(),
                                 start=1):
            code = _code(line)
            if built.search(code) and not (member.search(code) and not code.lstrip().startswith("for ")):
                bad.append(f"{model} {script}:{n}")
    assert not bad, bad[:10]


def test_no_hash_seed_is_set():
    """The run sets no Python hash seed: no row of the run settings names one and run.py does not set
    PYTHONHASHSEED."""
    rows = list(csv.DictReader(open(HERE / "config" / "execution" / "run_settings.csv", encoding="utf-8")))
    assert not [r for r in rows if "hash" in r["key"]], rows
    assert "PYTHONHASHSEED" not in (HERE / "run.py").read_text(encoding="utf-8")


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
