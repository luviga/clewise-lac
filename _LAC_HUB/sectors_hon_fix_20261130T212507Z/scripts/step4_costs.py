"""Step 4 (rule 6 of the brief, decision j of 29 November): the same cost in every scenario.
For CapitalCost, FixedCost and VariableCost of every Honduras sector model, each NDC row of the scenario workbook is
compared year by year with the BAU compile of the baseline snapshot (B1_Output_Params/BAU):
  BAU 0 and policy non-zero   -> BAU takes the policy value: a BAU row with the same parameter and technology is
                                 added to the policy sheet (or the existing BAU row is updated); its other year cells
                                 hold the BAU compile values;
  both non-zero and different -> the BAU value is kept in both: the NDC and LTS cells take the BAU value.
Values of formula cells are read from their stored results; a formula cell that is written becomes a number.
Every cell written is a row of cost_cells.csv (model, workbook, sheet, cell, technology, parameter, year, BAU before,
policy value, BAU after). Usage: python -I step4_costs.py [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from pathlib import Path

import openpyxl

import hon_lib as L
import hon_xl

BASE = Path(M._cfg['base'])
DRY = '--dry' in sys.argv
COSTS = ('CapitalCost', 'FixedCost', 'VariableCost')


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def bau_costs(m):
    out = {}
    for (p, key), v in L.read_folder(L.mdir(BASE, m) / 'B1_Output_Params' / 'BAU').items():
        if p in COSTS:
            out[(p, dict(key).get('TECHNOLOGY'), L.year_of((p, key)))] = v
    return out


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


rows = []
for m in L.MODELS:
    f = L.mdir(M.ROOT, m) / 'B1_Scenario_Config.xlsx'
    wb = openpyxl.load_workbook(f)
    wv = openpyxl.load_workbook(f, data_only=True)
    bau = bau_costs(m)
    changed = False
    for ws in wb.worksheets:
        h = headers(ws)
        if 'Scenario' not in h or 'Parameter' not in h:
            continue
        vs = wv[ws.title]
        sc, pc = h['Scenario'], h['Parameter']
        tc = h.get('Set') or h.get('Tech_Set')
        ycols = {v: c for v, c in h.items() if isinstance(v, int)}
        last = max([r for r in range(2, ws.max_row + 1) if ws.cell(r, sc).value is not None] or [1])
        bau_rows = {(ws.cell(r, pc).value, ws.cell(r, tc).value): r for r in range(2, last + 1)
                    if ws.cell(r, sc).value == 'BAU' and ws.cell(r, pc).value in COSTS}
        for r in range(2, last + 1):
            if ws.cell(r, sc).value != 'NDC' or ws.cell(r, pc).value not in COSTS:
                continue
            p, t = ws.cell(r, pc).value, ws.cell(r, tc).value
            lts = [q for q in range(2, last + 1) if ws.cell(q, sc).value == 'LTS' and ws.cell(q, pc).value == p
                   and ws.cell(q, tc).value == t]
            for y, c in sorted(ycols.items()):
                pv = round(num(vs.cell(r, c).value), 4)
                bv = bau.get((p, t, y))
                bv = float(bv) if bv is not None else 0.0
                if abs(pv - bv) <= 1e-9:
                    continue
                if bv == 0 and pv != 0:
                    if (p, t) not in bau_rows:
                        last += 1
                        for cc in range(1, max(c.column for c in ws[1]) + 1):
                            ws.cell(last, cc).value = ws.cell(r, cc).value
                        ws.cell(last, sc).value = 'BAU'
                        for yy, ccol in ycols.items():   # start from the BAU compile, then write the policy cells
                            b0 = bau.get((p, t, yy))
                            ws.cell(last, ccol).value = float(b0) if b0 is not None else 0.0
                        bau_rows[(p, t)] = last
                    cell = ws.cell(bau_rows[(p, t)], c)
                    cell.value = pv
                    rows.append([m, 'B1_Scenario_Config.xlsx', ws.title, cell.coordinate, t, p, y, bv, pv, pv,
                                 'BAU 0, policy value: BAU takes the policy value'])
                else:
                    for q in [r] + lts:
                        ws.cell(q, c).value = bv
                        rows.append([m, 'B1_Scenario_Config.xlsx', ws.title, ws.cell(q, c).coordinate, t, p, y, bv,
                                     pv, bv, f'both non-zero and different: {ws.cell(q, sc).value} takes the BAU value'])
                changed = True
    if changed and not DRY:
        hon_xl.save(wb, f)
    print(m, 'cells', sum(1 for x in rows if x[0] == m), flush=True)
L.write_csv(M.JOB / 'cost_cells.csv', ['model', 'workbook', 'sheet', 'cell', 'technology', 'parameter', 'year',
                                        'bau_before', 'policy_value', 'bau_after', 'case'], rows)
