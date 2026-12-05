"""Copy every compiled _0 data file of the sixteen models of this job and the 18 FINAL files of the energy chain into a
folder, under the same relative paths (the suite reads it with --data-dir; compile_diff2.py and the solves read it).
Usage: python -I copy_compiled.py <dest folder> [--no-final]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import shutil
import sys
from pathlib import Path

SIXTEEN = ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT',
           'RD_AFOLU', 'RD_IPPU', 'RD_WASTE', 'ECU_AGR', 'ECU_IPPU', 'ECU_USCUSS', 'ECU_WASTE', 'JAM_AFOLU', 'JAM_WASTE']
dest = Path(sys.argv[1])
finals = {r['scenario']: r['stage3_folder'] for r in csv.DictReader(
    open(M.ROOT / 'config' / 'scenarios' / 'scenario_catalogue.csv', encoding='utf-8')) if r['stage3_folder']}
n = 0
for m in csv.DictReader(open(M.ROOT / 'config' / 'gates' / 'models.csv', encoding='utf-8')):
    if m['model'] not in SIXTEEN:
        continue
    for s in m['scenarios'].split('|'):
        names = [f'{s}_0']
        if m['stage3'] == 'yes' and s in finals and '--no-final' not in sys.argv:
            names.append(finals[s])
        for nm in names:
            f = M.ROOT / m['path'] / 'Executables' / nm / f'{nm}.txt'
            if f.exists():
                d = dest / m['path'] / 'Executables' / nm / f'{nm}.txt'
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, d)
                n += 1
            else:
                print('missing', f, flush=True)
print('copied', n, 'files to', dest)
