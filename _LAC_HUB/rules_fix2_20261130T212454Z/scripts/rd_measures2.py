"""Step 5.3 (D7): the two published Dominican sector measures become exact, in NDC and in LTS through 2035.

DR-SM-01 (NDC 3.0 p.162, p.163): HFC imports 5 percent below BAU in 2030. In RD_IPPU (sheet IPPU) the demands of the
  HFC refrigerants E5IPPUREFR_AC_HFC* (SpecifiedAnnualDemand) take NDC(y) = r(y) x BAU(y), r = 1 in 2024 on a straight
  line to 0.95 in 2030, 0.95 after (the published share held); BAU(y) from the compiled BAU table. LTS equals NDC
  through 2035; after 2035 the continuation rule of the other LTS rows: LTS(y) = BAU(y) + d(2035) + (y - 2035) x
  (d(2035) - d(2030)) / 5 with d = NDC - BAU.
DR-SM-02 (NDC 3.0 p.42, p.176): 7 percent of municipal solid waste valorised in 2035. In RD_WASTE (sheet Waste) the
  recycled share s_rec = R / T (R the recycled inorganic flow INORG_RCY_OS and the flows of its chain, T the municipal
  solid waste E5TSWTSW of the scenario) runs from its 2024 value on a straight line to 0.07 in 2035, held after. R is
  set to s_rec x T; the not-separated flow N = T - R; the other routes keep the shares the scaled NDC rows give them
  (collected C = s_col x N, uncollected U = N - C, landfill LF = s_lf x C, open dump OD = C - LF, open burning OB = s_ob
  x U, other SC = U - OB). The same in LTS through 2035; after 2035 dr_waste_lts.py continues the shares.
Both measures are left out of the rule 1c scaling (work/measure_rows_<model>.csv). Run after dr_scale.py.
Usage: python -I rd_measures.py <RD_IPPU|RD_WASTE> [--lts] [--write-measure-rows]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_lib as L  # noqa: E402
import dr_wb2 as dr_wb  # noqa: E402  (LAC_RULES_FIX2: lock owner name)
import csv
import sys

name = sys.argv[1]
lts_mode = '--lts' in sys.argv
mdir = M.ROOT / M.MODELS[name][0]
wbpath = mdir / 'B1_Scenario_Config.xlsx'
HIST, Y_IPPU, Y_WASTE = 2024, 2030, 2035
LOW, UP, DEM = 'TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit', 'SpecifiedAnnualDemand'
HFC = ('E5IPPUREFR_AC_HFC32', 'E5IPPUREFR_AC_HFC125', 'E5IPPUREFR_AC_HFC134a', 'E5IPPUREFR_AC_HFC143a')
R_ITEMS = [(LOW, 'INORG_RCY_OS'), (UP, 'INORG_RCY_OS'), (LOW, 'INORG_DCOLL'), (LOW, 'INORG_SS'), (LOW, 'OSS_INORG')]
ROUTES = {'N': [(LOW, 'NO_SS')], 'C': [(LOW, 'NO_OSS_BLEND'), (LOW, 'BLEND_NO_DCOLL')],
          'U': [(LOW, 'NO_OSS_NO_COLL'), (LOW, 'BLEND_NO_COLL')], 'LF': [(LOW, 'LANDFILL')], 'OD': [(LOW, 'NO_CONTR_OD')],
          'OB': [(LOW, 'OPEN_BURN')], 'SC': [(LOW, 'SIT_CLAN')]}
log = []


def tech(fuel):
    """The refrigerant technology that supplies an HFC demand (REFR_AC_HFC32 for E5IPPUREFR_AC_HFC32)."""
    return fuel.replace('E5IPPU', '')



if '--write-measure-rows' in sys.argv:
    rows = ([('IPPU', DEM, f, '') for f in HFC] + [('IPPU', par, tech(f), '') for f in HFC for par in (LOW, UP)]
            if name == 'RD_IPPU' else
            [('Waste', p, t, '') for p, t in R_ITEMS])
    with open(M.JOB / 'work' / f'measure_rows_{name}.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['sheet', 'parameter', 'set', 'set2'])
        w.writerows(rows)
    print('measure rows written', len(rows))
    sys.exit(0)


def bau(par, item):
    t = L.keyed(mdir / 'B1_Output_Params' / 'BAU' / f'{par}.csv')
    col = 'FUEL' if par == DEM else 'TECHNOLOGY'
    return {L.year_of(k): L.num(v) for k, v in t.items() if L.kget(k, col) == item}


def rows_of(ws):
    h = [c.value for c in ws[1]]
    col = {c: i for i, c in enumerate(h) if isinstance(c, str)}
    years = {int(v): i for i, v in enumerate(h) if isinstance(v, int) or (isinstance(v, str) and str(v).isdigit())}
    out = {}
    for r in range(2, ws.max_row + 1):
        sc = ws.cell(r, col['Scenario'] + 1).value
        if sc in ('NDC', 'LTS'):
            k = (sc, str(ws.cell(r, col['Parameter'] + 1).value), str(ws.cell(r, col['Set'] + 1).value))
            out.setdefault(k, r)
    return out, years


def put(ws, r, ci, sc, par, item, y, v):
    c = ws.cell(r, ci + 1)
    if isinstance(c.value, (int, float)) and abs(c.value - v) <= 1e-12 * max(1, abs(v)):
        return
    log.append([wbpath.name, ws.title, c.coordinate, sc, par, item, y, c.value, round(v, 10)])
    c.value = round(v, 10)


def ippu(wb):
    ws = wb['IPPU']
    rows, years = rows_of(ws)
    for f in HFC:
        # the demand of the refrigerant and the activity limits of the technology that supplies it carry the measure
        for par, item in ((DEM, f), (LOW, tech(f)), (UP, tech(f))):
            b = bau(par, item)
            ratio = {y: (1 - 0.05 * (y - HIST) / (Y_IPPU - HIST)) if y <= Y_IPPU else 0.95 for y in years if y > HIST}
            ndc = {y: ratio[y] * b[y] for y in ratio}
            for sc in ('NDC', 'LTS'):
                r = rows[(sc, par, item)]
                for y, ci in years.items():
                    if y <= HIST:
                        continue
                    if sc == 'LTS' and y > 2035:
                        if not lts_mode:
                            continue
                        d35, d30 = ndc[2035] - b[2035], ndc[2030] - b[2030]
                        put(ws, r, ci, sc, par, item, y, max(0.0, b[y] + d35 + (y - 2035) * (d35 - d30) / 5.0))
                    elif not lts_mode:
                        put(ws, r, ci, sc, par, item, y, ndc[y])


def waste(wb):
    ws = wb['Waste']
    rows, years = rows_of(ws)
    for sc in ('NDC', 'LTS'):
        def get(par, item, y):
            return ws.cell(rows[(sc, par, item)], years[y] + 1).value
        T = {y: get(DEM, 'E5TSWTSW', y) for y in years}
        s0 = get(LOW, 'INORG_RCY_OS', HIST) / T[HIST]
        for y in years:
            if y <= HIST or (sc == 'LTS' and y > 2035):
                continue
            s_rec = s0 + (0.07 - s0) * (y - HIST) / (Y_WASTE - HIST) if y <= Y_WASTE else 0.07
            n_old = get(LOW, 'NO_SS', y)
            c_old, u_old = get(LOW, 'NO_OSS_BLEND', y), get(LOW, 'NO_OSS_NO_COLL', y)
            lf_old, ob_old = get(LOW, 'LANDFILL', y), get(LOW, 'OPEN_BURN', y)
            # shares of the scaled routes, kept in [0, 1] (a share above 1 would leave a negative flow)
            s_col = min(1.0, max(0.0, c_old / n_old)) if n_old else 0.0
            s_lf = min(1.0, max(0.0, lf_old / c_old)) if c_old else 0.0
            s_ob = min(1.0, max(0.0, ob_old / u_old)) if u_old > 0 else 0.0
            R = s_rec * T[y]
            N = T[y] - R
            C = s_col * N
            U = N - C
            LF = s_lf * C
            vals = {'R': R, 'N': N, 'C': C, 'U': U, 'LF': LF, 'OD': C - LF, 'OB': s_ob * U, 'SC': U - s_ob * U}
            for par, item in R_ITEMS:
                put(ws, rows[(sc, par, item)], years[y], sc, par, item, y, vals['R'])
            for v, lst in ROUTES.items():
                for par, item in lst:
                    put(ws, rows[(sc, par, item)], years[y], sc, par, item, y, vals[v])


dr_wb.edit_values(wbpath, ippu if name == 'RD_IPPU' else waste)
out = M.JOB / 'work' / f'measures_{name}{"_lts" if lts_mode else ""}.csv'
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['workbook', 'sheet', 'cell', 'scenario', 'parameter', 'set', 'year', 'before', 'after'])
    w.writerows(log)
print(name, len(log), 'cells', '(LTS after 2035)' if lts_mode else '')
