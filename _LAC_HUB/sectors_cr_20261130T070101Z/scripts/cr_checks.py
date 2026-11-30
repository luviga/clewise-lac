"""Step 8 checks of this job on the compiled tables (B1_Output_Params and A2_Output_Params) of the clone.

history_identity.csv     every value the history rule set (from Executables/history_rule_log.csv of each model),
                         and history_identity_check.csv: keys up to 2024 where NDC or LTS still differs from BAU.
lts_ndc_check.csv        keys up to 2035 where LTS differs from NDC (must be none).
names_left.csv           scenario names other than BAU, NDC, LTS in the configuration (sheet Scenarios, Scenario
                         columns), the compiled folder names and the Scenario columns of the compiled tables.
compile_diff.csv         every compiled cell that differs from the base snapshot compile (keyed; BAU with BAU, NDC with
                         the old NDCcond folder, LTS with the old NDCcond folder too, as LTS equals NDC through 2035),
                         with its explanation; compile_diff_unexplained.csv the cells nothing explains.
Explanations: the history rule (policy years up to 2024), rule 6 cost cells (cost_cells.csv), the published measure
cells (measure_cells.csv), the rule 1c, 4a and 4c cells (work/scaled_<model>_<mode>.csv), the derived clinker limit
of CR_IPPU, and LTS through 2035 equal to NDC.
Usage: python -I cr_checks.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_lib as L  # noqa: E402
import csv
from collections import Counter

import openpyxl

BASE = M.BASE
J = M.JOB
NAMES = {'BAU', 'NDC', 'LTS'}
COST = {'CapitalCost', 'VariableCost', 'FixedCost'}


def w(name, header, rows):
    with open(J / name, 'w', newline='', encoding='utf-8') as fh:
        wr = csv.writer(fh, lineterminator='\n')
        wr.writerow(header)
        wr.writerows(rows)


def defaults(d):
    wbd = openpyxl.load_workbook(d / 'B1_Default_Param.xlsx', read_only=True)
    drows = list(wbd.worksheets[0].iter_rows(values_only=True))
    return {r[drows[0].index('Parameter')]: float(r[drows[0].index('Default_Value')]) for r in drows[1:] if r[0]}


hist, hist_left, lts_left, names = [], [], [], []
for name, (rel, *_r) in M.MODELS.items():
    d = M.ROOT / rel
    f = d / 'Executables' / 'history_rule_log.csv'
    if f.exists():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            k = r['key'].split(';')
            hist.append([name, r['scenario'], r['parameter'], r['key'], k[-1], r['before'], r['after']])
    b1 = d / 'B1_Output_Params'
    dflt = defaults(d)
    for sc in ('NDC', 'LTS'):
        for par, k, vb, vp in L.diff_folders(b1 / 'BAU', b1 / sc):
            y = L.year_of(k)
            if y is None or y > M.HIST_END:
                continue
            a = L.num(vb) if vb is not None else dflt.get(par, 0.0)    # a missing key reads the default, as in
            b = L.num(vp) if vp is not None else dflt.get(par, 0.0)    # the data file the solver reads
            if a is not None and b is not None and L.same(a, b):
                continue
            hist_left.append([name, sc, par, L.fmt_key(k), y, vb, vp])
    for par, k, vn, vl in L.diff_folders(b1 / 'NDC', b1 / 'LTS'):
        y = L.year_of(k)
        if y is None or y <= 2035:
            lts_left.append([name, par, L.fmt_key(k), y, vn, vl])
    wb = openpyxl.load_workbook(d / 'B1_Scenario_Config.xlsx', read_only=True)
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        h = rows[0]
        col = 'Name' if ws.title == 'Scenarios' else ('Scenario' if 'Scenario' in h else None)
        if col is None:
            continue
        for i, r in enumerate(rows[1:], start=2):
            v = r[h.index(col)]
            if v is not None and v not in NAMES:
                names.append([name, 'B1_Scenario_Config.xlsx', ws.title, f'row {i}', v])
    for folder in ('A2_Output_Params', 'B1_Output_Params'):
        for sd in (d / folder).iterdir():
            if sd.is_dir() and sd.name not in NAMES | {'Default'}:
                names.append([name, folder, sd.name, 'folder', sd.name])
            if sd.is_dir() and sd.name in NAMES:
                for fcsv in sd.glob('*.csv'):
                    with open(fcsv, encoding='utf-8') as fh:
                        bad = {r.get('Scenario') for r in csv.DictReader(fh)} - NAMES - {None, ''}
                    for v in bad:
                        names.append([name, folder, f'{sd.name}/{fcsv.name}', 'Scenario column', v])
w('history_identity.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'before', 'after'], hist)
w('history_identity_check.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'BAU', 'value'], hist_left)
w('lts_ndc_check.csv', ['model', 'parameter', 'key', 'year', 'NDC', 'LTS'], lts_left)
w('names_left.csv', ['model', 'file', 'place', 'where', 'name'], names)

# compile diff -----------------------------------------------------------------------------------------------------
cost = {(r['model'], r['technology'], r['parameter'], int(r['year'])) for r in csv.DictReader(open(J / 'cost_cells.csv'))}
meas = set()
if (J / 'measure_cells.csv').exists():
    for r in csv.DictReader(open(J / 'measure_cells.csv', encoding='utf-8')):
        meas.add((r['model'], r['scenario'], r['parameter'], int(r['year'])))
scaled = set()
for f in (J / 'work').glob('scaled_CR_*.csv'):
    model = '_'.join(f.stem.split('_')[1:3])
    for r in csv.DictReader(open(f, encoding='utf-8')):
        if True:   # every cell the scaling wrote, whatever the value it held before that write
            scaled.add((model, r['scenario'], r['parameter'], r['set'], r['set2'], int(r['year'])))
diff, unexpl = [], []
for name, (rel, *_r) in M.MODELS.items():
    for folder in ('A2_Output_Params', 'B1_Output_Params'):
        for sc, old in (('BAU', 'BAU'), ('NDC', 'NDCcond'), ('LTS', 'NDCcond')):
            a, b = BASE / rel / folder / old, M.ROOT / rel / folder / sc
            for par, k, vo, vn in L.diff_folders(a, b):
                y = L.year_of(k)
                t, fu, e = L.kget(k, 'TECHNOLOGY'), L.kget(k, 'FUEL'), L.kget(k, 'EMISSION')
                items = {t, fu, e} - {''}
                why = ''
                if folder == 'A2_Output_Params':
                    why = 'A2 output: the compiler writes the same tables for every policy scenario' if sc != 'BAU' else ''
                if not why and par in COST and (name, t, par, y) in cost:
                    why = 'cost (rule 6)'
                if not why and sc != 'BAU' and y is not None and y <= M.HIST_END:
                    why = 'history rule'
                if not why and sc != 'BAU' and (name, sc if (y or 0) > 2035 or sc == 'NDC' else 'NDC', par, y) in meas:
                    why = 'published measure (rule 1a)'
                if not why and sc != 'BAU':
                    for (m2, s2, p2, s1, s3, y2) in [(name, sc, par, i, j, y) for i in items for j in items | {''}]:
                        if (m2, s2, p2, s1, s3, y2) in scaled:
                            why = 'rule 1c' if sc == 'NDC' else ('rules 4a and 4c' if (y or 0) > 2035 else 'rule 1c, LTS equals NDC')
                            break
                if not why and sc == 'LTS' and (y or 0) <= 2035:
                    for i in items:
                        for j in items | {''}:
                            if (name, 'NDC', par, i, j, y) in scaled:
                                why = 'rule 1c, LTS equals NDC'
                    if not why and (name, 'NDC', par, y) in meas:
                        why = 'published measure (rule 1a), LTS equals NDC'
                row = [name, folder, sc, par, L.fmt_key(k), y, vo, vn, why]
                diff.append(row)
                if not why:
                    unexpl.append(row)
hdr = ['model', 'folder', 'scenario', 'parameter', 'key', 'year', 'base', 'now', 'explanation']
w('compile_diff.csv', hdr, diff)
w('compile_diff_unexplained.csv', hdr, unexpl)
print('history set', len(hist), '| history left', len(hist_left), '| LTS<>NDC to 2035', len(lts_left),
      '| names left', len(names), '| compile diff', len(diff), 'unexplained', len(unexpl))
print(Counter((r[0], r[2], r[3]) for r in unexpl).most_common(15))
