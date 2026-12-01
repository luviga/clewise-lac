"""Run only check R12 (gates.standard.lts_equals_ndc) on the data files of a folder, for a fast reading between compile
rounds; the full suite gives the counts of record. Usage: python -I r12_quick.py <data root> <b1|final> [model ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
from gates import config as C  # noqa: E402
from gates import gmpl  # noqa: E402
from gates.standard import lts_equals_ndc  # noqa: E402
from gates.view import View  # noqa: E402

data, point, only = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
thr = C.thresholds(M.ROOT)
finals = C.final_folder(M.ROOT)
total = 0
for m in C.models(M.ROOT):
    if only and m['model'] not in only:
        continue
    if point == 'final' and m['stage3'] != 'yes':
        continue
    dims = gmpl.model_dims(str(M.ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    views = {}
    for s in m['scenarios'].split('|'):
        folder = finals.get(s) if point == 'final' else f'{s}_0'
        f = data / m['path'] / 'Executables' / f'{folder}' / f'{folder}.txt'
        if folder and f.exists():
            d = gmpl.read_data(str(f), dims)
            views[s] = View(d, (d.sets.get('REGION') or [''])[0], thr)
    ctx = dict(model=m['model'], point=point, thr=thr, root=M.ROOT, base=m['base_scenario'])
    rows = list(lts_equals_ndc(m, views, ctx, m['stage3'] == 'yes'))
    total += len(rows)
    if rows:
        print(m['model'], len(rows), dict(Counter(r['parameter'] for r in rows)))
        for r in rows[:4]:
            print('   ', r['technology'], r['fuel'], r['year'], r['values'], r['message'])
print('R12 rows:', total)
