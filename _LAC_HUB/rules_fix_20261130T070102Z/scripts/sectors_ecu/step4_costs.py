"""Step 4 (rule 6 of the brief, decision j of 29 November): the same cost in every scenario.
For CapitalCost, FixedCost and VariableCost of every Ecuador sector model, each policy row (NDC and LTS) of the
scenario workbook is compared year by year with the BAU compile of the baseline snapshot:
  BAU 0 and policy non-zero  -> BAU takes the policy value: a BAU row with the same parameter and technology is added
                                to the policy sheet (or the existing BAU row is updated), year cells as said;
  both non-zero and different -> the BAU value is kept in both: the policy cells take the BAU value.
Every cell written is a row of cost_cells.csv (model, workbook, sheet, cell, technology, parameter, year, BAU before,
policy value, BAU after). Usage: python -I step4_costs.py <baseline root> [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from pathlib import Path

import openpyxl

import ecu_lib as L
import ecu_xl

BASE = Path(sys.argv[1])
DRY = '--dry' in sys.argv
COSTS = ('CapitalCost', 'FixedCost', 'VariableCost')


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def bau_costs(m):
    out = {}
    for (p, key), v in L.read_folder(BASE / 'Ecuador' / m / 'B1_Output_Params' / 'BAU').items():
        if p in COSTS:
            out[(p, dict(key).get('TECHNOLOGY'), L.year_of((p, key)))] = v
    return out


rows = []
for m in L.MODELS:
    f = M.ROOT / 'Ecuador' / m / 'B1_Scenario_Config.xlsx'
    wb = openpyxl.load_workbook(f)
    bau = bau_costs(m)
    changed = False
    for ws in wb.worksheets:
        h = headers(ws)
        if 'Scenario' not in h or 'Parameter' not in h:
            continue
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
                pv = ws.cell(r, c).value
                pv = float(pv) if pv is not None else 0.0
                bv = bau.get((p, t, y))
                bv = float(bv) if bv is not None else 0.0
                if abs(round(pv, 4) - bv) <= 1e-9:
                    continue
                if bv == 0 and pv != 0:
                    if (p, t) not in bau_rows:
                        last += 1
                        for cc in range(1, max(h.values()) + 1):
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
        ecu_xl.save(wb, f)
    print(m, 'cells', sum(1 for x in rows if x[0] == m), flush=True)
with open(M.JOB / 'cost_cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'workbook', 'sheet', 'cell', 'technology', 'parameter', 'year', 'bau_before', 'policy_value',
                'bau_after', 'case'])
    w.writerows(rows)
