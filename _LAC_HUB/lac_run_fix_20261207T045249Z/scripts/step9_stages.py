"""Step 9, Stages 0 to 3: stage_runner.py 0, 1, 2, then Stage 3 apply and test, the suite at the final point (base
scenarios; --b1-data-dir: the compiled files as B1 wrote them, saved in the job tmp folder before Stage 0), and only
with 0 FAIL the Stage 3 solves, emission cap and results. One JSON line per step in stage_logs/run/steps.jsonl.
Usage: python -I step9_stages.py <b1 data dir> [--from stage0|stage1|stage2|stage3a|suite|stage3b]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import datetime
import json
import os
import subprocess
import sys
import time

JOB, ROOT = M.JOB, M.ROOT
b1 = sys.argv[1]
start = sys.argv[sys.argv.index('--from') + 1] if '--from' in sys.argv else None
LOG = JOB / 'stage_logs' / 'run'
LOG.mkdir(parents=True, exist_ok=True)
env = M.solver_env(os.environ)
env['LAC_RUN'] = 'run'
env['LAC_SOLVE_LOG'] = str(JOB / 'stage_logs' / 'solve_log_raw.csv')
env['PYTHONIOENCODING'] = 'utf-8'
if M.TMP:
    env['TMP'] = env['TEMP'] = M.TMP
SR = str(JOB / 'scripts' / 'stage_runner.py')
MODELS = ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT']
STEPS = [('stage0', [sys.executable, '-I', SR, '0']),
         ('stage1', [sys.executable, '-I', SR, '1']),
         ('stage2', [sys.executable, '-I', SR, '2']),
         ('stage3a', [sys.executable, '-I', SR, '3', '--only', '1']),
         ('stage3test', [sys.executable, '-I', SR, '3', '--only', '2']),
         ('suite', [M.ANACONDA, '-I', 'gates', '--point', 'final', '--models'] + MODELS +
          ['--out', str(JOB / 'gates_final_stage3'), '--jobs', '4', '--b1-data-dir', b1]),
         ('stage3b', [sys.executable, '-I', SR, '3', '--from', '3'])]
go = start is None
for name, cmd in STEPS:
    if not go and name == start:
        go = True
    if not go:
        continue
    t0 = time.time()
    su = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    with open(LOG / f'step9_{name}.log', 'w', encoding='utf-8', newline='\n') as fh:
        r = subprocess.run(cmd, cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT, env=env, stdin=subprocess.DEVNULL)
    rec = dict(step=name, start_utc=su, seconds=round(time.time() - t0, 1), exit=r.returncode)
    if name == 'suite':
        rows = list(csv.DictReader(open(JOB / 'gates_final_stage3' / 'gate_results.csv', encoding='utf-8')))
        rec['fail'] = sum(1 for x in rows if x['class'] == 'FAIL')
    with open(LOG / 'steps.jsonl', 'a', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)
    if name == 'suite' and rec['fail']:
        print('suite FAIL at the final point: Stage 3 solves not started', flush=True)
        sys.exit(1)
