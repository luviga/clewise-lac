"""Step 2 (scenario names) on the scenario workbooks of the Honduras sector models.

  HON_IPPU, HON_WASTE  NDCcond becomes NDC (the conditional scenario: the NDC is the full commitment), NDCincond is
                       removed (its compiled inputs equal NDCcond's), LTS is built as a copy of the NDC rows.
  HON_AFOLU            NDC stays; NDP (the model's own long-term scenario, read by rule 4a in step 6) keeps its rows
                       but is deactivated, and is removed after step 6 (--remove-ndp); LTS is built as a copy of the
                       NDC rows.
  A2_Extra_Inputs/A-Xtra_Scenarios.xlsx  Other_Scenarios set to NDC (the compilers now take the policy scenarios
                       from B1_Scenario_Config.xlsx; the field kept an old name).
Rows are deleted with every formula of the sheet kept on the same cells (hon_xl.delete_rows_fixed). A copied LTS row
keeps the formula text of its NDC row, so its formula cells point at the NDC row and equal it.
History is set by the history rule of the runners (patch_code.py), not in the workbooks.
Usage: python -I step2_names.py [--remove-ndp] [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

import openpyxl

import hon_lib as HL
import hon_xl

DRY = '--dry' in sys.argv
REMOVE_NDP = '--remove-ndp' in sys.argv
SKIP = {'Scenarios', 'Overall_Parameters'}
LTS_DESCRIPTION = ('Long-term scenario: equal to NDC through 2035; after 2035 the NDC measures continue '
                   '(no published long-term strategy)')
LTS_DESCRIPTION_AFOLU = ('Long-term scenario: equal to NDC through 2035; after 2035 a straight line from the NDC '
                         'values of 2035 to the 2050 values of the National Decarbonization Plan vision of this model')
if REMOVE_NDP:
    RENAME = {'HON_AFOLU': {}, 'HON_IPPU': {}, 'HON_WASTE': {}}
    REMOVE = {'HON_AFOLU': {'NDP'}, 'HON_IPPU': set(), 'HON_WASTE': set()}
    BUILD_LTS = {m: False for m in HL.MODELS}
else:
    RENAME = {'HON_AFOLU': {}, 'HON_IPPU': {'NDCcond': 'NDC'}, 'HON_WASTE': {'NDCcond': 'NDC'}}
    REMOVE = {'HON_AFOLU': set(), 'HON_IPPU': {'NDCincond'}, 'HON_WASTE': {'NDCincond'}}
    BUILD_LTS = {m: True for m in HL.MODELS}
DEACTIVATE = {'HON_AFOLU': set() if REMOVE_NDP else {'NDP'}, 'HON_IPPU': set(), 'HON_WASTE': set()}


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def main():
    log = []
    for m in HL.MODELS:
        d = HL.mdir(M.ROOT, m)
        wb = openpyxl.load_workbook(d / 'B1_Scenario_Config.xlsx')
        ws = wb['Scenarios']
        h = headers(ws)
        dele = [r for r in range(2, ws.max_row + 1) if ws.cell(r, h['Name']).value in REMOVE[m]]
        for r in dele:
            log.append([m, 'Scenarios', ws.cell(r, h['Name']).value, 'removed'])
        hon_xl.delete_rows_fixed(ws, dele)
        for r in range(2, ws.max_row + 1):
            n = ws.cell(r, h['Name']).value
            if n in RENAME[m]:
                new = RENAME[m][n]
                ws.cell(r, h['Name']).value = new
                ws.cell(r, h['Reference']).value = new
                if ws.cell(r, h['Description']).value == n:
                    ws.cell(r, h['Description']).value = ('Nationally determined contribution: the full commitment of '
                                                          'the NDC 3.0, conditional part included')
                log.append([m, 'Scenarios', n, 'renamed ' + new])
            if n in DEACTIVATE[m]:
                ws.cell(r, h['Activated']).value = 'NO'
                log.append([m, 'Scenarios', n, 'deactivated until its values are read (rule 4a)'])
        names = [ws.cell(r, h['Name']).value for r in range(2, ws.max_row + 1)]
        if BUILD_LTS[m] and 'LTS' not in names:
            src = names.index('NDC') + 2
            new = ws.max_row + 1
            for c in range(1, ws.max_column + 1):
                ws.cell(new, c).value = ws.cell(src, c).value
            ws.cell(new, h['Name']).value = 'LTS'
            ws.cell(new, h['Reference']).value = 'LTS'
            ws.cell(new, h['Description']).value = LTS_DESCRIPTION_AFOLU if m == 'HON_AFOLU' else LTS_DESCRIPTION
            log.append([m, 'Scenarios', 'LTS', 'built from NDC'])
        for ws in wb.worksheets:
            if ws.title in SKIP:
                continue
            h = headers(ws)
            if 'Scenario' not in h or ws.max_row < 2:
                continue
            sc = h['Scenario']
            dele = [r for r in range(2, ws.max_row + 1) if ws.cell(r, sc).value in REMOVE[m]]
            hon_xl.delete_rows_fixed(ws, dele)
            renamed = 0
            for r in range(2, ws.max_row + 1):
                v = ws.cell(r, sc).value
                if v in RENAME[m]:
                    ws.cell(r, sc).value = RENAME[m][v]
                    renamed += 1
            built = 0
            if BUILD_LTS[m]:
                last_col = max(h.values()) if all(isinstance(c, int) for c in h.values()) else ws.max_column
                last_col = max(last_col, max(c.column for c in ws[1]))
                src = [r for r in range(2, ws.max_row + 1) if ws.cell(r, sc).value == 'NDC']
                new = max([r for r in range(2, ws.max_row + 1) if ws.cell(r, sc).value is not None] or [1])
                for r in src:
                    new += 1
                    for c in range(1, last_col + 1):
                        ws.cell(new, c).value = ws.cell(r, c).value
                    ws.cell(new, sc).value = 'LTS'
                    built += 1
            log.append([m, ws.title, '', f'rows removed {len(dele)}, renamed {renamed}, LTS rows built {built}'])
        if not DRY:
            hon_xl.save(wb, d / 'B1_Scenario_Config.xlsx')
        xf = d / 'A2_Extra_Inputs' / 'A-Xtra_Scenarios.xlsx'
        if xf.exists() and not REMOVE_NDP:
            wx = openpyxl.load_workbook(xf)
            wsx = wx.worksheets[0]
            changed = False
            for r in range(2, wsx.max_row + 1):
                if wsx.cell(r, 1).value == 'Other_Scenarios' and wsx.cell(r, 2).value != 'NDC':
                    log.append([m, 'A-Xtra_Scenarios.xlsx', wsx.cell(r, 2).value, 'Other_Scenarios set to NDC'])
                    wsx.cell(r, 2).value = 'NDC'
                    changed = True
            if changed and not DRY:
                hon_xl.save(wx, xf)
        print(m, 'done', flush=True)
    out = M.JOB / 'work' / ('step2_names_ndp.csv' if REMOVE_NDP else 'step2_names.csv')
    HL.write_csv(out, ['model', 'sheet', 'scenario', 'change'], log)
    for r in log:
        print(r)


main()
