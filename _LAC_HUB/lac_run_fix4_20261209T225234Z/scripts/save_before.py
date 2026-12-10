"""Copy the data files (and extract pickles) of the LAC_RUN_FIX3 run in the clone to <tmp>/before, keeping the
relative paths, so they can be compared after this job's rerun. Solver output files are not copied.
Usage: python -I save_before.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import shutil
from pathlib import Path

DIRS = ['CostaRica/CR_ENERGY/t1_confection', 'DominicanRepublic/RD_ENERGY', 'Ecuador/ECU_Energy',
        'Guatemala/GUA_ENERGY', 'Honduras/HON_ENERGY', 'Jamaica/JAM_ENERGY', 'Jamaica/JAM_TRANSPORT']
dst = Path(M.TMP) / 'before'
n = size = 0
for d in DIRS:
    ex = M.ROOT / d / 'Executables'
    for sub in ex.iterdir():
        if not sub.is_dir():
            continue
        for f in sub.iterdir():
            keep = (f.suffix == '.txt' and not f.name.endswith('_output.txt')) or f.name.endswith('.extract.pkl')
            if f.is_file() and keep:
                t = dst / f.relative_to(M.ROOT)
                t.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, t)
                n += 1
                size += f.stat().st_size
print(n, 'files', round(size / 1e6, 1), 'MB')
