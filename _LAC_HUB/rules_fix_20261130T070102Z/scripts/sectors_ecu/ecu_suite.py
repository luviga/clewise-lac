"""Step 8.7: the check suite at the b1 point on the four Ecuador sector models. config/gates/models.csv (which this job
does not edit) still lists the removed scenario names, so the suite runs on a scratch root in the machine's tmp folder:
config, gates and the job tables of the clone, the four model folders (B1_Output_Params, Executables, model file and
scenario workbook), and a models table whose scenario lists are rebuilt from each model's B1_Scenario_Config.xlsx
(sheet Scenarios, Activated YES), as build_models_table.py of the gates job builds them.
Usage: python -I ecu_suite.py <name>   (scratch root <tmp>/root_<name>, results in <tmp>/gates_<name>)"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

import ecu_lib as L

name = sys.argv[1]
tmp = Path(M.TMP)
R = tmp / f'root_{name}'
shutil.rmtree(R, ignore_errors=True)
(R / '_LAC_HUB').mkdir(parents=True)
for d in ('config', 'gates'):
    shutil.copytree(M.ROOT / d, R / d)
for j in (M.ROOT / '_LAC_HUB').iterdir():
    if j.is_dir():
        (R / '_LAC_HUB' / j.name).mkdir()
        for f in j.glob('*.csv'):
            shutil.copy2(f, R / '_LAC_HUB' / j.name / f.name)
for m in L.MODELS:
    src, dst = M.ROOT / 'Ecuador' / m, R / 'Ecuador' / m
    dst.mkdir(parents=True)
    for x in ('B1_Output_Params', 'Executables'):
        shutil.copytree(src / x, dst / x, ignore=shutil.ignore_patterns('*_Input.csv', '*_Output.csv', '*_output.txt'))
    for x in ('OSeMOSYS_Model.txt', 'B1_Scenario_Config.xlsx'):
        shutil.copy2(src / x, dst / x)
f = R / 'config' / 'gates' / 'models.csv'
rows = list(csv.DictReader(open(f, encoding='utf-8')))
for r in rows:
    if r['model'] in L.MODELS:
        sc = pd.read_excel(R / r['path'] / 'B1_Scenario_Config.xlsx', sheet_name='Scenarios')
        r['scenarios'] = '|'.join(str(x) for x, a in zip(sc['Reference'], sc['Activated'])
                                  if str(a).strip().upper() == 'YES')
        print(r['model'], r['scenarios'])
with open(f, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
out = tmp / f'gates_{name}'
r = subprocess.run(['py', '-I', 'gates', '--point', 'b1', '--models', *L.MODELS, '--out', str(out)], cwd=R,
                   capture_output=True, text=True)
print(r.stdout[-400:], r.stderr[-400:])
