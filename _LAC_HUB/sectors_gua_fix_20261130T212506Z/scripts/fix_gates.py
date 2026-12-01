"""Steps 5.2 and 6 of LAC_SECTORS_GUA_FIX: scenario difference register and the table gates.
Compiled inputs: GUA_IPPU and GUA_WASTE B1_Output_Params/<scenario>, GUA_AFOLU 1_Parameters/<scenario>; the head of
#25 is the copy in <tmp>/head. Cell tables of this job: unscaled_cells.csv (step 1), lts_ndc_cells.csv (step 3),
step2_fixes.csv (step 2, when it exists).
Writes: compile_diff.csv, compile_diff_unexplained.csv, history_identity_check.csv, lts_ndc_check.csv, names_left.csv,
cost_penalty_check.csv, gua_afolu_checks.csv, and the register
_LAC_HUB/sectors_gua_20261130T070121Z/scenario_difference_register.csv (columns as before).
Usage: python -I fix_gates.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import machine as M  # noqa: E402
import collections
import csv
import subprocess
from pathlib import Path

import openpyxl

import gua_lib as L

HEAD = M.TMP / 'head'
HIST, T1 = 2024, 2035
MODELS = {'GUA_IPPU': ('Guatemala/GUA_IPPU', 'B1_Output_Params'), 'GUA_WASTE': ('Guatemala/GUA_WASTE', 'B1_Output_Params'),
          'GUA_AFOLU': ('Guatemala/GUA_AFOLU', '1_Parameters')}
COST = ('CapitalCost', 'FixedCost', 'VariableCost')


def w(path, head, rows):
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        x = csv.writer(fh, lineterminator='\n')
        x.writerow(head)
        x.writerows(rows)


def load(root, m, s):
    rel, sub = MODELS[m]
    return L.read_folder(root / sub / s) if root == HEAD / m else L.read_folder(root / rel / sub / s)


def kparts(key):
    d = dict(key[1])
    return d.get('TECHNOLOGY', ''), d.get('FUEL', ''), d.get('EMISSION', '')


def idx(name, why):
    out = {}
    p = M.JOB / name
    if not p.exists():
        return out
    for r in csv.DictReader(open(p, encoding='utf-8')):
        item = r['key'].split('=', 1)[1]
        out[(r['model'], r['scenario'], r['parameter'], item, int(r['year']))] = why
    return out


def main():
    i1 = idx('unscaled_cells.csv', 'step 1: factor back to 1 (unscaled_cells.csv)')
    i3 = idx('lts_ndc_cells.csv', 'step 3: LTS takes the NDC value after 2035 (lts_ndc_cells.csv)')
    i2 = idx('step2_fixes.csv', 'step 2: recorded fix (step2_fixes.csv)')
    lines1 = {(m, s, p, it) for (m, s, p, it, y) in i1 if s == 'LTS'}
    new = {(m, s): load(M.ROOT, m, s) for m in MODELS for s in ('BAU', 'NDC', 'LTS')}
    diff_rows, unexpl, reg, hist_chk, lts_chk, cp = [], [], [], [], [], []
    for m in MODELS:
        for s in ('BAU', 'NDC', 'LTS'):
            for k, a, b in L.diff(load(HEAD / m, m, s), new[(m, s)]):
                y = L.year_of(k)
                item = next(x for x in kparts(k) if x) if any(kparts(k)) else ''
                key = (m, s, k[0], item, y)
                why = i3.get(key) or i2.get(key) or i1.get(key) or ''
                if not why and s == 'LTS' and y is not None and y > T1 and (m, s, k[0], item) in lines1:
                    why = 'step 1: LTS line after 2035 that starts from an unscaled cell'
                if s == 'BAU':
                    why = ''
                row = [m, MODELS[m][1], s, k[0], L.key_text(k), y, a, b, why]
                diff_rows.append(row)
                if not why:
                    unexpl.append(row)
        nb = new[(m, 'BAU')]
        for s in ('NDC', 'LTS'):
            grp = collections.defaultdict(list)
            for k, a, b in L.diff(nb, new[(m, s)]):
                y = L.year_of(k)
                if y is not None and y <= HIST:
                    hist_chk.append([m, s, k[0], L.key_text(k), y, a, b])
                if k[0] in COST:
                    cp.append([m, s, k[0], L.key_text(k), y, a, b, 'cost differs from BAU'])
                grp[(k[0],) + kparts(k)].append((y, a, b))
            for (p, t, f, e), items in sorted(grp.items()):
                items.sort(key=lambda x: (x[0] or 0))
                ys = [i[0] for i in items if i[0] is not None]
                ex = items[len(items) // 2]
                n3 = sum(1 for (mm, ss, pp, it, yy) in i3 if (mm, ss, pp, it) == (m, s, p, t or f or e))
                meas, src = measure(m, s, t or f or e, n3)
                reg.append([MODELS[m][0], p, s, t, f, e, 'projection', len(items), min(ys) if ys else '', max(ys) if ys else '',
                            ex[0], ex[1], ex[2], meas, src])
        for s in ('BAU', 'NDC', 'LTS'):
            for (p, k), v in new[(m, s)].items():
                if p == 'EmissionsPenalty' and v not in (0, 0.0):
                    cp.append([m, s, p, L.key_text(k), L.year_of(k), '', v, 'non-zero EmissionsPenalty'])
        for k, a, b in L.diff(new[(m, 'NDC')], new[(m, 'LTS')]):
            y = L.year_of(k)
            if y is not None and y <= T1:
                lts_chk.append([m, k[0], L.key_text(k), y, a, b])
    J = M.JOB
    hd = ['model', 'folder', 'scenario', 'parameter', 'key', 'year', 'head_value', 'new_value', 'explanation']
    w(J / 'compile_diff.csv', hd, diff_rows)
    w(J / 'compile_diff_unexplained.csv', hd, unexpl)
    w(J / 'history_identity_check.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'bau', 'policy'], hist_chk)
    w(J / 'lts_ndc_check.csv', ['model', 'parameter', 'key', 'year', 'ndc', 'lts'], lts_chk)
    w(J / 'cost_penalty_check.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'bau', 'value', 'finding'], cp)
    w(M.ORIG_JOB / 'scenario_difference_register.csv',
      ['model', 'parameter', 'scenario', 'technology', 'fuel', 'emission', 'year_group', 'cells', 'first_year', 'last_year',
       'example_year', 'bau_value', 'policy_value', 'policy_measure', 'source'], reg)
    print('compile diff', len(diff_rows), 'unexplained', len(unexpl), 'BAU differences', sum(1 for r in diff_rows if r[2] == 'BAU'),
          'history', len(hist_chk), 'lts vs ndc', len(lts_chk), 'cost or penalty findings', len(cp), 'register', len(reg))
    names()
    afolu(new, hist_chk, lts_chk, cp, reg)


def measure(m, s, item, n3):
    n3t = '; after 2035 the rows of a group in which an LTS value lay closer to BAU than NDC take the NDC values of that year' if n3 else ''
    if m == 'GUA_AFOLU':
        if s == 'NDC':
            if item == 'Deforestacion':
                return 'NDC 3.0 gross deforestation: straight line from the 2024 value to 0.020833 Mha in 2035, held after', 'GUA-01 Cuadro 3 p.33 (GUA-M01)'
            return 'land and practice limits of the model NDC (no published value)', 'model NDC measures'
        return ('LTS equal to NDC through 2035; after 2035 a straight line from the NDC 2035 value to the 2050 value of the long-term case of the model' + n3t,
                'model long-term case' + ('; LTS never above NDC after 2035' if n3 else ''))
    what = 'HFC phase-down' if m == 'GUA_IPPU' else 'waste routes and wastewater demands'
    if s == 'NDC':
        return f'{what} of the model NDC (no published value)', 'model NDC measures'
    return (f'LTS equal to NDC through 2035; after 2035 the model NDC difference from BAU continues on its 2030 to 2035 straight line' + n3t,
            'model NDC measures continued at their 2030 to 2035 pace' + ('; LTS never above NDC after 2035' if n3 else ''))


def names():
    ok = {'BAU', 'NDC', 'LTS'}
    out = []
    for m, (rel, sub) in MODELS.items():
        d = M.ROOT / rel
        files = sorted((d / sub).rglob('*.csv')) + (sorted((d / 'A2_Output_Params').rglob('*.csv')) if m != 'GUA_AFOLU' else [])
        for f in files:
            with open(f, encoding='utf-8') as fh:
                for r in csv.DictReader(fh):
                    v = r.get('Scenario')
                    if v not in (None, '') and v not in ok:
                        out.append([m, f.relative_to(M.ROOT).as_posix(), 'Scenario', v])
                        break
        if m != 'GUA_AFOLU':
            wb = openpyxl.load_workbook(d / 'B1_Scenario_Config.xlsx', read_only=True)
            for ws in wb.worksheets:
                rows = list(ws.iter_rows(values_only=True))
                if not rows:
                    continue
                h = list(rows[0])
                for col in (('Name', 'Reference') if ws.title == 'Scenarios' else ('Scenario',)):
                    if col in h:
                        for r in rows[1:]:
                            v = r[h.index(col)]
                            if v not in (None, '') and v not in ok:
                                out.append([m, f'B1_Scenario_Config.xlsx/{ws.title}', col, v])
            for sub2 in ('A2_Output_Params', 'B1_Output_Params', 'Executables'):
                for x in (d / sub2).iterdir():
                    if x.is_dir() and x.name.replace('_0', '') not in ok | {'Default'}:
                        out.append([m, f'{sub2}/{x.name}', 'folder', x.name])
        else:
            for sub2 in ('1_Parameters', '2_Model'):
                for x in (d / sub2).iterdir():
                    if x.is_dir() and x.name not in ok:
                        out.append([m, f'{sub2}/{x.name}', 'folder', x.name])
    w(M.JOB / 'names_left.csv', ['model', 'file', 'field', 'name'], out)
    print('names left', len(out))


def afolu(new, hist_chk, lts_chk, cp, reg):
    ac = []
    d = M.ROOT / MODELS['GUA_AFOLU'][0]
    for s in ('BAU', 'NDC', 'LTS'):
        r = subprocess.run([M.GLPSOL, '--check', '-m', str(d / 'Long_Model.txt'), '-d', str(d / '2_Model' / s / 'data_land.txt')],
                           capture_output=True, text=True, cwd=str(M.TMP))
        okc = r.returncode == 0 and 'Model has been successfully generated' in r.stdout
        ac.append(['translation', s, 'glpsol --check -m Long_Model.txt -d data_land.txt', 'pass' if okc else 'FAIL',
                   r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]])
    for s in ('NDC', 'LTS'):
        n = sum(1 for x in hist_chk if x[0] == 'GUA_AFOLU' and x[1] == s)
        ac.append(['history identical', s, 'keys up to 2024 differing from BAU', 'pass' if n == 0 else 'FAIL', n])
    n = sum(1 for x in lts_chk if x[0] == 'GUA_AFOLU')
    ac.append(['LTS equals NDC through 2035', 'LTS', 'keys up to 2035 differing from NDC', 'pass' if n == 0 else 'FAIL', n])
    for s in ('BAU', 'NDC', 'LTS'):
        nz = sum(1 for x in cp if x[0] == 'GUA_AFOLU' and x[1] == s and x[2] == 'EmissionsPenalty')
        ac.append(['every EmissionsPenalty 0', s, 'non-zero EmissionsPenalty values', 'pass' if nz == 0 else 'FAIL', nz])
    for s in ('NDC', 'LTS'):
        nd = sum(1 for x in cp if x[0] == 'GUA_AFOLU' and x[1] == s and x[2] in COST)
        ac.append(['same cost in every scenario', s, 'cost values differing from BAU', 'pass' if nd == 0 else 'FAIL', nd])
    regk = {(r[1], r[2], r[3]) for r in reg if r[0] == MODELS['GUA_AFOLU'][0]}
    miss = sum(1 for s in ('NDC', 'LTS') for k, a, b in L.diff(new[('GUA_AFOLU', 'BAU')], new[('GUA_AFOLU', s)])
               if (k[0], s, kparts(k)[0]) not in regk)
    ac.append(['every policy difference in the register', 'NDC, LTS', 'differences with no register row', 'pass' if miss == 0 else 'FAIL', miss])
    st = M.JOB / 'solve_status.csv'
    if st.exists():
        for r in csv.DictReader(open(st, encoding='utf-8')):
            if r['model'] == 'GUA_AFOLU':
                ac.append(['solves OPTIMAL', r['scenario'], 'glpsol status of the data file', 'pass' if 'OPTIMAL' in r['status'] else 'FAIL',
                           f"{r['status']} objective {r['objective']}"])
    w(M.JOB / 'gua_afolu_checks.csv', ['check', 'scenario', 'what', 'result', 'detail'], ac)
    for r in ac:
        print(*r)


main()
