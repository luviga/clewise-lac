"""Step 6, before Stage 3 apply (which removes the FINAL folders of the Stage 3 scenarios): move the solver output files
of the Stage 3 FINAL folders of LAC_RUN_FIX3 (<name>_output.txt and the files beside it whose names start with it: the
extract cache and the solver log) to <tmp>/stash, keeping the relative paths, so that a run whose data file comes out
byte for byte the same can have its output put back in place and reused (s3_solve.py). Nothing else is moved.
Usage: python -I stash_outputs.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

dst = Path(M.TMP) / 'stash'
n = 0
for m in S4.models(M.ROOT):
    for s in LT.scenarios():
        d = M.ROOT / m['path'] / 'Executables' / f'{s}_FINAL_0'
        if not d.is_dir():
            continue
        for f in d.iterdir():
            if f.is_file() and f.name.startswith(f'{s}_FINAL_0_output.txt'):
                t = dst / f.relative_to(M.ROOT)
                t.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), str(t))
                n += 1
print(n, 'files moved to', dst)
