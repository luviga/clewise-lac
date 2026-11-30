"""Steps 3 and 4 at the workbook origin.
GUA_AFOLU (2_Model/<scenario>/ModeloSuelo_<scenario>.xlsx, the workbooks 1_csv_generation.py reads):
  history: every year column up to history_end_year of every row of NDC and LTS in the parameter sheets the generation
           script reads takes the value of the BAU workbook's row with the same identity columns (Parameter to FUEL);
  penalty: every value of sheet EmissionsPenalty is set to 0 in BAU, NDC and LTS (the old values go to
           work/afolu_penalties_before.csv).
GUA_IPPU (B1_Scenario_Config.xlsx, sheet IPPU), rule 6: for each NDC CapitalCost row a BAU row with the same values is
added (BAU held 0, the cost of the HFC alternatives); each cell is a row of cost_cells.csv. GUA_WASTE and GUA_AFOLU hold
no cost cell where BAU is 0 and a policy scenario holds a value (checked on the baseline compile, written to
cost_cells.csv as a note row each).
Usage: python -I gua_step3_4.py [--dry]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

import openpyxl

import gua_xl

DRY = '--dry' in sys.argv
SHEETS = ['AccumulatedAnnualDemand', 'CapitalCost', 'EmissionActivityRatio', 'EmissionsPenalty', 'FixedCost',
          'InputActivityRatio', 'OperationalLife', 'OutputActivityRatio', 'ResidualCapacity', 'SpecifiedAnnualDemand',
          'SpecifiedDemandProfile', 'TotalAnnualMaxCapacity', 'TotalTechnologyAnnualActivityLo',
          'TotalTechnologyAnnualActivityUp', 'VariableCost', 'YearSplit']
ID_COLS = 11   # Parameter, REGION, TECHNOLOGY, SEASON, DAYTYPE, EMISSION, STORAGE, MODE, TIMESLICE, BRACKET, FUEL


def history_end():
    with open(M.ROOT / 'config' / 'scenarios' / 'rules' / 'stage_controller.csv', encoding='utf-8', newline='') as fh:
        for r in csv.DictReader(fh):
            if r.get('name') == 'history_end_year':
                return int(float(r['value']))


LAST = history_end()


def years(ws):
    return {c.value: c.column for c in ws[2] if isinstance(c.value, int) and 1990 < c.value < 2100}


def ident(ws, r):
    return tuple(ws.cell(r, c).value for c in range(1, ID_COLS + 1))


def afolu():
    d = M.ROOT / M.AFOLU / '2_Model'
    wbs = {s: openpyxl.load_workbook(d / s / f'ModeloSuelo_{s}.xlsx') for s in ('BAU', 'NDC', 'LTS')}
    hist, pen = [], []
    for sh in SHEETS:
        wsb = wbs['BAU'][sh]
        yb = years(wsb)
        bau = {}
        for r in range(3, wsb.max_row + 1):
            if wsb.cell(r, 1).value is None:
                continue
            bau.setdefault(ident(wsb, r), r)
        for s in ('NDC', 'LTS'):
            ws = wbs[s][sh]
            ys = years(ws)
            for r in range(3, ws.max_row + 1):
                if ws.cell(r, 1).value is None:
                    continue
                k = ident(ws, r)
                rb = bau.get(k)
                for y, c in ys.items():
                    if y > LAST or y not in yb:
                        continue
                    cell = ws.cell(r, c)
                    if rb is None:
                        hist.append(['GUA_AFOLU', s, f'ModeloSuelo_{s}.xlsx', sh, cell.coordinate, '|'.join(str(x) for x in k if x is not None), y, cell.value, '', 'no BAU row with this identity; left'])
                        continue
                    want = wsb.cell(rb, yb[y]).value
                    if cell.value != want:
                        hist.append(['GUA_AFOLU', s, f'ModeloSuelo_{s}.xlsx', sh, cell.coordinate, '|'.join(str(x) for x in k if x is not None), y, cell.value, want, 'set to the BAU workbook value'])
                        cell.value = want
    for s, wb in wbs.items():
        ws = wb['EmissionsPenalty']
        ys = years(ws)
        for r in range(3, ws.max_row + 1):
            if ws.cell(r, 1).value is None:
                continue
            for y, c in ys.items():
                cell = ws.cell(r, c)
                if cell.value not in (0, None):
                    pen.append(['GUA_AFOLU', s, ws.cell(r, 6).value, y, cell.value])
                    cell.value = 0
    if not DRY:
        for s, wb in wbs.items():
            gua_xl.save(wb, d / s / f'ModeloSuelo_{s}.xlsx')
    print('AFOLU history cells', len(hist), 'penalty cells', len(pen))
    return hist, pen


def ippu_costs():
    f = M.ROOT / 'Guatemala' / 'GUA_IPPU' / 'B1_Scenario_Config.xlsx'
    wb = openpyxl.load_workbook(f)
    ws = wb['IPPU']
    h = {c.value: c.column for c in ws[1] if c.value is not None}
    yc = {v: c for v, c in h.items() if isinstance(v, int)}
    rows = []
    have_bau = {(ws.cell(r, h['Parameter']).value, ws.cell(r, h['Set']).value) for r in range(2, ws.max_row + 1)
                if ws.cell(r, h['Scenario']).value == 'BAU'}
    src = [r for r in range(2, ws.max_row + 1) if ws.cell(r, h['Scenario']).value == 'NDC'
           and ws.cell(r, h['Parameter']).value == 'CapitalCost']
    new = max(r for r in range(2, ws.max_row + 1) if ws.cell(r, h['Scenario']).value is not None)
    for r in src:
        key = ('CapitalCost', ws.cell(r, h['Set']).value)
        if key in have_bau:
            continue
        new += 1
        for c in range(1, ws.max_column + 1):
            ws.cell(new, c).value = ws.cell(r, c).value
        ws.cell(new, h['Scenario']).value = 'BAU'
        for y, c in sorted(yc.items()):
            v = ws.cell(new, c).value
            if v not in (0, None):
                rows.append(['GUA_IPPU', 'B1_Scenario_Config.xlsx', 'IPPU', ws.cell(new, c).coordinate, key[1],
                             'CapitalCost', y, 0.0, v, v, 'BAU 0, policy value: BAU takes the policy value (new BAU row copied from the NDC row)'])
    if not DRY:
        gua_xl.save(wb, f)
    print('IPPU cost cells', len(rows))
    return rows


def main():
    hist, pen = afolu()
    cost = ippu_costs()
    cost.append(['GUA_WASTE', '', '', '', '', '', '', '', '', '', 'no cell: BAU and the policy scenario hold the same costs in the baseline compile'])
    cost.append(['GUA_AFOLU', '', '', '', '', '', '', '', '', '', 'no cell: BAU, NDC and LTS hold the same costs in the baseline tables'])
    with open(M.JOB / 'work' / 'afolu_history_cells.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'scenario', 'workbook', 'sheet', 'cell', 'key', 'year', 'before', 'after', 'action'])
        w.writerows(hist)
    with open(M.JOB / 'work' / 'afolu_penalties_before.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'scenario', 'emission', 'year', 'value_before'])
        w.writerows(pen)
    with open(M.JOB / 'cost_cells.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'workbook', 'sheet', 'cell', 'technology', 'parameter', 'year', 'bau_before', 'policy_value',
                    'bau_after', 'case'])
        w.writerows(cost)


main()
