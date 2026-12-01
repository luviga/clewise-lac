"""Step 0: compile-only baseline of the seven models on the unchanged clone, kept outside the repository.

  1. compile_check.py energy (six energy models, A2 and B1 in check mode) and compile_check.py other JAM_TRANSPORT;
  2. stage3_build.py (scenario_rules.py, stage3_apply.py, tracked caps, translation of the 18 FINAL files);
  3. copy every compiled _0 data file of the seven models and the 18 FINAL files into the baseline folder named by
     the first argument, under the same relative paths (the suite reads it with --data-dir).
Usage: py -I baseline.py <baseline folder> [--copy-only]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import shutil
import subprocess
import sys
from pathlib import Path

ROOT, JOB = M.ROOT, M.JOB
S = JOB / 'scripts'
BASE = Path(sys.argv[1])
SEVEN = ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT',
         'RD_IPPU', 'RD_WASTE', 'ECU_WASTE', 'JAM_WASTE']  # LAC_RULES_FIX: the eleven models of the job

if '--copy-only' not in sys.argv:
    for cmd in (['energy'], ['other', 'JAM_TRANSPORT', 'RD_IPPU', 'RD_WASTE', 'ECU_WASTE', 'JAM_WASTE']):
        r = subprocess.run([sys.executable, '-I', str(S / 'compile_check.py')] + cmd, cwd=ROOT)
        print('compile', cmd, 'exit', r.returncode, flush=True)
    r = subprocess.run([sys.executable, '-I', str(S / 'stage3_build.py')], cwd=ROOT)
    print('stage3_build exit', r.returncode, flush=True)

finals = {r['scenario']: r['stage3_folder'] for r in csv.DictReader(
    open(ROOT / 'config' / 'scenarios' / 'scenario_catalogue.csv', encoding='utf-8')) if r['stage3_folder']}
n = 0
for m in csv.DictReader(open(_Mos.environ.get('LAC_MODELS_CSV') or (ROOT / 'config' / 'gates' / 'models.csv'), encoding='utf-8')):
    if m['model'] not in SEVEN:
        continue
    for s in m['scenarios'].split('|'):
        names = [f'{s}_0']
        if m['stage3'] == 'yes' and s in finals:
            names.append(finals[s])
        for nm in names:
            f = ROOT / m['path'] / 'Executables' / nm / f'{nm}.txt'
            if f.exists():
                d = BASE / m['path'] / 'Executables' / nm / f'{nm}.txt'
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, d)
                n += 1
            else:
                print('missing', f, flush=True)
print('copied', n, 'files to', BASE)
