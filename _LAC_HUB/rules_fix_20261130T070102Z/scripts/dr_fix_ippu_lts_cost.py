"""One-off repair of this job's own earlier step: the LTS continuation of RD_IPPU ran while the compiled BAU still had
no HFC capital cost, so it changed the LTS CapitalCost cells after 2035. Rule 6 sets costs (the same cost in every
scenario): each LTS CapitalCost row of sheet IPPU takes the cells of the NDC row of the same technology.
Usage: python -I dr_fix_ippu_lts_cost.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_wb  # noqa: E402

path = M.ROOT / M.MODELS['RD_IPPU'][0] / 'B1_Scenario_Config.xlsx'


def fn(wb):
    ws = wb['IPPU']
    h = [c.value for c in ws[1]]
    si, pi, ti = h.index('Scenario'), h.index('Parameter'), h.index('Set')
    ycols = [i for i, v in enumerate(h) if isinstance(v, int)]
    rows = {}
    for r in range(2, ws.max_row + 1):
        rows[(ws.cell(r, si + 1).value, ws.cell(r, pi + 1).value, ws.cell(r, ti + 1).value)] = r
    n = 0
    for (sc, par, tech), r in rows.items():
        if sc == 'LTS' and par == 'CapitalCost':
            src = rows[('NDC', par, tech)]
            for i in ycols:
                if ws.cell(r, i + 1).value != ws.cell(src, i + 1).value:
                    ws.cell(r, i + 1).value = ws.cell(src, i + 1).value
                    n += 1
    print('cells restored', n)


dr_wb.edit_values(path, fn)
