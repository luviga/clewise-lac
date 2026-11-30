"""Step 2 (scenario names and history) on the scenario workbooks of the Ecuador sector models.

Names (rules of the brief, section 3):
  ECU_IPPU, ECU_WASTE  NDCcond becomes NDC, NDCincond is removed, LTS is built as a copy of the NDC rows.
  ECU_USCUSS           NDC takes the rows of NDCCON (the conditional scenario, which includes the unconditional
                       measures: the NDC is the full commitment), NDCINC and NDCCON are removed, LTS is built as a copy
                       of the NDC rows.
  ECU_AGR              BAU, NDC and LTS stay; the two Emission_Restriction rows of scenarios the model does not have
                       (NDCINC, NDCCON, both no limit) are removed.
  A2_Extra_Inputs/A-Xtra_Scenarios.xlsx  Other_Scenarios set to NDC (the compilers now take the policy scenarios from
                       B1_Scenario_Config.xlsx; the field kept an old name).
History: every year column up to the history end year (config/scenarios/rules/stage_controller.csv) of every NDC and
LTS row of the policy sheets takes the value the base compile holds for BAU (B1_Output_Params/BAU of the baseline
snapshot); each changed cell is a row of history_identity_cells.csv.
Usage: python -I step2_names_history.py <baseline root> [--dry]"""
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
ROOT = M.ROOT
SKIP = {'Scenarios', 'Overall_Parameters'}
RENAME = {'ECU_IPPU': {'NDCcond': 'NDC'}, 'ECU_WASTE': {'NDCcond': 'NDC'}, 'ECU_USCUSS': {'NDCCON': 'NDC'},
          'ECU_AGR': {}}
REMOVE = {'ECU_IPPU': {'NDCincond'}, 'ECU_WASTE': {'NDCincond'}, 'ECU_USCUSS': {'NDCINC', 'NDC'},
          'ECU_AGR': {'NDCINC', 'NDCCON'}}
SCEN_REMOVE = {'ECU_IPPU': {'NDCincond'}, 'ECU_WASTE': {'NDCincond'}, 'ECU_USCUSS': {'NDCINC', 'NDCCON'},
               'ECU_AGR': set()}
SCEN_RENAME = {'ECU_IPPU': {'NDCcond': 'NDC'}, 'ECU_WASTE': {'NDCcond': 'NDC'}, 'ECU_USCUSS': {}, 'ECU_AGR': {}}
BUILD_LTS = {'ECU_IPPU': True, 'ECU_WASTE': True, 'ECU_USCUSS': True, 'ECU_AGR': False}
LTS_DESCRIPTION = ('Long-term scenario: equal to NDC through 2035; after 2035 the CC 2070 pathway of PLANMICC '
                   '(Plan Nacional de Mitigacion del Cambio Climatico 2024-2070)')
SET_COL = {'t': 'TECHNOLOGY', 'f': 'FUEL', 'e': 'EMISSION'}


def history_end():
    with open(ROOT / 'config' / 'scenarios' / 'rules' / 'stage_controller.csv', encoding='utf-8', newline='') as fh:
        for r in csv.DictReader(fh):
            if r.get('name') == 'history_end_year':
                return int(float(r['value']))


LAST = history_end()


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def bau_index(model):
    """{(parameter, year): [(dict of the index columns, value)]} of the baseline BAU compile."""
    out = {}
    for (p, key), v in L.read_folder(BASE / 'Ecuador' / model / 'B1_Output_Params' / 'BAU').items():
        out.setdefault((p, L.year_of((p, key))), []).append((dict(key), v))
    return out


def bau_value(bau, p, ident, y):
    """Values of the BAU compile whose key holds every (column, value) of the row identity."""
    vals = {v for d, v in bau.get((p, y), []) if all(d.get(c) == x for c, x in ident) and not isinstance(v, list)}
    return sorted(vals)


def row_ident(ws, h, r):
    """(parameter, identity) of a policy row, from its Parameter, set and set index columns."""
    g = lambda name: ws.cell(r, h[name]).value if name in h else None  # noqa: E731
    p = g('Parameter')
    ident = []
    if 'Tech_Set' in h:
        ident.append(('TECHNOLOGY', str(g('Tech_Set'))))
        if g('Emission_Set'):
            ident.append(('EMISSION', str(g('Emission_Set'))))
    else:
        ident.append((SET_COL[str(g('Set_Index')).strip()], str(g('Set'))))
        if 'Set2' in h and g('Set2'):
            ident.append((SET_COL[str(g('Set_Index2')).strip()], str(g('Set2'))))
    return p, frozenset(ident)


def main():
    hist_rows, name_rows = [], []
    for m in L.MODELS:
        d = ROOT / 'Ecuador' / m
        wb = openpyxl.load_workbook(d / 'B1_Scenario_Config.xlsx')
        bau = bau_index(m)
        # sheet Scenarios
        ws = wb['Scenarios']
        h = headers(ws)
        for r in range(ws.max_row, 1, -1):
            n = ws.cell(r, h['Name']).value
            if n in SCEN_REMOVE[m]:
                name_rows.append([m, 'Scenarios', n, 'removed'])
                ws.delete_rows(r)
        for r in range(2, ws.max_row + 1):
            n = ws.cell(r, h['Name']).value
            if n in SCEN_RENAME[m]:
                ws.cell(r, h['Name']).value = SCEN_RENAME[m][n]
                ws.cell(r, h['Reference']).value = SCEN_RENAME[m][n]
                name_rows.append([m, 'Scenarios', n, 'renamed ' + SCEN_RENAME[m][n]])
        names = [ws.cell(r, h['Name']).value for r in range(2, ws.max_row + 1)]
        if BUILD_LTS[m] and 'LTS' not in names:
            src = names.index('NDC') + 2
            new = ws.max_row + 1
            for c in range(1, ws.max_column + 1):
                ws.cell(new, c).value = ws.cell(src, c).value
            ws.cell(new, h['Name']).value = 'LTS'
            ws.cell(new, h['Reference']).value = 'LTS'
            ws.cell(new, h['Description']).value = LTS_DESCRIPTION
            name_rows.append([m, 'Scenarios', 'LTS', 'built from NDC'])
        # policy sheets
        for ws in wb.worksheets:
            if ws.title in SKIP:
                continue
            h = headers(ws)
            if 'Scenario' not in h or ws.max_row < 2:
                continue
            sc = h['Scenario']
            removed = 0
            for r in range(ws.max_row, 1, -1):
                if ws.cell(r, sc).value in REMOVE[m]:
                    ws.delete_rows(r)
                    removed += 1
            renamed = 0
            for r in range(2, ws.max_row + 1):
                v = ws.cell(r, sc).value
                if v in RENAME[m]:
                    ws.cell(r, sc).value = RENAME[m][v]
                    renamed += 1
            built = 0
            last_col = max(h.values())
            if BUILD_LTS[m]:
                src = [r for r in range(2, ws.max_row + 1) if ws.cell(r, sc).value == 'NDC']
                new = max([r for r in range(2, ws.max_row + 1) if ws.cell(r, sc).value is not None] or [1])
                for r in src:
                    new += 1
                    for c in range(1, last_col + 1):
                        ws.cell(new, c).value = ws.cell(r, c).value
                    ws.cell(new, sc).value = 'LTS'
                    built += 1
            name_rows.append([m, ws.title, '', f'rows removed {removed}, renamed {renamed}, LTS rows built {built}'])
            # history cells
            ycols = {v: c for v, c in h.items() if isinstance(v, int)}
            for r in range(2, ws.max_row + 1):
                if ws.cell(r, sc).value not in ('NDC', 'LTS'):
                    continue
                if 'Parameter' not in h:
                    continue
                p, ident = row_ident(ws, h, r)
                for y, c in sorted(ycols.items()):
                    if y > LAST:
                        continue
                    vals = bau_value(bau, p, ident, y)
                    cell = ws.cell(r, c)
                    if len(vals) > 1:
                        hist_rows.append([m, ws.title, cell.coordinate, ws.cell(r, sc).value, p,
                                          ';'.join(f'{a}={b}' for a, b in sorted(ident)), y, cell.value, '',
                                          'several BAU values for the row; cell left'])
                        continue
                    if not vals:
                        hist_rows.append([m, ws.title, cell.coordinate, ws.cell(r, sc).value, p,
                                          ';'.join(f'{a}={b}' for a, b in sorted(ident)), y, cell.value, '',
                                          'no BAU value in the compiled tables; cell left'])
                        continue
                    want = vals[0]
                    if cell.value is None or not L.same(round(float(cell.value), 4), float(want)):
                        hist_rows.append([m, ws.title, cell.coordinate, ws.cell(r, sc).value, p,
                                          ';'.join(f'{a}={b}' for a, b in sorted(ident)), y, cell.value, want,
                                          'set to the BAU value'])
                        cell.value = want
        if not DRY:
            ecu_xl.save(wb, d / 'B1_Scenario_Config.xlsx')
        # A-Xtra_Scenarios: Other_Scenarios field
        xf = d / 'A2_Extra_Inputs' / 'A-Xtra_Scenarios.xlsx'
        wx = openpyxl.load_workbook(xf)
        ws = wx.worksheets[0]
        for r in range(2, ws.max_row + 1):
            if ws.cell(r, 1).value == 'Other_Scenarios' and ws.cell(r, 2).value != 'NDC':
                name_rows.append([m, 'A-Xtra_Scenarios.xlsx', ws.cell(r, 2).value, 'Other_Scenarios set to NDC'])
                ws.cell(r, 2).value = 'NDC'
        if not DRY:
            ecu_xl.save(wx, xf)
        print(m, 'done', flush=True)
    with open(M.JOB / 'history_identity_cells.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'sheet', 'cell', 'scenario', 'parameter', 'key', 'year', 'before', 'after', 'action'])
        w.writerows(hist_rows)
    with open(M.JOB / 'work' / 'step2_names.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'sheet', 'scenario', 'change'])
        w.writerows(name_rows)
    print(len(hist_rows), 'history cells;', len(name_rows), 'name changes')


main()
