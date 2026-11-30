"""Infeasibility search: solve the compiled data file of a scenario with the values of one parameter group taken from
another compiled folder (key by key), one group at a time.
Usage: python -I swap_test.py <model> <scenario> <other B1 folder> <param[,param]> [...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import shutil
import sys
from pathlib import Path

import hon_lib as L
import hon_scale as SC
import hon_solve as S

sys.path.insert(0, str(M.ROOT))
from gates import gmpl  # noqa: E402

model, scen, other = sys.argv[1], sys.argv[2], Path(sys.argv[3])
d = L.mdir(M.ROOT, model)
dims = gmpl.model_dims(str(d / 'OSeMOSYS_Model.txt'))
cur = L.read_folder(d / 'B1_Output_Params' / scen)
oth = L.read_folder(other)
work = Path(M.TMP) / 'swap'
work.mkdir(exist_ok=True)
src = d / 'Executables' / f'{scen}_0' / f'{scen}_0.txt'
for grp in sys.argv[4:]:
    pars = grp.split(',')
    ch = {(k[0], tuple(sorted(k[1]))): v for k, v in oth.items()
          if k[0] in pars and isinstance(v, float) and not L.same(v, cur.get(k))}
    dat = work / 'swap.txt'
    done, left = SC.write_data(src, dat, dims, ch)
    st, obj, rows, secs = S.solve(d / 'OSeMOSYS_Model.txt', dat, 'swap')
    print(grp, 'values swapped', done, 'not found', left, st, obj, flush=True)
