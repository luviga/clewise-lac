"""inputs/scenarios/sector_scaling_hon.csv: one row per model, sector, scenario and target year with the factor of the
rule 1c scaling, the figure matched, the solved and published values in the model's unit (the published value is the
NDC 3.0 figure as a share of its own sector BAU applied to the model BAU) and the gap; an ASSUMPTION sentence where the
factor is not set by a published figure (a physical bound set it). Values come from work/targets_model.csv, the
factors from the command line and the solved values from the final emissions file.
Usage: python -I step5_table.py <final emissions csv> <model:group:f30:f35:limit_text> [...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

import hon_lib as L
import hon_scale as SC

SECTOR = {'agriculture': 'Agriculture', 'land': 'LULUCF', 'ippu': 'IPPU', 'waste': 'Waste'}
em = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')):
    em[(r['model'], r['scenario'])].append((r['emission'], int(r['year']), float(r['value'])))
fx, why = {}, {}
for a in sys.argv[2:]:
    m, g, f30, f35, lim = a.split(':', 4)
    fx[(m, g)] = (float(f30), float(f35))
    why[(m, g)] = lim
rows = []
for r in csv.DictReader(open(M.JOB / 'work' / 'targets_model.csv', encoding='utf-8')):
    m, g, y = r['model'], r['group'], int(r['year'])
    f30, f35 = fx[(m, g)]
    f = f30 if y == 2030 else f35
    labels = SC.LABELS[(m, g)]
    b = SC.label_value(em[(m, 'BAU')], labels, y)
    cut = b - SC.label_value(em[(m, 'NDC')], labels, y)
    tgt = float(r['share_of_ndc_bau']) * abs(b)
    gap = 100 * (cut - tgt) / abs(tgt)
    unit = r['unit']
    assumption = ''
    if why[(m, g)]:
        assumption = (f'ASSUMPTION: the agricultural NDC measures of {m} are scaled by {f:.4f} in every year from 2025 '
                      f'to 2050, the largest factor at which {why[(m, g)]}; at this factor the cut of the agricultural '
                      f'CO2e labels against BAU in {y} is {cut:.3f} {unit}, below the {tgt:.3f} {unit} that the NDC 3.0 '
                      f'cut of {r["published_kt"]} kt CO2e (p.25) gives as a share ({float(r["share_of_ndc_bau"]):.4f}) '
                      f'of its own agriculture BAU of {r["ndc_sector_bau_kt"]} kt (Tabla 2, p.24) applied to the model '
                      f'BAU of {b:.3f} {unit}.')
    rows.append(['Honduras', m, SECTOR[g], 'NDC', y, round(f, 6), r['value_id'], round(cut, 6), round(tgt, 6), unit,
                 round(gap, 3), assumption])
L.write_csv(M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_hon.csv',
            ['country', 'model', 'sector', 'scenario', 'target_year', 'factor', 'value_id_matched', 'solved_value',
             'published_value', 'unit', 'gap_percent', 'assumption'], rows)
for r in rows:
    print(r[:11])
