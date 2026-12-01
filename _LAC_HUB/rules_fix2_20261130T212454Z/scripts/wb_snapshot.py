"""Snapshot and difference of the scenario rows of a B1_Scenario_Config.xlsx (steps 5 and 6).

  snapshot <workbook> <out.csv>      every cell of a year column in a row with a Scenario (sheet, cell, scenario,
                                     parameter, set, set2, year, value as stored: a number or a formula text)
  diff <before.csv> <after.csv> <out.csv> <model>
                                     the cells whose stored value differs (model, sheet, cell, scenario, parameter,
                                     set, set2, year, before, after)
Usage: python -I wb_snapshot.py snapshot|diff ..."""
import csv
import sys

from openpyxl import load_workbook

F = ['sheet', 'cell', 'scenario', 'parameter', 'set', 'set2', 'year', 'value']


def snapshot(path, out):
    wb = load_workbook(path)
    rows = []
    for ws in wb.worksheets:
        h = [c.value for c in ws[1]]
        if 'Scenario' not in h or 'Parameter' not in h:
            continue
        col = {c: i for i, c in enumerate(h) if isinstance(c, str)}
        setc = 'Set' if 'Set' in col else ('Tech_Set' if 'Tech_Set' in col else None)
        years = {i: int(v) for i, v in enumerate(h) if isinstance(v, int) or (isinstance(v, str) and v.isdigit())}
        for r in range(2, ws.max_row + 1):
            sc = ws.cell(r, col['Scenario'] + 1).value
            if sc is None:
                continue
            par = ws.cell(r, col['Parameter'] + 1).value
            st = ws.cell(r, col[setc] + 1).value if setc else ''
            s2 = ws.cell(r, col['Set2'] + 1).value if 'Set2' in col else ''
            for i, y in years.items():
                c = ws.cell(r, i + 1)
                v = c.value
                rows.append([ws.title, c.coordinate, sc, par, st if st is not None else '', s2 if s2 is not None else '',
                             y, repr(v) if isinstance(v, float) else ('' if v is None else v)])
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(F)
        w.writerows(rows)
    print(len(rows), 'cells')


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def diff(a, b, out, model):
    ra = {(r['sheet'], r['cell']): r for r in csv.DictReader(open(a, encoding='utf-8'))}
    rb = {(r['sheet'], r['cell']): r for r in csv.DictReader(open(b, encoding='utf-8'))}
    rows = []
    for k in sorted(set(ra) | set(rb), key=lambda k: (k[0], k[1])):
        x, y = ra.get(k), rb.get(k)
        va, vb = (x or {}).get('value', ''), (y or {}).get('value', '')
        na, nb = num(va), num(vb)
        same = (na is not None and nb is not None and abs(na - nb) <= 1e-12 * max(1.0, abs(na))) or va == vb
        if not same:
            r = y or x
            rows.append([model, k[0], k[1], r['scenario'], r['parameter'], r['set'], r['set2'], r['year'], va, vb])
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'sheet', 'cell', 'scenario', 'parameter', 'set', 'set2', 'year', 'before', 'after'])
        w.writerows(rows)
    print(len(rows), 'cells differ')


if __name__ == '__main__':
    if sys.argv[1] == 'snapshot':
        snapshot(sys.argv[2], sys.argv[3])
    else:
        diff(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
