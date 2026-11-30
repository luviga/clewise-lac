"""Step 7 (rule 7): scenario_difference_register.csv of this job = every row of LAC_ALIGN's register unchanged plus
one row per policy measure of the Ecuador sector models: each group of compiled inputs (B1_Output_Params, the data the
solver reads) that differs between BAU and NDC or LTS, keyed by model, parameter, scenario, technology, fuel and
emission, with its first and last year, an example, the measure and its rule or value id.
Usage: python -I step7_register.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
from collections import defaultdict

import ecu_lib as L

ALIGN = M.ROOT / '_LAC_HUB' / 'align_20261124T021708Z' / 'scenario_difference_register.csv'
HEAD = ['model', 'parameter', 'scenario', 'technology', 'fuel', 'emission', 'year_group', 'cells', 'first_year',
        'last_year', 'example_year', 'bau_value', 'policy_value', 'policy_measure', 'source']
NDC_RULE = ('ASSUMPTION: the model\'s existing NDC measure stays (rule 1e); the NDC in force (ECU-01, Tabla 3 p.55) '
            'gives sector action lines without a sector figure')
MEASURE = {
    'ECU_IPPU': {
        'InputActivityRatio': 'clinker factor of cement (clinker and other materials per unit of cement)',
        'EmissionActivityRatio': 'process emission factors (ceramics, lime)',
        'SpecifiedAnnualDemand': 'HFC use and process product demands of the scenario workbook',
        'TotalTechnologyAnnualActivityLowerLimit': 'HFC imports and process activities pinned to the scenario demands',
        'TotalTechnologyAnnualActivityUpperLimit': 'HFC imports, clinker production and process activities limited to the scenario demands'},
    'ECU_WASTE': {
        'SpecifiedAnnualDemand': 'solid waste and wastewater treatment demands (landfill gas power, collection, treatment)',
        'TotalTechnologyAnnualActivityLowerLimit': 'shares of solid waste and wastewater routes (composting, recycling, landfill gas power, treatment)',
        'TotalTechnologyAnnualActivityUpperLimit': 'limits of solid waste and wastewater routes',
        'EmissionActivityRatio': 'landfill gas power: methane captured (negative factor)'},
    'ECU_USCUSS': {
        'SpecifiedAnnualDemand': 'land-change demands: avoided deforestation and land conversion (conditional NDC measures)',
        'OutputActivityRatio': 'output row of a non-motorised transport technology carried by the policy tables of the workbook (no land-use or emission effect)'},
    'ECU_AGR': {
        'EmissionActivityRatio': 'livestock and crop emission factors of the scenario workbook (SmartGrid rows; values kept as they are, decision of 23 November)'},
}
scale = {}
for m in L.MODELS:
    f = M.JOB / 'work' / f'scale_{m}_LTS.json'
    if f.exists():
        scale[m] = json.load(open(f, encoding='utf-8'))


def source(m, scen, p, y0, y1):
    if m == 'ECU_AGR':
        return 'ASSUMPTION: ECU_AGR values stay as they are (decision of 23 November); history equal to BAU (rule 5)'
    if scen == 'NDC' or y1 <= 2035:
        return NDC_RULE
    s = scale.get(m)
    txt = f'LTS: equal to NDC through 2035; after 2035 rule 1c scaling towards {", ".join(s["labels"])} ' \
          f'{s["target"]} Mt CO2e in {s["target_year"]} (PLANMICC CC 2070, sector_targets.csv), factor {s["factor"]:.4f}' \
        if s else 'LTS equal to NDC'
    if m == 'ECU_IPPU' and p in ('InputActivityRatio', 'EmissionActivityRatio'):
        txt += '; PLANMICC measures ECU-M201 to ECU-M203 loaded first (rule 1a)'
    return txt


rows = list(csv.DictReader(open(ALIGN, encoding='utf-8')))
out = [[r.get(h, '') for h in HEAD] for r in rows]
added = 0
for m in L.MODELS:
    bau = L.read_folder(M.ROOT / 'Ecuador' / m / 'B1_Output_Params' / 'BAU')
    for scen in ('NDC', 'LTS'):
        pol = L.read_folder(M.ROOT / 'Ecuador' / m / 'B1_Output_Params' / scen)
        grp = defaultdict(list)
        for key, a, b in L.diff(bau, pol):
            a0 = 0.0 if a is None else a
            b0 = 0.0 if b is None else b
            if isinstance(a0, list) or isinstance(b0, list) or L.same(float(a0), float(b0)):
                continue   # a missing row and a row at the default 0 are the same input
            d = dict(key[1])
            grp[(key[0], d.get('TECHNOLOGY', ''), d.get('FUEL', ''), d.get('EMISSION', ''))].append(
                (L.year_of(key) or 0, a0, b0))
        for (p, t, f_, e), items in sorted(grp.items()):
            items.sort()
            y0, y1 = items[0][0], items[-1][0]
            ex = items[0]
            meas = MEASURE.get(m, {}).get(p, f'{p} of the scenario workbook')
            out.append([f'Ecuador/{m}', p, scen, t, f_, e, 'history' if y1 <= L.HISTORY_END else 'projection',
                        len(items), y0, y1, ex[0], ex[1], ex[2], meas, source(m, scen, p, y0, y1)])
            added += 1
with open(M.JOB / 'scenario_difference_register.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(HEAD)
    w.writerows(out)
print(len(rows), 'rows carried,', added, 'rows added')
