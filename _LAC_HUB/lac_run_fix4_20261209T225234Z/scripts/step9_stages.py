"""Step 6, Stages 1 to 3 (LAC_RUN_FIX4 order): stage_runner.py 1 and 2; the LAC_RUN_FIX3 Stage 3 outputs set aside
(stash_outputs.py, Stage 3 apply removes the FINAL folders); Stage 3 apply and test; capacity_factor_floor.csv; the
FINAL files against LAC_RUN_FIX3 before any solve (stop on a key of category other); the rule A tables; the BAU FINAL
solves (s3_solve.py, reuse of identical files); rule 8 on the NDC and LTS FINAL files (stage3_apply.py
--hold-base-builds) and their comparison (stop on other); the suite at the final point; only with 0 FAIL the NDC and
LTS FINAL solves, the emission cap and the Stage 3 results. One JSON line per step in stage_logs/run/steps.jsonl.
Usage: python -I step9_stages.py <b1 data dir> [--from <step>]"""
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
PY = M.ANACONDA
BAT = str(M.ROOT / 'stage3_run_all.bat')
MODELS = ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT']
FVB = [PY, '-I', str(JOB / 'scripts' / 'final_vs_before.py'), str(M.TMP) + '/before']
STEPS = [('stage1', [sys.executable, '-I', SR, '1']),
         ('stage2', [sys.executable, '-I', SR, '2']),
         ('stash', [PY, '-I', str(JOB / 'scripts' / 'stash_outputs.py')]),
         ('stage3a', [sys.executable, '-I', SR, '3', '--only', '1']),
         ('stage3test', [sys.executable, '-I', SR, '3', '--only', '2']),
         ('cf_floor', [PY, '-I', str(JOB / 'scripts' / 'cf_floor_table.py'), str(JOB / 'capacity_factor_floor.csv'),
                       str(JOB / 'cf_floor_plants.csv')]),
         ('final_compare', FVB + [str(JOB / 'final_vs_before_stage3.csv'), str(JOB / 'final_vs_before_stage3_summary.csv')]),
         ('rule_a_tables', [PY, '-I', str(JOB / 'scripts' / 'rule_a_tables.py'), str(M.TMP) + '/before']),
         ('s3_bau', [PY, '-I', str(JOB / 'scripts' / 's3_solve.py'), 'BAU']),
         ('s3_hold', [PY, 'stage3_apply.py', '--root', '.', '--hold-base-builds']),
         ('final_compare_hold', FVB + [str(JOB / 'final_vs_before_hold.csv'), str(JOB / 'final_vs_before_hold_summary.csv'),
                                       '--scenarios', 'NDC', 'LTS']),
         ('suite', [PY, '-I', 'gates', '--point', 'final', '--models'] + MODELS +
          ['--out', str(JOB / 'gates_final_stage3'), '--jobs', '4', '--b1-data-dir', b1]),
         ('s3_policy', [PY, '-I', str(JOB / 'scripts' / 's3_solve.py'), 'NDC', 'LTS']),
         ('s3_cap', [sys.executable, '-I', SR, '3', '--only', '4']),
         ('s3_results', [sys.executable, '-I', SR, '3', '--only', '5'])]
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
        print('suite FAIL at the final point: NDC and LTS FINAL solves not started', flush=True)
        sys.exit(1)
    if name == 's3_hold' and r.returncode != 0:
        print('rule 8 on the NDC and LTS FINAL files failed: stopped', flush=True)
        sys.exit(1)
    if name.startswith('final_compare'):
        summ = JOB / ('final_vs_before_stage3_summary.csv' if name == 'final_compare' else 'final_vs_before_hold_summary.csv')
        other = sum(int(x['keys']) for x in csv.DictReader(open(summ, encoding='utf-8')) if x['category'] == 'other')
        print(f'{name}: {other} keys of category other', flush=True)
        if other or r.returncode:
            print('FINAL files differ from LAC_RUN_FIX3 outside the allowed keys: stopped before the solves', flush=True)
            sys.exit(1)
    if name in ('stage1', 'stage2', 'stage3a', 's3_bau', 's3_policy') and r.returncode != 0:
        print(f'{name} failed: stopped', flush=True)
        sys.exit(1)
