"""Step 4: published_totals_comparison.csv, every published total beside the same quantity in the solved models.
No total drives an input (rule N1); the table only compares.

Totals: the NDC sector figures of the original job's sector_targets.csv (CR-SF-IPPU, CR-SF-AFOLU, CR-SF-WASTE, 2030
and 2035; a cut against BAU, as the NDC prints each contribution as emissions avoided) and the 2050 levels of
Table 4 of the National Decarbonization Plan (CR-T078 to CR-T081; levels), with every column of the table as printed
(plan_table4_p34.csv). Model quantity: the cut against the model BAU (BAU minus scenario) for the NDC figures, the
level for the plan values; CR_AFOLU: the ten CO2E_ category labels for the NDC figures, the agriculture labels for
CR-T079 and the land labels for CR-T081 (cr_machine.py). Difference = model minus published, percent of |published|.
The basis sentence of each document comes from published_basis.csv.
Usage: python -I fx_published.py <run tag>"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

tag = sys.argv[1]
J = M.JOB
ORIG = M.ROOT / '_LAC_HUB' / 'sectors_cr_20261130T070101Z'
T = {r['value_id']: r for r in csv.DictReader(open(ORIG / 'sector_targets.csv', encoding='utf-8'))}
T4 = list(csv.DictReader(open(J / 'plan_table4_p34.csv', encoding='utf-8')))
BASIS = {r['source_id']: r for r in csv.DictReader(open(J / 'published_basis.csv', encoding='utf-8'))}
DOC = {'CR-01': 'NDC 3.0 of Costa Rica (2025)', 'CR-02': 'National Decarbonization Plan 2018-2050 (2019)'}
lab = defaultdict(float)
for r in csv.DictReader(open(J / 'runs' / tag / 'emissions.csv', encoding='utf-8')):
    lab[(r['model'], r['scenario'], r['emission'], int(r['year']))] += float(r['value']) * M.KT_PER_UNIT[r['model']]
LABELS = {'CR_IPPU': ('CO2e_IPPU',), 'CR_WASTE': ('CO2e_WASTE',), 'CR_AFOLU': M.AFOLU_AGRI + M.AFOLU_LAND,
          'AGRI': M.AFOLU_AGRI, 'LAND': M.AFOLU_LAND}


def level(model, labels, sc, y):
    return sum(lab[(model, sc, e, y)] for e in labels)


def r2(x):
    return round(x, 2)


rows = []
for vid, model in (('CR-SF-IPPU-2030', 'CR_IPPU'), ('CR-SF-IPPU-2035', 'CR_IPPU'), ('CR-SF-AFOLU-2030', 'CR_AFOLU'),
                   ('CR-SF-AFOLU-2035', 'CR_AFOLU'), ('CR-SF-WASTE-2030', 'CR_WASTE'), ('CR-SF-WASTE-2035', 'CR_WASTE')):
    t = T[vid]
    y, pub = int(t['year']), float(t['value_kt_CO2e'])
    labs = LABELS[model]
    b = level(model, labs, 'BAU', y)
    cn, cl = b - level(model, labs, 'NDC', y), b - level(model, labs, 'LTS', y)
    parts = [r for r in T.values() if r['use'] == f'part of {vid}']
    names = [r['sector'].split('(')[1].split()[0].rstrip(')') for r in parts]
    printed = (f"sum of the estimated reductions the NDC prints per contribution, Gg CO2e avoided in {y}: "
               + ' + '.join(f"{n} {r['value']}" for n, r in zip(names, parts)) + f" = {t['value']}")
    rows.append([vid, DOC[t['source_id']], t['page'], y, printed, 'Gg CO2e (1 Gg = 1 kt)', pub, 'not printed (the NDC prints no sector value of its scenario without additional measures)',
                 '', '', '', '', '', model, ' + '.join(labs), 'cut against the model BAU (BAU minus scenario), kt CO2e',
                 r2(b), r2(cn), r2(cl), r2(cn - pub), r2((cn - pub) / abs(pub) * 100), r2(cl - pub),
                 r2((cl - pub) / abs(pub) * 100), BASIS[t['source_id']]['basis'] + ' (' + BASIS[t['source_id']]['pages'] + ')'])
for vid, model, labs in (('CR-T078', 'CR_IPPU', LABELS['CR_IPPU']), ('CR-T079', 'CR_AFOLU', LABELS['AGRI']),
                         ('CR-T080', 'CR_WASTE', LABELS['CR_WASTE']), ('CR-T081', 'CR_AFOLU', LABELS['LAND'])):
    t = T[vid]
    sector = next(r['sector'] for r in T4 if r['value_id'] == vid)
    cols = {r['column_as_printed']: r for r in T4 if r['sector'] == sector}
    me = cols[next(c for c, r in cols.items() if r['value_id'] == vid)]
    inv = next(r for c, r in cols.items() if c.startswith('Reference'))
    base = next(r for c, r in cols.items() if c.startswith('Base case'))
    two = next(r for c, r in cols.items() if c.startswith('Scenario 2'))
    one5 = next(r for c, r in cols.items() if c.startswith('Scenario 1.5'))
    pub = float(me['value_kt_CO2e'])
    y = int(me['year'])
    b, n, l_ = (level(model, labs, sc, y) for sc in ('BAU', 'NDC', 'LTS'))
    rows.append([vid, DOC['CR-02'], me['page'], y,
                 f"{me['value_as_printed']} in column '{me['column_as_printed']}', row '{me['row_as_printed']}' (no unit in the table; read as Mt CO2e)",
                 'Mt CO2e (Figure 8 axis)', pub,
                 f"base case {base['value_as_printed']} (2050); 2012 inventory {inv['value_as_printed']}", base['page'],
                 inv['value_as_printed'], base['value_as_printed'], two['value_as_printed'], one5['value_as_printed'],
                 model, ' + '.join(labs), 'level in 2050, kt CO2e', r2(b), r2(n), r2(l_), r2(n - pub),
                 r2((n - pub) / abs(pub) * 100), r2(l_ - pub), r2((l_ - pub) / abs(pub) * 100),
                 BASIS['CR-02']['basis'] + ' (' + BASIS['CR-02']['pages'] + ')'])
with open(J / 'published_totals_comparison.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['value_id', 'document', 'page', 'year', 'quantity_as_printed', 'unit', 'published_kt_CO2e',
                'document_reference_value', 'document_reference_page', 'table4_2012_inventory_as_printed',
                'table4_base_case_2050_as_printed', 'table4_scenario_2C_2050_as_printed',
                'table4_scenario_1p5C_2050_as_printed', 'model', 'model_labels', 'model_quantity', 'model_BAU_level_kt',
                'model_NDC_kt', 'model_LTS_kt', 'difference_NDC_kt', 'difference_NDC_percent', 'difference_LTS_kt',
                'difference_LTS_percent', 'document_basis'])
    w.writerows(rows)
for r in rows:
    print(r[0], r[3], r[6], r[16:23])
