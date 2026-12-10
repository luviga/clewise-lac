"""Step 6, the second pass after the rule K fix (results point X2 FAIL, Guatemala LTS 2050): the chain of the affected
model only. Stages 1 and 2 (every country; only Guatemala can change), capacity_factor_floor.csv, Stage 3 apply and rule
8 for Guatemala, the FINAL files against LAC_RUN_FIX3 (all models, stop on category other), Guatemala BAU, NDC and LTS
FINAL solves (s3_solve.py, reuse of LAC_RUN_FIX3 outputs where the data file is the same), the suite at the final point,
the emission cap and Stage 3 results; Stage 4 apply of every model (the job tables stay whole; files of the other
models come out as before), the Stage 4 files against LAC_RUN_FIX3, base-check, LTSOPT check, register, suite at final
--stage4, and the Guatemala Stage 4 solves (forced: the Stage 4 outputs in place came from the first pass). One JSON
line per step in stage_logs/run/steps.jsonl (steps named g2_*).
Usage: python -I gua_chain.py [--from <step>]"""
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
C = 'Guatemala'
LOG = JOB / 'stage_logs' / 'run'
env = M.solver_env(os.environ)
env['LAC_RUN'] = 'run2'
env['LAC_SOLVE_LOG'] = str(JOB / 'stage_logs' / 'solve_log_raw.csv')
env['PYTHONIOENCODING'] = 'utf-8'
if M.TMP:
    env['TMP'] = env['TEMP'] = M.TMP
S = JOB / 'scripts'
SR = str(S / 'stage_runner.py')
PY = [M.ANACONDA, '-I']
T = JOB / 'stage_logs' / 'stage4'
LOG4 = str(JOB / 'stage_logs' / 'stage4_solves.csv')
APPLY_LOG = str(T / 'stage4_apply_log.csv')
MODELS = ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT']
SC = ['BAU', 'NDC', 'LTS', 'OPT']
FVB = PY + [str(S / 'final_vs_before.py'), str(M.TMP) + '/before']
STEPS = [
    ('g2_stage1', [M.ANACONDA, '-I', SR, '1']),
    ('g2_stage2', [M.ANACONDA, '-I', SR, '2']),
    ('g2_cf_floor', PY + [str(S / 'cf_floor_table.py'), str(JOB / 'capacity_factor_floor.csv'),
                          str(JOB / 'cf_floor_plants.csv')]),
    ('g2_stage3a', [M.ANACONDA, 'stage3_apply.py', '--root', '.', '--clean', '--uncap-pp-maxcap', '--countries', C]),
    ('g2_stage3test', [M.ANACONDA, 'stage3_test.py', '--root', '.']),
    ('g2_final_compare', FVB + [str(JOB / 'final_vs_before_stage3.csv'), str(JOB / 'final_vs_before_stage3_summary.csv')]),
    ('g2_s3_bau', PY + [str(S / 's3_solve.py'), 'BAU', '--countries', C]),
    ('g2_s3_hold', [M.ANACONDA, 'stage3_apply.py', '--root', '.', '--hold-base-builds', '--countries', C]),
    ('g2_final_compare_hold', FVB + [str(JOB / 'final_vs_before_hold.csv'), str(JOB / 'final_vs_before_hold_summary.csv'),
                                     '--scenarios', 'NDC', 'LTS']),
    ('g2_suite', PY + ['gates', '--point', 'final', '--models'] + MODELS +
     ['--out', str(JOB / 'gates_final_stage3'), '--jobs', '4', '--b1-data-dir', str(ROOT)]),
    ('g2_s3_policy', PY + [str(S / 's3_solve.py'), 'NDC', 'LTS', '--countries', C]),
    ('g2_s3_cap', [M.ANACONDA, '-I', SR, '3', '--only', '4']),
    ('g2_s3_results', [M.ANACONDA, '-I', SR, '3', '--only', '5']),
    ('g2_s4_opt', PY + ['stage4_apply.py', 'opt', '--log', APPLY_LOG, '--classes-out', str(T / 'opt_classes.csv'),
                        '--sets-out', str(T / 'opt_sets.csv'), '--limits-out', str(T / 'opt_limits.csv')]),
    ('g2_s4_ltsopt', PY + ['stage4_apply.py', 'ltsopt', '--log', APPLY_LOG, '--classes-out',
                           str(T / 'ltsopt_classes.csv'), '--sets-out', str(T / 'ltsopt_sets.csv'),
                           '--limits-out', str(T / 'ltsopt_limits.csv')]),
    ('g2_s4_fuel_high', PY + ['stage4_apply.py', 'case', 'fuel_high', '--scenarios'] + SC + ['--log', APPLY_LOG]),
    ('g2_s4_fuel_low', PY + ['stage4_apply.py', 'case', 'fuel_low', '--scenarios'] + SC + ['--log', APPLY_LOG]),
    ('g2_s4_dry_hydro', PY + ['stage4_apply.py', 'case', 'dry_hydro', '--scenarios'] + SC +
     ['--log', APPLY_LOG, '--cells-out', str(T / 'dry_hydro_cells.csv')]),
    ('g2_s4_pace', PY + [str(S / 'pace_limits.py')]),
    ('g2_s4_tables', PY + [str(S / 'stage4_tables.py'), str(T / 'opt_classes.csv'), str(T / 'ltsopt_classes.csv'),
                           str(T / 'opt_limits.csv'), str(T / 'ltsopt_limits.csv')]),
    ('g2_s4_compare', FVB + [str(JOB / 'final_vs_before_stage4.csv'), str(JOB / 'final_vs_before_stage4_summary.csv'),
                             '--scenarios', 'OPT', 'LTSOPT'] +
     [f'{s}_{c}' for c in ('fuel_high', 'fuel_low', 'dry_hydro') for s in SC]),
    ('g2_s4_base_check', PY + ['stage4_apply.py', 'base-check', '--out', str(JOB / 'base_feasibility_check.csv'),
                               '--log', APPLY_LOG]),
    ('g2_s4_ltsopt_check', PY + [str(S / 'ltsopt_check.py')]),
    ('g2_s4_register', PY + [str(S / 'stage4_register_fix.py'), str(T / 'opt_classes.csv'),
                             str(T / 'ltsopt_classes.csv')]),
    ('g2_s4_suite', PY + ['gates', '--point', 'final', '--stage4', '--models'] + MODELS +
     ['--out', str(JOB / 'gates_final_stage4'), '--jobs', '4', '--b1-data-dir', str(ROOT)]),
    ('g2_s4_solves', PY + [str(S / 's4_solve.py'), LOG4, 'opt', 'ltsopt', 'cases', '--countries', C, '--force']),
]
STOP_RC = {'g2_stage3a', 'g2_s3_bau', 'g2_s3_hold', 'g2_s3_policy', 'g2_s4_opt', 'g2_s4_ltsopt', 'g2_s4_base_check',
           'g2_s4_solves'}
SUMM = {'g2_final_compare': 'final_vs_before_stage3_summary.csv', 'g2_final_compare_hold': 'final_vs_before_hold_summary.csv',
        'g2_s4_compare': 'final_vs_before_stage4_summary.csv'}
start = sys.argv[sys.argv.index('--from') + 1] if '--from' in sys.argv else None
go = start is None
for name, cmd in STEPS:
    go = go or name == start
    if not go:
        continue
    t0 = time.time()
    su = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    with open(LOG / f'step9_{name}.log', 'w', encoding='utf-8', newline='\n') as fh:
        r = subprocess.run(cmd, cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT, env=env, stdin=subprocess.DEVNULL)
    rec = dict(step=name, start_utc=su, seconds=round(time.time() - t0, 1), exit=r.returncode)
    if name in SUMM:
        rec['other'] = sum(int(x['keys']) for x in csv.DictReader(open(JOB / SUMM[name], encoding='utf-8'))
                           if x['category'] == 'other')
    if name in ('g2_suite', 'g2_s4_suite'):
        g = JOB / ('gates_final_stage3' if name == 'g2_suite' else 'gates_final_stage4') / 'gate_results.csv'
        rec['fail'] = sum(1 for x in csv.DictReader(open(g, encoding='utf-8')) if x['class'] == 'FAIL')
    with open(LOG / 'steps.jsonl', 'a', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)
    if rec.get('other') or rec.get('fail') or (name in STOP_RC and r.returncode):
        print(f'stopped at {name}', flush=True)
        sys.exit(1)
