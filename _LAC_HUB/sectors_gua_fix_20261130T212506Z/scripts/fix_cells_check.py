"""Gate checks on the workbook cells: every row of unscaled_cells (work/unscaled_cells_raw.csv) holds its value now and
its model's own value; every cell of the original measure_cells.csv still holds its published value (GUA-M01). An
optional extra cell table (lts_ndc_cells.csv), whose cells a later step wrote again, is checked against its own
after column and its cells are left out of the first check. Prints the counts of cells that differ.
Usage: python -I fix_cells_check.py [extra table]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import machine as M  # noqa: E402
import csv
import sys

import openpyxl

PATH = {'B1_Scenario_Config.xlsx': lambda m: M.ROOT / 'Guatemala' / m / 'B1_Scenario_Config.xlsx'}
wbs = {}


def cell(model, workbook, sheet, coord):
    p = PATH[workbook](model) if workbook in PATH else M.ROOT / M.AFOLU / '2_Model' / workbook.split('_')[1].split('.')[0] / workbook
    if p not in wbs:
        wbs[p] = openpyxl.load_workbook(p)
    return wbs[p][sheet][coord].value


def num(x):
    return float(x) if x not in ('', None) else None


later = set()
if len(sys.argv) > 1:
    later = {(r['model'], r['workbook'], r['sheet'], r['cell']) for r in csv.DictReader(open(M.JOB / sys.argv[1], encoding='utf-8'))}
bad_now = bad_own = n_later = 0
for r in csv.DictReader(open(M.WORK / 'unscaled_cells_raw.csv', encoding='utf-8')):
    v = cell(r['model'], r['workbook'], r['sheet'], r['cell'])
    if (r['model'], r['workbook'], r['sheet'], r['cell']) in later:
        n_later += 1   # written again by the later table (rule N2); checked there
        continue
    if v is None or abs(v - float(r['value_now'])) > 1e-12 * max(1, abs(v)):
        bad_now += 1
    if abs(float(r['value_now']) - float(r['model_own_value'])) > 0:
        bad_own += 1
bad_m = n_m = 0
for r in csv.DictReader(open(M.ORIG_JOB / 'measure_cells.csv', encoding='utf-8')):
    n_m += 1
    v = cell(r['model'], r['workbook'], r['sheet'], r['cell'])
    if abs(v - float(r['after'])) > 1e-12:
        bad_m += 1
print('unscaled cells written again by', sys.argv[1] if len(sys.argv) > 1 else '-', n_later, '; others differing from value now', bad_now, '; value now differing from the model own value', bad_own)
print('measure cells', n_m, 'differing from the published value', bad_m)
if len(sys.argv) > 1:
    bad = n = 0
    for r in csv.DictReader(open(M.JOB / sys.argv[1], encoding='utf-8')):
        n += 1
        v = cell(r['model'], r['workbook'], r['sheet'], r['cell'])
        if abs(v - float(r['after'])) > 1e-12 * max(1, abs(v)):
            bad += 1
    print(sys.argv[1], n, 'cells,', bad, 'differing from after')
