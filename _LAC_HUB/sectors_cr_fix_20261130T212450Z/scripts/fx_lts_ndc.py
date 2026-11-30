"""Step 3 (rule N2): every CO2e label of each model and every year after lts_equals_ndc_until (stage controller
table) where the solved LTS emission exceeds the solved NDC emission by more than rel_tol (config/gates/thresholds.csv)
of the absolute NDC value. Labels: every emission label of the model whose name holds CO2E (any case).

Usage: python -I fx_lts_ndc.py <tag_before> [<tag_after>] [--actions model=action ...]
  tag_before: the run (runs/<tag>/emissions.csv) the list of step 3.1 is made from;
  tag_after:  the run after step 3 (the same tag when step 3 changed nothing).
Writes lts_ndc_emissions_check.csv (model, label, year, NDC, LTS before step 3, LTS after, unit, excess before,
excess after, action) with one row per label and year after 2035, and prints the label-years that exceed."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv
import sys

args = [a for a in sys.argv[1:] if not a.startswith('--') and '=' not in a]
acts = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
tb = args[0]
ta = args[1] if len(args) > 1 else args[0]
ctrl = {r['name']: r['value'] for r in csv.DictReader(open(M.ROOT / 'config' / 'scenarios' / 'rules' / 'stage_controller.csv', encoding='utf-8'))}
UNTIL = int(ctrl['lts_equals_ndc_until'])
thr = {r['key']: r['value'] for r in csv.DictReader(open(M.ROOT / 'config' / 'gates' / 'thresholds.csv', encoding='utf-8'))}
REL = float(thr['rel_tol'])
UNIT = {'CR_AFOLU': 'Mt CO2e', 'CR_IPPU': 't CO2e', 'CR_WASTE': 't CO2e'}


def load(tag):
    d = {}
    for r in csv.DictReader(open(M.JOB / 'runs' / tag / 'emissions.csv', encoding='utf-8')):
        if 'CO2E' in r['emission'].upper():
            d[(r['model'], r['scenario'], r['emission'], int(r['year']))] = float(r['value'])
    return d


B, A = load(tb), load(ta)


def excess(lts, ndc):
    return lts - ndc > REL * abs(ndc)


rows, over_b, over_a = [], [], []
keys = sorted({(m, e, y) for (m, s, e, y) in B if s == 'NDC' and y > UNTIL})
for m, e, y in keys:
    n, lb = B[(m, 'NDC', e, y)], B.get((m, 'LTS', e, y))
    na, la = A.get((m, 'NDC', e, y)), A.get((m, 'LTS', e, y))
    xb = lb is not None and excess(lb, n)
    xa = la is not None and na is not None and excess(la, na)
    if xb:
        over_b.append((m, e, y, n, lb))
    if xa:
        over_a.append((m, e, y, na, la))
    rows.append([m, e, y, repr(n), repr(lb), repr(la), repr(na), UNIT[m], 'yes' if xb else 'no', 'yes' if xa else 'no',
                 acts.get(m, 'none')])
with open(M.JOB / 'lts_ndc_emissions_check.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'label', 'year', 'NDC', 'LTS_before_step3', 'LTS_after', 'NDC_after', 'unit',
                'LTS_above_NDC_before', 'LTS_above_NDC_after', 'action'])
    w.writerows(rows)
print(f'lts_equals_ndc_until {UNTIL}, rel_tol {REL}; label-years checked {len(rows)}; above NDC before {len(over_b)}, after {len(over_a)}')
for x in over_b[:60]:
    print('before', x)
for x in over_a[:60]:
    print('after', x)
