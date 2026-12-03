"""glpsol --check (translate the model with the data file and generate the problem; no solve) on every Stage 4 data
file of the energy-chain models, through the check-mode wrapper (glpsol_wrap.py, GLPSOL_CHECK=1), two at a time.
Usage: python -I check_stage4_files.py [--workers 2] [names...]   (names: OPT LTSOPT BAU_fuel_high ...; default all)
Writes glpsol_check_stage4.csv in the job folder (model, scenario, file, translation, rows, columns, seconds)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import stage4_apply as S4  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2
if "--workers" in sys.argv:
    args = [a for a in args if a != str(workers)]
cases = list(dict.fromkeys(r["case"] for r in S4._csv(ROOT / "config" / "scenarios" / "stage4_cases.csv")))
names = args or (["OPT", "LTSOPT"] + [f"{s}_{c}" for s in ("BAU", "NDC", "LTS") for c in cases])
LOG = JOB / "work" / "check_log_stage4.jsonl"
LOG.parent.mkdir(exist_ok=True)
jobs = []
for m in S4.models(ROOT):
    for n in names:
        f = S4.out_path(ROOT, m, n)
        if f.exists():
            jobs.append((m, n, f))


def run(job):
    m, n, f = job
    env = dict(os.environ, GLPSOL_CHECK="1", GLPSOL_CHECK_LOG=str(LOG))
    r = subprocess.run([M.ANACONDA, "-I", str(JOB / "scripts" / "glpsol_wrap.py"), "-m",
                        str(ROOT / m["path"] / "OSeMOSYS_Model.txt"), "-d", str(f)], env=env, capture_output=True,
                       text=True)
    out = r.stdout.strip()
    row = dict(model=m["model"], scenario=n, file=f.relative_to(ROOT).as_posix(),
               translation="translated" if r.returncode == 0 and "translated" in out else "T0", output=out[-160:])
    print(json.dumps(row), flush=True)
    return row


with ThreadPoolExecutor(max_workers=workers) as ex:
    rows = list(ex.map(run, jobs))
dest = JOB / ("glpsol_check_stage4.csv" if not args else f"glpsol_check_stage4_{'_'.join(args)}.csv")
with open(dest, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(len(rows), "files,", sum(r["translation"] == "translated" for r in rows), "translated")
