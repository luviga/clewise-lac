"""Gate 1a: compile every model (run.py --to compile_models) in a fresh clone of this repository's current branch,
with PYTHONHASHSEED set to the given seed in the environment of run.py (and so of every compiler and runner).

    python -I compile_with_seed.py <clone folder> <seed>

The clone gets the ignored machine file of this repository (config/execution/machine.local.json). The log of run.py
goes to <clone folder>.log.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]


def main():
    dst, seed = Path(sys.argv[1]), sys.argv[2]
    branch = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip()
    if not dst.exists():
        subprocess.run(["git", "clone", "-q", "--branch", branch, str(ROOT), str(dst)], check=True)
    shutil.copy2(ROOT / "config" / "execution" / "machine.local.json", dst / "config" / "execution")
    env = dict(os.environ, PYTHONHASHSEED=seed)
    with open(str(dst) + ".log", "w", encoding="utf-8") as fh:
        r = subprocess.run([sys.executable, "-I", "run.py", "--to", "compile_models", "--run-name", f"seed{seed}"],
                           cwd=dst, env=env, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    print("exit", r.returncode)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
