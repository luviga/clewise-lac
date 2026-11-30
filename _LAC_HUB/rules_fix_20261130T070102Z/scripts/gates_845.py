"""Gates 8.4 and 8.5 on the compiled files of this job, every parameter, key by key:
  8.4 history identical: no key with a year up to history_end_year where NDC or LTS differs from BAU, in the files the
      solver reads (FINAL files of the energy chain; the compiled _0 files of JAM_TRANSPORT and the sector models);
  8.5 LTS equals NDC through lts_equals_ndc_until (2035): no key where LTS differs from NDC, in the same files.
An upper bound at or above no_limit_at_or_above in both files counts as equal.
Writes history_identity.csv and lts_ndc_check.csv (one row per difference) and prints the counts.
Usage: py -I gates_845.py [model ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402

only = sys.argv[1:] or ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT',
                        'RD_IPPU', 'RD_WASTE', 'ECU_WASTE', 'JAM_WASTE']
thr = GC.thresholds(M.ROOT)
nolim = thr['no_limit_at_or_above']
last = int(LT.controller('history_end_year'))
until = int(LT.controller('lts_equals_ndc_until', '1'))
finals = GC.final_folder(M.ROOT)
models = {m['model']: m for m in GC.models(M.ROOT)}


def load(m, s):
    folder = finals[s] if m['stage3'] == 'yes' else f'{s}_0'
    dims = gmpl.model_dims(str(M.ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    return gmpl.read_data(str(M.ROOT / m['path'] / 'Executables' / folder / f'{folder}.txt'), dims), dims, folder


def diffs(a, b, dims, ymax):
    for p, sets in dims.items():
        if 'YEAR' not in sets:
            continue
        yi = sets.index('YEAR')
        pa, pb = a.params.get(p), b.params.get(p)
        if pa is None and pb is None:
            continue
        for k in set(pa.values if pa else {}) | set(pb.values if pb else {}):
            if int(k[yi]) > ymax:
                continue
            x = pa.get(k, pa.default) if pa else 0.0
            y = pb.get(k, pb.default) if pb else 0.0
            x, y = x or 0.0, y or 0.0
            if x >= nolim and y >= nolim:
                continue
            if abs(x - y) > thr['rel_tol'] * max(abs(x), abs(y)) + thr['abs_tol']:
                yield p, '|'.join(k), k[yi], x, y


hist, ltsn = [], []
for name in only:
    m = models[name]
    sc = m['scenarios'].split('|')
    d = {s: load(m, s) for s in sc}
    base = m['base_scenario']
    for s in sc:
        if s == base:
            continue
        for p, k, y, x, z in diffs(d[base][0], d[s][0], d[s][1], last):
            hist.append(dict(model=name, file=d[s][2], scenario=s, parameter=p, key=k, year=y, bau=x, policy=z))
    if 'NDC' in d and 'LTS' in d:
        for p, k, y, x, z in diffs(d['NDC'][0], d['LTS'][0], d['LTS'][1], until):
            ltsn.append(dict(model=name, file=d['LTS'][2], parameter=p, key=k, year=y, ndc=x, lts=z))
for fname, rows, fields in (('history_identity.csv', hist, ['model', 'file', 'scenario', 'parameter', 'key', 'year', 'bau', 'policy']),
                            ('lts_ndc_check.csv', ltsn, ['model', 'file', 'parameter', 'key', 'year', 'ndc', 'lts'])):
    with open(M.JOB / fname, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(fname, len(rows), 'differences', dict(Counter(r['model'] for r in rows)))
