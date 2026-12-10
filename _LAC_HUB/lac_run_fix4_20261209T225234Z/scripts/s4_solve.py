"""Step 6: the Stage 4 solves of the named steps of stage4_run.py (base, opt, ltsopt, cases) with reuse: a data file
byte for byte the file LAC_RUN_FIX3 solved (the copy in <tmp>/before) whose output is in place is not solved again and
gets a row 'reused' in stage_logs/reused.csv; every other file goes to `stage4_run.py --files ... --jobs 3 --log <log>`
in the order of the plan.
--countries C ...: only the files of these countries; --force: solve them without the reuse test (an output in place
that comes from a data file solved after LAC_RUN_FIX3 is not that run's output).
Usage: python -I s4_solve.py <log csv> <step> [<step> ...] [--countries C ...] [--force]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import os
import subprocess
import sys

sys.path.insert(0, str(M.ROOT))
import stage4_run as R4  # noqa: E402
from s3_solve import log_reused, reusable  # noqa: E402

args = [a for a in sys.argv[1:] if a != '--force']
force = '--force' in sys.argv
only = args[args.index('--countries') + 1:] if '--countries' in args else []
args = args[:args.index('--countries')] if only else args
log, steps = args[0], args[1:]
todo = []
for step, m, s, case, data in R4.plan(M.ROOT, steps, only):
    label = f"{m['model']} {s}{'_' + case if case else ''} ({step})"
    if not force and reusable(data, R4.output_of(data)):
        log_reused(label, data)
        print('reused', label, flush=True)
    else:
        todo.append(str(data))
print(len(todo), 'to solve', flush=True)
rc = 0
if todo:
    env = M.solver_env(os.environ)
    env['LAC_SOLVE_LOG'] = str(M.JOB / 'stage_logs' / 'solve_log_raw.csv')
    env['PYTHONIOENCODING'] = 'utf-8'
    rc = subprocess.run([M.ANACONDA, '-I', 'stage4_run.py', '--files'] + todo + ['--jobs', '3', '--log', log],
                        cwd=str(M.ROOT), env=env, stdin=subprocess.DEVNULL).returncode
sys.exit(rc)
