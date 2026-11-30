"""Step 5 and 8.6: solve the compiled data files (Executables/<scenario>_0/<scenario>_0.txt) of the sector models this
job changed, one at a time in a scratch folder, and read status, objective and every AnnualEmissions value (the
solution file is deleted after it is read). Writes solve_status.csv and <out>_emissions.csv in the job folder.
Usage: py -I sector_solve_rf.py <emissions out csv> [model path ...]"""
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

out_em = Path(sys.argv[1])
paths = sys.argv[2:] or ['DominicanRepublic/RD_IPPU', 'DominicanRepublic/RD_WASTE', 'Ecuador/ECU_WASTE', 'Jamaica/JAM_WASTE']
st_rows, em_rows = [], []
for p in paths:
    d = M.ROOT / p
    for dat in sorted((d / 'Executables').glob('*_0/*_0.txt')):
        scen = dat.parent.name[:-2]
        work = Path(tempfile.mkdtemp(dir=M.TMP))
        o = work / 'out.txt'
        t0 = time.time()
        subprocess.run([M.GLPSOL, '-m', str(d / 'OSeMOSYS_Model.txt'), '-d', str(dat), '-o', str(o)], cwd=work,
                       capture_output=True)
        st, obj, em = S.parse(o) if o.exists() else ('NO OUTPUT', '', [])
        shutil.rmtree(work, ignore_errors=True)
        st_rows.append(dict(model=p.split('/')[-1], scenario=scen, status=st, objective=obj, seconds=round(time.time() - t0, 1)))
        for e in em:
            em_rows.append(dict(model=p.split('/')[-1], scenario=scen, emission=e[0], year=e[1], value=e[2]))
        print(st_rows[-1], flush=True)
with open(M.JOB / 'solve_status.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['model', 'scenario', 'status', 'objective', 'seconds'], lineterminator='\n')
    w.writeheader()
    w.writerows(st_rows)
with open(out_em, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['model', 'scenario', 'emission', 'year', 'value'], lineterminator='\n')
    w.writeheader()
    w.writerows(em_rows)
