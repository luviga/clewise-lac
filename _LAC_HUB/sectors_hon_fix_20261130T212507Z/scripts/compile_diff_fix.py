"""Step 6.10 of the fix: compiled inputs (B1_Output_Params of the three Honduras sector models) compared with the
compiled inputs of the pull request head (a copy taken before any edit), key by key, the Scenario column dropped.
A difference is explained when it is one of:
  step 1    an NDC or LTS value of a cell of unscaled_cells.csv (factor back to 1);
  step 1.3  an LTS value after 2035 of lts_cells.csv of this folder (rule 4a or 4b with no factor, or the NDC value
            where no LTS rule moves the key now);
  step 2    a cell of fix_cells.csv of this folder (a recorded fix of an infeasible scenario), if any;
  step 3    an LTS value after 2035 of lts_ndc_cells.csv (rule N2).
BAU differences are never explained. Writes compile_diff.csv and compile_diff_unexplained.csv in this folder.
Usage: python -I compile_diff_fix.py <folder of the head copy>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from pathlib import Path

import hon_lib as L

HEADCOPY = Path(sys.argv[1])


def cells(name, scen_col=None):
    f = M.JOB / name
    out = {}
    if f.exists():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            out[(r['model'], r[scen_col] if scen_col else 'LTS', r['parameter'], r['key'], int(r['year']))] = r
    return out


unscaled = cells('unscaled_cells.csv', 'scenario')
lts_line = cells('lts_cells.csv')
fixes = cells('fix_cells.csv', 'scenario')
n2 = cells('lts_ndc_cells.csv')


def explain(m, scen, key):
    k = (m, scen, key[0], L.key_text(key), L.year_of(key))
    if scen == 'BAU':
        return ''
    if k in n2:
        return 'step 3: rule N2 (' + n2[k]['reason'] + ')'
    if k in fixes:
        return 'step 2: recorded fix'
    if k in lts_line:
        return 'step 1.3: ' + lts_line[k]['rule']
    if k in unscaled:
        return 'step 1: factor back to 1, the model value'
    return ''


rows, bad = [], []
for m in L.MODELS:
    for scen in ('BAU', 'NDC', 'LTS'):
        old = L.read_folder(L.mdir(HEADCOPY, m) / 'B1_Output_Params' / scen)
        new = L.read_folder(L.mdir(M.ROOT, m) / 'B1_Output_Params' / scen)
        for key, a, b in L.diff(old, new):
            why = explain(m, scen, key)
            row = [m, scen, key[0], L.key_text(key), L.year_of(key), a, b, why]
            rows.append(row)
            if not why:
                bad.append(row)
        print(m, scen, 'differences', sum(1 for r in rows if r[0] == m and r[1] == scen), 'unexplained',
              sum(1 for r in bad if r[0] == m and r[1] == scen), flush=True)
HEAD = ['model', 'scenario', 'parameter', 'key', 'year', 'head_value', 'new_value', 'explanation']
L.write_csv(M.JOB / 'compile_diff.csv', HEAD, rows)
L.write_csv(M.JOB / 'compile_diff_unexplained.csv', HEAD, bad)
print(len(rows), 'differences,', len(bad), 'unexplained')
for r in bad[:10]:
    print('  ', r)
