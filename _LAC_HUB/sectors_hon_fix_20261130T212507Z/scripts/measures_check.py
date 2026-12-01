"""Steps 1.4, 4 and 6.5 of the fix: the published measures (rule 1a) after the factors returned to 1.
1. Every cell of the original job's measure_cells.csv still holds its value in the scenario workbook (NDC rows 2025 to
   2050, LTS rows 2025 to 2035).
2. sector_targets_check.csv of this folder, measures and checks only, read from the compiled inputs:
   clinker factor of cement (InputActivityRatio PROD_CEM CLK_PROD) 0.676 (2030) and 0.665 (2035); raw material input
   1 minus the factor; the cap of traditional clinker equal to the factor (4 decimals) x the upper limit of PROD_CEM,
   rounded up to 4 decimals; solid waste generation (SpecifiedAnnualDemand E5TSWTSW) 0.95 and 0.90 of BAU; rate of use
   of recoverable waste (INORG_SS + ORG_SS over the generation) 0.22 and 0.30; mixed collected waste balance
   (LANDFILL + NO_CONTR_OD = BLEND_NO_DCOLL) in every year 2025 to 2050.
Usage: python -I measures_check.py   Writes sector_targets_check.csv and work/measure_cells_check.csv."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import math

import openpyxl

import hon_lib as L

OLD = M.JOB.parent / 'sectors_hon_20261130T070115Z'
TOL = 1e-4   # the 4-decimal rounding of the runners
LL, UL = 'TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit'

# 1. workbook cells
mc = list(csv.DictReader(open(OLD / 'measure_cells.csv', encoding='utf-8')))
wbs, out1 = {}, []
for r in mc:
    if r['model'] not in wbs:
        wbs[r['model']] = openpyxl.load_workbook(L.mdir(M.ROOT, r['model']) / 'B1_Scenario_Config.xlsx')
    v = wbs[r['model']][r['sheet']][r['cell']].value
    ok = isinstance(v, (int, float)) and abs(float(v) - float(r['new_value'])) < 5e-9
    out1.append([r['model'], r['sheet'], r['cell'], r['scenario'], r['parameter'], r['set'], r['year'], r['new_value'],
                 v, 'equal' if ok else 'differs'])
L.write_csv(M.JOB / 'work' / 'measure_cells_check.csv', ['model', 'sheet', 'cell', 'scenario', 'parameter', 'set',
                                                          'year', 'loaded_value', 'value_now', 'check'], out1)
print('measure cells', len(out1), 'differing', sum(1 for r in out1 if r[-1] != 'equal'))


# 2. compiled values
def get(m, scen):
    return L.read_folder(L.mdir(M.ROOT, m) / 'B1_Output_Params' / scen)


def val(t, p, y, **kw):
    for k, v in t.items():
        if k[0] == p and L.year_of(k) == y and all(dict(k[1]).get(c) == x for c, x in kw.items()):
            return v
    return None


rows = []
ib = get('HON_IPPU', 'BAU')
for s in ('NDC', 'LTS'):
    t = get('HON_IPPU', s)
    for y, pub, vid in ((2030, 0.676, 'HON-S01'), (2035, 0.665, 'HON-S02')):
        f = val(t, 'InputActivityRatio', y, TECHNOLOGY='PROD_CEM', FUEL='CLK_PROD')
        rows.append([vid, 'measure', 'HON_IPPU', s, y, 'clinker factor of cement', pub, f, 'fraction',
                     'equal' if abs(f - pub) < 5e-9 else 'differs', 'InputActivityRatio PROD_CEM CLK_PROD'])
    for y in range(2025, 2051):
        f = val(t, 'InputActivityRatio', y, TECHNOLOGY='PROD_CEM', FUEL='CLK_PROD')
        raw = val(t, 'InputActivityRatio', y, TECHNOLOGY='PROD_CEM', FUEL='RAW_MAT_CEM')
        cem = val(t, UL, y, TECHNOLOGY='PROD_CEM')
        cap = val(t, UL, y, TECHNOLOGY='PROD_CLK_TRAD')
        need = math.ceil(round(f, 4) * cem * 1e4) / 1e4
        rows.append(['HON-S01; HON-S02', 'check', 'HON_IPPU', s, y, 'raw material input = 1 - clinker factor',
                     round(1 - f, 4), raw, 'fraction', 'equal' if abs(raw - (1 - f)) < TOL else 'differs', ''])
        rows.append(['HON-S01; HON-S02', 'check', 'HON_IPPU', s, y,
                     'cap of traditional clinker = clinker factor x cement production, rounded up', need, cap, 'kt',
                     'equal' if abs(cap - need) < TOL else 'differs', f'cement production upper limit {cem}'])
wb_ = get('HON_WASTE', 'BAU')
for s in ('NDC', 'LTS'):
    t = get('HON_WASTE', s)
    for y, pub, vid in ((2030, 0.05, 'HON-T046'), (2035, 0.10, 'HON-T047')):
        b = val(wb_, 'SpecifiedAnnualDemand', y, FUEL='E5TSWTSW')
        g = val(t, 'SpecifiedAnnualDemand', y, FUEL='E5TSWTSW')
        cut = 1 - g / b
        rows.append([vid, 'measure', 'HON_WASTE', s, y, 'solid waste generation cut against BAU', pub, round(cut, 6),
                     'fraction', 'equal within the 4-decimal rounding' if abs(g - b * (1 - pub)) < TOL else 'differs',
                     f'generation BAU {b}, {s} {g}'])
    for y, pub, vid in ((2030, 0.22, 'HON-S04'), (2035, 0.30, 'HON-S05')):
        g = val(t, 'SpecifiedAnnualDemand', y, FUEL='E5TSWTSW')
        sep = val(t, LL, y, TECHNOLOGY='INORG_SS') + val(t, LL, y, TECHNOLOGY='ORG_SS')
        rows.append([vid, 'measure', 'HON_WASTE', s, y, 'rate of use of recoverable waste', pub, round(sep / g, 6),
                     'fraction', 'equal within the 4-decimal rounding' if abs(sep - pub * g) < 2 * TOL else 'differs',
                     f'separated {round(sep, 4)} of {g}'])
    for y in range(2025, 2051):
        lf, od = val(t, LL, y, TECHNOLOGY='LANDFILL'), val(t, LL, y, TECHNOLOGY='NO_CONTR_OD')
        bl = val(t, LL, y, TECHNOLOGY='BLEND_NO_DCOLL')
        rows.append(['HON-S04; HON-S05', 'check', 'HON_WASTE', s, y,
                     'mixed collected waste = LANDFILL + NO_CONTR_OD', bl, round(lf + od, 4), 'kt',
                     'equal within the 4-decimal rounding' if abs(lf + od - bl) < 2 * TOL else 'differs',
                     f'LANDFILL {lf}, NO_CONTR_OD {od}'])
L.write_csv(M.JOB / 'sector_targets_check.csv', ['value_id', 'kind', 'model', 'scenario', 'year', 'quantity',
                                                 'published_or_expected', 'compiled', 'unit', 'result', 'note'], rows)
print('sector_targets_check rows', len(rows), 'differing', sum(1 for r in rows if r[9] == 'differs'))
for r in rows:
    if r[9] == 'differs':
        print('  ', r)
