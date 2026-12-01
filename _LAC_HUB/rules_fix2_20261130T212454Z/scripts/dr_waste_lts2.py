"""Rule 4 for the solid waste routes of RD_WASTE, after 2035. The routes are fixed flows that must add up (lower
limits on every route of one waste stream), so the NDC minus BAU difference is continued on the shares of each
split, not on each flow on its own; a share stays in [0, 1] and every flow is rebuilt from its parent:
  T  = municipal solid waste E5TSWTSW (difference continued as a quantity, not below 0)
  R  = recycled inorganic waste = s_rec x T          (INORG_RCY_OS, INORG_DCOLL, INORG_SS, OSS_INORG)
  N  = not separated = T - R                          (NO_SS)
  C  = collected = s_col x N                          (NO_OSS_BLEND, BLEND_NO_DCOLL);  U = N - C (NO_OSS_NO_COLL, BLEND_NO_COLL)
  LF = sanitary landfill = s_lf x C (LANDFILL);       OD = C - LF (NO_CONTR_OD)
  OB = open burning = s_ob x U (OPEN_BURN);           SC = U - OB (SIT_CLAN)
Each share s(y) after 2035 = s_BAU(y) + ds(2035) + (y - 2035) x (ds(2035) - ds(2030)) / 5, ds = s_NDC - s_BAU, with
the NDC shares read from the scaled NDC rows of B1_Scenario_Config.xlsx and the BAU shares from the compiled BAU.
Only the LTS cells after 2035 of these rows change. Appends to work/scaled_RD_WASTE_lts.csv.
Usage: python -I dr_waste_lts.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_lib as L  # noqa: E402
import dr_wb2 as dr_wb  # noqa: E402  (LAC_RULES_FIX2: lock owner name)
import csv
from openpyxl import load_workbook

mdir = M.ROOT / M.MODELS['RD_WASTE'][0]
wbpath = mdir / 'B1_Scenario_Config.xlsx'
LOW, UP, DEM = 'TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit', 'SpecifiedAnnualDemand'
ITEMS = {'T': [(DEM, 'E5TSWTSW')],
         'R': [(LOW, 'INORG_RCY_OS'), (UP, 'INORG_RCY_OS'), (LOW, 'INORG_DCOLL'), (LOW, 'INORG_SS'), (LOW, 'OSS_INORG')],
         'N': [(LOW, 'NO_SS')], 'C': [(LOW, 'NO_OSS_BLEND'), (LOW, 'BLEND_NO_DCOLL')],
         'U': [(LOW, 'NO_OSS_NO_COLL'), (LOW, 'BLEND_NO_COLL')], 'LF': [(LOW, 'LANDFILL')], 'OD': [(LOW, 'NO_CONTR_OD')],
         'OB': [(LOW, 'OPEN_BURN')], 'SC': [(LOW, 'SIT_CLAN')]}
YEARS = range(2018, 2051)


def bau_flows():
    out = {}
    for v, lst in ITEMS.items():
        par, item = lst[0]
        t = L.keyed(mdir / 'B1_Output_Params' / 'BAU' / f'{par}.csv')
        col = 'FUEL' if par == DEM else 'TECHNOLOGY'
        out[v] = {L.year_of(k): L.num(x) for k, x in t.items() if L.kget(k, col) == item}
    return out


def shares(fl, y):
    T, R, N, C, U, LF, OB = (fl[v][y] for v in ('T', 'R', 'N', 'C', 'U', 'LF', 'OB'))
    return {'rec': R / T if T else 0.0, 'col': C / N if N else 0.0, 'lf': LF / C if C else 0.0, 'ob': OB / U if U else 0.0}


wb0 = load_workbook(wbpath)
ws0 = wb0['Waste']
h = [c.value for c in ws0[1]]
col = {c: i for i, c in enumerate(h) if isinstance(c, str)}
ycol = {int(v): i for i, v in enumerate(h) if isinstance(v, int)}
rows = {}
for r in range(2, ws0.max_row + 1):
    sc = ws0.cell(r, col['Scenario'] + 1).value
    if sc in ('NDC', 'LTS'):
        rows[(sc, ws0.cell(r, col['Parameter'] + 1).value, ws0.cell(r, col['Set'] + 1).value)] = r
ndc = {v: {y: float(ws0.cell(rows[('NDC',) + lst[0]], ycol[y] + 1).value) for y in YEARS} for v, lst in ITEMS.items()}
bau = bau_flows()
s30b, s35b, s30n, s35n = shares(bau, 2030), shares(bau, 2035), shares(ndc, 2030), shares(ndc, 2035)
dT30, dT35 = ndc['T'][2030] - bau['T'][2030], ndc['T'][2035] - bau['T'][2035]
new = {}
for y in range(2036, 2051):
    sb = shares(bau, y)
    s = {k: min(1.0, max(0.0, sb[k] + (s35n[k] - s35b[k]) + (y - 2035) * ((s35n[k] - s35b[k]) - (s30n[k] - s30b[k])) / 5))
         for k in sb}
    T = max(0.0, bau['T'][y] + dT35 + (y - 2035) * (dT35 - dT30) / 5)
    R = s['rec'] * T
    N = T - R
    C = s['col'] * N
    U = N - C
    LF = s['lf'] * C
    OB = s['ob'] * U
    new[y] = {'T': T, 'R': R, 'N': N, 'C': C, 'U': U, 'LF': LF, 'OD': C - LF, 'OB': OB, 'SC': U - OB}
log = []


def fn(wb):
    ws = wb['Waste']
    for v, lst in ITEMS.items():
        for par, item in lst:
            r = rows[('LTS', par, item)]
            for y in range(2036, 2051):
                c = ws.cell(r, ycol[y] + 1)
                val = round(new[y][v], 10)
                log.append(['B1_Scenario_Config.xlsx', 'Waste', c.coordinate, 'LTS', par, item, '', y, bau[v][y], c.value,
                            '', val, 'LTS continuation after 2035 on route shares (dr_waste_lts.py)'])
                c.value = val


dr_wb.edit_values(wbpath, fn)
out = M.JOB / 'work' / 'scaled_RD_WASTE_lts.csv'
keep = []
if out.exists():
    with open(out, encoding='utf-8') as fh:
        rd = csv.reader(fh)
        hdr = next(rd)
        done = {(r[4], r[5], r[7]) for r in log}
        keep = [r for r in rd if (r[4], r[5], r[7]) not in done]
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['workbook', 'sheet', 'cell', 'scenario', 'parameter', 'set', 'set2', 'year', 'BAU_value', 'old_NDC_value',
                'factor', 'new_value', 'rule'])
    w.writerows(keep + log)
print('shares 2035 BAU', {k: round(v, 4) for k, v in s35b.items()}, 'NDC', {k: round(v, 4) for k, v in s35n.items()})
print('2050', {k: round(v, 4) for k, v in new[2050].items()})
