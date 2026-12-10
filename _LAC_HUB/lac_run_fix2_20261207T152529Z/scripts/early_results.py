"""Early check of the Stage 3 results (BAU, NDC and LTS of the energy models, before Stage 4 is solved): the result
tables of results_tables.py for those runs only, written to a scratch folder, and the results point of the suite on
them. Usage: python -I early_results.py <out folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import results_tables as RT  # noqa: E402

if __name__ == '__main__':
    out = Path(sys.argv[1])
    orig = RT.runs
    RT.runs = lambda root: [r for r in orig(root) if not r[2] and r[1] in ('BAU', 'NDC', 'LTS') and r[0]['stage3'] == 'yes']
    RT.main([str(out), '--jobs', '3'])
