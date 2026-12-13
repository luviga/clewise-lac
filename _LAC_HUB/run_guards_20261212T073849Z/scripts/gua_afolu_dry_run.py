"""Step 5 dry run: the script steps of GUA_AFOLU (config/execution/model_scripts.csv, in order) in a copy of its
folder, with the glpsol wrapper of the run (clewise/pipeline/glpsol_wrap.py) first on PATH, then every file of the
copy compared with the committed file of the same path (bytes; tracked files only) and the solves of the wrapper log.

    python -I gua_afolu_dry_run.py <scratch folder>

Interpreter and solver paths come from the ignored machine file of the repository (config/execution/machine.local.json).
"""
import csv
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]


def main():
    tmp = Path(sys.argv[1])
    mach = json.loads((ROOT / "config" / "execution" / "machine.local.json").read_text(encoding="utf-8"))
    steps = [r for r in csv.DictReader(open(ROOT / "config" / "execution" / "model_scripts.csv", encoding="utf-8"))]
    path = steps[0]["path"]
    src = ROOT / "areas" / path
    dst = tmp / "model"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    wrap = tmp / "wrap"
    wrap.mkdir(parents=True, exist_ok=True)
    (wrap / "glpsol.bat").write_text(f'@echo off\r\n"{mach["python"]}" -I "{ROOT / "clewise" / "pipeline" / "glpsol_wrap.py"}" '
                                     f'%*\r\nexit /b %ERRORLEVEL%\r\n', encoding="utf-8")
    log = tmp / "solves.jsonl"
    if log.exists():
        log.unlink()
    env = dict(os.environ, PYTHONIOENCODING="utf-8", GLPSOL_WRAP_REAL=mach["glpsol"], GLPSOL_WRAP_LOG=str(log))
    env["PATH"] = os.pathsep.join([str(wrap), str(Path(mach["glpsol"]).parent), env["PATH"]])
    for r in sorted(steps, key=lambda r: int(r["order"])):
        with open(tmp / f"step_{r['order']}.log", "w", encoding="utf-8") as fh:
            p = subprocess.run([mach["python"], r["script"]] + r["arguments"].split(), cwd=dst, env=env, stdout=fh,
                               stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        print("step", r["order"], r["script"], "exit", p.returncode, flush=True)
    for ln in log.read_text(encoding="utf-8").splitlines():
        d = json.loads(ln)
        print("solve", Path(d["data"]).parent.name, d["returncode"], d["status"], d["objective"])
    tracked = subprocess.run(["git", "ls-files", f"areas/{path}"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    diff = []
    for t in tracked:
        rel = t[len(f"areas/{path}/"):]
        a, b = dst / rel, ROOT / t
        if not a.exists() or a.read_bytes() != b.read_bytes():
            diff.append(rel)
    new = [p.relative_to(dst).as_posix() for p in dst.rglob("*") if p.is_file()
           and f"areas/{path}/{p.relative_to(dst).as_posix()}" not in tracked]
    print("tracked files", len(tracked), "differing", len(diff), diff[:20])
    print("new files", new[:20])


if __name__ == "__main__":
    main()
