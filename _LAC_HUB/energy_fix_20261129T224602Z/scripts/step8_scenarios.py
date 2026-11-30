"""Step 8: Costa Rica LTSOPT and JAM_TRANSPORT NDP and LTSOPT are not among the three scenarios in force (BAU, NDC,
LTS; LTS-OPT is built later in LAC_STAGE4): deactivated in each model's Scenarios sheet (rows kept); their stray
compiled folders are removed by the job (git rm of tracked A2 folders, deletion of untracked data files), and
config/gates/models.csv lists the activated scenarios. Usage: py -I step8_scenarios.py [--dry-run]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import shutil
import subprocess
import sys
from wb_edit import Book

dry = '--dry-run' in sys.argv
STEP = '8 scenario folders'
for model, names in (('CostaRica/CR_ENERGY/t1_confection', ('LTSOPT',)), ('Jamaica/JAM_TRANSPORT', ('NDP', 'LTSOPT'))):
    b = Book(model, 'B1_Scenario_Config.xlsx')
    for n in names:
        b.set('Scenarios', {'Name': n}, 'Activated', 'YES', 'NO',
              dict(year='Activated', parameter='', step=STEP,
                   derivation='scenario not in force (BAU, NDC, LTS are; LTS-OPT is built in LAC_STAGE4): deactivated, '
                              'row kept'))
    b.save(dry)
if dry:
    sys.exit()
R = M.ROOT
for rel in ('Jamaica/JAM_TRANSPORT/A2_Output_Params/NDP', 'Jamaica/JAM_TRANSPORT/A2_Output_Params/LTSOPT'):
    if (R / rel).exists():
        subprocess.run(['git', 'rm', '-r', '-q', '--', rel], cwd=R, check=True)
        if (R / rel).exists():
            shutil.rmtree(R / rel)
        print('removed', rel)
for rel in ('CostaRica/CR_ENERGY/t1_confection/Executables/LTSOPT_0', 'Jamaica/JAM_TRANSPORT/Executables/NDP_0',
            'Jamaica/JAM_TRANSPORT/Executables/LTSOPT_0'):
    if (R / rel).exists():
        shutil.rmtree(R / rel)
        print('removed', rel)
mf = R / 'config/gates/models.csv'
rows = list(csv.DictReader(open(mf, encoding='utf-8', newline='')))
for r in rows:
    if r['model'] in ('CR_ENERGY', 'JAM_TRANSPORT'):
        r['scenarios'] = 'BAU|NDC|LTS'
with open(mf, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('models.csv updated')
