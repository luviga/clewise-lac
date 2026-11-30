"""Step 6.3: scenario_difference_register.csv of this job: one row per group of inputs (model, parameter, scenario,
technology, fuel, emission, history or policy years) that differs between BAU and a policy scenario in the compiled
files of this job AND holds a cell this job changed (compile_diff.csv), with the measure behind it. Groups untouched
by this job stay covered by the registers of the earlier folders (R5 reads them together).
Compiled files: the _0 files of the eleven models (b1) and the FINAL files of the energy chain.
Usage: py -I scen_register_rf.py"""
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

thr = GC.thresholds(M.ROOT)
nolim = thr['no_limit_at_or_above']
last = int(LT.controller('history_end_year'))
models = {m['model']: m for m in GC.models(M.ROOT)}
finals = GC.final_folder(M.ROOT)
changed = defaultdict(dict)   # (model path, file, parameter) -> {key: explanation}
for r in csv.DictReader(open(M.JOB / 'compile_diff.csv', encoding='utf-8')):
    p = models[r['model']]['path']
    changed[(p, r['file'], r['parameter'])][r['key']] = r['explanation']
MEASURE = {'step 2': 'biofuel blend as an energy share (lac_tables.blend_shares and apply_blend_rules on '
                     'inputs/scenarios/blend_shares.csv with inputs/scenarios/fuel_heating_values.csv)',
           'step 3': 'LTS equal to NDC through 2035, then a straight line from the NDC 2035 value to the LTS 2050 value',
           'step 4': 'LTS fleet shares of the INTRANT plan in 2050 on a line from the NDC 2035 share (GEN-104)',
           'step 5 (D7)': 'Dominican sector measures exact (DR-SM-01 HFC demand 0.95 x BAU in 2030; DR-SM-02 7 percent '
                          'of municipal solid waste valorised in 2035) and the NDC measures scaled to the published '
                          'sector figure of 2030',
           'step 5 (D5)': 'Jamaica waste LTS limits on a straight line from the NDC 2035 value to the LTS 2050 value'}
SOURCE = {'step 2': 'CR-T020|CR-T021|GUA-T014|AFDC_FUELPROP', 'step 4': 'GEN-104', 'step 5 (D7)': 'DR-01'}
out = []
for (path, folder, par), keys in sorted(changed.items()):
    m = next(x for x in models.values() if x['path'] == path)
    dims = gmpl.model_dims(str(M.ROOT / path / 'OSeMOSYS_Model.txt'))
    if par not in dims:
        continue
    sets = dims[par]
    scen = folder.replace('_FINAL_0', '').replace('_0', '')
    if scen == m['base_scenario']:
        continue
    bfold = finals['BAU'] if folder.endswith('FINAL_0') else 'BAU_0'
    db = gmpl.read_data(str(M.ROOT / path / 'Executables' / bfold / f'{bfold}.txt'), dims)
    dp = gmpl.read_data(str(M.ROOT / path / 'Executables' / folder / f'{folder}.txt'), dims)
    pb, pp = db.params.get(par), dp.params.get(par)
    yi = sets.index('YEAR') if 'YEAR' in sets else None
    grp = defaultdict(list)
    for ks, ex in keys.items():
        k = tuple(ks.split('|'))
        a = pb.get(k, pb.default) if pb else 0.0
        b = pp.get(k, pp.default) if pp else 0.0
        a, b = a or 0.0, b or 0.0
        if a >= nolim and b >= nolim or abs(a - b) <= thr['rel_tol'] * max(abs(a), abs(b)) + thr['abs_tol']:
            continue
        y = int(k[yi]) if yi is not None else None
        t = k[sets.index('TECHNOLOGY')] if 'TECHNOLOGY' in sets else ''
        f = k[sets.index('FUEL')] if 'FUEL' in sets else ''
        e = k[sets.index('EMISSION')] if 'EMISSION' in sets else ''
        grp[(t, f, e, 'history' if y is not None and y <= last else 'policy')].append((y, a, b, ex))
    for (t, f, e, yg), items in sorted(grp.items()):
        items.sort(key=lambda x: (x[0] or 0))
        ex = items[-1][3]
        step = next((s for s in MEASURE if ex.startswith(s)), ex.split(':')[0])
        out.append(dict(model=path, parameter=par, scenario=scen, technology=t, fuel=f, emission=e, year_group=yg,
                        cells=len(items), first_year=items[0][0] or '', last_year=items[-1][0] or '',
                        example_year=items[-1][0] or '', bau_value=items[-1][1], policy_value=items[-1][2],
                        policy_measure=MEASURE.get(step, ex), source=SOURCE.get(step, '')))
fields = ['model', 'parameter', 'scenario', 'technology', 'fuel', 'emission', 'year_group', 'cells', 'first_year',
          'last_year', 'example_year', 'bau_value', 'policy_value', 'policy_measure', 'source']
with open(M.JOB / 'scenario_difference_register.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
    w.writeheader()
    w.writerows(out)
print(len(out), 'register rows')
