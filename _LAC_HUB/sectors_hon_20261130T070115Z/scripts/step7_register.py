"""Step 7 (rule 7): scenario_difference_register.csv of this job, the Honduras sector models only: one row per group of
compiled inputs (B1_Output_Params, the data the solver reads) that differs between BAU and NDC or LTS, keyed by model,
parameter, scenario, technology, fuel and emission, with its first and last year, an example, the measure and its rule
or value id. A missing row and a row at the declared default of B1_Default_Param.xlsx are the same input.
Usage: python -I step7_register.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
from collections import defaultdict

import pandas as pd

import hon_lib as L
import hon_scale as SC

HEAD = ['model', 'parameter', 'scenario', 'technology', 'fuel', 'emission', 'year_group', 'cells', 'first_year',
        'last_year', 'example_year', 'bau_value', 'policy_value', 'policy_measure', 'source']


def factors(m):
    out = {}
    for f in (M.JOB / 'work').glob(f'scale_{m}_*.json'):
        r = json.load(open(f, encoding='utf-8'))
        out[(r['group'], r['year'])] = r
    return out


def measure_keys():
    out = defaultdict(set)
    for r in csv.DictReader(open(M.JOB / 'work' / 'measure_keys.csv', encoding='utf-8')):
        out[r['model']].add((r['parameter'], r['key']))
    return out


MEAS = measure_keys()
VID = {('HON_IPPU', 'InputActivityRatio'): 'HON-S01, HON-S02 on HON-S03 (clinker factor of cement, rule 1a)',
       ('HON_IPPU', 'TotalTechnologyAnnualActivityUpperLimit'): 'HON-S01, HON-S02 on HON-S03 (traditional clinker '
       'capped at the clinker the cement needs, rule 1a)',
       ('HON_WASTE', 'SpecifiedAnnualDemand'): 'HON-T046, HON-T047 (per capita waste generation, rule 1a)',
       ('HON_WASTE', 'TotalTechnologyAnnualActivityLowerLimit'): 'HON-S04, HON-S05 (rate of use of recoverable '
       'waste) with the mass balance of the collection chains, rule 1a'}
GROUP_TEXT = {'agriculture': 'agriculture measures of the model (crops, livestock, agricultural soils)',
              'land': 'land-use measures of the model (forest, land-use change)',
              'ippu': 'IPPU measures of the model (HFC use, clinker production)',
              'waste': 'waste measures of the model (solid waste routes, wastewater, landfill)'}


def source(m, scen, p, key_text, y0, y1, grp, fx):
    if y1 <= L.HISTORY_END:
        return 'history rule of the runner (years up to 2024 take the BAU value)'
    parts = []
    if (p, key_text) in MEAS.get(m, set()):
        parts.append(VID.get((m, p), 'published measure, rule 1a'))
    elif grp in ('agriculture', 'land', 'ippu', 'waste'):
        f30, f35 = fx.get((grp, 2030)), fx.get((grp, 2035))
        if f30 and f35:
            parts.append(f'rule 1c: NDC measure scaled by {f30["factor"]:.4f} (2030) and {f35["factor"]:.4f} '
                         f'(2035), sector_scaling_hon.csv')
    else:
        parts.append('NDC measure of the model kept as the workbook holds it (rule 1e: no published figure for '
                     'this part of the model)')
    if scen == 'LTS' and y1 > 2035:
        parts.append('LTS after 2035: rule 4a (straight line to the National Decarbonization Plan vision of 2050)'
                     if m == 'HON_AFOLU' else 'LTS after 2035: rule 4b (2030 to 2035 pace continues)')
    return '; '.join(parts)


def defaults(m):
    d = pd.read_excel(L.mdir(M.ROOT, m) / 'B1_Default_Param.xlsx')
    return dict(zip(d.iloc[:, 0].astype(str), d.iloc[:, 1]))


out = []
for m in L.MODELS:
    fx = factors(m)
    dflt = defaults(m)
    bau = L.read_folder(L.mdir(M.ROOT, m) / 'B1_Output_Params' / 'BAU')
    for scen in ('NDC', 'LTS'):
        pol = L.read_folder(L.mdir(M.ROOT, m) / 'B1_Output_Params' / scen)
        grp = defaultdict(list)
        for key, a, b in L.diff(bau, pol):
            dv = float(dflt.get(key[0], 0.0))
            a0 = dv if a is None else a
            b0 = dv if b is None else b
            if isinstance(a0, list) or isinstance(b0, list) or not isinstance(a0, float) or not isinstance(b0, float):
                continue
            if L.same(a0, b0):
                continue
            d = dict(key[1])
            grp[(key[0], d.get('TECHNOLOGY', ''), d.get('FUEL', ''), d.get('EMISSION', ''), L.key_text(key))].append(
                (L.year_of(key) or 0, a0, b0, SC.group_of(m, key)))
        for (p, t, f_, e, kt), items in sorted(grp.items()):
            items.sort()
            y0, y1 = items[0][0], items[-1][0]
            ex = items[0]
            g = ex[3]
            if (p, kt) in MEAS.get(m, set()):
                meas = 'published measure: ' + VID.get((m, p), p)
            elif p in SC.COSTS:
                meas = 'cost of the policy technology (the same cost in every scenario where BAU holds it, rule 6)'
            else:
                meas = GROUP_TEXT.get(g, 'energy and transport measures of the model')
            out.append([L.MODELS[m], p, scen, t, f_, e, 'history' if y1 <= L.HISTORY_END else 'projection',
                        len(items), y0, y1, ex[0], ex[1], ex[2], meas, source(m, scen, p, kt, y0, y1, g, fx)])
L.write_csv(M.JOB / 'scenario_difference_register.csv', HEAD, out)
print(len(out), 'rows')
