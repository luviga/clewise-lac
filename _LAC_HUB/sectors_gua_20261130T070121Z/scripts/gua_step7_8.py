"""Steps 7 and 8 (tables): scenario difference register, compile comparison with the baseline, history identity,
LTS against NDC through 2035, names left, the GUA_AFOLU checks outside the suite, and history_identity.csv.
Compiled inputs compared: GUA_IPPU and GUA_WASTE B1_Output_Params/<scenario>; GUA_AFOLU 1_Parameters/<scenario>
(the tables its data files are written from). Baseline: the base snapshot compiled with its own scripts
(NDP compared with NDC and with LTS; NDPhigh and NDPlow removed).
Usage: python -I gua_step7_8.py <base root>"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import collections
import csv
import subprocess
import sys
from pathlib import Path

import openpyxl

import gua_lib as L

BASE = Path(sys.argv[1])
HIST = 2024
MODELS = {'GUA_IPPU': ('Guatemala/GUA_IPPU', 'B1_Output_Params'), 'GUA_WASTE': ('Guatemala/GUA_WASTE', 'B1_Output_Params'),
          'GUA_AFOLU': ('Guatemala/GUA_AFOLU', '1_Parameters')}
OLD = {'BAU': 'BAU', 'NDC': 'NDP', 'LTS': 'NDP'}
OLD_AFOLU = {'BAU': 'BAU', 'NDC': 'NDC', 'LTS': 'LTS'}


def w(name, head, rows, folder=None):
    with open((folder or M.JOB) / name, 'w', newline='', encoding='utf-8') as fh:
        x = csv.writer(fh, lineterminator='\n')
        x.writerow(head)
        x.writerows(rows)


def load(root, m, s):
    rel, sub = MODELS[m]
    return L.read_folder(root / rel / sub / s)


def kparts(key):
    d = dict(key[1])
    return d.get('TECHNOLOGY', ''), d.get('FUEL', ''), d.get('EMISSION', '')


def cells_index():
    """{(model, scenario, parameter, item, year): source} of the cells written by steps 4 to 6."""
    idx = {}
    for f in (M.JOB / 'work').glob('scaling_cells_GUA_*.csv'):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            if r['model'] == 'GUA_AFOLU':
                idx[('GUA_AFOLU', r['scenario'], r['parameter'], r['technology'], int(r['year']))] = r['rule']
            else:
                sc = 'NDC' if f.stem.endswith('_ndc') else 'LTS'
                item = r['key'].split('=', 1)[1]
                idx[(r['model'], sc, r['parameter'], item, int(r['year']))] = 'scaled (rule 1c)' if sc == 'NDC' else 'rules 4b and 4c'
    for r in csv.DictReader(open(M.JOB / 'work' / 'measure_cells_GUA_AFOLU.csv', encoding='utf-8')):
        idx[('GUA_AFOLU', 'NDC', r['parameter'], r['technology'], int(r['year']))] = 'measure GUA-M01 (rule 1a)'
    return idx


def main():
    idx = cells_index()
    new = {(m, s): load(M.ROOT, m, s) for m in MODELS for s in ('BAU', 'NDC', 'LTS')}
    diff_rows, unexpl, reg, hist_chk, lts_chk = [], [], [], [], []
    for m in MODELS:
        olds = OLD_AFOLU if m == 'GUA_AFOLU' else OLD
        nb = new[(m, 'BAU')]
        for s in ('BAU', 'NDC', 'LTS'):
            base = load(BASE, m, olds[s])
            cur = new[(m, s)]
            for k, a, b in L.diff(base, cur):
                y = L.year_of(k)
                t, f, e = kparts(k)
                item = t or f or e
                why = ''
                if k[0] == 'EmissionsPenalty' and b == 0:
                    why = 'repair: EmissionsPenalty to 0 (step 3)'
                elif s == 'BAU' and m == 'GUA_IPPU' and k[0] == 'CapitalCost':
                    why = 'cost rule 6: BAU takes the policy value (step 4)'
                elif s != 'BAU' and y is not None and y <= HIST and L.same(b, nb.get(k)):
                    why = 'history: equal to BAU (steps 2 and 3)'
                elif s == 'LTS' and y is not None and y <= 2035 and L.same(b, new[(m, 'NDC')].get(k)) and y >= 2025:
                    why = 'LTS equal to NDC through 2035 (step 6)'
                elif (m, s, k[0], item, y) in idx:
                    why = idx[(m, s, k[0], item, y)]
                elif s == 'LTS' and m != 'GUA_AFOLU' and y is not None and y > 2035:
                    why = ''
                row = [m, MODELS[m][1], s, olds[s], k[0], L.key_text(k), y, a, b, why]
                diff_rows.append(row)
                if not why:
                    unexpl.append(row)
        for s in ('NDC', 'LTS'):
            cur = new[(m, s)]
            grp = collections.defaultdict(list)
            for k, a, b in L.diff(nb, cur):
                y = L.year_of(k)
                if y is not None and y <= HIST:
                    hist_chk.append([m, s, k[0], L.key_text(k), y, a, b])
                grp[(k[0],) + kparts(k)].append((y, a, b))
            for (p, t, f, e), items in sorted(grp.items()):
                items.sort(key=lambda x: (x[0] or 0))
                ys = [i[0] for i in items if i[0] is not None]
                ex = items[len(items) // 2]
                if m == 'GUA_AFOLU':
                    meas = ('NDC 3.0 gross deforestation 0.020833 Mha in 2035 (GUA-M01), then ' if t == 'Deforestacion' else '') + \
                        ('land and practice limits of the model NDC, difference from BAU times 4.8275' if s == 'NDC' else 'LTS equal to NDC through 2035; after 2035 a straight line to the long-term case of the model, difference from BAU scaled up to 2.0420 in 2050')
                    src = 'GUA-01 Cuadro 1 and 3 (GUA-T031, GUA-M01)' if s == 'NDC' else 'GUA-04 (GUA-T064, GUA-T065)'
                elif m == 'GUA_IPPU':
                    meas = 'HFC phase-down of the model NDC, difference from BAU times 1.0802' if s == 'NDC' else 'LTS equal to NDC through 2035; after 2035 the NDC difference from BAU continues on its 2030 to 2035 line, scaled toward the long-term strategy'
                    src = 'GUA-01 Cuadro 1 (GUA-T026)' if s == 'NDC' else 'GUA-04 (GUA-T063)'
                else:
                    meas = 'waste and wastewater measures of the model NDC, unchanged' if s == 'NDC' else 'LTS equal to NDC through 2035; after 2035 the NDC difference from BAU continues on its 2030 to 2035 line, scaled toward the long-term strategy'
                    src = 'GUA-01 Cuadro 2 p.29 (no waste figure or measure)' if s == 'NDC' else 'GUA-04 (GUA-T066)'
                reg.append([MODELS[m][0], p, s, t, f, e, 'projection', len(items), min(ys) if ys else '', max(ys) if ys else '',
                            ex[0], ex[1], ex[2], meas, src])
        cur_n, cur_l = new[(m, 'NDC')], new[(m, 'LTS')]
        for k, a, b in L.diff(cur_n, cur_l):
            y = L.year_of(k)
            if y is not None and y <= 2035:
                lts_chk.append([m, k[0], L.key_text(k), y, a, b])
    w('compile_diff.csv', ['model', 'folder', 'scenario', 'baseline_folder', 'parameter', 'key', 'year', 'baseline_value', 'new_value', 'explanation'], diff_rows)
    w('compile_diff_unexplained.csv', ['model', 'folder', 'scenario', 'baseline_folder', 'parameter', 'key', 'year', 'baseline_value', 'new_value', 'explanation'], unexpl)
    w('history_identity_check.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'bau', 'policy'], hist_chk)
    w('lts_ndc_check.csv', ['model', 'parameter', 'key', 'year', 'ndc', 'lts'], lts_chk)
    w('scenario_difference_register.csv', ['model', 'parameter', 'scenario', 'technology', 'fuel', 'emission', 'year_group', 'cells', 'first_year', 'last_year',
                                           'example_year', 'bau_value', 'policy_value', 'policy_measure', 'source'], reg)
    print('compile diff', len(diff_rows), 'unexplained', len(unexpl), 'history', len(hist_chk), 'lts vs ndc', len(lts_chk), 'register', len(reg))
    # history_identity.csv: runner logs and AFOLU workbook cells
    hrows = []
    for m in ('GUA_IPPU', 'GUA_WASTE'):
        f = M.ROOT / MODELS[m][0] / 'Executables' / 'history_identity_log.csv'
        for r in csv.DictReader(open(f, encoding='utf-8')):
            hrows.append([m, r['scenario'], r['parameter'], r['key'], r['year'], r['before'], r['after'], 'B1 runner history rule: ' + r['source']])
    for r in csv.DictReader(open(M.JOB / 'work' / 'afolu_history_cells.csv', encoding='utf-8')):
        hrows.append(['GUA_AFOLU', r['scenario'], r['sheet'], r['key'], r['year'], r['before'], r['after'], f"workbook {r['workbook']} cell {r['cell']}: {r['action']}"])
    w('history_identity.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'before', 'after', 'how'], hrows)
    # names left
    names = []
    ok = {'BAU', 'NDC', 'LTS'}
    for m, (rel, sub) in MODELS.items():
        d = M.ROOT / rel
        for f in sorted((d / sub).rglob('*.csv')) + (sorted((d / 'A2_Output_Params').rglob('*.csv')) if m != 'GUA_AFOLU' else []):
            with open(f, encoding='utf-8') as fh:
                for r in csv.DictReader(fh):
                    v = r.get('Scenario')
                    if v not in (None, '') and v not in ok:
                        names.append([m, f.relative_to(M.ROOT).as_posix(), 'Scenario', v])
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
                                names.append([m, f'B1_Scenario_Config.xlsx/{ws.title}', col, v])
            wx = openpyxl.load_workbook(d / 'A2_Extra_Inputs' / 'A-Xtra_Scenarios.xlsx', read_only=True)
            for r in wx.worksheets[0].iter_rows(values_only=True):
                if r[0] in ('Main_Scenario', 'Other_Scenarios') and r[1] not in ok:
                    names.append([m, 'A2_Extra_Inputs/A-Xtra_Scenarios.xlsx', r[0], r[1]])
            for sub2 in ('A2_Output_Params', 'B1_Output_Params', 'Executables'):
                for x in (d / sub2).iterdir():
                    if x.is_dir() and x.name.replace('_0', '') not in ok | {'Default'}:
                        names.append([m, f'{sub2}/{x.name}', 'folder', x.name])
        else:
            for sub2 in ('1_Parameters', '2_Model'):
                for x in (d / sub2).iterdir():
                    if x.is_dir() and x.name not in ok:
                        names.append([m, f'{sub2}/{x.name}', 'folder', x.name])
    w('names_left.csv', ['model', 'file', 'field', 'name'], names)
    print('names left', len(names))
    # GUA_AFOLU checks outside the suite
    ac = []
    d = M.ROOT / MODELS['GUA_AFOLU'][0]
    for s in ('BAU', 'NDC', 'LTS'):
        r = subprocess.run([M.GLPSOL, '--check', '-m', str(d / 'Long_Model.txt'), '-d', str(d / '2_Model' / s / 'data_land.txt')],
                           capture_output=True, text=True, cwd=str(M.TMP))
        okc = r.returncode == 0 and 'Model has been successfully generated' in r.stdout
        ac.append(['translation', s, 'glpsol --check -m Long_Model.txt -d data_land.txt', 'pass' if okc else 'FAIL', r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]])
    for s in ('NDC', 'LTS'):
        n = sum(1 for x in hist_chk if x[0] == 'GUA_AFOLU' and x[1] == s)
        ac.append(['history identical (gate 2)', s, 'keys up to 2024 differing from BAU', 'pass' if n == 0 else 'FAIL', n])
    n = sum(1 for x in lts_chk if x[0] == 'GUA_AFOLU')
    ac.append(['LTS equals NDC through 2035 (gate 3)', 'LTS', 'keys up to 2035 differing from NDC', 'pass' if n == 0 else 'FAIL', n])
    for s in ('BAU', 'NDC', 'LTS'):
        nz = sum(1 for (p, k), v in new[('GUA_AFOLU', s)].items() if p == 'EmissionsPenalty' and v not in (0, 0.0))
        ac.append(['every EmissionsPenalty 0', s, 'non-zero EmissionsPenalty values', 'pass' if nz == 0 else 'FAIL', nz])
    costp = ('CapitalCost', 'FixedCost', 'VariableCost')
    for s in ('NDC', 'LTS'):
        nd = sum(1 for k, a, b in L.diff(new[('GUA_AFOLU', 'BAU')], new[('GUA_AFOLU', s)]) if k[0] in costp)
        ac.append(['rule 6 (same cost in every scenario)', s, 'cost values differing from BAU', 'pass' if nd == 0 else 'FAIL', nd])
    regk = {(r[1], r[2], r[3]) for r in reg if r[0] == MODELS['GUA_AFOLU'][0]}
    miss = 0
    for s in ('NDC', 'LTS'):
        for k, a, b in L.diff(new[('GUA_AFOLU', 'BAU')], new[('GUA_AFOLU', s)]):
            if (k[0], s, kparts(k)[0]) not in regk:
                miss += 1
    ac.append(['every policy difference in the register', 'NDC, LTS', 'differences with no register row', 'pass' if miss == 0 else 'FAIL', miss])
    st = M.JOB / 'work' / 'final_status.csv'
    if st.exists():
        for r in csv.DictReader(open(st, encoding='utf-8')):
            if r['model'] == 'GUA_AFOLU':
                ac.append(['solves OPTIMAL', r['scenario'], 'glpsol status of the data file', 'pass' if 'OPTIMAL' in r['status'] else 'FAIL', f"{r['status']} objective {r['objective']}"])
    w('gua_afolu_checks.csv', ['check', 'scenario', 'what', 'result', 'detail'], ac)
    for r in ac:
        print(*r)


main()
