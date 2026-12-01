"""Step 1 check of the fix: after the unscaled workbooks are compiled, every compiled NDC value equals the value the
model held before any factor (the original job's unscaled NDC tables, kept before its scaling), and LTS equals NDC in
every key through lts_equals_ndc_until (2035). Usage: python -I check_unscaled.py <folder of the kept unscaled tables>
Prints the differing keys per model; writes work/check_unscaled.csv (model, check, parameter, key, year, a, b)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from pathlib import Path

import hon_lib as L

KEEP = Path(sys.argv[1])
rows = []
for m in L.MODELS:
    d = L.mdir(M.ROOT, m) / 'B1_Output_Params'
    ndc, lts = L.read_folder(d / 'NDC'), L.read_folder(d / 'LTS')
    keep = L.read_folder(KEEP / f'scale_{m}_NDC' / 'unscaled_params')
    a = [x for x in L.diff(keep, ndc)]
    b = [x for x in L.diff(ndc, lts) if (L.year_of(x[0]) or 0) <= 2035]
    rows += [[m, 'NDC against the model value', k[0], L.key_text(k), L.year_of(k), va, vb] for k, va, vb in a]
    rows += [[m, 'LTS against NDC to 2035', k[0], L.key_text(k), L.year_of(k), va, vb] for k, va, vb in b]
    print(m, 'NDC keys differing from the model value', len(a), '; LTS keys differing from NDC to 2035', len(b))
    for k, va, vb in (a + b)[:8]:
        print('   ', k[0], L.key_text(k), L.year_of(k), va, vb)
(M.JOB / 'work').mkdir(exist_ok=True)
L.write_csv(M.JOB / 'work' / 'check_unscaled.csv', ['model', 'check', 'parameter', 'key', 'year', 'a', 'b'], rows)
