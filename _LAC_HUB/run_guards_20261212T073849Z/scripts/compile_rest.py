"""Gate 1a after a stop: compile, in a clone where run.py --to compile_models stopped, the transport and sector models
of config/gates/models.csv from the named model to the end of the table, with run.py's own A2 and B1 steps (the
run name and workspace of the stopped run). The hash seed comes from the environment.

    python -I compile_rest.py <clone> <run name> <first model>
"""
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace


def main():
    clone, name, first = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    spec = importlib.util.spec_from_file_location("clone_run", clone / "run.py")
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    r = R.Run(SimpleNamespace(run_name=name, reference="", start="compile_models", reference_results=""))
    env = r.glpsol_wrap()
    rows = R._csv(clone / "config" / "gates" / "models.csv")
    names = [m["model"] for m in rows]
    for m in rows[names.index(first):]:
        if m["kind"] == "energy":
            continue
        folder = R.LT.area(m["path"])
        r.a2(m["model"], folder, m["a2_compiler"], "direct", False)
        r.b1(m["model"], folder, m["b1_runner"], env)
    r.log(step="compile_models_rest", done=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print("STOPPED", e, flush=True)
        sys.exit(1)
