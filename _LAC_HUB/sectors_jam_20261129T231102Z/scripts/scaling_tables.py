"""Step 5 outputs: inputs/scenarios/sector_scaling_jam.csv (one row per sector model, sector, scenario and target year:
factor, value matched, solved and published value, gap, ASSUMPTION sentence) and scaling_cells.csv in the job folder
(every workbook cell this job changed for a measure or for LTS equals NDC, from work/scaling_cells.csv). The numbers of
the ASSUMPTION sentences are read from the compiled inputs of this run (B1_Output_Params).
Usage: python -I scaling_tables.py"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jamlib as J  # noqa: E402


def val(model, scen, par, item, y):
    rows, cols = J.read_scenario(J.ROOT, model, scen).get(par, ({}, []))
    for k, v in rows.items():
        if J.year_of(k, cols) == y and item in k:
            return float(v if not isinstance(v, list) else v[0])
    return None


def pct(model, scen, par, items, y):
    b = sum(val(model, 'BAU', par, i, y) or 0 for i in items)
    p = sum(val(model, scen, par, i, y) or 0 for i in items)
    return 100 * (p - b) / b if b else 0.0


ck = {(r['value_id'], r['scenario']): r for r in csv.DictReader(open(J.JOB / 'sector_targets_check.csv', encoding='utf-8'))}
A = 'JAM_AFOLU'
d = lambda s, f, y: val(A, s, 'SpecifiedAnnualDemand', f, y) - val(A, 'BAU', 'SpecifiedAnnualDemand', f, y)  # noqa: E731
crops = ['T5BANAGR', 'T5CERAGR', 'T5CNTAGR', 'T5COCAGR', 'T5COFAGR', 'T5CONAGR', 'T5FRTAGR', 'T5LEGAGR', 'T5OTTUAGR',
         'T5PLAAGR', 'T5POTAGR', 'T5VEGAGR', 'T5YAMAGR']
live = ['T5CARBOVGAN', 'T5CARPOLGAN', 'T5CARPORGAN', 'T5LECGAN', 'T5OTRCARGAN']
ear = 'EmissionActivityRatio'
rows = []


def row(model, sector, scen, ty, factor, vid, sol, pub, gap, sent):
    rows.append(['Jamaica', model, sector, scen, ty, factor, vid, sol, pub, gap, sent])


for vid, sc in (('JAM-T036', 'NDC'), ('JAM-T039', 'NDC'), ('JAM-T040', 'NDC'), ('JAM-T096', 'LTS'), ('JAM-T097', 'LTS'), ('JAM-T100', 'LTS')):
    c = ck[(vid, sc)]
    yr = {'JAM-T036': 2035, 'JAM-T039': 2030, 'JAM-T040': 2035}.get(vid, 2050)
    row(A, 'agriculture' if vid == 'JAM-T100' else 'forestry', sc, yr, 'measure loaded (no factor)', vid, c['solved'],
        c['published'], c['gap_percent'], '')
row(A, 'forestry', 'NDC', 2035, 1, '', '', '', '',
    f"ASSUMPTION JAM_AFOLU-NDC-1: the NDC keeps the model's secondary and dry forest increases, "
    f"{d('NDC', 'E5BOSSEC', 2030):.4f} Mha and {d('NDC', 'E5BOSDRY', 2030):.4f} Mha above BAU in 2030, "
    f"{d('NDC', 'E5BOSSEC', 2035):.4f} Mha and {d('NDC', 'E5BOSDRY', 2035):.4f} Mha in 2035 and "
    f"{d('NDC', 'E5BOSSEC', 2050):.4f} Mha and {d('NDC', 'E5BOSDRY', 2050):.4f} Mha in 2050, because NDC 3.0 publishes "
    "no figure for these forest classes and its forest measures count towards the forestry target (p.7); together with "
    "the published measures the forest area of 2050 stays above the long-term strategy's 3 percent of land over 2020 (p.15).")
row(A, 'land use', 'NDC', 2035, 1, '', '', '', '',
    f"ASSUMPTION JAM_AFOLU-NDC-2: the NDC keeps the model's lower settlement and other land demand, "
    f"{d('NDC', 'E5COBSET', 2030):.4f} Mha and {d('NDC', 'E5COBOTL', 2030):.4f} Mha against BAU in 2030 and "
    f"{d('NDC', 'E5COBSET', 2050):.4f} Mha and {d('NDC', 'E5COBOTL', 2050):.4f} Mha in 2050, with their activity bands, "
    "because NDC 3.0 publishes no land-use figure for these classes; no public document gives a value to check it against.")
row(A, 'agriculture', 'NDC', 2035, 1, '', '', '', '',
    f"ASSUMPTION JAM_AFOLU-NDC-3: the NDC keeps the model's pasture sequestration factor of "
    f"{val(A, 'NDC', ear, 'LU_PAS', 2030):.4f} Mt CO2e per Mha in 2030 and {val(A, 'NDC', ear, 'LU_PAS', 2050):.4f} in 2050 "
    "(0 in BAU), because NDC 3.0 publishes no agriculture measure; the long-term strategy plans silvopastoral solutions "
    "by 2050 (p.15, p.87).")
row(A, 'agriculture', 'NDC', 2035, 1, '', '', '', '',
    f"ASSUMPTION JAM_AFOLU-NDC-4: the NDC keeps the model's crop and livestock emission factor reductions, "
    f"{pct(A, 'NDC', ear, crops, 2030):.1f} percent (crops, sum of factors) and {pct(A, 'NDC', ear, live, 2030):.1f} percent "
    f"(livestock) against BAU in 2030, {pct(A, 'NDC', ear, crops, 2035):.1f} and {pct(A, 'NDC', ear, live, 2035):.1f} percent "
    f"in 2035 and {pct(A, 'NDC', ear, crops, 2050):.1f} and {pct(A, 'NDC', ear, live, 2050):.1f} percent in 2050, because "
    "NDC 3.0 covers no agriculture; the long-term strategy's 2030 milestone of livestock emissions 14 percent below 2020 "
    "(p.14, p.87) is smaller than the model's livestock reduction.")
row(A, 'agriculture', 'LTS', 2050, 1, '', '', '', '',
    f"ASSUMPTION JAM_AFOLU-LTS-1: after 2035 the LTS keeps the model's deeper crop, livestock and pasture factors, "
    f"{pct(A, 'LTS', ear, crops, 2050):.1f} percent (crops) and {pct(A, 'LTS', ear, live, 2050):.1f} percent (livestock) "
    f"against BAU in 2050 and a pasture factor of {val(A, 'LTS', ear, 'LU_PAS', 2050):.4f} Mt CO2e per Mha, because the "
    "long-term strategy dates its agriculture cuts 2030 (p.87) and gives no later figure for crops and livestock; its 2050 "
    "silvopastoral measure is loaded on cropland separately (JAM-T100).")
W = 'JAM_WASTE'
row(W, 'waste', 'NDC', 2035, 0, '', '', '', '',
    "ASSUMPTION JAM_WASTE-NDC-1: the NDC equals BAU in every waste input for 2021 to 2055, because NDC 3.0 covers energy, "
    "cement and forestry only and holds no waste measure or figure (p.6); the model BAU gives 1.31 Mt CO2e in 2050 "
    "against 1.3 Mt in the long-term strategy's baseline trajectory (p.89).")
lim = 'TotalTechnologyAnnualActivityLowerLimit'
row(W, 'waste', 'LTS', 2050, 1, '', '', '', '',
    f"ASSUMPTION JAM_WASTE-LTS-1: from 2036 the LTS keeps the model's waste treatment limits, composting at least "
    f"{val(W, 'LTS', lim, 'COMPOST', 2036):.4f} Mt in 2036 and {val(W, 'LTS', lim, 'COMPOST', 2050):.4f} Mt in 2050 and "
    f"sanitary landfill at least {val(W, 'LTS', lim, 'LANDFILL', 2036):.4f} Mt in 2036 and "
    f"{val(W, 'LTS', lim, 'LANDFILL', 2050):.4f} Mt in 2050 (0 in BAU), with open dumping falling to "
    f"{val(W, 'LTS', lim, 'NO_CONTR_OD', 2050):.4f} Mt by 2050, because the long-term strategy names composting, "
    "waste-to-energy and sanitary landfills and a 70 percent cut of waste emissions but prints no year for them (p.92); "
    "up to 2035 the LTS equals the NDC, which equals BAU.")
path = J.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_jam.csv'
J.write_csv(path, ['country', 'model', 'sector', 'scenario', 'target_year', 'factor', 'value_id_matched', 'solved_value',
                   'published_value', 'gap_percent', 'assumption'], rows)
cells = []
for r in csv.DictReader(open(J.JOB / 'work' / 'scaling_cells.csv', encoding='utf-8')):
    cells.append([r['model'] + '/B1_Scenario_Config.xlsx', r['sheet'], r['cell'], r['scenario'], r['parameter'], r['item'],
                  r['year'], r['BAU value'], r['old value'], r['kind'], r['new value']])
J.write_csv(J.JOB / 'scaling_cells.csv', ['workbook', 'sheet', 'cell', 'scenario', 'parameter', 'item', 'year', 'BAU value',
                                          'old value', 'factor or rule', 'new value'], cells)
for r in rows:
    print(r[1], r[2], r[3], r[10][:400])
print(len(cells), 'cells')
