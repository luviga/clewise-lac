"""Steps 3.1 and 8.5: every compiled key (every parameter) whose LTS value differs from the NDC value in a year up to
lts_equals_ndc_until (stage controller), in the compiled _0 files of the given models.
An upper bound at or above no_limit_at_or_above in both files counts as equal.
Usage: py -I lts_ndc_keys.py <data root> <out.csv> [model ...]
Writes <out.csv> (model, parameter, key, year, ndc, lts) and prints the counts by model and parameter."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402

data_root, out = Path(sys.argv[1]), Path(sys.argv[2])
only = sys.argv[3:] or ['CR_ENERGY', 'RD_ENERGY', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_TRANSPORT']
thr = GC.thresholds(M.ROOT)
until = int(LT.controller('lts_equals_ndc_until', '1'))
nolim = thr['no_limit_at_or_above']
models = {m['model']: m for m in GC.models(M.ROOT)}
if Path(M.TMP or '').joinpath('models_regen.csv').exists():
    models.update({m['model']: m for m in GC.read_csv(Path(M.TMP) / 'models_regen.csv')})
rows = []
for name in only:
    m = models[name]
    dims = gmpl.model_dims(str(M.ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    d = {s: gmpl.read_data(str(data_root / m['path'] / 'Executables' / f'{s}_0' / f'{s}_0.txt'), dims)
         for s in ('NDC', 'LTS')}
    for p, sets in dims.items():
        if 'YEAR' not in sets:
            continue
        yi = sets.index('YEAR')
        pn, pl = d['NDC'].params.get(p), d['LTS'].params.get(p)
        if pn is None and pl is None:
            continue
        for k in sorted(set(pn.values if pn else {}) | set(pl.values if pl else {})):
            if int(k[yi]) > until:
                continue
            a = pn.get(k, 0.0) if pn else 0.0
            b = pl.get(k, 0.0) if pl else 0.0
            if a >= nolim and b >= nolim:
                continue
            if abs(a - b) > thr['rel_tol'] * max(abs(a), abs(b)) + thr['abs_tol']:
                rows.append(dict(model=name, parameter=p, key='|'.join(k), year=k[yi], ndc=a, lts=b))
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['model', 'parameter', 'key', 'year', 'ndc', 'lts'], lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'keys')
for (mm, p), n in sorted(Counter((r['model'], r['parameter']) for r in rows).items()):
    print(f'  {mm} {p}: {n}')
