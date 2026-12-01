"""Step 8.3: compile-only comparison with the baseline, data file by data file and key by key (every parameter):
the compiled _0 files of the eleven models and the 18 FINAL files of the energy chain. Each difference is tied to
the step whose change explains it:
  step 2 (D3)  blend rule: InputActivityRatio of a blend mixer, EmissionActivityRatio of a blended technology,
               VariableCost of a blend supply technology (lac_tables technology groups), any scenario;
  step 3 (D1)  scenario LTS of the energy chain: road transport technologies (classes and groups of the fleet groups,
               names starting TR or Techs_) and the demands of road transport and of the passenger modes
               (SpecifiedAnnualDemand of the fuels the D1 rows write), and every value they feed in the same file;
               and, in the LTS FINAL files, the power plant activity limits of years up to 2035 (Stage 3 takes the
               NDC controller values for LTS through lts_equals_ndc_until);
  step 4 (D2)  the same in RD_ENERGY LTS (the INTRANT classes and their groups are inside the step 3 set);
  step 5       RD_IPPU and RD_WASTE NDC and LTS (D7 measures and the refit of the factor), JAM_WASTE LTS limits after
               2035 (D5);
Anything else is unexplained (compile_diff_unexplained.csv must be empty).
Usage: py -I compile_diff_rf.py <baseline root> <new root>"""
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

base, new = Path(sys.argv[1]), Path(sys.argv[2])
thr = GC.thresholds(M.ROOT)
models = {m['model']: m for m in GC.models(M.ROOT)}
ELEVEN = ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT',
          'RD_IPPU', 'RD_WASTE', 'ECU_WASTE', 'JAM_WASTE']
COUNTRY = {LT.model_path(c): c for c in LT.countries()}
finals = GC.final_folder(M.ROOT)
D1_FUELS = {'CostaRica': ('DEMTRNPAS',), 'Guatemala': ('E6TDPAS', 'E6TRNOMOT'), 'Honduras': ('E6TDPAS', 'E6TRNOMOT'),
            'Ecuador': ('E5TRO',), 'Jamaica': ('E5TRO',)}


def blend_techs(country):
    out = set()
    if not country:
        return out
    for g in ('blend_mixer', 'blend_supply'):
        try:
            out |= set(LT.tech_map(g, country))
        except KeyError:
            pass
    for g in ('gasoline_blend', 'diesel_blend'):
        try:
            out |= set(LT.emission_map(g, country))
        except KeyError:
            pass
    return out


def explain(mname, country, scen, par, key, sets):
    t = key[sets.index('TECHNOLOGY')] if 'TECHNOLOGY' in sets else ''
    f = key[sets.index('FUEL')] if 'FUEL' in sets else ''
    y = int(key[sets.index('YEAR')]) if 'YEAR' in sets else None
    if t and t in blend_techs(country) and par in ('InputActivityRatio', 'EmissionActivityRatio', 'VariableCost'):
        return 'step 2 (D3): blend rule on energy shares'
    energy_chain = mname in ('CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT')
    if energy_chain and scen == 'LTS':
        road = t.startswith('TR') or t.startswith('Techs_')
        dem = bool(f) and par == 'SpecifiedAnnualDemand' and any(f.startswith(p) for p in D1_FUELS.get(country, ()))
        if road or dem:
            return ('step 4 (D2): INTRANT classes and LTS equal to NDC through 2035' if mname == 'RD_ENERGY'
                    else 'step 3 (D1): LTS equals NDC through 2035, then a line to the LTS 2050 value')
    if energy_chain and scen == 'LTS' and y and y <= 2035 and t.startswith(tuple(LT.techs('power_plant_prefix')))             and par in ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit'):
        return 'step 3 (D1): Stage 3 rule, LTS plant limits equal the NDC controller values through 2035'
    if mname in ('RD_IPPU', 'RD_WASTE') and scen in ('NDC', 'LTS'):
        return 'step 5 (D7): exact Dominican measures and refitted factor'
    if mname == 'JAM_WASTE' and scen == 'LTS' and y and y > 2035 and par.startswith('TotalTechnologyAnnualActivity'):
        return 'step 5 (D5): Jamaica waste LTS line after 2035'
    return ''


rows = []
for mname in ELEVEN:
    m = models[mname]
    country = COUNTRY.get(m['path'], 'Jamaica' if mname == 'JAM_TRANSPORT' else '')
    dims = gmpl.model_dims(str(M.ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    files = [(s, f'{s}_0') for s in m['scenarios'].split('|')]
    if m['stage3'] == 'yes':
        files += [(s, finals[s]) for s in m['scenarios'].split('|') if s in finals]
    for scen, folder in files:
        fa = base / m['path'] / 'Executables' / folder / f'{folder}.txt'
        fb = new / m['path'] / 'Executables' / folder / f'{folder}.txt'
        if not fa.exists() or not fb.exists():
            rows.append(dict(model=mname, file=folder, scenario=scen, parameter='(file)', key='', base='' if not fa.exists() else 'present',
                             new='' if not fb.exists() else 'present', explanation=''))
            continue
        da, db = gmpl.read_data(str(fa), dims), gmpl.read_data(str(fb), dims)
        for par, sets in dims.items():
            pa, pb = da.params.get(par), db.params.get(par)
            if pa is None and pb is None:
                continue
            for k in set(pa.values if pa else {}) | set(pb.values if pb else {}):
                a = pa.get(k, None) if pa else None
                b = pb.get(k, None) if pb else None
                a = a if a is not None else (pa.default if pa else 0.0) or 0.0
                b = b if b is not None else (pb.default if pb else 0.0) or 0.0
                if abs(a - b) <= thr['rel_tol'] * max(abs(a), abs(b)) + thr['abs_tol']:
                    continue
                rows.append(dict(model=mname, file=folder, scenario=scen, parameter=par, key='|'.join(k), base=a, new=b,
                                 explanation=explain(mname, country, scen, par, k, sets)))
        sa, sb = {k: tuple(v) for k, v in da.sets.items()}, {k: tuple(v) for k, v in db.sets.items()}
        for k in set(sa) | set(sb):
            if sorted(sa.get(k, ())) != sorted(sb.get(k, ())):
                rows.append(dict(model=mname, file=folder, scenario=scen, parameter=f'set {k}', key='', base=len(sa.get(k, ())),
                                 new=len(sb.get(k, ())), explanation=''))
fields = ['model', 'file', 'scenario', 'parameter', 'key', 'base', 'new', 'explanation']
for name, sel in (('compile_diff.csv', rows), ('compile_diff_unexplained.csv', [r for r in rows if not r['explanation']])):
    with open(M.JOB / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(sel)
c = Counter((r['model'], r['explanation'] or 'UNEXPLAINED') for r in rows)
for k, v in sorted(c.items()):
    print(k, v)
print(len(rows), 'differences;', sum(1 for r in rows if not r['explanation']), 'unexplained')
