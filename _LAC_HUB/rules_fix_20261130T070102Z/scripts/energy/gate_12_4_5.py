"""Gates 12.4 and 12.5.
12.4 history identical: keys of the FINAL files with a year up to the last history year where NDC or LTS differs
     from BAU (every parameter, both no-limit sentinels counted equal) -> history_identity.csv (rows = differences).
12.5 LTS equals NDC through 2035 in every Tech_Adoption, blend and storage value:
     - compiled class shares (gates.targets.ta_share) of every technology with a Tech_Adoption row in LTS, years up to
       2035, in the _0 files;
     - blend shares of inputs/scenarios/blend_shares.csv (lac_tables.blend_shares) for every country and fuel;
     - minimum and maximum capacity of STOELE and the capacity-target plants in the _0 files;
     -> lts_ndc_check.csv (rows = differences).
Usage: py -I gate_12_4_5.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
import pandas as pd  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402
from gates.targets import _lsf, capacity, ta_share  # noqa: E402
from gates.view import View  # noqa: E402

ROOT = M.ROOT
thr = GC.thresholds(ROOT)
last = int(LT.controller('history_end_year'))
until = int(LT.controller('lts_equals_ndc_until', '1'))
cat = {r['scenario']: r['stage3_folder'] for r in GC.catalogue(ROOT) if r['stage3_folder']}
nolim = thr['no_limit_at_or_above']
hist, ltsn = [], []
lsf = _lsf()
for m in GC.models(ROOT):
    if m['model'] not in ('CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT'):
        continue
    dims = gmpl.model_dims(str(ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    if m['stage3'] == 'yes':
        fin = {s: gmpl.read_data(str(ROOT / m['path'] / 'Executables' / cat[s] / f'{cat[s]}.txt'), dims)
               for s in ('BAU', 'NDC', 'LTS')}
        b = fin['BAU']
        for s in ('NDC', 'LTS'):
            for name, sets in b.dims.items():
                if 'YEAR' not in sets:
                    continue
                pb, ps = b.params.get(name), fin[s].params.get(name)
                if pb is None and ps is None:
                    continue
                yi = sets.index('YEAR')
                for k in set(pb.values if pb else {}) | set(ps.values if ps else {}):
                    if int(k[yi]) > last:
                        continue
                    x = pb.get(k, 0.0) if pb else 0.0
                    y = ps.get(k, 0.0) if ps else 0.0
                    if x >= nolim and y >= nolim:
                        continue
                    if abs(x - y) > thr['rel_tol'] * max(abs(x), abs(y)) + thr['abs_tol']:
                        hist.append(dict(model=m['model'], scenario=s, parameter=name, key='|'.join(k), bau=x, policy=y))
    zero = {s: gmpl.read_data(str(ROOT / m['path'] / 'Executables' / f'{s}_0' / f'{s}_0.txt'), dims)
            for s in ('NDC', 'LTS')}
    vn = View(zero['NDC'], zero['NDC'].sets['REGION'][0], thr)
    vl = View(zero['LTS'], zero['LTS'].sets['REGION'][0], thr)
    wb = ROOT / m['path'] / 'B1_Scenario_Config.xlsx'
    try:
        ta = pd.read_excel(wb, sheet_name='Tech_Adoption')
        techs = sorted(set(ta[ta['Scenario'].astype(str) == 'LTS']['Tech_Set'].astype(str)))
    except Exception:
        techs = []
    pub = {r['model_input'].split()[3] for r in csv.DictReader(open(M.JOB / 'published_values_loaded.csv', encoding='utf-8'))
           if r['result'] == 'loaded' and r['model_input'].startswith(m['path'] + '/') and ' Tech_Adoption ' in r['model_input']}
    for t in sorted(pub):
        rn = ta[(ta['Scenario'].astype(str) == 'NDC') & (ta['Tech_Set'].astype(str) == t)]
        rl = ta[(ta['Scenario'].astype(str) == 'LTS') & (ta['Tech_Set'].astype(str) == t)]
        for col in [c for c in ta.columns if str(c) in ('y_ini', 'Restriction_Type') or
                    (str(c).startswith('v_') and int(str(c)[2:]) <= until)]:
            a, c = str(rl.iloc[0][col]), str(rn.iloc[0][col])
            if a != c:
                ltsn.append(dict(model=m['model'], kind='Tech_Adoption cell', item=t, year=col, ndc=c, lts=a))
    for t in techs:
        for y in vl.years:
            if int(y) > until or int(y) <= last:
                continue
            a, c = ta_share(vl, t, y, lsf), ta_share(vn, t, y, lsf)
            if a is not None and c is not None and abs(a - c) > 1e-3:  # limits rounded to 4 digits
                ltsn.append(dict(model=m['model'], kind='Tech_Adoption share' + ('' if t in pub else ' (class without a published value)'),
                                 item=t, year=y, ndc=round(c, 6), lts=round(a, 6)))
    for t in ('STOELE', 'PP_SPV_DG'):
        for y in vl.years:
            if int(y) > until:
                continue
            a, c = capacity(vl, t, y), capacity(vn, t, y)
            if a != c:
                ltsn.append(dict(model=m['model'], kind='capacity (minimum, maximum)', item=t, year=y, ndc=c, lts=a))
for c in LT.countries():
    for f in ('ethanol', 'biodiesel'):
        ys = list(range(2018, until + 1))
        a, b = LT.blend_shares(c, 'LTS', f, ys), LT.blend_shares(c, 'NDC', f, ys)
        for y, x1, x2 in zip(ys, a, b):
            if abs(x1 - x2) > 1e-12:
                ltsn.append(dict(model=c, kind='blend share', item=f, year=y, ndc=x2, lts=x1))
for fname, rows, fields in (('history_identity.csv', hist, ['model', 'scenario', 'parameter', 'key', 'bau', 'policy']),
                            ('lts_ndc_check.csv', ltsn, ['model', 'kind', 'item', 'year', 'ndc', 'lts'])):
    with open(M.JOB / fname, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(fname, len(rows), 'differences')
