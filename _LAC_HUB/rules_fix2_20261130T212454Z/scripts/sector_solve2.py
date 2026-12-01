"""Steps 0, 5, 6 and 8.6: solve the compiled data files (Executables/<scenario>_0/<scenario>_0.txt) of sector models one
at a time in a scratch folder and read status, objective and every AnnualEmissions value (the solution file is deleted
after it is read). The data files are read from <data root> (the repository root, or a copy of the compiled files).
Usage: python -I sector_solve2.py <out folder> <data root> <model path> [model path ...] [--scen BAU,NDC,LTS]
Writes <out folder>/solve_status.csv and <out folder>/emissions.csv (appending rows of models already there are
replaced)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import ecu_solve as S

args = [a for a in sys.argv[1:] if not a.startswith('--')]
scen_only = None
for a in sys.argv:
    if a.startswith('--scen='):
        scen_only = a.split('=', 1)[1].split(',')
out, data_root, paths = Path(args[0]), Path(args[1]), args[2:]
out.mkdir(parents=True, exist_ok=True)
names = {p.split('/')[-1] for p in paths}


def keep(f, field):
    if not f.exists():
        return []
    return [r for r in csv.DictReader(open(f, encoding='utf-8')) if r[field] not in names]


st_rows = keep(out / 'solve_status.csv', 'model')
em_rows = keep(out / 'emissions.csv', 'model')
for p in paths:
    d = data_root / p
    model = p.split('/')[-1]
    for dat in sorted((d / 'Executables').glob('*_0/*_0.txt')):
        scen = dat.parent.name[:-2]
        if scen.endswith('_FINAL') or (scen_only and scen not in scen_only):
            continue
        work = Path(tempfile.mkdtemp(dir=str(M.GATES_TMP)))
        o = work / 'out.txt'
        t0 = time.time()
        subprocess.run([M.GLPSOL, '-m', str(M.ROOT / p / 'OSeMOSYS_Model.txt'), '-d', str(dat), '-o', str(o)],
                       cwd=work, capture_output=True)
        st, obj, em = S.parse(o) if o.exists() else ('NO OUTPUT', '', [])
        shutil.rmtree(work, ignore_errors=True)
        st_rows.append(dict(model=model, scenario=scen, status=st, objective=obj, seconds=round(time.time() - t0, 1)))
        for e in em:
            em_rows.append(dict(model=model, scenario=scen, emission=e[0], year=e[1], value=e[2]))
        print(st_rows[-1], flush=True)
        with open(out / 'solve_status.csv', 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=['model', 'scenario', 'status', 'objective', 'seconds'], lineterminator='\n')
            w.writeheader()
            w.writerows(st_rows)
        with open(out / 'emissions.csv', 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=['model', 'scenario', 'emission', 'year', 'value'], lineterminator='\n')
            w.writeheader()
            w.writerows(em_rows)
