"""Step 4 follow-up: the BAU cost rows that rule 6 copied from the NDC rows of CR_IPPU (sheet IPPU, CapitalCost) also
copied the NDC history cells, which hold rounding residues (for example -1.34e-11 in 2021) where BAU held 0. Every
cell of such a BAU row for a year up to the last history year takes the base snapshot BAU value of the same key (the
compiled B1_Output_Params/BAU of the base snapshot), so BAU history is unchanged by this job. Appends the cells to
cost_cells.csv (case H).
Usage: python -I cr_cost_history.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_lib as L  # noqa: E402
import cr_wb  # noqa: E402
import csv

name = 'CR_IPPU'
rel = M.MODELS[name][0]
wbpath = M.ROOT / rel / 'B1_Scenario_Config.xlsx'
base = {(L.kget(k, 'TECHNOLOGY'), L.year_of(k)): L.num(v)
        for k, v in L.keyed(M.BASE / rel / 'B1_Output_Params' / 'BAU' / 'CapitalCost.csv').items()}
techs = {r['technology'] for r in csv.DictReader(open(M.JOB / 'cost_cells.csv', encoding='utf-8')) if r['model'] == name}
log = []


def fn(wb):
    ws = wb['IPPU']
    h = [c.value for c in ws[1]]
    col = {c: i for i, c in enumerate(h) if isinstance(c, str)}
    years = {int(v): i for i, v in enumerate(h) if isinstance(v, int)}
    for r in range(2, ws.max_row + 1):
        sc, par, t = (ws.cell(r, col[c] + 1).value for c in ('Scenario', 'Parameter', 'Set'))
        if sc != 'BAU' or par != 'CapitalCost' or t not in techs:
            continue
        for y, ci in years.items():
            if y > M.HIST_END:
                continue
            cell = ws.cell(r, ci + 1)
            b = base.get((t, y), 0.0)
            if not isinstance(cell.value, (int, float)) or cell.value != b:
                log.append([name, wbpath.name, 'IPPU', cell.coordinate, t, par, y, cell.value, '', b, 'H'])
                cell.value = b


cr_wb.edit_values(wbpath, fn)
with open(M.JOB / 'cost_cells.csv', 'a', newline='', encoding='utf-8') as fh:
    csv.writer(fh, lineterminator='\n').writerows(log)
print(len(log), 'history cells set to the base BAU value')
