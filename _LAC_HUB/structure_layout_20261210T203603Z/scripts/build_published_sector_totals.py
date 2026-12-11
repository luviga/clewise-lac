"""inputs/scenarios/published_sector_totals.csv: the published sector emission totals that the sector comparison of
the LAC_RULES_FIX2 job read (its 55 rows, with the published value and unit of the merged comparison table of the
LAC_STAGE4_INPUTS job), as a tracked input of the published totals comparison. Labels and the comparison kind come
from the model_labels column: '(model BAU minus scenario)' is a cut against BAU, 'sum of the CO2e labels of the
model' leaves the labels empty (every label with the CO2 token), a row without a model has no model value.
Usage: python -I build_published_sector_totals.py"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HUB = ROOT / '_LAC_HUB'
a = list(csv.DictReader(open(HUB / 'rules_fix2_20261130T212454Z' / 'published_totals_comparison.csv', encoding='utf-8')))
m = [r for r in csv.DictReader(open(HUB / 'stage4_inputs_20261201T233530Z' / 'published_totals_comparison_all.csv',
                                     encoding='utf-8')) if r['origin_table'].startswith('rules_fix2')]
assert len(a) == len(m) and all(x['value_id'] == y['value_id'] and x['year'] == y['year'] for x, y in zip(a, m))
out = []
for x, y in zip(a, m):
    ml = x['model_labels']
    labels, comp = '', 'level'
    if x['model']:
        if '(model BAU minus scenario)' in ml:
            comp = 'cut against BAU'
        lab = re.sub(r'\s*\(.*\)$', '', ml).strip()
        labels = '' if lab.startswith('sum of the') else lab.replace('+', '|')
    out.append(dict(value_id=x['value_id'], country=x['country'], sector=y['sector'], model=x['model'], labels=labels,
                    comparison=comp, scenario=('BAU' if x['scenario'] == 'reference' else x['scenario']), year=x['year'], published_value=y['published_value'],
                    unit=y['unit'], document=x['document'], page=x['page'], quantity_as_printed=x['quantity_as_printed'],
                    basis=x['basis']))
with open(ROOT / 'inputs' / 'scenarios' / 'published_sector_totals.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(out[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(out)
print(len(out), 'rows')
