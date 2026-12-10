"""Step 6: the Stage 3 FINAL solves of the named scenarios (the runs of `lac_tables.py solver-runs FINAL`, the list
stage3_run_all.bat reads, each solved with `py -I solve.py -m -d -o` as the batch file does), with reuse: a run whose
data file is byte for byte the file LAC_RUN_FIX3 solved (the copy in <tmp>/before) and whose output is in place is not
solved again and gets a row 'reused' in stage_logs/reused.csv. Stage 3 apply removes the FINAL folders, so the
outputs of LAC_RUN_FIX3 wait in <tmp>/stash (stash_outputs.py): the output of a run whose data file is the same is put
back in place from there, then reused. At most three solves at a time.
Usage: python -I s3_solve.py <scenario> [<scenario> ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import datetime
import filecmp
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = M.ROOT
BEFORE = Path(M.TMP) / 'before'
LOG = M.JOB / 'stage_logs' / 'reused.csv'
env = M.solver_env(os.environ)
env['LAC_SOLVE_LOG'] = str(M.JOB / 'stage_logs' / 'solve_log_raw.csv')
env['PYTHONIOENCODING'] = 'utf-8'


STASH = Path(M.TMP) / 'stash'


def reusable(data, output):
    """True when data is byte for byte its copy in <tmp>/before and its output is in place (put back from the stash
    when it waits there: the output and the files beside it whose names start with it)."""
    rel = Path(data).resolve().relative_to(ROOT)
    b = BEFORE / rel
    if not b.exists() or not filecmp.cmp(str(b), str(data), shallow=False):
        return False
    out = Path(output).resolve()
    st = STASH / out.relative_to(ROOT)
    if not out.exists() and st.exists():
        for f in st.parent.iterdir():
            if f.name.startswith(st.name):
                shutil.move(str(f), str(out.parent / f.name))
    return out.exists()


def log_reused(label, data):
    new = not LOG.exists()
    with open(LOG, 'a', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        if new:
            w.writerow(['time_utc', 'label', 'data_file', 'status'])
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), label,
                    Path(data).resolve().relative_to(ROOT).as_posix(), 'reused'])


def main():
    args = sys.argv[1:]
    only = args[args.index('--countries') + 1:] if '--countries' in args else []
    scen = args[:args.index('--countries')] if only else args
    out = subprocess.run(['py', 'lac_tables.py', 'solver-runs', 'FINAL'] + scen, cwd=str(ROOT), capture_output=True,
                         text=True, env=env, stdin=subprocess.DEVNULL)
    runs = [ln.split('|') for ln in out.stdout.splitlines() if ln.count('|') == 3]
    todo = []
    runs = [r for r in runs if not only or r[0].split()[0] in only]
    for label, model, data, output in runs:
        if reusable(ROOT / data, ROOT / output):
            log_reused(label, ROOT / data)
            print('reused', label, flush=True)
        else:
            todo.append((label, model, data, output))

    def solve(r):
        label, model, data, output = r
        print('Running', label, flush=True)
        p = subprocess.run(['py', '-I', 'solve.py', '-m', model, '-d', data, '-o', output], cwd=str(ROOT), env=env,
                           capture_output=True, text=True, stdin=subprocess.DEVNULL)
        print(p.stdout[-2000:], p.stderr[-2000:], flush=True)
        return label, p.returncode

    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(solve, todo))
    for label, rc in res:
        print(label, 'exit', rc, flush=True)
    print(len(runs), 'runs,', len(todo), 'solved,', len(runs) - len(todo), 'reused', flush=True)
    sys.exit(1 if any(rc for _, rc in res) else 0)


if __name__ == '__main__':
    main()
