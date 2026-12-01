"""Steps 5 and 6: inputs/scenarios/sector_scaling_ecu.csv, one row per Ecuador sector model, scenario and target year:
factor, value id matched, solved value (final solve), published value, gap in percent and the ASSUMPTION sentence.
Usage: python -I step5_6_scaling_table.py <final emissions csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import sys

em = {}
for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')):
    em[(r['model'], r['scenario'], r['emission'], int(r['year']))] = float(r['value'])
SECTOR = {'ECU_AGR': 'Agriculture', 'ECU_IPPU': 'IPPU', 'ECU_USCUSS': 'LULUCF', 'ECU_WASTE': 'Waste'}
VID = {'ECU_IPPU': 'ECU-P122', 'ECU_USCUSS': 'ECU-P117', 'ECU_WASTE': 'ECU-P127'}
UNIT = {'ECU_IPPU': 'Mt CO2e', 'ECU_WASTE': 'Mt CO2e', 'ECU_USCUSS': 'kt CO2e', 'ECU_AGR': 'kt CO2e'}
NDC_TXT = {
    'ECU_AGR': ('ASSUMPTION: NDC keeps the livestock and crop emission factors of the scenario workbook from 2025 to '
                '2050 unchanged (factor 1), because the values of this model stay as they are; the second NDC (ECU-01, '
                'Tabla 3 p.55) names sustainable livestock and crop systems without a sector quantity.'),
    'ECU_IPPU': ('ASSUMPTION: NDC keeps the model\'s IPPU measures from 2025 to 2050 (clinker factor of cement 0.68 from '
                 '2030, HFC use about 12 percent below BAU in 2035) with factor 1, because the NDC in force sets an '
                 'economy-wide target only; its IPPU action lines (ECU-01 Tabla 3 p.55) name cement additions and HFC '
                 'reduction, and PLANMICC p.134 gives the same 0.68 clinker factor for 2024 to 2035.'),
    'ECU_USCUSS': ('ASSUMPTION: NDC keeps the model\'s conditional land-use measures from 2026 to 2050 (land-change '
                   'demands cut to about 8 percent of BAU by 2035) with factor 1, because the NDC in force sets an '
                   'economy-wide target only; its LULUCF action lines (ECU-01 Tabla 3 p.55) name conservation, '
                   'restoration and deforestation control.'),
    'ECU_WASTE': ('ASSUMPTION: NDC keeps the model\'s waste measures from 2023 to 2050 (landfill gas power 0.14 Mt of '
                  'waste in 2035, more composting and recycling, wastewater treatment) with factor 1, because the NDC in '
                  'force sets an economy-wide target only; its waste action lines (ECU-01 Tabla 3 p.55) name methane '
                  'capture, organic waste use and wastewater treatment.'),
}
rows = []
for m in ('ECU_AGR', 'ECU_IPPU', 'ECU_USCUSS', 'ECU_WASTE'):
    rows.append(['Ecuador', m, SECTOR[m], 'NDC', 2035, 1.0, '', '', '', '', NDC_TXT[m]])
    f = M.JOB / 'work' / f'scale_{m}_LTS.json'
    if m == 'ECU_AGR' or not f.exists():
        rows.append(['Ecuador', m, SECTOR[m], 'LTS', 2050, 1.0, 'ECU-P112', '', '17257 kt CO2e', '',
                     'ASSUMPTION: LTS equals NDC in every value from 2021 to 2050 (factor 1), because the values of this '
                     'model stay as they are; PLANMICC sets 17,257 kt CO2e for agriculture in 2050 (p.115).'])
        continue
    s = json.load(open(f, encoding='utf-8'))
    val = sum(em.get((m, 'LTS', e, s['target_year']), 0.0) for e in s['labels'])
    gap = 100 * (val - s['target']) / abs(s['target'])
    reached = abs(gap) <= 1
    lab = ' plus '.join(s['labels'])
    txt = (f'LTS equals NDC through 2035; from 2036 to 2050 every value in which it differs from BAU moves to BAU plus '
           f'{s["factor"]:.4f} times the difference in 2050, on a straight line from factor 1 in 2035, so that {lab} '
           f'reaches {s["target"]:g} {UNIT[m]} in 2050, the PLANMICC CC 2070 target of the sector ({VID[m]}).')
    if not reached:
        txt = ('ASSUMPTION: ' + txt.replace('so that', 'towards') +
               f' The factor stops at {s["factor"]:.4f}, where a value of the scenario reaches a physical bound '
               f'(an activity or demand at 0), and {lab} is {val:.4g} {UNIT[m]} in 2050.')
    if m == 'ECU_IPPU':
        txt += ' The PLANMICC measures of p.134 and p.135 (clinker factor 0.60, ceramics and lime emission cuts) load first.'
    rows.append(['Ecuador', m, SECTOR[m], 'LTS', s['target_year'], round(s['factor'], 6), VID[m], round(val, 4),
                 s['target'], round(gap, 3), txt])
out = M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_ecu.csv'
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['country', 'model', 'sector', 'scenario', 'target_year', 'factor', 'value_id_matched', 'solved_value',
                'published_value', 'gap_percent', 'assumption_sentence'])
    w.writerows(rows)
print(len(rows), 'rows ->', out)
