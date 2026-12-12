"""Pass-through wrapper of glpsol that records each solve of the A2 and B1 scripts of the model folders.

run.py writes a glpsol.bat that calls this file into the run's workspace folder and puts that folder first on PATH
for the B1 runners, so a runner's own `glpsol ...` command reaches the real solver unchanged (GLPSOL_WRAP_REAL names
it). The -o output file of an earlier solve is deleted before the solver starts, so the header read after the solve
is always this solve's. After the solve, the header of the -o output file (Status and Objective lines) is appended
as one JSON line to the file named by GLPSOL_WRAP_LOG, before the runner reads and deletes that output. Logging never
changes the solver's exit code.
"""
import json
import os
import subprocess
import sys

REAL = os.environ.get("GLPSOL_WRAP_REAL", "glpsol")
HEADER_LINES = 15  # the Status and Objective lines are in the first lines of a glpsol -o file

args = sys.argv[1:]
out = data = None
for i, a in enumerate(args):
    if a == "-o" and i + 1 < len(args):
        out = args[i + 1]
    if a == "-d" and i + 1 < len(args):
        data = args[i + 1]
if out and os.path.exists(out):
    os.remove(out)
rc = subprocess.call([REAL] + args)
try:
    status = objective = None
    if out and os.path.exists(out):
        with open(out, errors="replace") as fh:
            for _ in range(HEADER_LINES):
                line = fh.readline()
                if line.startswith("Status:"):
                    status = line.split(":", 1)[1].strip()
                if line.startswith("Objective:"):
                    objective = line.split(":", 1)[1].strip()
    rec = dict(data=data and os.path.abspath(data), output=out and os.path.abspath(out), returncode=rc, status=status,
               objective=objective, cwd=os.getcwd())
    log = os.environ.get("GLPSOL_WRAP_LOG")
    if log:
        with open(log, "a", newline="\n") as fh:
            fh.write(json.dumps(rec) + "\n")
except Exception as exc:  # logging must never change the solver's result
    sys.stderr.write(f"glpsol_wrap: could not log the solve: {exc}\n")
sys.exit(rc)
