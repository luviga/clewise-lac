"""Run the test files of the brief (section 3) with the Anaconda Python from the repository root, one log per file in
stage_logs/<tag>/, and print one line per file: PASS and FAIL counts read from the log.
Usage: python -I run_tests.py <tag>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import os
import re
import subprocess
import sys

tag = sys.argv[1]
LOG = M.JOB / 'stage_logs' / tag
LOG.mkdir(parents=True, exist_ok=True)
PY = M.ANACONDA
DEN = r'_STAGE0_OUTPUT\STAGE0_DENOMINATORS.xlsx'
TESTS = [('test_gates', [PY, 'test_gates.py']), ('test_stage4', [PY, 'test_stage4.py']),
         ('test_ao_safe_save', [PY, 'test_ao_safe_save.py']),
         ('test_ao_cost_repair_manager', [PY, 'test_ao_cost_repair_manager.py']),
         ('test_solve', [PY, 'test_solve.py']), ('stage3_test', [PY, 'stage3_test.py', '--root', '.']),
         ('stage1_test_v16', [PY, 'stage1_test_v16.py', '--skip-run']),
         ('stage2_test_v2', [PY, 'stage2_test_v2.py', '--stage0-denom', DEN])]
only = sys.argv[2:]
env = M.solver_env(os.environ)
env['PYTHONIOENCODING'] = 'utf-8'
rows = []
for name, cmd in TESTS:
    if only and name not in only:
        continue
    with open(LOG / f'{name}.log', 'w', encoding='utf-8', newline='\n') as fh:
        r = subprocess.run(cmd, cwd=str(M.ROOT), stdout=fh, stderr=subprocess.STDOUT, env=env, stdin=subprocess.DEVNULL)
    txt = (LOG / f'{name}.log').read_text(encoding='utf-8', errors='replace')
    p = len(re.findall(r'^\s*(?:\[)?PASS', txt, re.M))
    f = len(re.findall(r'^\s*(?:\[)?FAIL', txt, re.M))
    rows.append(dict(test=name, exit=r.returncode, pass_lines=p, fail_lines=f))
    print(name, 'exit', r.returncode, 'PASS', p, 'FAIL', f, flush=True)
with open(LOG / 'test_counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['test', 'exit', 'pass_lines', 'fail_lines'], lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
