"""Step 8.1: compile-only comparison of the job's compiled inputs (A2_Output_Params and B1_Output_Params of the three
Honduras sector models) with the baseline compile, file by file and key by key (Scenario column dropped).
Each new scenario is compared with the baseline folder it comes from:
  HON_IPPU, HON_WASTE  BAU <- BAU, NDC <- NDCcond, LTS <- NDCcond
  HON_AFOLU            BAU <- BAU, NDC <- NDC, LTS <- NDC
A difference is explained when it is one of:
  history  NDC or LTS in a year up to the history end year whose new value equals the new BAU value, or the declared
           default where BAU has no row (step 2, history rule of the runners);
  cost     a cost cell of cost_cells.csv (step 4), in BAU, NDC or LTS;
  scaled   an NDC value of scaling_keys (step 5, rule 1c);
  measure  an NDC value of a cell of measure_cells.csv (step 5, rule 1a);
  rule 4   an LTS value up to 2035 equal to the new NDC value; an LTS value after 2035 of lts_cells.csv (rule 4a or
           4b), or equal to the new NDC value where no measure moves after 2035.
Writes compile_diff.csv and compile_diff_unexplained.csv in the job folder.
Usage: python -I hon_compile_diff.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
from pathlib import Path

import pandas as pd

import hon_lib as L

BASE = Path(M._cfg['base'])
SOURCE = {'HON_IPPU': {'BAU': 'BAU', 'NDC': 'NDCcond', 'LTS': 'NDCcond'},
          'HON_WASTE': {'BAU': 'BAU', 'NDC': 'NDCcond', 'LTS': 'NDCcond'},
          'HON_AFOLU': {'BAU': 'BAU', 'NDC': 'NDC', 'LTS': 'NDC'}}


def read_cells(name):
    f = M.JOB / name
    return list(csv.DictReader(open(f, encoding='utf-8'))) if f.exists() else []


costs = {(r['model'], r['parameter'], r['technology'], int(r['year'])) for r in read_cells('cost_cells.csv')}
measures = {(r['model'], r['parameter'], r['set'], int(r['year'])) for r in read_cells('measure_cells.csv')}
scaled = {(r['model'], r['parameter'], r['key'], int(r['year'])) for r in read_cells('work/scaling_keys.csv')}
lts_cells = {(r['model'], r['parameter'], r['key'], int(r['year'])): r['rule'] for r in read_cells('lts_cells.csv')}


def explain(m, scen, key, new, bau_new, ndc_new, dflt):
    old_none = OLD_NONE[0]
    p = key[0]
    d = dict(key[1])
    y = L.year_of(key)
    t = d.get('TECHNOLOGY') or d.get('FUEL') or ''
    kt = L.key_text(key)
    if y is None:
        return ''
    if scen in ('NDC', 'LTS') and y <= L.HISTORY_END:
        b = bau_new if bau_new is not None else dflt.get(p)
        if new is not None and b is not None and L.same(float(new), float(b)):
            return 'history: value equals BAU (history rule)'
        if new is None and bau_new is None:
            return 'history: row of a history year BAU lacks, not printed'
    if scen in ('NDC', 'LTS') and y > L.HISTORY_END and old_none(key) and new is not None \
            and p in dflt and L.same(float(new), dflt[p]):
        return 'history: key BAU holds appended by the history rule; the declared default after 2024, as before'
    if p in ('CapitalCost', 'FixedCost', 'VariableCost') and (m, p, t, y) in costs:
        return 'cost: rule 6 (step 4)'
    if scen == 'NDC':
        if (m, p, kt, y) in scaled:
            return 'scaled: rule 1c (step 5)'
        for s in (d.get('FUEL'), d.get('TECHNOLOGY')):
            if (m, p, s, y) in measures:
                return 'measure: rule 1a (step 5)'
    if scen == 'LTS':
        nv = ndc_new.get(key)
        if y <= 2035 and new is not None and nv is not None and L.same(new, nv):
            return 'rule 4: LTS equals NDC through 2035'
        if y > 2035 and (m, p, kt, y) in lts_cells:
            return lts_cells[(m, p, kt, y)].split(':')[0] + ' (step 6)'
        if y > 2035 and new is not None and nv is not None and L.same(new, nv):
            return 'rule 4: LTS equals NDC after 2035 where no measure moves'
    return ''


def defaults(m):
    d = pd.read_excel(L.mdir(M.ROOT, m) / 'B1_Default_Param.xlsx')
    return {str(a): float(b) for a, b in zip(d.iloc[:, 0], d.iloc[:, 1])}


OLD_NONE = [None]
rows, unexplained = [], []
for m in L.MODELS:
    dflt = defaults(m)
    for kind in ('A2_Output_Params', 'B1_Output_Params'):
        bau_new = L.read_folder(L.mdir(M.ROOT, m) / kind / 'BAU')
        ndc_new = L.read_folder(L.mdir(M.ROOT, m) / kind / 'NDC')
        for scen, src in SOURCE[m].items():
            old = L.read_folder(L.mdir(BASE, m) / kind / src)
            new = {'BAU': bau_new, 'NDC': ndc_new}.get(scen) or L.read_folder(L.mdir(M.ROOT, m) / kind / scen)
            for key, a, b in L.diff(old, new):
                OLD_NONE[0] = (lambda k, a=a: a is None)
                why = explain(m, scen, key, b, bau_new.get(key), ndc_new, dflt)
                row = [m, kind, scen, src, key[0], L.key_text(key), L.year_of(key), a, b, why]
                rows.append(row)
                if not why:
                    unexplained.append(row)
        print(m, kind, 'differences', sum(1 for r in rows if r[0] == m and r[1] == kind),
              'unexplained', sum(1 for r in unexplained if r[0] == m and r[1] == kind), flush=True)
HEAD = ['model', 'folder', 'scenario', 'baseline_folder', 'parameter', 'key', 'year', 'baseline_value', 'new_value',
        'explanation']
L.write_csv(M.JOB / 'compile_diff.csv', HEAD, rows)
L.write_csv(M.JOB / 'compile_diff_unexplained.csv', HEAD, unexplained)
print(len(rows), 'differences,', len(unexplained), 'unexplained')
