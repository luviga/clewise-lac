"""Step 5: copy the compiled data files (Executables/<scenario>_0/<scenario>_0.txt of the six energy models and
JAM_TRANSPORT) to <tmp>/<name>, keeping the relative paths. Usage: python -I save_compiled.py <name>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import shutil
import sys
from pathlib import Path

DIRS = ['CostaRica/CR_ENERGY/t1_confection', 'DominicanRepublic/RD_ENERGY', 'Ecuador/ECU_Energy',
        'Guatemala/GUA_ENERGY', 'Honduras/HON_ENERGY', 'Jamaica/JAM_ENERGY', 'Jamaica/JAM_TRANSPORT']
dst = Path(M.TMP) / sys.argv[1]
n = 0
for d in DIRS:
    for sc in ('BAU', 'NDC', 'LTS'):
        f = M.ROOT / d / 'Executables' / f'{sc}_0' / f'{sc}_0.txt'
        if f.exists():
            t = dst / f.relative_to(M.ROOT)
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, t)
            n += 1
print(n, 'files to', dst)
