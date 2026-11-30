"""Import set-up of the LAC_SECTORS_GUA_FIX scripts. The scripts of the original job
(_LAC_HUB/sectors_gua_20261130T070121Z/scripts) are reused unchanged: this folder comes first on the import path, so
`machine` is the copy beside this file (job folder, work folder and tables of this job), and the original folder
second, for gua_lib, gua_solve, gua_xl, gua_scale_b1, gua_afolu_scale and gua_run. machine.HERE is then pointed at
the original folder, where the append shim and the copied check scripts live. The shared Excel lock is written with
this job's name."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIG = HERE.parents[1] / 'sectors_gua_20261130T070121Z' / 'scripts'
for p in (str(ORIG), str(HERE)):
    if p in sys.path:
        sys.path.remove(p)
sys.path.insert(0, str(ORIG))
sys.path.insert(0, str(HERE))
import machine as M  # noqa: E402

M.HERE = ORIG
M.FIX = HERE
M.WORK = M.JOB / 'work'
M.WORK.mkdir(exist_ok=True)
M.ORIG_JOB = ORIG.parent


def xl():
    import gua_xl
    gua_xl.JOBNAME = 'LAC_SECTORS_GUA_FIX'
    return gua_xl
