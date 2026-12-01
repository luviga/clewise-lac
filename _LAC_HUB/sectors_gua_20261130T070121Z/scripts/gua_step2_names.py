"""Step 2 (scenario names) on the scenario workbooks of GUA_IPPU and GUA_WASTE.
B1_Scenario_Config.xlsx, sheet Scenarios: NDP becomes NDC (Name, Reference, Description), NDPhigh and NDPlow are
removed, and an LTS row is added (a copy of the NDC row). Every sheet with a Scenario column: rows of NDPhigh and
NDPlow are removed, NDP rows are renamed NDC, and every NDC row is copied as an LTS row (LTS equals NDC until step 6
changes its values after 2035). A2_Extra_Inputs/A-Xtra_Scenarios.xlsx: Other_Scenarios NDP becomes NDC (a field the
compiler does not read).
What each removed scenario held is summarised from the baseline compile (B1_Output_Params of the base snapshot):
work/removed_scenarios.csv (differences of NDPhigh and NDPlow from NDP and from BAU, by parameter and technology).
Usage: python -I gua_step2_names.py <base root> [--dry]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import collections
import csv
import sys
from pathlib import Path

import openpyxl

import gua_lib as L
import gua_xl

BASE = Path(sys.argv[1])
DRY = '--dry' in sys.argv
RENAME = {'NDP': 'NDC'}
REMOVE = {'NDPhigh', 'NDPlow'}
LTS_DESCRIPTION = ('LTS: equal to NDC through 2035; after 2035 the NDC measures continue at their 2030 to 2035 pace '
                   'and the cumulative cut of the Estrategia Nacional de Desarrollo con Bajas Emisiones applies')


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def summarise_removed():
    rows = []
    for m, (rel, a2, b1) in M.B1_MODELS.items():
        f = {s: L.read_folder(BASE / rel / 'B1_Output_Params' / s) for s in ('BAU', 'NDP', 'NDPhigh', 'NDPlow')}
        for s in ('NDPhigh', 'NDPlow'):
            for ref in ('NDP', 'BAU'):
                grp = collections.defaultdict(list)
                for k, a, b in L.diff(f[ref], f[s]):
                    grp[(k[0], L.tech_of(k))].append((L.year_of(k), a, b))
                for (p, t), items in sorted(grp.items()):
                    ys = [y for y, a, b in items if y is not None]
                    y35 = [(a, b) for y, a, b in items if y == 2035]
                    rows.append([m, s, ref, p, t, len(items), min(ys) if ys else '', max(ys) if ys else '',
                                 f'{y35[0][0]:.6g}' if y35 and isinstance(y35[0][0], float) else '',
                                 f'{y35[0][1]:.6g}' if y35 and isinstance(y35[0][1], float) else ''])
    with open(M.JOB / 'work' / 'removed_scenarios.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'removed_scenario', 'compared_with', 'parameter', 'technology_or_fuel', 'cells',
                    'first_year', 'last_year', 'value_2035_compared', 'value_2035_removed'])
        w.writerows(rows)
    print(len(rows), 'removed-scenario summary rows')


def main():
    summarise_removed()
    log = []
    for m, (rel, a2, b1) in M.B1_MODELS.items():
        d = M.ROOT / rel
        wb = openpyxl.load_workbook(d / 'B1_Scenario_Config.xlsx')
        ws = wb['Scenarios']
        h = headers(ws)
        for r in range(ws.max_row, 1, -1):
            n = ws.cell(r, h['Name']).value
            if n in REMOVE:
                ws.delete_rows(r)
                log.append([m, 'Scenarios', n, 'removed'])
        for r in range(2, ws.max_row + 1):
            n = ws.cell(r, h['Name']).value
            if n in RENAME:
                for c in ('Name', 'Reference', 'Description'):
                    if ws.cell(r, h[c]).value == n:
                        ws.cell(r, h[c]).value = RENAME[n]
                log.append([m, 'Scenarios', n, 'renamed ' + RENAME[n]])
        names = [ws.cell(r, h['Name']).value for r in range(2, ws.max_row + 1)]
        if 'LTS' not in names:
            src = names.index('NDC') + 2
            new = ws.max_row + 1
            for c in range(1, ws.max_column + 1):
                ws.cell(new, c).value = ws.cell(src, c).value
            ws.cell(new, h['Name']).value = 'LTS'
            ws.cell(new, h['Reference']).value = 'LTS'
            ws.cell(new, h['Description']).value = LTS_DESCRIPTION
            log.append([m, 'Scenarios', 'LTS', 'added as a copy of NDC'])
        for ws in wb.worksheets:
            if ws.title in ('Scenarios', 'Overall_Parameters'):
                continue
            h = headers(ws)
            if 'Scenario' not in h or ws.max_row < 2:
                continue
            sc = h['Scenario']
            removed = renamed = built = 0
            for r in range(ws.max_row, 1, -1):
                if ws.cell(r, sc).value in REMOVE:
                    ws.delete_rows(r)
                    removed += 1
            for r in range(2, ws.max_row + 1):
                if ws.cell(r, sc).value in RENAME:
                    ws.cell(r, sc).value = RENAME[ws.cell(r, sc).value]
                    renamed += 1
            if not any(ws.cell(r, sc).value == 'LTS' for r in range(2, ws.max_row + 1)):
                last_col = ws.max_column
                src = [r for r in range(2, ws.max_row + 1) if ws.cell(r, sc).value == 'NDC']
                new = max([r for r in range(2, ws.max_row + 1) if ws.cell(r, sc).value is not None] or [1])
                for r in src:
                    new += 1
                    for c in range(1, last_col + 1):
                        ws.cell(new, c).value = ws.cell(r, c).value
                    ws.cell(new, sc).value = 'LTS'
                    built += 1
            if removed or renamed or built:
                log.append([m, ws.title, '', f'rows removed {removed}, renamed {renamed}, LTS rows added {built}'])
        if not DRY:
            gua_xl.save(wb, d / 'B1_Scenario_Config.xlsx')
        xf = d / 'A2_Extra_Inputs' / 'A-Xtra_Scenarios.xlsx'
        wx = openpyxl.load_workbook(xf)
        ws = wx.worksheets[0]
        for r in range(2, ws.max_row + 1):
            if ws.cell(r, 1).value == 'Other_Scenarios' and ws.cell(r, 2).value in RENAME:
                log.append([m, 'A-Xtra_Scenarios', ws.cell(r, 2).value, 'Other_Scenarios set to NDC'])
                ws.cell(r, 2).value = 'NDC'
        if not DRY:
            gua_xl.save(wx, xf)
        print(m, 'done', flush=True)
    with open(M.JOB / 'work' / 'step2_names.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'sheet', 'scenario', 'change'])
        w.writerows(log)
    for r in log:
        print(*r)


main()
