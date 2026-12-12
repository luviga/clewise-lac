"""Builder of config/gates/models.csv, the table of models the check suite reads.

One row per OSeMOSYS_Model.txt in the tree (folders whose path holds a part starting with '_' are left out).
Scenario list: rows of the model's own B1_Scenario_Config.xlsx sheet Scenarios with Activated YES, column Reference,
as the B1 runners read it; base scenario: the Name of the row with Base YES.
Kind: energy for the model folders of the country table (config/preparation/Config_country_codes.yaml through
lac_tables; those are the models stage3_apply.py patches), transport for a model whose path holds the text of
models_table_transport_marker, sector otherwise.
Scripts: the A2 compiler and B1 runner of the country table for energy models; otherwise A2_Compiler.py when the
folder holds it, else the first A2_Compiler*.py whose name holds none of models_table_a2_skip_markers, and the first
B1_*Parallel*.py whose name holds none of models_table_b1_skip_markers (all markers in config/gates/thresholds.csv).
model_file_version numbers the distinct OSeMOSYS_Model.txt contents in path order.
Then one row per model of config/execution/model_scripts.csv (models run by their own scripts, in table order): kind
scripts, no A2 compiler or B1 runner, the scenarios of the run (catalogue group in_use) with its base scenario,
model_file_version of the model file its solving step names (numbered after the others). Column checks: empty for a
model the check suite reads; for a model of kind scripts the reason it is left out of the checks (the suite reads
the model file and the B1 tables of the standard layout, which such a model does not have).

    py -I gates/models_table.py            write config/gates/models.csv (from the repository root)
    py -I gates/models_table.py --check    exit 1 when the tracked table differs from the builder's output
    py -I gates/models_table.py --out F    write the table to F
    (py -m gates.models_table works as well; isolated mode leaves the working folder off the import path, so
    `py -I -m gates.models_table` cannot find the package, as for the suite itself)
Run it after every merge that changes a model's scenarios, and commit the result (PIPELINE_WORKFLOW.md)."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import sys
from pathlib import Path

if __package__ in (None, ""):  # run as a file (py -I gates/models_table.py): isolated mode leaves the root off the path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from clewise.gates import config as C
else:
    from . import config as C

ROOT = Path(__file__).resolve().parents[2]
FIELDS = ["model", "path", "kind", "a2_compiler", "b1_runner", "scenarios", "base_scenario", "stage3",
          "model_file_version", "description", "checks"]
SCRIPTS_OUT_OF_CHECKS = ("left out of the checks: the check suite reads the model file and the B1 tables of the "
                         "standard layout, and this model, run by its own scripts, has neither")


def _lac_tables(root: Path):
    spec = importlib.util.spec_from_file_location("lac_tables", str(root / "lac_tables.py"))
    lt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lt)
    return lt


def _markers(thr, key):
    v = thr.get(key, "")
    return [m for m in str(v).split("|") if m]


def _scenarios(xlsx: Path):
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    try:
        ws = wb["Scenarios"]
        it = ws.iter_rows(values_only=True)
        hdr = [str(h).strip() if h is not None else "" for h in next(it)]
        ix = {h: i for i, h in enumerate(hdr)}
        scen, base = [], []
        for r in it:
            if r is None or all(v is None for v in r):
                continue
            ref, act = r[ix["Reference"]], r[ix["Activated"]]
            if str(act).strip().upper() == "YES" and ref is not None and str(ref) != "based":
                scen.append(str(ref))
            if str(r[ix["Base"]]).strip().upper() == "YES":
                base.append(str(r[ix["Name"]]))
        return scen, base
    finally:
        wb.close()


def build(root: Path = ROOT):
    thr = C.thresholds(root)
    lt = _lac_tables(root)
    energy = {lt.model_path(c): c for c in lt.countries()}
    transport = _markers(thr, "models_table_transport_marker")
    a2_skip = _markers(thr, "models_table_a2_skip_markers")
    b1_skip = _markers(thr, "models_table_b1_skip_markers")
    rows, versions = [], {}
    for mf in sorted(C.area(root).rglob("OSeMOSYS_Model.txt")):
        rel = mf.parent.relative_to(C.area(root)).as_posix()
        if rel.startswith("_") or "/_" in rel:
            continue
        d = mf.parent
        if rel in energy:
            c = energy[rel]
            a2, b1, kind = lt.country_value(c, "a2_script"), lt.country_value(c, "b1_script"), "energy"
        else:
            a2s = sorted(p.name for p in d.glob("A2_Compiler*.py")
                         if p.name == "A2_Compiler.py" or not any(k in p.name for k in a2_skip))
            a2 = "A2_Compiler.py" if "A2_Compiler.py" in a2s else a2s[0]
            b1 = sorted(p.name for p in d.glob("B1_*Parallel*.py") if not any(k in p.name for k in b1_skip))[0]
            kind = "transport" if any(k in rel.upper() for k in transport) else "sector"
        scen, base = _scenarios(d / "B1_Scenario_Config.xlsx")
        h = hashlib.sha1(mf.read_bytes()).hexdigest()
        versions.setdefault(h, len(versions) + 1)
        model = rel.split("/")[1] if rel.count("/") >= 1 else rel
        rows.append(dict(model=model, path=rel, kind=kind, a2_compiler=a2, b1_runner=b1, scenarios="|".join(scen),
                         base_scenario=base[0] if base else "", stage3="yes" if kind == "energy" else "no",
                         model_file_version=f"v{versions[h]}",
                         description=f"{kind} model {model}; scenarios activated in its scenario configuration",
                         checks=""))
    for model in dict.fromkeys(r["model"] for r in C.script_steps(root)):
        steps = [r for r in C.script_steps(root) if r["model"] == model]
        mf = next(r["model_file"] for r in steps if r["model_file"])
        h = hashlib.sha1((C.area(root) / steps[0]["path"] / mf).read_bytes()).hexdigest()
        versions.setdefault(h, len(versions) + 1)
        rows.append(dict(model=model, path=steps[0]["path"], kind="scripts", a2_compiler="", b1_runner="",
                         scenarios="|".join(lt.scenarios()), base_scenario=lt.scenario("base"), stage3="no",
                         model_file_version=f"v{versions[h]}",
                         description=f"scripts model {model}; scenarios of the run, steps in its step table",
                         checks=SCRIPTS_OUT_OF_CHECKS))
    return rows


def render(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gates.models_table")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--out", default="")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    text = render(build(root))
    target = root / "config" / "gates" / "models.csv"
    if a.check:
        same = target.exists() and target.read_bytes().decode("utf-8") == text
        print("config/gates/models.csv " + ("equals the builder output" if same else "differs from the builder output"))
        return 0 if same else 1
    out = Path(a.out) if a.out else target
    out.write_bytes(text.encode("utf-8"))
    print(f"{out}: {text.count(chr(10)) - 1} models")
    return 0


if __name__ == "__main__":
    sys.exit(main())
