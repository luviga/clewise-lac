"""Step 8 checks on the final compile and solves of the three Honduras sector models.
  history_identity.csv        every value the runners' history rule set (Executables/history_rule_log.csv of each
                              model, final compile)
  history_identity_check.csv  every key up to the history end year where NDC or LTS differs from BAU (a missing key
                              reads the declared default); must be empty
  lts_ndc_check.csv           every key up to 2035 where LTS differs from NDC; must be empty
  names_left.csv              every scenario name other than BAU, NDC, LTS in the scenario fields of the configuration
                              and of the compiled outputs
  sector_targets_check.csv    each published figure against the final solved emissions, each loaded measure against
                              its published value, the livestock cumulative figure beside the model
  solve_status.csv            status and objective of every final solve
Usage: python -I step8_checks.py <final status csv> <final emissions csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

import openpyxl
import pandas as pd

import hon_lib as L
import hon_scale as SC

OK = {'BAU', 'NDC', 'LTS'}
st_f, em_f = sys.argv[1], sys.argv[2]


def defaults(m):
    d = pd.read_excel(L.mdir(M.ROOT, m) / 'B1_Default_Param.xlsx')
    return {str(a): float(b) for a, b in zip(d.iloc[:, 0], d.iloc[:, 1])}


# history identity
log, check, lts_ndc = [], [], []
for m in L.MODELS:
    d = L.mdir(M.ROOT, m)
    f = d / 'Executables' / 'history_rule_log.csv'
    if f.exists():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            log.append([m, r['scenario'], r['parameter'], r['key'], r['before'], r['after']])
    dflt = defaults(m)
    bau = L.read_folder(d / 'B1_Output_Params' / 'BAU')
    ndc = L.read_folder(d / 'B1_Output_Params' / 'NDC')
    lts = L.read_folder(d / 'B1_Output_Params' / 'LTS')
    for scen, pol in (('NDC', ndc), ('LTS', lts)):
        for k, a, b in L.diff(bau, pol):
            y = L.year_of(k)
            if y is None or y > L.HISTORY_END:
                continue
            a0 = dflt.get(k[0], 0.0) if a is None else a
            b0 = dflt.get(k[0], 0.0) if b is None else b
            if not L.same(float(a0), float(b0)):
                check.append([m, scen, k[0], L.key_text(k), y, a, b])
    for k, a, b in L.diff(ndc, lts):
        y = L.year_of(k)
        if y is None or y <= 2035:
            lts_ndc.append([m, k[0], L.key_text(k), y, a, b])
L.write_csv(M.JOB / 'history_identity.csv', ['model', 'scenario', 'parameter', 'key', 'before', 'after'], log)
L.write_csv(M.JOB / 'history_identity_check.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'bau', 'policy'],
            check)
L.write_csv(M.JOB / 'lts_ndc_check.csv', ['model', 'parameter', 'key', 'year', 'ndc', 'lts'], lts_ndc)

# names left
names = []
for m in L.MODELS:
    d = L.mdir(M.ROOT, m)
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
        if r and r[0] in ('Other_Scenarios', 'Main_Scenario') and str(r[1]) not in OK:
            names.append([m, 'A-Xtra_Scenarios.xlsx', str(r[0]), str(r[1])])
    for folder in ('A2_Output_Params', 'B1_Output_Params', 'Executables'):
        base = d / folder
        if not base.exists():
            continue
        for s in base.iterdir():
            n = s.name[:-2] if folder == 'Executables' and s.name.endswith('_0') else s.name
            if s.is_dir() and n not in OK and n != 'Default':
                names.append([m, folder, 'folder', n])
            if s.is_dir() and folder != 'Executables' and s.name != 'Default':
                for f in s.glob('*.csv'):
                    with open(f, encoding='utf-8', newline='') as fh:
                        for r in csv.DictReader(fh):
                            v = r.get('Scenario')
                            if v and v not in OK:
                                names.append([m, folder, f'{s.name}/{f.name}', v])
                                break
L.write_csv(M.JOB / 'names_left.csv', ['model', 'file', 'field', 'name'], names)

# solve status
st = list(csv.DictReader(open(st_f, encoding='utf-8')))
L.write_csv(M.JOB / 'solve_status.csv', ['model', 'scenario', 'status', 'objective', 'seconds'],
            [[r['model'], r['scenario'], r['status'], r['objective'], r['seconds']] for r in st])

# targets check
em = defaultdict(list)
for r in csv.DictReader(open(em_f, encoding='utf-8')):
    em[(r['model'], r['scenario'])].append((r['emission'], int(r['year']), float(r['value'])))
tc = []
for r in csv.DictReader(open(M.JOB / 'work' / 'targets_model.csv', encoding='utf-8')):
    m, g, y = r['model'], r['group'], int(r['year'])
    labels = SC.LABELS[(m, g)]
    b = SC.label_value(em[(m, 'BAU')], labels, y)
    for scen in ('NDC', 'LTS'):
        v = SC.label_value(em[(m, scen)], labels, y)
        cut = b - v
        tgt = float(r['share_of_ndc_bau']) * abs(b)
        gap = 100 * (cut - tgt) / abs(tgt)
        tc.append([r['value_id'], 'figure', m, g, scen, y, 'cut against BAU', round(tgt, 4), round(cut, 4), r['unit'],
                   round(gap, 3), 'met within 1 percent' if abs(gap) <= 1 else 'unreachable (For the Discussion)',
                   f'model BAU {b:.4f}; published {r["published_kt"]} kt over the NDC sector BAU '
                   f'{r["ndc_sector_bau_kt"]} kt = {float(r["share_of_ndc_bau"]):.6f}'])
# livestock cumulative (HON-T036) beside the model: cut of the livestock labels 2025-2035
liv = ['CO2e_LULUCF_FERMEN', 'CO2e_LULUCF_GESTI', 'CO2e_LULUCF_GESTI_N2O']
for scen in ('NDC', 'LTS'):
    cum = sum(SC.label_value(em[('HON_AFOLU', 'BAU')], liv, y) - SC.label_value(em[('HON_AFOLU', scen)], liv, y)
              for y in range(2021, 2036))
    tc.append(['HON-T036', 'figure (check only)', 'HON_AFOLU', 'agriculture', scen, 2035,
               'cumulative cut 2021-2035 of the livestock labels', 2.1, round(cum, 4), 'Mt CO2e',
               round(100 * (cum - 2.1) / 2.1, 3), 'reported beside the model (not matched)',
               'labels CO2e_LULUCF_FERMEN, _GESTI, _GESTI_N2O; years up to 2024 equal BAU'])
# measures: compiled values against the published values
for model, par, item, col, year, want, vid in (
        ('HON_IPPU', 'InputActivityRatio', 'CLK_PROD', 'FUEL', 2030, 0.676, 'HON-S01'),
        ('HON_IPPU', 'InputActivityRatio', 'CLK_PROD', 'FUEL', 2035, 0.665, 'HON-S02')):
    for scen in ('NDC', 'LTS'):
        t = L.read_folder(L.mdir(M.ROOT, model) / 'B1_Output_Params' / scen)
        v = [x for k, x in t.items() if k[0] == par and dict(k[1]).get(col) == item and L.year_of(k) == year]
        tc.append([vid, 'measure', model, 'ippu', scen, year, 'clinker factor of cement', want, v[0] if v else '',
                   'fraction', '', 'equal' if v and abs(v[0] - want) < 1e-9 else 'differs', ''])
for scen in ('NDC', 'LTS'):
    d = L.mdir(M.ROOT, 'HON_WASTE') / 'B1_Output_Params'
    b = L.read_folder(d / 'BAU')
    t = L.read_folder(d / scen)

    def val(tab, par, col, item, y):
        v = [x for k, x in tab.items() if k[0] == par and dict(k[1]).get(col) == item and L.year_of(k) == y]
        return v[0] if v else None
    for y, cut, vid in ((2030, 0.05, 'HON-T046'), (2035, 0.10, 'HON-T047')):
        db = val(b, 'SpecifiedAnnualDemand', 'FUEL', 'E5TSWTSW', y)
        dp = val(t, 'SpecifiedAnnualDemand', 'FUEL', 'E5TSWTSW', y)
        got = 1 - dp / db
        tc.append([vid, 'measure', 'HON_WASTE', 'waste', scen, y, 'solid waste generation cut against BAU', cut,
                   round(got, 6), 'fraction', '', 'equal within the 4-decimal rounding' if abs(got - cut) < 1e-6
                   else 'differs', f'generation BAU {db}, {scen} {dp}'])
    for y, rate, vid in ((2030, 0.22, 'HON-S04'), (2035, 0.30, 'HON-S05')):
        LL = 'TotalTechnologyAnnualActivityLowerLimit'
        sep = val(t, LL, 'TECHNOLOGY', 'INORG_SS', y) + val(t, LL, 'TECHNOLOGY', 'ORG_SS', y)
        dp = val(t, 'SpecifiedAnnualDemand', 'FUEL', 'E5TSWTSW', y)
        tc.append([vid, 'measure', 'HON_WASTE', 'waste', scen, y, 'rate of use of recoverable waste', rate,
                   round(sep / dp, 6), 'fraction', '', 'equal within the 4-decimal rounding'
                   if abs(sep / dp - rate) < 1e-5 else 'differs', f'separated {sep:.4f} of {dp}'])
L.write_csv(M.JOB / 'sector_targets_check.csv', ['value_id', 'kind', 'model', 'group', 'scenario', 'year', 'quantity',
                                                 'published_in_model_terms', 'solved_or_loaded', 'unit',
                                                 'gap_percent', 'result', 'note'], tc)
print('history values set', len(log), '| history differences left', len(check), '| LTS vs NDC to 2035',
      len(lts_ndc), '| names left', len(names))
for r in tc:
    print(r[:12])
