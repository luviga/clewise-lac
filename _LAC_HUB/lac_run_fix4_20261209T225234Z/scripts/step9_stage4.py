"""Step 6, Stage 4 (LAC_RUN_FIX4: solves through s4_solve.py, reuse of files identical to LAC_RUN_FIX3; the Stage 4
files against LAC_RUN_FIX3 before the base check, stopping on a key of category other). Order: JAM_TRANSPORT base solves; stage4_apply.py opt, ltsopt and the three
cases on BAU, NDC, LTS and OPT; the pace table and the step 4 tables; base-check (0 failures); the LTS-OPT limits
check; the job register of the Stage 4 files; the suite at final --stage4 (0 FAIL); then the solves OPT, LTSOPT and
cases (stage4_run.py, three at a time). One JSON line per step in stage_logs/run/steps.jsonl; stops at a gate.
Usage: python -I step9_stage4.py <b1 data dir> [--from <step>]"""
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
env['LAC_SOLVE_LOG'] = str(JOB / 'stage_logs' / 'solve_log_raw.csv')
env['PYTHONIOENCODING'] = 'utf-8'
if M.TMP:
    env['TMP'] = env['TEMP'] = M.TMP
PY = [M.ANACONDA, '-I']
S = JOB / 'scripts'
T = JOB / 'stage_logs' / 'stage4'
T.mkdir(parents=True, exist_ok=True)
LOG4 = str(JOB / 'stage_logs' / 'stage4_solves.csv')
APPLY_LOG = str(T / 'stage4_apply_log.csv')
MODELS = ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT']
SC = ['BAU', 'NDC', 'LTS', 'OPT']
STEPS = [
    ('s4_base', PY + [str(S / 's4_solve.py'), LOG4, 'base']),
    ('s4_opt', PY + ['stage4_apply.py', 'opt', '--log', APPLY_LOG, '--classes-out', str(T / 'opt_classes.csv'),
                     '--sets-out', str(T / 'opt_sets.csv'), '--limits-out', str(T / 'opt_limits.csv')]),
    ('s4_ltsopt', PY + ['stage4_apply.py', 'ltsopt', '--log', APPLY_LOG, '--classes-out',
                        str(T / 'ltsopt_classes.csv'), '--sets-out', str(T / 'ltsopt_sets.csv'),
                        '--limits-out', str(T / 'ltsopt_limits.csv')]),
    ('s4_fuel_high', PY + ['stage4_apply.py', 'case', 'fuel_high', '--scenarios'] + SC + ['--log', APPLY_LOG]),
    ('s4_fuel_low', PY + ['stage4_apply.py', 'case', 'fuel_low', '--scenarios'] + SC + ['--log', APPLY_LOG]),
    ('s4_dry_hydro', PY + ['stage4_apply.py', 'case', 'dry_hydro', '--scenarios'] + SC + ['--log', APPLY_LOG,
                                                                                       '--cells-out',
                                                                                       str(T / 'dry_hydro_cells.csv')]),
    ('s4_pace', PY + [str(S / 'pace_limits.py')]),
    ('s4_tables', PY + [str(S / 'stage4_tables.py'), str(T / 'opt_classes.csv'), str(T / 'ltsopt_classes.csv'),
                        str(T / 'opt_limits.csv'), str(T / 'ltsopt_limits.csv')]),
    ('s4_compare', PY + [str(S / 'final_vs_before.py'), str(M.TMP) + '/before', str(JOB / 'final_vs_before_stage4.csv'),
                         str(JOB / 'final_vs_before_stage4_summary.csv'), '--scenarios', 'OPT', 'LTSOPT']
     + [f'{s}_{c}' for c in ('fuel_high', 'fuel_low', 'dry_hydro') for s in SC]),
    ('s4_base_check', PY + ['stage4_apply.py', 'base-check', '--out', str(JOB / 'base_feasibility_check.csv'),
                            '--log', APPLY_LOG]),
    ('s4_ltsopt_check', PY + [str(S / 'ltsopt_check.py')]),
    ('s4_register', PY + [str(S / 'stage4_register_fix.py'), str(T / 'opt_classes.csv'),
                          str(T / 'ltsopt_classes.csv')]),
    ('s4_suite', PY + ['gates', '--point', 'final', '--stage4', '--models'] + MODELS +
     ['--out', str(JOB / 'gates_final_stage4'), '--jobs', '4', '--b1-data-dir', b1]),
    ('s4_solves', PY + [str(S / 's4_solve.py'), LOG4, 'opt', 'ltsopt', 'cases']),
]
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
    if name == 's4_suite':
        rows = list(csv.DictReader(open(JOB / 'gates_final_stage4' / 'gate_results.csv', encoding='utf-8')))
        rec['fail'] = sum(1 for x in rows if x['class'] == 'FAIL')
    with open(LOG / 'steps.jsonl', 'a', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)
    if name == 's4_compare':
        other = sum(int(x['keys']) for x in csv.DictReader(open(JOB / 'final_vs_before_stage4_summary.csv',
                                                                encoding='utf-8')) if x['category'] == 'other')
        rec['other'] = other
        print(f'Stage 4 files: {other} keys of category other', flush=True)
    if (name == 's4_suite' and rec['fail']) or (name == 's4_compare' and (rec['other'] or r.returncode)) or             (name in ('s4_base_check', 's4_opt', 's4_ltsopt', 's4_base') and r.returncode != 0):
        print(f'gate or step failed at {name}: stopped', flush=True)
        sys.exit(1)
