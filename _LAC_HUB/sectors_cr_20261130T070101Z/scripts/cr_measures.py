"""Step 5, rule 1a: published sector measures with a lever in the model load first, exact in their year (rule E: a
straight line from the 2024 value to the first published year, between published years, held after the last).

Measures loaded (sector_targets.csv, kind measure, use 'loaded'):
  CR_IPPU, CR-SM-CLK-2030 and CR-SM-CLK-2035: clinker per unit of cement 0.66 in 2030 and 0.62 in 2035 (PIUP-2, NDC p.55):
  the InputActivityRatio row of fuel CLK_PROD (sheet IPPU, rows NDC and LTS); the RAW_MAT_CEM row of the same
  technology takes 1 minus the clinker value (the two inputs make one unit of cement, as in every year of the model).
The 2024 value is the compiled BAU value of the same key. In LTS the cells after 2035 are left to rule 4a (step 6).
Cells are rounded to 4 decimals (the precision of the scenario rows). The measure rows are listed in
work/measure_rows_<model>.csv so the scaling leaves them alone, and every cell written goes to measure_cells.csv.
Usage: python -I cr_measures.py [--dry]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_lib as L  # noqa: E402
import cr_wb  # noqa: E402
import csv
import sys

dry = '--dry' in sys.argv
J = M.JOB
targets = {}
with open(J / 'sector_targets.csv', encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        if r['kind'] == 'measure' and r['use'].startswith('loaded'):
            targets[r['value_id']] = r
name = 'CR_IPPU'
mdir = M.ROOT / M.MODELS[name][0]
wbpath = mdir / 'B1_Scenario_Config.xlsx'
pts = {int(targets[v]['year']): float(targets[v]['value']) for v in ('CR-SM-CLK-2030', 'CR-SM-CLK-2035')}
bau = L.keyed(mdir / 'B1_Output_Params' / 'BAU' / 'InputActivityRatio.csv')
v24 = [L.num(v) for k, v in bau.items() if L.kget(k, 'FUEL') == 'CLK_PROD' and L.year_of(k) == 2024]
assert len(set(v24)) == 1, v24
pts[2024] = v24[0]
ys = sorted(pts)


def rule_e(y):
    if y >= ys[-1]:
        return pts[ys[-1]]
    for a, b in zip(ys, ys[1:]):
        if a <= y <= b:
            return pts[a] + (pts[b] - pts[a]) * (y - a) / (b - a)


log = []
rows_out = set()


def fn(wb):
    ws = wb['IPPU']
    h = [c.value for c in ws[1]]
    col = {c: i for i, c in enumerate(h) if isinstance(c, str)}
    years = {int(v): i for i, v in enumerate(h) if isinstance(v, int)}
    for r in range(2, ws.max_row + 1):
        sc, par, st = (ws.cell(r, col[c] + 1).value for c in ('Scenario', 'Parameter', 'Set'))
        if sc not in ('NDC', 'LTS') or par != 'InputActivityRatio' or st not in ('CLK_PROD', 'RAW_MAT_CEM'):
            continue
        rows_out.add(('IPPU', par, st, ''))
        for y, ci in years.items():
            if y <= M.HIST_END or (sc == 'LTS' and y > 2035):
                continue
            clk = round(rule_e(y), 4)
            new = clk if st == 'CLK_PROD' else round(1 - clk, 4)
            cell = ws.cell(r, ci + 1)
            log.append([name, wbpath.name, 'IPPU', cell.coordinate, sc, par, 'PROD_CEM (input ' + st + ')', y,
                        cell.value, new, 'CR-SM-CLK-2030; CR-SM-CLK-2035' if st == 'CLK_PROD' else
                        'CR-SM-CLK-2030; CR-SM-CLK-2035 (1 minus the clinker value)'])
            cell.value = new


if dry:
    from openpyxl import load_workbook
    fn(load_workbook(wbpath))
else:
    cr_wb.edit_values(wbpath, fn)
with open(J / 'work' / f'measure_rows_{name}.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['sheet', 'parameter', 'set', 'set2'])
    w.writerows(sorted(rows_out))
with open(J / 'measure_cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'workbook', 'sheet', 'cell', 'scenario', 'parameter', 'technology', 'year', 'old_value',
                'new_value', 'value_id'])
    w.writerows(log)
print(len(log), 'cells', sum(1 for x in log if abs(float(x[8]) - x[9]) > 1e-9), 'changed', '(dry)' if dry else '')
