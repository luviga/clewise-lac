"""Step 1: unscaled_cells.csv, every workbook cell that held a factor other than 1 at the head (from
scaling_cells_head.csv), with its value at the head, its value now (fx_scale.py at factor 1, read back from the
workbook) and the value the cell held before the original job's scaling step (the `old_value` column of
scaling_cells_head.csv), with why the value now differs from that `before` value where it does.
Usage: python -I fx_unscaled.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv

import openpyxl

J = M.JOB
head = [r for r in csv.DictReader(open(J / 'scaling_cells_head.csv', encoding='utf-8')) if abs(float(r['factor']) - 1) > 1e-12]
wbs = {}
rows = []
for r in head:
    m = r['model']
    if m not in wbs:
        wbs[m] = openpyxl.load_workbook(M.ROOT / M.MODELS[m][0] / 'B1_Scenario_Config.xlsx')
    now = wbs[m][r['sheet']][r['cell']].value
    before = float(r['old_value'])
    eq = abs(float(now) - before) < 1e-9
    if eq:
        why = 'equals the value before scaling: the model long-term rows of HFC equal its NDC rows, so the rule 4a line is the NDC value'
    elif r['set'] == 'PROD_CLK_TRAD':
        why = ('rule 4a of the original job (not a factor): clinker production limit = written LTS clinker ratio x cement '
               'demand of the year, rounded up to 4 decimals (GAPS item 8 of the original job); the before value is the NDC limit')
    else:
        why = ('rule 4a of the original job (not a factor): straight line from the NDC value of 2035 to the 2050 value of '
               'the model long-term scenario (clinker ratio 0.60, raw materials 0.40); the before value is the NDC value')
    key = ';'.join(x for x in (r['parameter'], r['set'], r['set2']) if x)
    rows.append([m, r['workbook'], r['sheet'], r['cell'], r['scenario'], key, r['year'], r['new_value'], now,
                 r['factor'], r['old_value'], 'yes' if eq else 'no', why])
with open(J / 'unscaled_cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'workbook', 'sheet', 'cell', 'scenario', 'key', 'year', 'value_at_head', 'value_now',
                'factor_at_head', 'before_value_head', 'now_equals_before', 'why_now_differs_from_before'])
    w.writerows(rows)
print(len(rows), 'cells;', sum(1 for x in rows if x[11] == 'no'), 'differ from the before column')
