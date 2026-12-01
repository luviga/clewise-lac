"""The #20 check suite at the b1 point on GUA_IPPU and GUA_WASTE, from a scratch root (config/gates/models.csv of the
repository is not edited by this job). The scratch root, in the job's temporary folder, holds config, gates, the root
Python files, the CSV tables of every _LAC_HUB job folder (so the suite reads the newest scenario difference
register, as on main), the scripts of the gates job, and the two model folders copied from <model root> (solver output
files left out). config/gates/models.csv of the scratch root is then rebuilt by build_models_table.py of the gates job
(scenario lists from each model's B1_Scenario_Config.xlsx), and the suite runs there.
Usage: python -I gua_suite.py <name> <model root> [--no-job]
  --no-job  leave this job's folder out of the scratch root (baseline: the registers of main only)
Results: <tmp>/gates_<name>/gate_results.csv and gate_summary.csv; per-check counts printed."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import collections
import csv
import os
import shutil
import subprocess
import sys
from pathlib import Path

name, mroot = sys.argv[1], Path(sys.argv[2])
nojob = '--no-job' in sys.argv
R = M.TMP / f'root_{name}'
shutil.rmtree(R, ignore_errors=True)
(R / '_LAC_HUB').mkdir(parents=True)
for d in ('config', 'gates'):
    shutil.copytree(M.ROOT / d, R / d, ignore=shutil.ignore_patterns('__pycache__'))
for f in M.ROOT.glob('*.py'):
    shutil.copy2(f, R / f.name)
for j in (M.ROOT / '_LAC_HUB').iterdir():
    if not j.is_dir() or (nojob and j.name == M.JOB.name):
        continue
    (R / '_LAC_HUB' / j.name).mkdir()
    for f in j.glob('*.csv'):
        shutil.copy2(f, R / '_LAC_HUB' / j.name / f.name)
gj = '_LAC_HUB/gates_20261125T055704Z/scripts'
shutil.copytree(M.HERE / 'gates', R / gj, ignore=shutil.ignore_patterns('__pycache__'))
for m, (path, a2, b1) in M.B1_MODELS.items():
    shutil.copytree(mroot / path, R / path, ignore=shutil.ignore_patterns('*_output.txt', '*_Output.csv', '__pycache__'))
env = dict(os.environ)
env['TMP'] = env['TEMP'] = str(M.TMP)
r = subprocess.run([M.ANACONDA, '-I', str(R / gj / 'build_models_table.py')], cwd=R, capture_output=True, text=True, env=env)
print('models table:', r.returncode, r.stdout[-300:], r.stderr[-300:])
for row in csv.DictReader(open(R / 'config' / 'gates' / 'models.csv', encoding='utf-8')):
    print(' ', row['model'], row['scenarios'])
out = M.TMP / f'gates_{name}'
shutil.rmtree(out, ignore_errors=True)
r = subprocess.run(['py', '-I', 'gates', '--point', 'b1', '--models', *M.B1_MODELS, '--out', str(out), '--jobs', '1'],
                   cwd=R, capture_output=True, text=True, env=env)
print(r.stdout[-500:], r.stderr[-500:])
cnt = collections.Counter()
for row in csv.DictReader(open(out / 'gate_results.csv', encoding='utf-8')):
    cnt[(row['model'], row['check'], row['class'])] += 1
for k, v in sorted(cnt.items()):
    print(*k, v)
