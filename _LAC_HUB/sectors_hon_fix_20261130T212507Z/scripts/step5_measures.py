"""Step 5, rule 1a: published sector measures with a lever, loaded exact in their year into the NDC and LTS rows of
the scenario workbooks (years 2025 to 2050 for NDC, 2025 to 2035 for LTS; LTS after 2035 follows rule 4b in step 6).
A measure runs on a straight line from its 2024 value to its first published year, between published years, and is
held after the last one.

HON_IPPU, clinker factor of cement (HON-S01, HON-S02 on HON-S03): the BTR clinker fraction 0.75 minus 7.4
  percentage points in 2030 (0.676) and minus 8.5 in 2035 (0.665). Lever: InputActivityRatio of PROD_CEM for CLK_PROD;
  RAW_MAT_CEM takes 1 minus the clinker factor (the two inputs make one unit of cement, as in the BAU rows).
HON_WASTE, per capita solid waste generation (HON-T046, HON-T047): 5 percent below the baseline in 2030 and 10
  percent in 2035; the baseline is the BAU generation of the same year (population is the same in every scenario,
  so a per capita cut is the same cut of the total). Lever: SpecifiedAnnualDemand of E5TSWTSW = BAU x (1 - cut).
HON_WASTE, rate of use of recoverable waste (HON-S04, HON-S05): 22 percent in 2030 and 30 percent in 2035 of the
  generated waste, from the BAU rate of 2024 (separated inorganic plus organic waste over the total). Lever: the lower
  activity limits of the separation chains (INORG_SS, INORG_DCOLL, OSS_INORG, INORG_RCY_OS and ORG_SS, ORG_DCOLL,
  OSS_ORG, COMPOST), split between inorganic and organic as the model's NDC rows split them in the same year.
  The chains that follow take the mass balance: NO_SS = generation - separated; BLEND_NO_DCOLL = NO_OSS_BLEND = NO_SS -
  BLEND_NO_COLL; LANDFILL and NO_CONTR_OD share BLEND_NO_DCOLL as the NDC rows share it (that share is a model
  measure, scaled in step 5 by rule 1c).
Writes measure_cells.csv (model, workbook, sheet, cell, scenario, parameter, set, year, old value, new value, value
id, formula) and work/measure_keys.csv (compiled keys of the measure cells, excluded from the scaling).
Usage: python -I step5_measures.py [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import math
import sys

import openpyxl

import hon_lib as L
import hon_xl

DRY = '--dry' in sys.argv
YEARS = list(range(2025, 2051))


def line(y, pts):
    """Straight line through (year, value) points, held after the last."""
    pts = sorted(pts)
    if y >= pts[-1][0]:
        return pts[-1][1]
    for (y0, v0), (y1, v1) in zip(pts, pts[1:]):
        if y0 <= y <= y1:
            return v0 + (v1 - v0) * (y - y0) / (y1 - y0)
    return pts[0][1]


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def compiled(model, scen, par, col, item):
    out = {}
    for (p, k), v in L.read_folder(L.mdir(M.ROOT, model) / 'B1_Output_Params' / scen).items():
        if p == par and dict(k).get(col) == item:
            out[L.year_of((p, k))] = v
    return out


def rows_of(ws, par, item):
    h = headers(ws)
    setc = h.get('Set') or h.get('Tech_Set')
    return [r for r in range(2, ws.max_row + 1) if ws.cell(r, h['Parameter']).value == par
            and str(ws.cell(r, setc).value) == item and ws.cell(r, h['Scenario']).value in ('NDC', 'LTS')]


cells, keys = [], []


def write(model, ws, par, item, setcol, vals, vid, formula):
    h = headers(ws)
    for r in rows_of(ws, par, item):
        sc = ws.cell(r, h['Scenario']).value
        for y, v in vals.items():
            if sc == 'LTS' and y > 2035:
                continue
            c = ws.cell(r, h[y])
            new = round(v, 4)
            cells.append([model, 'B1_Scenario_Config.xlsx', ws.title, c.coordinate, sc, par, item, y, c.value, new,
                          vid, formula])
            c.value = new
    kt = f'{setcol}={item}' + (';MODE_OF_OPERATION=1' if par in ('InputActivityRatio',) else '')
    if par == 'InputActivityRatio':
        kt = f'TECHNOLOGY=PROD_CEM;FUEL={item};MODE_OF_OPERATION=1'
    for y in vals:
        keys.append([model, par, kt, y])


def ippu():
    m = 'HON_IPPU'
    f = L.mdir(M.ROOT, m) / 'B1_Scenario_Config.xlsx'
    wb = openpyxl.load_workbook(f)
    ws = wb['IPPU']
    base = 0.75
    clk = {y: line(y, [(2024, base), (2030, base - 0.074), (2035, base - 0.085)]) for y in YEARS}
    write(m, ws, 'InputActivityRatio', 'CLK_PROD', 'FUEL', clk, 'HON-S01; HON-S02; HON-S03',
          'straight line from 0.75 (2024) to 0.75 - 0.074 (2030) and 0.75 - 0.085 (2035), held after')
    write(m, ws, 'InputActivityRatio', 'RAW_MAT_CEM', 'FUEL', {y: 1 - v for y, v in clk.items()},
          'HON-S01; HON-S02; HON-S03', '1 minus the clinker factor of the same year')
    # the NDC caps traditional clinker production at the clinker the cement demand needs (clinker factor x cement
    # production, as its own rows do: 0.75 x 2947.946 = 2210.96 in 2025); the cap follows the loaded factor, rounded
    # up to 4 decimals so the cap never falls below the need
    cem = compiled(m, 'NDC', 'TotalTechnologyAnnualActivityUpperLimit', 'TECHNOLOGY', 'PROD_CEM')
    write(m, ws, 'TotalTechnologyAnnualActivityUpperLimit', 'PROD_CLK_TRAD', 'TECHNOLOGY',
          {y: math.ceil(round(clk[y], 4) * cem[y] * 1e4) / 1e4 for y in YEARS}, 'HON-S01; HON-S02; HON-S03',
          'clinker factor (as the runner rounds it, 4 decimals) x upper limit of PROD_CEM (cement production), rounded up to 4 decimals')
    if not DRY:
        hon_xl.save(wb, f)


def waste():
    m = 'HON_WASTE'
    f = L.mdir(M.ROOT, m) / 'B1_Scenario_Config.xlsx'
    wb = openpyxl.load_workbook(f)
    ws = wb['Waste']
    LL = 'TotalTechnologyAnnualActivityLowerLimit'
    dem_b = compiled(m, 'BAU', 'SpecifiedAnnualDemand', 'FUEL', 'E5TSWTSW')
    inorg_b = compiled(m, 'BAU', LL, 'TECHNOLOGY', 'INORG_SS')
    org_b = compiled(m, 'BAU', LL, 'TECHNOLOGY', 'ORG_SS')
    nd = {t: compiled(m, 'NDC', LL, 'TECHNOLOGY', t) for t in ('INORG_SS', 'ORG_SS', 'LANDFILL', 'NO_CONTR_OD',
                                                                'BLEND_NO_COLL')}
    s0 = (inorg_b[2024] + org_b[2024]) / dem_b[2024]
    cut = {y: line(y, [(2024, 0.0), (2030, 0.05), (2035, 0.10)]) for y in YEARS}
    rate = {y: line(y, [(2024, s0), (2030, 0.22), (2035, 0.30)]) for y in YEARS}
    D = {y: dem_b[y] * (1 - cut[y]) for y in YEARS}
    V = {y: rate[y] * D[y] for y in YEARS}
    fi = {y: nd['INORG_SS'][y] / (nd['INORG_SS'][y] + nd['ORG_SS'][y]) for y in YEARS}
    INORG = {y: V[y] * fi[y] for y in YEARS}
    ORG = {y: V[y] - INORG[y] for y in YEARS}
    NOSS = {y: D[y] - V[y] for y in YEARS}
    BLEND = {y: NOSS[y] - nd['BLEND_NO_COLL'][y] for y in YEARS}
    lam = {y: nd['LANDFILL'][y] / (nd['LANDFILL'][y] + nd['NO_CONTR_OD'][y]) for y in YEARS}
    vid_g, vid_r = 'HON-T046; HON-T047', 'HON-S04; HON-S05'
    write(m, ws, 'SpecifiedAnnualDemand', 'E5TSWTSW', 'FUEL', D, vid_g,
          'BAU generation x (1 - cut); cut on a straight line from 0 (2024) to 0.05 (2030) and 0.10 (2035), held after')
    for t in ('INORG_SS', 'INORG_DCOLL', 'OSS_INORG', 'INORG_RCY_OS'):
        write(m, ws, LL, t, 'TECHNOLOGY', INORG, vid_r,
              f'rate x generation x inorganic part of the NDC rows; rate from {s0:.6f} (2024) to 0.22 (2030) and '
              '0.30 (2035), held after')
    for t in ('ORG_SS', 'ORG_DCOLL', 'OSS_ORG', 'COMPOST'):
        write(m, ws, LL, t, 'TECHNOLOGY', ORG, vid_r, 'rate x generation x organic part of the NDC rows')
    write(m, ws, LL, 'NO_SS', 'TECHNOLOGY', NOSS, vid_g + '; ' + vid_r, 'generation - separated waste')
    for t in ('NO_OSS_BLEND', 'BLEND_NO_DCOLL'):
        write(m, ws, LL, t, 'TECHNOLOGY', BLEND, vid_g + '; ' + vid_r,
              'generation - separated waste - BLEND_NO_COLL of the NDC rows')
    # LANDFILL and NO_CONTR_OD: the NDC share of disposal on the new collected mass (scaled later by rule 1c)
    for t, share in (('LANDFILL', lam), ('NO_CONTR_OD', {y: 1 - v for y, v in lam.items()})):
        h = headers(ws)
        for r in rows_of(ws, LL, t):
            sc = ws.cell(r, h['Scenario']).value
            for y in YEARS:
                if sc == 'LTS' and y > 2035:
                    continue
                c = ws.cell(r, h[y])
                new = round(BLEND[y] * share[y], 4)
                cells.append([m, 'B1_Scenario_Config.xlsx', ws.title, c.coordinate, sc, LL, t, y, c.value, new,
                              'mass balance', 'collected mixed waste x NDC share of ' + t])
                c.value = new
    if not DRY:
        hon_xl.save(wb, f)
    print('waste 2024 rate', s0)


PARTS = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--part=')] or ['ippu', 'waste']
done_models = []
if 'ippu' in PARTS:
    ippu()
    done_models.append('HON_IPPU')
if 'waste' in PARTS:
    waste()
    done_models.append('HON_WASTE')
mc = M.JOB / 'measure_cells.csv'
if mc.exists():
    old_rows = [r for r in csv.reader(open(mc, encoding='utf-8'))][1:]
    first = {(r[0], r[2], r[3]): r[8] for r in old_rows}
    for c in cells:
        if (c[0], c[2], c[3]) in first:
            c[8] = first[(c[0], c[2], c[3])]
    cells[:0] = [r for r in old_rows if r[0] not in done_models]
    mk = M.JOB / 'work' / 'measure_keys.csv'
    keys[:0] = [r for r in csv.reader(open(mk, encoding='utf-8'))][1:] if mk.exists() else []
    keys[:] = [r for r in keys if not (r[0] in done_models and r in keys[:0] and False)]
    seen = set()
    keys[:] = [r for r in keys if not (tuple(map(str, r)) in seen or seen.add(tuple(map(str, r))))]
L.write_csv(M.JOB / 'measure_cells.csv', ['model', 'workbook', 'sheet', 'cell', 'scenario', 'parameter', 'set',
                                           'year', 'old_value', 'new_value', 'value_id', 'formula'], cells)
L.write_csv(M.JOB / 'work' / 'measure_keys.csv', ['model', 'parameter', 'key', 'year'], keys)
print(len(cells), 'cells;', len(keys), 'keys')
