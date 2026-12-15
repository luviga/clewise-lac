# Builds parameters.csv, parameter_candidates.csv, firewood_table.csv and gdp_inputs_in_model.csv for Guatemala.
import sys, pandas as pd, openpyxl, re, fitz
J = sys.argv[1].rstrip('/') + '/'; D = J + 'downloads/'; sys.stdout.reconfigure(encoding='utf-8')
COL = 'country,sector,parameter,year_or_period,central,low,high,unit,class,source_id,page_or_table,value_as_printed,definition,choice_reason,assumption_sentence'.split(',')
P, Q = [], []; NO, NI, NS = 'national official', 'international official', 'no source'
def add(T, sec, par, y, c, lo, hi, u, k, s, p, v, d, why, asm=''): T.append(dict(zip(COL, ['Guatemala', sec, par, y, c, lo, hi, u, k, s, p, v, d, why, asm])))
# B1 GDP
ws = openpyxl.load_workbook(D + 'banguat_1.1.xlsx', data_only=True).worksheets[0]
for r in ws.iter_rows(values_only=True):
    m = re.match(r'(20\d\d)', str(r[1] or ''))
    if m and 2018 <= int(m[1]) <= 2025:
        add(P, 'macro', 'real GDP growth, observed', int(m[1]), round(r[3], 2), '', '', 'percent a year', NO, 'BANGUAT11', 'single sheet, column PIB Real Var. %', f'{r[3]:.5f}', 'change of real GDP, chained volume, reference year 2013' + ('; preliminary figure' if 'p/' in str(r[1]) else ''), "It is the central bank's own national accounts table, updated at the same address every year.")
wp = "It is the central bank's latest published central forecast, and the range it prints gives low and high."
for y, c, l, h, v in ((2026, 4.3, 3.3, 5.3, 'entre 3.3% y 5.3% en 2026 ... valores centrales de 4.3%'), (2027, 4.0, 3.0, 5.0, 'entre 3.0% y 5.0% en 2027 ... valores centrales de ... 4.0%')):
    add(P, 'macro', 'real GDP growth, official projection', y, c, l, h, 'percent a year', NO, 'BANGUATIPM', 'PDF p.33 (printed 29), section 3', v, 'forecast growth of real GDP', wp)
add(P, 'macro', 'real GDP growth, last official rate held', '2028-2050', 4.0, 3.0, 5.0, 'percent a year', NO, 'BANGUATIPM', 'PDF p.33 (printed 29), section 3', 'entre 3.0% y 5.0% en 2027 ... valores centrales de ... 4.0%', 'rate of 2027, the last official year, held to 2050', 'The official path ends in 2027 and its last rate is held, as the rule for all countries says.')
for y, c in ((2023, 2.5), (2024, 2.6), (2025, 2.6), (2026, 2.7), (2027, 2.7)):
    add(Q, 'macro', 'real GDP growth, official projection', y, c, '', '', 'percent a year', NO, 'MULTI2023', 'PDF p.6, section 2.3', {2023: '2.5 por ciento', 2024: '2.6 por ciento', 2025: '2.6 por ciento', 2026: '2.7 por ciento', 2027: '2.7 por ciento'}[y], 'central bank projections of 26 April 2022 printed in the multiannual budget 2023-2027', 'Not chosen: older than the central bank report of September 2026 and already overtaken by observed growth.')
# B2 population
t = ''.join(fitz.open(D + 'INE_01_Metodologia_Nacional.pdf')[i].get_text() + '\n' for i in (24, 25)); pop = {}
for m in re.finditer(r'\n(20\d\d)\n(\d\d,\d{3},\d{3})\n', t): pop[int(m[1])] = m[2]
x = pd.read_excel(D + 'INE_proyecciones_2015_2030.xlsx'); tot = x[x.SEXO.astype(str) == '0']
chk = {y: int(tot[[c for c in x if str(c) == str(y)][0]].sum()) for y in range(2015, 2031)}
bad = [y for y in range(2018, 2031) if chk[y] != int(pop[y].replace(',', ''))]; print('population check against the INE dataset, differing years:', bad)
for y in range(2018, 2051):
    s, p, v = ('INEPROY', 'single sheet, SEXO = 0, sum over municipalities and ages', f'{chk[y]}') if y <= 2030 else ('INEPOP', 'PDF p.26, Cuadro 7', pop[y])
    add(P, 'population', 'total population', y, int(pop[y].replace(',', '')), '', '', 'persons', NO, s, p, v, 'mid-year resident population, projection based on the 2018 census corrected for omission', "It is the statistics institute's only projection to 2050 and the one the central bank uses for GDP per person.")
for y, c in ((1994, 5.2), (2002, 5.1), (2018, 4.5)):
    add(P if y == 2018 else Q, 'population', 'persons per household', y, c, '', '', 'persons', NO, 'CENSO2018', 'PDF p.78 (printed 65), Grafico 26', f'{c}', 'persons counted divided by households counted', 'It is the census value, read on one public page.' if y == 2018 else 'Not chosen: earlier census, kept to show the fall.')
add(P, 'population', 'households', 2018, 3275931, '', '', 'households', NO, 'CENSO2018', 'PDF p.286 (printed 273), Cuadro B4.1', '3,275,931', 'households counted in the census, not corrected for omission', 'It is the only full count of households.')
# surveys
sv = pd.read_csv(J + 'work/survey_cooking_fuel.csv'); sv['year'] = sv.year.astype(str)
ID = {('ENCOVI used wood last month', '2011'): ('ENCOVI2011', 'file of households, variable P01D27, weight FACTOR'), ('ENCOVI used wood last month', '2014'): ('ENCOVI2014', 'file of households, variable P01D27, weight FACTOR'),
      ('ENEI main fuel', '2018 (2)'): ('ENEI2018', 'file of households, variable P02B05, weight FACTOR'), ('ENEI main fuel', '2019 (2)'): ('ENEI2019', 'file of households, variable P02B05, weight Factor'),
      ('ENEI main fuel', '2021'): ('ENEI2021', 'file of households, variable P02B05, weight FACTOR'), ('ENIGH main fuel', '2022-23'): ('ENIGH2023', 'file of households, variable B1P01C05, weight PONDERADOR')}
for (s, y), (sid, pg) in ID.items():
    g = sv[(sv.survey == s) & (sv.year == y)]; main = 'main' in s; T = P
    r0 = g[g.area == 'national'].iloc[0]
    add(T, 'population', 'households, survey estimate', y, int(r0.all_households), '', '', 'households', NO, sid, pg.replace('variable ' + pg.split('variable ')[1].split(',')[0], 'all rows'), f'sum of weights {int(r0.all_households)} over {int(r0["sample"])} interviews', 'households expanded with the survey weights', 'It is the base of the cooking fuel shares of the same survey.')
    for a in ('national', 'urban', 'rural'):
        for f in (('wood', 'propane', 'electricity', 'kerosene', 'charcoal', 'does not cook', 'other') if main else ('yes',)):
            r = g[(g.area == a) & (g.fuel == f)]
            if not len(r): continue
            r = r.iloc[0]; nm = f'share of households whose main cooking fuel is {f}' if main and f not in ('does not cook', 'other') else f'share of households: {f} (cooking fuel question)' if main else 'share of households that cooked with wood last month'
            last = sid == 'ENIGH2023'
            add(T, 'residential', f'{nm}, {a}', y, r.share_pct, '', '', 'percent of households', NO, sid, pg, f'weighted count {int(r.households)} of {int(r.all_households)}', ('one main fuel per household' if main else 'any use in the month before the interview, also beside another fuel; not comparable with main fuel'),
                'It is the latest household survey with the main cooking fuel by area, with the largest sample.' if last else 'It is one wave of the series, computed the same way from the public household file.')
for f, c, s in (('wood', 1782861, 54.42), ('propane', 1432144, 43.72), ('electricity', 35346, 1.08), ('kerosene', 1648, 0.05), ('charcoal', 946, 0.03), ('other', 455, 0.01), ('does not cook', 22531, 0.69)):
    assert abs(100 * c / 3275931 - s) < 0.006, (f, 100 * c / 3275931)
    add(P, 'residential', f'share of households whose main cooking fuel is {f}, national' if f not in ('other', 'does not cook') else f'share of households: {f} (cooking fuel question), national', '2018 census', s, '', '', 'percent of households', NO, 'CENSO2018', 'PDF p.286 (printed 273), Cuadro B4.1', f'{c:,} of 3,275,931 households', 'one main fuel per household, full count', 'It is the full count in the base year of the model.')
for a, v in (('urban', '32,7%'), ('rural', '84%')):
    add(P, 'residential', f'share of households whose main cooking fuel is wood or charcoal, {a}', '2018 census', float(v[:-1].replace(',', '.')), '', '', 'percent of households', NI, 'CEPAL2023', 'PDF p.53 (printed 51)', v, 'wood and charcoal together', 'The census table gives no area split, and this page prints it from the same census.')
add(P, 'residential', 'share of households whose main cooking fuel is wood, national', '2022 ENEI', 49.6, '', '', 'percent of households', NO, 'ENEI2022', 'PDF p.26 (printed 14), section 2.15', 'la leña con un 49.6%', 'one main fuel per household', 'It is one wave of the series, printed by the statistics institute.')
add(P, 'residential', 'share of households whose main cooking fuel is propane, national', '2022 ENEI', 48.2, '', '', 'percent of households', NO, 'ENEI2022', 'PDF p.26 (printed 14), section 2.15', 'gas propano con un 48.2%', 'one main fuel per household', 'It is one wave of the series, printed by the statistics institute.')
for g, v in (('in extreme poverty', 97.2), ('in poverty, not extreme', 86.9), ('not in poverty', 57.8)):
    add(P, 'residential', f'share of households using wood, {g}', '2023 ENCOVI', v, '', '', 'percent of households', NO, 'ENCOVI2023', 'PDF p.42', f'Uso de leña {v}', 'use of wood by poverty group; the document prints no national total', 'It is the only value of this survey for all the country that could be opened.')
add(P, 'residential', 'firewood demand, all uses', 'study of 2012', 27.98, '', '', 'million cubic metres a year', NO, 'INAB2013', 'PDF p.16 (printed 4)', '27.98 millones de metros cúbicos', 'total demand; 85 percent rural homes and 13 percent urban homes (PDF p.16 and 17)', 'It is the only national total of wood demand by a national office that could be opened; it checks the balance.')
add(P, 'residential', 'firewood use per household that cooks with wood', '2018', '', '', '', 'GJ per household a year', NS, '', '', '', 'energy of wood per household cooking with wood', 'No national office prints it; left to the regional table.')
# B3 electricity
add(P, 'electricity', 'growth of electricity demand, medium case', '2024-2054', 3.02, '', 4.38, 'percent a year', NO, 'PEG2024', 'PDF p.82, Tabla 6', 'Proyección Demanda Media 3.02% ; Proyección Demanda Alta 4.38%', 'average growth of energy demand of the national interconnected system in GWh, at wholesale level, losses included; the plan prints no table by year and no sector split', 'It is the current plan of the energy ministry and its medium case; the plan drops its low case, so low stays empty.')
add(Q, 'electricity', 'growth of electricity demand, historic', '2018-2022', 3.47, '', '', 'percent a year', NO, 'PEG2024', 'PDF p.82, Tabla 6', 'Demanda Histórica 3.47% (*Histórico desde 2018)', 'average observed growth', 'Not chosen: history, not the projection.')
# B5
add(P, 'transport', 'elasticity of transport activity to GDP', 'any', '', '', '', 'ratio', NS, '', '', '', 'passenger-km or tonne-km against GDP', 'No national plan that could be opened prints one; left to the regional table.')
add(Q, 'transport', 'income elasticity of vehicle-km', '2016', 0.7, 0.4, 1.0, 'ratio', NI, 'CEPAL2018', 'PDF p.30', 'adoptamos el valor intermedio de ambos (0.7), así como un intervalo de 0.4 y 1', 'vehicle-km of private cars against income; taken from values for the United States and the United Kingdom', 'Not chosen: borrowed from other countries and covers private cars only; a candidate for the regional table.')
pd.DataFrame(P, columns=COL).to_csv(J + 'parameters.csv', index=False, encoding='utf-8'); pd.DataFrame(Q, columns=COL).to_csv(J + 'parameter_candidates.csv', index=False, encoding='utf-8')
# firewood table
un = pd.read_csv(D + 'UNSD_API_energy_320.csv', dtype=str); w = un[(un.COMMODITY == '5110') & (un.TRANSACTION == '1231')]
m3 = {int(r.TIME_PERIOD): float(r.OBS_VALUE) for r in w.itertuples()}; cf = {int(r.TIME_PERIOD): float(r.CONVERSION_FACTOR) for r in w.itertuples()}
w2 = pd.read_csv(D + 'UNSD_API_fuelwood_320.csv', dtype=str); m3.update({int(r.TIME_PERIOD): float(r.OBS_VALUE) for r in w2.itertuples()}); cf.update({int(r.TIME_PERIOD): float(r.CONVERSION_FACTOR) for r in w2.itertuples()})
dm = pd.read_csv('areas/Guatemala/GUA_ENERGY/B1_Output_Params/BAU/SpecifiedAnnualDemand.csv'); dm = dm[dm.FUEL == 'E5RESFIR'].set_index('YEAR').Value
hh11 = int(sv[(sv.year == '2011') & (sv.area == 'national') & (sv.fuel == 'yes')].households.iloc[0]); use = 27.98e6 * 0.98 / hh11
F = []
def row(y, s, d, sh, h): F.append(dict(year=y, survey=s, definition=d, wood_share_pct=sh, households_with_wood=h, households_times_INAB_use_thousand_m3=round(h * use / 1e3), UNSD_household_wood_thousand_m3=m3[y], UNSD_PJ=round(m3[y] * cf[y] / 1e3, 1), model_E5RESFIR_PJ=round(float(dm[y]), 1) if y in dm.index else '', UNSD_m3_per_household=round(m3[y] * 1e3 / h, 1), model_GJ_per_household=round(float(dm[y]) * 1e6 / h) if y in dm.index else ''))
g = lambda y, f: sv[(sv.year == y) & (sv.area == 'national') & (sv.fuel == f)].iloc[0]
for y, k, f, s, d in ((2011, '2011', 'yes', 'ENCOVI', 'any use'), (2014, '2014', 'yes', 'ENCOVI', 'any use'), (2018, '2018 (2)', 'wood', 'ENEI', 'main fuel'), (2019, '2019 (2)', 'wood', 'ENEI', 'main fuel'), (2021, '2021', 'wood', 'ENEI', 'main fuel'), (2022, '2022-23', 'wood', 'ENIGH', 'main fuel')):
    r = g(k, f); row(y, s, d, r.share_pct, int(r.households))
row(2018, 'Census', 'main fuel', 54.42, 1782861)
F = pd.DataFrame(F).sort_values(['year', 'survey']); F.to_csv(J + 'firewood_table.csv', index=False); print('INAB demand per household using wood in 2011, m3:', round(use, 2)); print(F.to_string())
G = [('GUA_ENERGY/A2_Extra_Inputs/A-Xtra_Projections.xlsx', 'Projections', 'Variation_GDP: 3.2 percent 2019 to 2023, 3.8 percent 2024 to 2050; e_Passenger and e_Freight by year', 'A2_Compiler.py and A2_Compiler_Guatemala.py: growth of the four road transport demands', 'Variation_GDP: observed growth 2019 to 2025, official projection 2026 and 2027, then 4.0 percent held (parameters.csv)'),
     ('GUA_ENERGY/_GDP_Ref.xlsx', 'GDP', 'GDP 68,004 (2018), 70,634, 69,561, then 3.5 percent to 2023 and 3.8 percent from 2024; GDP_Growth', 'B1_Base_Scenarios_Adj_Parallel_Guatemala.py and B1_Energy_Base_Scenarios_Adj_Parallel_mac_DR.py: divides cost outputs by GDP; no demand', 'growth as above; level from Banguat cuadro 1.1'),
     ('GUA_ENERGY/_GDP_Ref.xlsx', 'Elasticities, Intensities', 'typed elasticities and energy intensities', 'read by no script', 'none needed'),
     ('GUA_ENERGY/A1_Outputs/A-O_Demand.xlsx and A-O_Demand_Guatemala.xlsx', 'Demand_Projection', 'no GDP value; the projection mode GDP coupling on the four transport rows', 'A2_Compiler.py', 'none: points to A-Xtra_Projections.xlsx')]
pd.DataFrame(G, columns='file,sheet,value_held,what_reads_it,sourced_series_that_replaces_it'.split(',')).to_csv(J + 'gdp_inputs_in_model.csv', index=False)
print(pd.DataFrame(P)['class'].value_counts()); print(len(P), len(Q))
