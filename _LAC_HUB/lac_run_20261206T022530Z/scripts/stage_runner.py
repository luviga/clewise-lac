"""Phase D: run the steps of one pipeline stage with Anaconda Python from the repository root (commands of PIPELINE_WORKFLOW.md),
one log per step in stage_logs/, one JSON line per step in stage_logs/stage_status.jsonl. Batch files by full path.
Usage: py -I scripts/stage_runner.py <0|1|2|3> [--from N] [--only N]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import datetime, json, os, subprocess, sys, time

ROOT = M.ROOT_S
JOB = M.JOB_S
LOG = JOB + '/stage_logs/' + os.environ.get('LAC_RUN', 'baseline')
PY = M.ANACONDA
DEN = r'_STAGE0_OUTPUT\STAGE0_DENOMINATORS.xlsx'
# the Stage 3 command of PIPELINE_WORKFLOW.md: while stage3_apply.py has --skip-orphan-cap, pass it with the
# country the workflow names; once the option is removed (step 4) the command has none
import re as _re  # noqa: E402
_wf = open(M.ROOT / 'PIPELINE_WORKFLOW.md', encoding='utf-8').read()
_m = _re.search(r'stage3_apply\.py --root \. --clean --uncap-pp-maxcap --skip-orphan-cap (\w+)', _wf)
_has = 'skip-orphan-cap' in open(M.ROOT / 'stage3_apply.py', encoding='utf-8').read()
SKIP = ['--skip-orphan-cap', _m.group(1)] if (_m and _has) else []
STEPS = {
    '0': [('stage0_clean', [PY, 'stage0_clean.py', '--confirm']), ('scenario_rules', [PY, 'scenario_rules.py', '--root', '.']), ('stage0_run', [PY, 'stage0_run.py']),
          ('stage0_run_all', ['cmd', '/c', str(M.ROOT / 'stage0_run_all.bat')]), ('stage0_collect_outputs', [PY, 'stage0_collect_outputs.py']),
          ('stage0_capacity_check', [PY, 'stage0_capacity_check.py']), ('stage0_recommend_shares', [PY, 'stage0_recommend_shares.py']),
          ('stage0_test', [PY, 'stage0_test.py'])],
    '1': [('stage1_share_analyzer_v16', [PY, 'stage1_share_analyzer_v16.py']), ('stage1_test_v16', [PY, 'stage1_test_v16.py', '--skip-run'])],
    '2': [('stage2_apply_v2', [PY, 'stage2_apply_v2.py', '--root', '.', '--stage0-denom', DEN]),
          ('stage2_test_v2', [PY, 'stage2_test_v2.py', '--stage0-denom', DEN])],
    '3': [('stage3_apply', [PY, 'stage3_apply.py', '--root', '.', '--clean', '--uncap-pp-maxcap'] + SKIP),
          ('stage3_test', [PY, 'stage3_test.py', '--root', '.']), ('stage3_run_all', ['cmd', '/c', str(M.ROOT / 'stage3_run_all.bat')]),
          ('stage3_emission_cap', [PY, 'stage3_emission_cap.py', '--root', '.', '--glpsol', M.GLPSOL]),
          ('stage3_results', [PY, 'stage3_results.py', '--root', '.'])],
}
st = sys.argv[1]
start = int(sys.argv[sys.argv.index('--from') + 1]) if '--from' in sys.argv else 1
only = int(sys.argv[sys.argv.index('--only') + 1]) if '--only' in sys.argv else None
os.makedirs(LOG, exist_ok=True)
env = dict(os.environ)
env['PATH'] = os.pathsep.join(p for p in env['PATH'].split(os.pathsep) if 'glpsol_wrap' not in p)
env = M.solver_env(env)  # LAC_RUN: glpsol and CPLEX folders first on PATH, so solve.py finds both by name
env.setdefault('LAC_SOLVE_LOG', JOB + '/stage_logs/solve_log_raw.csv')
env['PYTHONIOENCODING'] = 'utf-8'
# LAC_RUN: stage0_clean.py deletes stage0_run_all.bat and stage0_run.py writes it again with a direct glpsol line per
# run; the tracked file (solver line through solve.py) is kept here and put back before the solves
BATS = {n: (M.ROOT / n).read_bytes() for n in ('stage0_run_all.bat', 'stage0_run_all.sh') if (M.ROOT / n).exists()}
for i, (name, cmd) in enumerate(STEPS[st], start=1):
    if i < start or (only and i != only):
        continue
    if st == '0' and name == 'stage0_run_all':
        for n, b in BATS.items():
            (M.ROOT / n).write_bytes(b)
    lf = f'{LOG}/s{st}_{i:02d}_{name}.log'
    t0 = time.time()
    su = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    with open(lf, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('$ ' + ' '.join(os.path.basename(c) if c == PY else c for c in cmd) + '\n')
        fh.flush()
        r = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, env=env, stdin=subprocess.DEVNULL)  # LAC_RUN: the batch files end with pause
    rec = dict(stage=st, step=i, name=name, start_utc=su, seconds=round(time.time() - t0, 1), exit=r.returncode,
               log=os.path.basename(lf))
    with open(f'{LOG}/stage_status.jsonl', 'a', encoding='utf-8') as fh:
        fh.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)
