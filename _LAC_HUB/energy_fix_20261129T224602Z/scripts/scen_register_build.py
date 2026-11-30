"""Step 9.3 (decision k): scenario_difference_register.csv of this job, the register R5 reads (latest job). Every
input that differs between BAU and a policy scenario, in the compiled _0 files (b1 point) and the FINAL files, grouped
by model, parameter, scenario, technology, fuel, emission and year group (history up to the last history year, or
the years after it), with the policy measure or the rule that writes it and its source. Rows of LAC_ALIGN's register
whose key still differs keep their measure text; new keys take the rule of classify(). A group no rule explains is
written as 'no policy measure' (a failure). Usage: py -I scen_register_build.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402

ROOT = M.ROOT
thr = GC.thresholds(ROOT)
last = int(LT.controller('history_end_year'))
cat = {r['scenario']: r['stage3_folder'] for r in GC.catalogue(ROOT) if r['stage3_folder']}
models = [m for m in GC.models(ROOT) if m['model'] in
          ('CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT')]
OLD = {}
for r in csv.DictReader(open(ROOT / '_LAC_HUB/align_20261124T021708Z/scenario_difference_register.csv', encoding='utf-8')):
    OLD[(r['model'], r['parameter'], r['scenario'], r['technology'], r['fuel'], r['emission'], r['year_group'])] = r
COUNTRY = {LT.model_path(c): c for c in LT.countries()}
STAGE3 = set(str(thr['stage3_patched_parameters']).split('|'))
PP = tuple(LT.techs('power_plant_prefix'))
TARGET_IDS = defaultdict(set)
for r in csv.DictReader(open(ROOT / 'inputs/scenarios/scenario_values.csv', encoding='utf-8')):
    TARGET_IDS[(r['country'], r['scenario'])].update(x for x in r['value_id'].split('|') if x)
PUB = defaultdict(set)
for r in csv.DictReader(open(M.JOB / 'published_values_loaded.csv', encoding='utf-8')):
    if r['result'] == 'loaded':
        mi = r['model_input'].split()
        if len(mi) >= 4 and mi[1] == 'Tech_Adoption':
            PUB[(mi[0].rsplit('/', 1)[0], mi[2], mi[3])].add(r['value_id'])


def blend_techs(country):
    out = set()
    for g in ('gasoline_blend', 'diesel_blend'):
        out |= set(LT.emission_map(g, country))
    return out | set(LT.tech_map('blend_supply', country)) | set(LT.tech_map('blend_mixer', country))


def classify(model, p, sc, t, f, e, grp, point):
    c = COUNTRY.get(model)
    key = (model, p, sc, t, f, e, grp)
    if key in OLD and OLD[key]['policy_measure'] != 'no policy measure':
        return OLD[key]['policy_measure'], OLD[key]['source']
    if grp == 'history':
        if c is not None:
            return ('history equalised in the solved data',
                    'scenario_rules.py history rule (years up to 2024 take the BAU value)')
        return ('no policy measure', '')
    if c is not None and t in blend_techs(c):
        ids = sorted({r for r in ('CR-T020', 'CR-T021', 'GUA-T014', 'HON-T024') if r.split('-')[0] in
                      {'CostaRica': 'CR', 'Guatemala': 'GUA', 'Honduras': 'HON'}.get(c, 'x')})
        return ('biofuel blend (lac_tables.apply_blend_rules on inputs/scenarios/blend_shares.csv: mixer ratios, '
                'emission factors x (1 - b), supply cost with the biofuel price)', '|'.join(ids) or 'blend_shares.csv')
    if t == 'STOELE' or (c is not None and t in LT.tech_map('capacity_target_plant', c)):
        ids = sorted(TARGET_IDS.get((c, sc), set()) & {'HON-T093', 'JAM-T120', 'CR-T042', 'CR-T043'})
        return ('published storage or distributed capacity (rule E: minimum = maximum capacity)', '|'.join(ids))
    if t.upper().startswith(PP) and p in STAGE3 | {'TotalAnnualMaxCapacityInvestment'}:
        if point == 'final':
            ids = sorted(TARGET_IDS.get((c, sc), set()))
            return ('Stage 3 rule: power plant activity limits from the Stage 2 controller built from the published '
                    'targets (stage3_apply.py), the release of the share pins and the build rate limits after '
                    'cap_start_year in an emission cap scenario (decisions b and i)',
                    '|'.join(ids) if ids else 'controller shares (no published target: policy shares equal BAU)')
        return ('limits of the scenario workbook (Electrical rows), replaced from 2025 by Stage 3',
                'no published source: stylised measure (Stage 3 writes the plant limits from 2025)')
    if p == 'AnnualEmissionLimit':
        return ('energy emission cap (stage3_emission_cap.py through scenario_rules.set_rows; '
                'inputs/scenarios/scenario_values.csv lever energy_emission_reduction_vs_bau)',
                'ASSUMPTION r (scenario_values.csv)')
    if p in ('ReserveMargin', 'ReserveMarginTagFuel', 'ReserveMarginTagTechnology', 'RETagTechnology', 'RETagFuel'):
        return ('Stage 3 rule (stage3_apply.py)', 'stage_controller.csv')
    if t.startswith(('TR', 'Techs_', 'T4')) or (f.startswith('E6') and p == 'SpecifiedAnnualDemand'):
        ids = sorted(PUB.get((model, sc, t), set()))
        return ('transport measures of the scenario workbook (adoption, mode shift, occupancy, distance)',
                '|'.join(ids) if ids else 'no published source: stylised measure')
    if p == 'SpecifiedAnnualDemand':
        return ('demand measures of the scenario workbook (efficiency, electrification, transport electricity)',
                'no published source: stylised measure')
    if p in ('InputActivityRatio', 'OutputActivityRatio'):
        return ('efficiency measures of the scenario workbook', 'no published source: stylised measure')
    if p in ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit',
             'TotalAnnualMaxCapacity', 'TotalAnnualMinCapacity', 'TotalAnnualMinCapacityInvestment',
             'TotalAnnualMaxCapacityInvestment'):
        return ('limits of the scenario workbook (Electrical rows)', 'no published source: stylised measure')
    if p == 'EmissionActivityRatio':
        return ('emission factors of the scenario workbook (SmartGrid rows)', 'no published source: stylised measure')
    return ('no policy measure', '')


def key_parts(dims, k):
    d = dict(zip(dims, k))
    return d.get('TECHNOLOGY', ''), d.get('FUEL', ''), d.get('EMISSION', ''), d.get('YEAR', '')


rows = {}
nolim = thr['no_limit_at_or_above']
for m in models:
    dims = gmpl.model_dims(str(ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    scen = [s for s in m['scenarios'].split('|') if s]
    for point in ('b1', 'final'):
        if point == 'final' and m['stage3'] != 'yes':
            continue
        files = {}
        for s in scen:
            nm = f'{s}_0' if point == 'b1' else cat.get(s)
            if not nm:
                continue
            f = ROOT / m['path'] / 'Executables' / nm / f'{nm}.txt'
            if f.exists():
                files[s] = gmpl.read_data(str(f), dims)
        base = m.get('base_scenario') or 'BAU'
        if base not in files:
            continue
        db = files[base]
        for s, ds in files.items():
            if s == base:
                continue
            for name, sets in db.dims.items():
                pb, ps = db.params.get(name), ds.params.get(name)
                if pb is None and ps is None:
                    continue
                keys = set(pb.values if pb else {}) | set(ps.values if ps else {})
                for k in keys:
                    a = pb.get(k, 0.0) if pb else 0.0
                    b = ps.get(k, 0.0) if ps else 0.0
                    if a >= nolim and b >= nolim:
                        continue
                    if abs(a - b) <= thr['rel_tol'] * max(abs(a), abs(b)) + thr['abs_tol']:
                        continue
                    t, f_, e, y = key_parts(sets, k)
                    grp = 'history' if y and int(y) <= last else 'policy'
                    rk = (m['path'], name, s, t, f_, e, grp)
                    rr = rows.get(rk)
                    yi = int(y) if y else 0
                    if rr is None:
                        measure, source = classify(m['path'], name, s, t, f_, e, grp, point)
                        rows[rk] = dict(model=m['path'], parameter=name, scenario=s, technology=t, fuel=f_, emission=e,
                                        year_group=grp, cells=1, first_year=yi, last_year=yi, example_year=yi,
                                        bau_value=a, policy_value=b, policy_measure=measure, source=source)
                    else:
                        rr['cells'] += 1
                        rr['first_year'] = min(rr['first_year'], yi)
                        rr['last_year'] = max(rr['last_year'], yi)
out = M.JOB / 'scenario_difference_register.csv'
F = ['model', 'parameter', 'scenario', 'technology', 'fuel', 'emission', 'year_group', 'cells', 'first_year',
     'last_year', 'example_year', 'bau_value', 'policy_value', 'policy_measure', 'source']
# rows of the old register for the models this job does not compile (sector models) are carried unchanged
mine = {m['path'] for m in models}
carried = [r for r in OLD.values() if r['model'] not in mine]
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=F, lineterminator='\n')
    w.writeheader()
    w.writerows(carried)
    w.writerows(sorted(rows.values(), key=lambda r: (r['model'], r['parameter'], r['scenario'], r['technology'],
                                                      r['fuel'], r['emission'], r['year_group'])))
bad = [r for r in rows.values() if r['policy_measure'] == 'no policy measure']
print(len(rows), 'groups,', len(carried), 'carried rows of other models,', len(bad), 'without a policy measure')
for r in bad[:20]:
    print('  no measure:', r['model'], r['parameter'], r['scenario'], r['technology'], r['fuel'], r['emission'],
          r['year_group'], r['first_year'], r['last_year'])
