"""Step 12.3: compile-only comparison of this job's data files with the baseline (compiled on the unchanged clone),
file by file and key by key: every compiled _0 file of the seven models and the 18 FINAL files, parsed by parameter
and index (the declared defaults apply to missing keys). Each difference is tied to a step of the brief by rule:
  2  Tech_Adoption (Costa Rica, Honduras): road transport technologies and groups of NDC and LTS
  3  blends: technologies of technology_types.csv groups gasoline_blend, diesel_blend, blend_supply, blend_mixer
  4  storage and distributed capacity: STOELE, capacity_target_plant technologies
  5  distances: transport technologies, groups and demand fuels of the four models whose distance changed
  6  history: Costa Rica PWRGEO, PWRSPVTRN, PWRWNONS, PWRFOI up to 2024 (6.1); Jamaica T4ELE_HEA (6.3);
     JAM_TRANSPORT activity ratios that only a policy scenario held in history
  7  DiscountRate (7.1, 7.3); Ecuador emission factors (7.2)
  8  scenario files removed (Costa Rica LTSOPT, JAM_TRANSPORT NDP and LTSOPT)
  9  emission cap (AnnualEmissionLimit) and build rate limits (TotalAnnualMaxCapacityInvestment of power plants) of
     the released scenarios (FINAL)
BAU may change only under steps 3, 4, 5, 6, 7 and 8. A difference with no rule, or a BAU difference under step 2 or
9, goes to compile_diff_unexplained.csv. Usage: py -I compile_diff_job.py <baseline root>
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402

BASE = Path(sys.argv[1])
ROOT = M.ROOT
thr = GC.thresholds(ROOT)
last = int(LT.controller('history_end_year'))
cat = {r['scenario']: r['stage3_folder'] for r in GC.catalogue(ROOT) if r['stage3_folder']}
SEVEN = ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT']
models = {m['model']: m for m in GC.models(ROOT)}
COUNTRY = {LT.model_path(c): c for c in LT.countries()}
DIST = {'DominicanRepublic/RD_ENERGY': ('Techs_Buses_Pub', 'Techs_Buses_Tur'), 'Guatemala/GUA_ENERGY': ('Techs_He_Freight',),
        'Honduras/HON_ENERGY': ('Techs_Buses_Tur',), 'Jamaica/JAM_TRANSPORT': ('Techs_Auto', 'Techs_SUV')}
ALLOWED_BAU = {'3', '4', '5', '6', '7', '8'}
BLEND = {}
for c in LT.countries():
    s = set()
    for g in ('gasoline_blend', 'diesel_blend'):
        s |= set(LT.emission_map(g, c))
    s |= set(LT.tech_map('blend_supply', c)) | set(LT.tech_map('blend_mixer', c))
    BLEND[LT.model_path(c)] = s
CONTROLLER_CHANGED = {('Ecuador/ECU_Energy', 'NDC'), ('Ecuador/ECU_Energy', 'LTS'), ('Jamaica/JAM_ENERGY', 'NDC')}
CAPT = {LT.model_path(c): set(LT.tech_map('capacity_target_plant', c)) | {'STOELE'} for c in LT.countries()}


def transport(t, f):
    return t.startswith(('TR', 'Techs_', 'T4')) or f.startswith(('E6', 'E5TR', 'E4'))


def step_of(path, sc, p, t, f, e, y, point):
    yi = int(y) if y else 0
    if p == 'DiscountRate':
        return '7', 'discount rate from B1_Default_Param.xlsx (7.1) and official rates (7.3)'
    if path == 'Ecuador/ECU_Energy' and p == 'EmissionActivityRatio':
        return '7', 'emission factors written with emission_factor_rounding_digits (7.2)'
    if t in BLEND.get(path, set()):
        return '3', 'blend rule on blend_shares.csv (mixer ratios, emission factors, supply cost)'
    if t in CAPT.get(path, set()):
        return '4', 'published storage or distributed capacity (minimum = maximum capacity; Stage 3 capacity-target rule)'
    if path == 'CostaRica/CR_ENERGY/t1_confection' and t in ('PWRGEO', 'PWRSPVTRN', 'PWRWNONS', 'PWRFOI') and yi <= last:
        return '6', 'policy history rows take the BAU values (6.1)'
    if path == 'Jamaica/JAM_ENERGY' and t == 'T4ELE_HEA':
        return '6', 'T4ELE_HEA ratios 0 to 1 (6.3)'
    if path == 'Jamaica/JAM_TRANSPORT' and p in ('InputActivityRatio', 'OutputActivityRatio') and yi <= last and sc != 'BAU':
        return '6', 'policy-only activity ratios set to the BAU default in history (JAM_TRANSPORT runner rule)'
    if point == 'final' and t.upper().startswith(('PP', 'PWR')) and (path, sc) in CONTROLLER_CHANGED and \
            p in ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit'):
        return '2', 'rule E part 6: controller regenerated (Stage 1 and 2 on the tracked Stage 0 outputs)'
    if point == 'final' and p == 'AnnualEmissionLimit':
        return '9', 'energy emission cap with r of scenario_values.csv (9.1)'
    if point == 'final' and p == 'TotalAnnualMaxCapacityInvestment':
        return '9', 'build rate limits of the released plants (9.2)'
    if path in DIST and transport(t, f):
        if path in ('Honduras/HON_ENERGY',) and sc != 'BAU' and not t.startswith(('TRBTUR', 'Techs_Buses_Tur')):
            return '2', 'Tech_Adoption rule E (Honduras)'
        return '5', 'vehicle distance of ' + ', '.join(DIST[path]) + ' and the limits the runners derive from it'
    if path in ('CostaRica/CR_ENERGY/t1_confection', 'Honduras/HON_ENERGY') and sc != 'BAU' and transport(t, f):
        return '2', 'Tech_Adoption rule E'
    return '', ''


def files_of(root, m, point):
    out = {}
    for s in m['scenarios'].split('|') + (['LTSOPT'] if m['model'] == 'CR_ENERGY' else []) + \
            (['NDP', 'LTSOPT'] if m['model'] == 'JAM_TRANSPORT' else []):
        nm = f'{s}_0' if point == 'b1' else cat.get(s)
        if not nm:
            continue
        f = root / m['path'] / 'Executables' / nm / f'{nm}.txt'
        out[s] = f
    return out


rows, unexpl = [], []
F = ['model', 'point', 'scenario', 'parameter', 'technology', 'fuel', 'emission', 'year', 'baseline', 'after', 'step',
     'explained_by']
for name in SEVEN:
    m = models[name]
    dims = gmpl.model_dims(str(ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    for point in ('b1', 'final'):
        if point == 'final' and m['stage3'] != 'yes':
            continue
        fb, fn = files_of(BASE, m, point), files_of(ROOT, m, point)
        for s in sorted(set(fb) | set(fn)):
            a_ex, b_ex = fb.get(s) and fb[s].exists(), fn.get(s) and fn[s].exists()
            if not a_ex and not b_ex:
                continue
            if a_ex != b_ex:
                st = '8' if s in ('LTSOPT', 'NDP') else ''
                r = dict(model=m['path'], point=point, scenario=s, parameter='(file)', technology='', fuel='', emission='',
                         year='', baseline='present' if a_ex else 'absent', after='present' if b_ex else 'absent',
                         step=st, explained_by='scenario deactivated, stray compiled data removed (8)' if st else '')
                rows.append(r)
                if not st:
                    unexpl.append(r)
                continue
            da, dn = gmpl.read_data(str(fb[s]), dims), gmpl.read_data(str(fn[s]), dims)
            for p, sets in da.dims.items():
                pa, pn = da.params.get(p), dn.params.get(p)
                if pa is None and pn is None:
                    continue
                keys = set(pa.values if pa else {}) | set(pn.values if pn else {})
                for k in keys:
                    va = pa.get(k) if pa else None
                    vn = pn.get(k) if pn else None
                    va = 0.0 if va is None else va
                    vn = 0.0 if vn is None else vn
                    if abs(va - vn) <= thr['rel_tol'] * max(abs(va), abs(vn)) + thr['abs_tol']:
                        continue
                    d = dict(zip(sets, k))
                    t, f_, e, y = d.get('TECHNOLOGY', ''), d.get('FUEL', ''), d.get('EMISSION', ''), d.get('YEAR', '')
                    st, why = step_of(m['path'], s, p, t, f_, e, y, point)
                    if s == 'BAU' and st and st not in ALLOWED_BAU:
                        why = f'BAU change under step {st}, which may not change BAU'
                        st = ''
                    r = dict(model=m['path'], point=point, scenario=s, parameter=p, technology=t, fuel=f_, emission=e,
                             year=y, baseline=va, after=vn, step=st, explained_by=why)
                    rows.append(r)
                    if not st:
                        unexpl.append(r)
for fname, data in (('compile_diff.csv', rows), ('compile_diff_unexplained.csv', unexpl)):
    with open(M.JOB / fname, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=F, lineterminator='\n')
        w.writeheader()
        w.writerows(data)
print(len(rows), 'differences,', len(unexpl), 'unexplained')
from collections import Counter  # noqa: E402
for k, n in Counter((r['model'].split('/')[1], r['point'], r['scenario'], r['parameter'], r['step']) for r in rows).most_common(60):
    print(n, k)
print('unexplained groups:')
for k, n in Counter((r['model'].split('/')[1], r['point'], r['scenario'], r['parameter'], r['technology']) for r in unexpl).most_common(80):
    print(n, k)
