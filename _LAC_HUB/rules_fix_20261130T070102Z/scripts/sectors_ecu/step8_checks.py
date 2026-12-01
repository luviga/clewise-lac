"""Step 8 checks on the final compile and solves of the four Ecuador sector models.
  history_identity.csv   every key of years up to the history end year that this job set to BAU in NDC or LTS (from
                         compile_diff.csv: before = baseline policy value, after = new value), and, as rows with
                         check 'remaining', every key up to that year where NDC or LTS still differs from BAU (must be 0)
  lts_ndc_check.csv      every key up to 2035 where LTS differs from NDC (must be 0)
  names_left.csv         every scenario name other than BAU, NDC, LTS in the scenario fields of the configuration
                         (B1_Scenario_Config.xlsx sheet Scenarios and the Scenario column of its sheets,
                         A-Xtra_Scenarios.xlsx) and of the compiled outputs (folder names and Scenario column of
                         A2_Output_Params, B1_Output_Params, Executables)
  sector_targets_check.csv  each figure matched (work/scale_*.json) against the final solved emissions
  gate_counts.csv        FAIL and WARN counts per check and model at the b1 point, baseline and final
Usage: python -I step8_checks.py <final emissions csv> <baseline gate_summary.csv> <final gate_summary.csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import sys

import openpyxl

import ecu_lib as L

OK = {'BAU', 'NDC', 'LTS'}
em_f, gb, gf = sys.argv[1], sys.argv[2], sys.argv[3]


def write(name, head, rows):
    with open(M.JOB / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)


# history identity
hist = []
for r in csv.DictReader(open(M.JOB / 'compile_diff.csv', encoding='utf-8')):
    if r['folder'] == 'B1_Output_Params' and r['explanation'].startswith(('history', 'repair: policy row')):
        hist.append([r['model'], r['scenario'], r['parameter'], r['key'], r['year'], r['baseline_value'],
                     r['new_value'], 'set to BAU (step 2)'])
remaining, lts_ndc = 0, []
for m in L.MODELS:
    d = M.ROOT / 'Ecuador' / m / 'B1_Output_Params'
    bau = L.read_folder(d / 'BAU')
    ndc = L.read_folder(d / 'NDC')
    lts = L.read_folder(d / 'LTS')
    for scen, pol in (('NDC', ndc), ('LTS', lts)):
        for k, a, b in L.diff(bau, pol):
            y = L.year_of(k)
            if y is not None and y <= L.HISTORY_END and not L.same(float(a or 0.0), float(b or 0.0)):
                hist.append([m, scen, k[0], L.key_text(k), y, a, b, 'remaining difference'])
                remaining += 1
    for k, a, b in L.diff(ndc, lts):
        y = L.year_of(k)
        if y is None or y <= 2035:
            lts_ndc.append([m, k[0], L.key_text(k), y, a, b])
write('history_identity.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'before', 'after', 'check'], hist)
write('lts_ndc_check.csv', ['model', 'parameter', 'key', 'year', 'ndc', 'lts'], lts_ndc)

# names left
names = []
for m in L.MODELS:
    d = M.ROOT / 'Ecuador' / m
    wb = openpyxl.load_workbook(d / 'B1_Scenario_Config.xlsx', read_only=True)
    for ws in wb.worksheets:
        rows = ws.iter_rows(values_only=True)
        head = next(rows, None) or ()
        cols = [i for i, h in enumerate(head) if h in (('Name', 'Reference') if ws.title == 'Scenarios' else ('Scenario',))]
        for r in rows:
            for i in cols:
                v = r[i] if i < len(r) else None
                if v is not None and str(v) not in OK:
                    names.append([m, 'B1_Scenario_Config.xlsx', ws.title, str(v)])
    wx = openpyxl.load_workbook(d / 'A2_Extra_Inputs' / 'A-Xtra_Scenarios.xlsx', read_only=True)
    for r in wx.worksheets[0].iter_rows(values_only=True):
        if r and r[0] == 'Other_Scenarios' and str(r[1]) not in OK:
            names.append([m, 'A-Xtra_Scenarios.xlsx', 'Other_Params', str(r[1])])
    for folder in ('A2_Output_Params', 'B1_Output_Params', 'Executables'):
        base = d / folder
        if not base.exists():
            continue
        for s in base.iterdir():
            n = s.name[:-2] if folder == 'Executables' and s.name.endswith('_0') else s.name
            if s.is_dir() and n not in OK and n != 'Default':
                names.append([m, folder, 'folder', n])
            if s.is_dir() and folder != 'Executables':
                for f in s.glob('*.csv'):
                    with open(f, encoding='utf-8', newline='') as fh:
                        for r in csv.DictReader(fh):
                            v = r.get('Scenario')
                            if v and v not in OK and not (s.name == 'Default'):
                                names.append([m, folder, f'{s.name}/{f.name}', v])
                                break
write('names_left.csv', ['model', 'file', 'field', 'name'], names)

# targets check
em = {}
for r in csv.DictReader(open(em_f, encoding='utf-8')):
    em[(r['model'], r['scenario'], r['emission'], int(r['year']))] = float(r['value'])
tc = []
for m in L.MODELS:
    f = M.JOB / 'work' / f'scale_{m}_LTS.json'
    if not f.exists():
        continue
    s = json.load(open(f, encoding='utf-8'))
    val = sum(em.get((m, 'LTS', e, s['target_year']), 0.0) for e in s['labels'])
    gap = 100 * (val - s['target']) / abs(s['target'])
    tc.append([m, 'LTS', s['target_year'], '+'.join(s['labels']), round(val, 4), s['target'], round(gap, 3),
               'met' if abs(gap) <= 1 else 'unreachable', round(s['factor'], 6), round(s['factor_limit'], 6)])
write('sector_targets_check.csv', ['model', 'scenario', 'year', 'labels', 'solved', 'published', 'gap_percent',
                                   'result', 'factor', 'factor_limit_physical_bounds'], tc)

# gate counts
gc = []
for point, f in (('baseline', gb), ('final', gf)):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        gc.append([point, r['model'], r['check'], r['class'], r['count']])
write('gate_counts.csv', ['run', 'model', 'check', 'class', 'count'], gc)
print('history set', len([h for h in hist if h[-1] != 'remaining difference']), 'remaining', remaining,
      '| LTS vs NDC to 2035', len(lts_ndc), '| names left', len(names), '| targets', tc)
