"""Step 6 checks on the compiled tables (B1_Output_Params) of the clone, against the head's compiled tables (copied to
<tmp>/head before any edit). cr_checks.py of the original job, changed to compare with the head and to explain each
difference by this job's steps.

history_check.csv        keys up to 2024 where NDC or LTS differs from BAU (gate 2; must be none).
lts_ndc_check.csv        keys up to lts_equals_ndc_until where LTS differs from NDC, every parameter (gate 3; none).
names_left.csv           scenario names other than BAU, NDC, LTS in the configuration and compiled tables (gate 1).
cost_penalty_check.csv   EmissionsPenalty cells that are not 0, and CapitalCost, FixedCost, VariableCost keys that
                         differ between BAU and NDC or LTS (gate 4; none).
measure_check.csv        every cell of the original job's measure_cells.csv: compiled NDC (every year) and LTS (through
                         lts_equals_ndc_until) against the published value written (gate 5).
unscaled_check.csv       every cell of unscaled_cells.csv: compiled LTS value against the workbook value now (gate 6).
compile_diff.csv         every compiled key that differs from the head, with its explanation (gate 10), and
compile_diff_unexplained.csv the keys nothing explains.
Explanations: step 1 (a cell of unscaled_cells.csv), step 2 (work/step2_fix_cells.csv, if any), step 3
(lts_ndc_cells.csv, if any). BAU must not change.
Usage: python -I fx_checks.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_lib as L  # noqa: E402
import csv
from collections import Counter

import openpyxl

J = M.JOB
HEAD = M.TMP / 'head'
NAMES = {'BAU', 'NDC', 'LTS'}
COST = ('CapitalCost', 'VariableCost', 'FixedCost')
ctrl = {r['name']: r['value'] for r in csv.DictReader(open(M.ROOT / 'config' / 'scenarios' / 'rules' / 'stage_controller.csv', encoding='utf-8'))}
UNTIL = int(ctrl['lts_equals_ndc_until'])


def w(name, header, rows):
    with open(J / name, 'w', newline='', encoding='utf-8') as fh:
        wr = csv.writer(fh, lineterminator='\n')
        wr.writerow(header)
        wr.writerows(rows)


def defaults(d):
    wbd = openpyxl.load_workbook(d / 'B1_Default_Param.xlsx', read_only=True)
    drows = list(wbd.worksheets[0].iter_rows(values_only=True))
    return {r[drows[0].index('Parameter')]: float(r[drows[0].index('Default_Value')]) for r in drows[1:] if r[0]}


def cells(f):
    out = set()
    if f.exists():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            out.add((r['model'], r['scenario'], r['parameter'], r['set'], r.get('set2', ''), int(r['year'])))
    return out


hist_left, lts_left, names, costpen = [], [], [], []
for name, (rel, *_r) in M.MODELS.items():
    d = M.ROOT / rel
    b1 = d / 'B1_Output_Params'
    dflt = defaults(d)
    for sc in ('NDC', 'LTS'):
        for par, k, vb, vp in L.diff_folders(b1 / 'BAU', b1 / sc):
            y = L.year_of(k)
            if y is not None and y <= M.HIST_END:
                a = L.num(vb) if vb is not None else dflt.get(par, 0.0)
                b = L.num(vp) if vp is not None else dflt.get(par, 0.0)
                if not (a is not None and b is not None and L.same(a, b)):
                    hist_left.append([name, sc, par, L.fmt_key(k), y, vb, vp])
            if par in COST:
                costpen.append([name, sc, par, L.fmt_key(k), y, vb, vp, 'cost differs from BAU'])
    for sc in NAMES:
        f = b1 / sc / 'EmissionsPenalty.csv'
        if f.exists():
            for k, v in L.keyed(f).items():
                if L.num(v) not in (0.0, None):
                    costpen.append([name, sc, 'EmissionsPenalty', L.fmt_key(k), L.year_of(k), '', v, 'not 0'])
    for par, k, vn, vl in L.diff_folders(b1 / 'NDC', b1 / 'LTS'):
        y = L.year_of(k)
        if y is None or y <= UNTIL:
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
w('history_check.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'BAU', 'value'], hist_left)
w('lts_ndc_check.csv', ['model', 'parameter', 'key', 'year', 'NDC', 'LTS'], lts_left)
w('names_left.csv', ['model', 'file', 'place', 'where', 'name'], names)
w('cost_penalty_check.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'BAU', 'value', 'issue'], costpen)

# gate 5: measures ------------------------------------------------------------------------------------------------
meas_rows = []
orig = M.ROOT / '_LAC_HUB' / 'sectors_cr_20261130T070101Z'
comp = {}
for r in csv.DictReader(open(orig / 'measure_cells.csv', encoding='utf-8')):
    sc, y = r['scenario'], int(r['year'])
    tech, fuel = r['technology'].split(' (input ')
    fuel = fuel.rstrip(')')
    for chk in (('NDC',) if sc == 'NDC' else ('LTS',)):
        if chk == 'LTS' and y > UNTIL:
            continue
        key = (r['model'], chk, r['parameter'])
        if key not in comp:
            comp[key] = L.keyed(M.ROOT / M.MODELS[r['model']][0] / 'B1_Output_Params' / chk / f"{r['parameter']}.csv")
        got = [L.num(v) for k, v in comp[key].items() if L.kget(k, 'TECHNOLOGY') == tech and L.kget(k, 'FUEL') == fuel
               and L.year_of(k) == y]
        ok = len(got) == 1 and abs(got[0] - float(r['new_value'])) < 1e-9
        meas_rows.append([r['model'], chk, r['parameter'], tech, fuel, y, r['new_value'], got[0] if got else '',
                          'equal' if ok else 'differs', r['value_id']])
# the LTS rows of measures through 2035 equal the NDC measure (measure_cells.csv lists LTS cells only from 2025 to 2035)
w('measure_check.csv', ['model', 'scenario', 'parameter', 'technology', 'fuel', 'year', 'published_written',
                        'compiled', 'result', 'value_id'], meas_rows)

# gate 6: unscaled cells compiled as written ------------------------------------------------------------------------
uns_rows = []
ufile = J / 'work' / 'fx_scaled_CR_IPPU_lts.csv'
lts_tab = {}
uns_cells = set()
for r in csv.DictReader(open(ufile, encoding='utf-8')):
    par, s1, y = r['parameter'], r['set'], int(r['year'])
    uns_cells.add(('CR_IPPU', 'LTS', par, s1, r['set2'], y))
    if par not in lts_tab:
        lts_tab[par] = L.keyed(M.ROOT / M.MODELS['CR_IPPU'][0] / 'B1_Output_Params' / 'LTS' / f'{par}.csv')
    got = [L.num(v) for k, v in lts_tab[par].items() if L.year_of(k) == y and s1 in {L.kget(k, 'TECHNOLOGY'), L.kget(k, 'FUEL'), L.kget(k, 'EMISSION')}]
    wbv = float(r['new_value'])
    ok = len(got) >= 1 and all(abs(g - round(wbv, 4)) < 1e-9 for g in got)
    uns_rows.append(['CR_IPPU', 'LTS', par, s1, y, wbv, '|'.join(repr(g) for g in got), 'equal' if ok else 'differs'])
w('unscaled_check.csv', ['model', 'scenario', 'parameter', 'set', 'year', 'workbook_now', 'compiled_now', 'result'], uns_rows)

# gate 10: compile diff with the head ---------------------------------------------------------------------------------
fix2 = cells(J / 'work' / 'step2_fix_cells.csv')
step3 = cells(J / 'lts_ndc_cells.csv')
diff, unexpl = [], []
for name, (rel, *_r) in M.MODELS.items():
    for sc in ('BAU', 'NDC', 'LTS'):
        a, b = HEAD / rel / 'B1_Output_Params' / sc, M.ROOT / rel / 'B1_Output_Params' / sc
        for par, k, vo, vn in L.diff_folders(a, b):
            y = L.year_of(k)
            items = {L.kget(k, 'TECHNOLOGY'), L.kget(k, 'FUEL'), L.kget(k, 'EMISSION')} - {''}
            why = ''
            cands = [(name, sc, par, i, j, y) for i in items for j in items | {''}]
            if sc != 'BAU':
                if any(c in uns_cells for c in cands):
                    why = 'step 1: factor back to 1 (unscaled_cells.csv; rule 4a line at factor 1)'
                elif any(c in fix2 for c in cands):
                    why = 'step 2: recorded fix (work/step2_fix_cells.csv)'
                elif any(c in step3 for c in cands):
                    why = 'step 3: LTS takes the NDC value (lts_ndc_cells.csv)'
            row = [name, 'B1_Output_Params', sc, par, L.fmt_key(k), y, vo, vn, why]
            diff.append(row)
            if not why:
                unexpl.append(row)
hdr = ['model', 'folder', 'scenario', 'parameter', 'key', 'year', 'head', 'now', 'explanation']
w('compile_diff.csv', hdr, diff)
w('compile_diff_unexplained.csv', hdr, unexpl)
print('history left', len(hist_left), '| LTS<>NDC to', UNTIL, len(lts_left), '| names left', len(names),
      '| cost/penalty', len(costpen), '| measures differ', sum(1 for r in meas_rows if r[8] != 'equal'), 'of', len(meas_rows),
      '| unscaled differ', sum(1 for r in uns_rows if r[7] != 'equal'), 'of', len(uns_rows),
      '| compile diff', len(diff), 'unexplained', len(unexpl))
print(Counter((r[0], r[2], r[3]) for r in diff).most_common(15))
