"""Build parameters.csv, firewood_check.csv, fleet_check.csv. usage: python -I build_parameters.py <clone root> <job folder>"""
import sys, os, csv, openpyxl, pandas as pd
ROOT, JOB = sys.argv[1:3]
exec(open(os.path.join(JOB, 'scripts', 'data_read.py'), encoding='utf-8').read())
NO, IO = 'national official', 'international official'
P = []; COLS = 'country,sector,parameter,year_or_period,central,low,high,unit,class,source_id,page_or_table,value_as_printed,definition,choice_reason,assumption_sentence'.split(',')
def add(*a, ass=''): P.append(dict(zip(COLS, ('Honduras',) + a + (ass,))))
# B1 GDP
D = 'Real GDP growth, annual percent, GDP at market prices at constant prices (reference year 2000)'
add('economy', 'GDP growth, observed', 2018, 3.8, '', '', 'percent a year', NO, 'BCH-HC2018-2020', 'PDF p.15', 'Variación porcentual 3.8', D, 'The central bank compiles the national accounts and prints the rate.')
for y, v in zip(range(2019, 2026), (2.6, -9.0, 12.6, 4.1, 3.6, 3.6, 3.8)): add('economy', 'GDP growth, observed', y, v, '', '', 'percent a year', NO, 'BCH-BE2025', 'PDF p.130 (printed 115), Cuadro 105 (picture, read by eye)', '%.1f' % v, D + ('; 2024 and 2025 preliminary' if y > 2023 else ''), 'The central bank compiles the national accounts and the latest bulletin prints one consistent series.')
for y, v in zip(range(2026, 2032), (3.5, 3.7, 3.9, 3.9, 3.8, 3.9)):
    b = y <= 2030
    add('economy', 'GDP growth, official projection', y, v, 3.0 if b else '', 4.0 if b else '', 'percent a year', NO, 'SEFIN-MMFMP2027-2030', 'PDF p.87, Cuadro 1 (base case)' + ('; range PDF p.62, Cuadro 34' if b else ''), '%.1f' % v + ('; range 3.0 a 4.0' if b else ''), D + ', base case of the public debt analysis' , 'It is the only official table with one value for each year, and the values lie inside the 3.0 to 4.0 range the same document prints for 2026 to 2030.')
add('economy', 'GDP growth, official projection', '2032-2035', 3.9, '', '', 'percent a year', NO, 'SEFIN-MMFMP2027-2030', 'PDF p.84', 'para el período 2031-2046 [...] un crecimiento promedio de 3.9%', D + ', average of 2031 to 2046', 'The document prints one average for the period.')
add('economy', 'GDP growth, official projection', '2036-2046', 3.9, '', '', 'percent a year', NO, 'SEFIN-MMFMP2027-2030', 'PDF p.87, Cuadro 1 (base case)', '2036: 3.9; 2046: 3.9; 2036-46 promedio: 3.9', D, 'The document prints 2036, 2046 and the average of the years between, all equal.')
add('economy', 'GDP growth, last official rate held', '2047-2050', 3.9, '', '', 'percent a year', NO, 'SEFIN-MMFMP2027-2030', 'PDF p.87, Cuadro 1 (base case)', '2046: 3.9', D + '; the rate of the last official year, held', 'The last official year is 2046 and its rate is held.', ass='GDP grows 3.9 percent a year from 2047 to 2050, the rate of the last year of the finance ministry base case (2046); check: the ministry prints the same 3.9 percent as the average of 2031 to 2046.')
add('economy', 'GDP growth, other official projection (not chosen)', '2026-2027', '', 3.0, 4.0, 'percent a year', NO, 'BCH-PM2026-2027', 'PDF p.7', '3.0 - 4.0', D, 'It prints a range only and stops in 2027.')
add('economy', 'GDP growth, other official projection (not chosen)', '2022-2050', 4.0, '', '', 'percent a year', NO, 'SEN-PROSP-F1', 'PDF p.22, Tabla 3', 'PIB, Tasa 2022-2050: 4.0%', D + ', energy planning assumption', 'It rests on an earlier edition of the finance ministry framework.')
# B2 population and households
pop = {2018:(9012229,46),2019:(9158345,50),2020:(9304380,54),2021:(9450711,58),2022:(9597739,62),2023:(9745149,66),2024:(9892632,70),2025:(10039862,74),2026:(10186738,78),2027:(10333151,82),2028:(10478798,86),2029:(10623391,90),2030:(10766670,94),2035:(11464062,252),2040:(12121153,256),2045:(12733685,260),2050:(13300468,264)}
for y, (v, p) in pop.items():
    g = '' if y < 2035 else ' Between five-year points use the constant yearly rate that joins them.'
    add('population', 'total population, 1 July', y, v, '', '', 'persons', NO, 'INE-TOMO9', 'PDF p.%d' % p, '91,58,345 (digit grouping as printed; men 4,459,196 plus women 4,699,149)' if y == 2019 else format(v, ','), 'Total population projected from the 2013 census.' + g, 'The statistics institute projection runs to 2050, so no rate has to be held.')
for y in (2018, 2022, 2023, 2024, 2025, 2026):
    ws = openpyxl.load_workbook(os.path.join(JOB, 'downloads', 'ine_viv', '%d.xlsx' % y), data_only=True)['Cuadro04']; r = [c.value for c in ws[6]]
    assert r[0].strip() == 'Total Nacional'
    add('households', 'number of households', y, round(r[1]), '', '', 'households', NO, 'INE-VIV%d' % y, 'sheet Cuadro04, cell B6', '%.2f' % r[1], 'Households in occupied dwellings, household survey expanded to the country', 'The statistics institute publishes the table for each survey.')
    add('households', 'persons per household', y, round(r[5], 3), '', '', 'persons per household', NO, 'INE-VIV%d' % y, 'sheet Cuadro04, cell F6', '%.4f' % r[5], 'Average of all households', 'Same table as the number of households.')
for y, h, n in ((2030, 3077, 3.50), (2035, 3457, 3.32), (2040, 3855, 3.14), (2045, 4269, 2.98), (2050, 4697, 2.83)):
    add('households', 'number of households, projection', y, h * 1000, '', '', 'households', NO, 'SEN-PROSP-F1', 'PDF p.8, Tabla 1', '%s (miles)' % format(h, ','), 'Households, from the INE population projection and falling household size', 'It is the only national projection of households read and it uses the INE population.')
    add('households', 'persons per household, projection', y, n, '', '', 'persons per household', NO, 'SEN-PROSP-F1', 'PDF p.8, Tabla 1', '%.2f' % n, 'Average of all households', 'Same table as the projected households.')
# B3 electricity
C2 = '12777.84 13276.04 13760.01 14209.39 14732.61 15264.85 15761.50 16267.18 16833.70 17384.68 17903.76 18467.34 19065.48 19633.72 20200.01 20817.70 21451.77'.split()
RT = [None, 3.90, 3.65, 3.27, 3.68, 3.61, 3.25, 3.21, 3.48, 3.27, 2.99, 3.15, 3.24, 2.98, 2.88, 3.06, 3.05]
HI = '13305.28 13824.05 14327.99 14795.93 15340.74 15894.95 16412.11 16938.65 17528.57 18102.28 18642.79 19229.64 19852.46 20444.16 21033.83 21677.01 22337.26'.split()
LO = '12250.39 12728.03 13192.02 13622.86 14124.48 14634.75 15110.90 15595.70 16138.84 16667.07 17164.73 17705.05 18278.50 18823.28 19366.20 19958.38 20566.28'.split()
DE = 'Demand of the national grid: billed sales of all sectors plus transmission and distribution losses, with new self-generation and electric vehicles; final projection of the plan (its central case), no split by sector printed'
for i, y in enumerate(range(2024, 2041)):
    add('electricity', 'electricity demand', y, float(C2[i]), float(LO[i]), float(HI[i]), 'GWh', NO, 'ODS-PIEG2026-ANX', 'PDF p.37, Tabla C-2; low and high PDF p.38, Tabla C-3', format(float(C2[i]), ',.2f'), DE + ('; 2024 is a projected value, not the record' if y == 2024 else ''), 'It is the current plan of the system operator.')
    if i: add('electricity', 'electricity demand growth', y, RT[i], '', '', 'percent a year', NO, 'ODS-PIEG2026-ANX', 'PDF p.37, Tabla C-2', '%.2f' % RT[i], DE, 'The operator asks that the rates be applied to the recorded 2024 demand.')
add('electricity', 'electricity demand growth, last rate held', '2041-2050', 3.05, '', '', 'percent a year', NO, 'ODS-PIEG2026-ANX', 'PDF p.37, Tabla C-2', '2040: 3.05', DE + '; the rate of the last plan year, held', 'The last plan year is 2040 and its rate is held.', ass='Electricity demand grows 3.05 percent a year from 2041 to 2050, the rate of the last year of the operator plan (2040); check: the energy secretariat projects 3.4 percent a year for final electricity demand of the grid from 2022 to 2050.')
# B4 firewood
ck = {(int(r['year']), r['area']): r for r in csv.DictReader(open(os.path.join(JOB, 'ephpm_cooking.csv'), encoding='utf-8'))}
F = lambda r, k: float(r[k])
for (y, a), r in ck.items():
    T = F(r, 'households'); var = r['variable']; sid = 'INE-EPHPM2001-2011' if y < 2012 else 'INE-EPHPM%d' % y
    pg = 'database variable %s, one record per head of household, weight %s' % (var, 'factor' if y < 2020 else 'FACTOR')
    for k, n in (('wood', 'wood'), ('lpg', 'LPG'), ('electricity', 'electricity'), ('kerosene', 'kerosene')):
        add('residential cooking', 'share of households with %s as main cooking fuel, %s' % (n, a), y, round(100 * F(r, k) / T, 1), '', '', 'percent of all households', NO, sid, pg, 'weighted count %s of %s households' % (format(round(F(r, k)), ','), format(round(T), ',')), 'Main fuel the household uses to cook; households that do not cook or gave no answer stay in the total', 'The database of the statistics institute is the only national source by year, and the steps are in scripts/ephpm_cooking.py.')
    add('residential cooking', 'households with wood as main cooking fuel, %s' % a, y, round(F(r, 'wood')), '', '', 'households', NO, sid, pg, 'weighted count %s' % format(round(F(r, 'wood')), ','), 'Main fuel the household uses to cook', 'Same count as the share.')
for y, c, a, w, sh, t, lp, el, ke in ((2013, 'Censo 2013', 'total', 1028630, 54.7, 1881578, 22.1, 16.7, 4.9), (2016, 'EPHPM 2016', 'total', 941807, 48.1, 1958427, 30.9, 18.1, 2.9), (2013, 'Censo 2013', 'urban', 299130, 28.5, 1049650, 34.7, 27.2, 7.7), (2016, 'EPHPM 2016', 'urban', 279196, 25.2, 1108517, 42.1, 28.1, 4.6)):
    q = 'Cuadro II.2, PDF p.33' if a == 'total' else 'Cuadro II.3, PDF p.35'; why = 'The ECLAC table prints the census and survey of the statistics institute side by side; no national table read prints the share for this year by household.'
    add('residential cooking', 'households with wood as main cooking fuel, %s' % a, y, w, '', '', 'households', IO, 'CEPAL-BIOMASA-HN', q, format(w, ',').replace(',', ' '), c + ', main cooking fuel of the household', why)
    for n, v in (('wood', sh), ('LPG', lp), ('electricity', el), ('kerosene', ke)): add('residential cooking', 'share of households with %s as main cooking fuel, %s' % (n, a), y, v, '', '', 'percent of all households', IO, 'CEPAL-BIOMASA-HN', q, ('%.1f' % v).replace('.', ','), c + ', main cooking fuel of the household', why)
add('residential cooking', 'households with wood as main cooking fuel, rural', 2016, 662610, '', '', 'households', IO, 'CEPAL-BIOMASA-HN', 'Cuadro II.4, PDF p.35', '662 610 (77,96 percent)', 'EPHPM 2016, main cooking fuel of the household', 'Same table as the census row.')
add('residential cooking', 'dwellings with wood as cooking fuel, rural', 2013, 711349, '', '', 'dwellings', NO, 'INE-CENSO2013-T2', 'PDF p.379, Cuadro 10', 'Leña 711,349 of 812,280 rural dwellings', 'Occupied private dwellings, fuel used to cook, census 2013', 'The census volume prints the count.')
add('residential cooking', 'wood use per person in households that cook with wood', 2025, 2.52, '', '', 'kg per person a day', NO, 'SEN-BEN2025', 'PDF p.47 (printed 33)', '2.52 kg/personas/día', 'Average use per person a day before the household size factor and the saving of improved stoves; the balance takes it from Pachauri and others (2018); moisture not stated', 'The national balance prints it as the input of its own firewood estimate, so the model and the balance start from the same number.')
add('residential cooking', 'energy content of firewood', 2025, round(8920.62 / 3438.42 * KBEP * 1e3, 2), '', '', 'GJ per tonne', NO, 'SEN-BEN2025', 'PDF p.49 (printed 35); factor PDF p.51', '8,920.62 kBEP de leña equivalente a 3,438.42 miles de toneladas; 0.6196 kBEP/GWh', 'Energy per tonne of wood as used in the national balance (2.594 BEP per tonne)', 'It is the factor the balance itself applies.')
add('residential cooking', 'saving of wood with an improved stove', 2018, 22.61, '', '', 'percent', NO, 'SEN-BEN2018', 'PDF p.30 (printed 17)', '22.61%', 'Field saving against a traditional stove', 'The national balance prints it as the input of its own estimate.')
for y, (v, s, p) in WOOD.items(): add('residential', 'residential firewood in the national balance', y, round(v * KBEP, 2), '', '', 'PJ', NO, s, p, '%s kBEP' % format(v, ','), 'Final consumption of firewood by households, estimated by the secretariat from the survey and 2.52 kg per person a day', 'The balance is the official figure the model row starts from.')
# B5 transport activity in the national plan
for n, v22, g, u in (('road passenger-km', 37.93, 4.0, 'billion passenger-km'), ('road tonne-km', 30.2, 4.0, 'billion tonne-km')):
    add('transport', n, 2022, v22, '', '', u, NO, 'SEN-PROSP-F1', 'PDF p.22, Tabla 3', str(v22), 'Activity of road transport in the planning model of the secretariat', 'Printed beside the GDP path of the same plan.')
    add('transport', n + ', growth in the plan', '2022-2050', g, '', '', 'percent a year', NO, 'SEN-PROSP-F1', 'PDF p.22, Tabla 3', '%.1f%%' % g, 'Yearly growth of the base case, beside GDP growth of 4.0 percent in the same table (GDP 3.3, passenger-km 5.5 and tonne-km 3.5 percent from 2010 to 2022)', 'The plan prints growth rates and no elasticity; both activities grow at the GDP rate.')
with open(os.path.join(JOB, 'parameters.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, COLS, lineterminator='\n'); w.writeheader(); w.writerows(P)
print('parameters', len(P))
# firewood check
ws = openpyxl.load_workbook(os.path.join(ROOT, 'areas/Honduras/HON_ENERGY/A1_Outputs/A-O_Demand.xlsx'), data_only=True)['Demand_Projection']
hd = [c.value for c in ws[1]]; mod = next({y: r[hd.index(y)] for y in range(2018, 2051)} for r in ws.iter_rows(values_only=True) if r[1] == 'E5RESFIR')
gj = 8920.62 / 3438.42 * KBEP * 1e3; R = []
for y in (2018, 2019, 2021, 2022, 2023, 2024, 2025):
    r = ck[(y, 'total')]; h, p = F(r, 'wood'), F(r, 'persons_in_wood_households'); b = WOOD[y][0] * KBEP
    u = 2.52 * 365 * p / h; pj = h * u * gj / 1e9
    R.append(dict(year=y, households_cooking_with_wood=round(h), persons_in_them=round(p), persons_per_household=round(p / h, 2), kg_per_household_a_year=round(u), gj_per_household_a_year=round(u * gj / 1000, 1), computed_pj=round(pj, 1), balance_pj=round(b, 1), model_row_pj=round(mod[y], 1), computed_minus_balance_pct=round(100 * (pj / b - 1), 1), balance_implied_kg_per_household=round(WOOD[y][0] * KBEP * 1e9 / gj / h)))
for n, R_ in (('firewood_check.csv', R),):
    with open(os.path.join(JOB, n), 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, list(R_[0]), lineterminator='\n'); w.writeheader(); w.writerows(R_)
for r in R: print(r)
# fleet check: registry against vehicles owned by households, and gasoline if households' count is used (diagnostic only)
v = {int(r['year']): r for r in csv.DictReader(open(os.path.join(JOB, 'ephpm_vehicles.csv'), encoding='utf-8')) if r.get('cars')}
d = pd.read_csv(os.path.join(JOB, 'transport_bottom_up_detail.csv')); Q = []
for y, r in v.items():
    b = BCH[y][2]; reg = b['Turismo'][1] + sum(sum(b[k]) for k in ('Camioneta', 'Jeep', 'PickUp')); g = d[(d.year == y) & (d.fuel == 'gasoline')]
    sc = lambda c: g[g.vehicle_class.isin(c)].pj.sum(); car, mot = sc(['Automobiles', 'Pick Up and Jeep']), sc(['Motorcycle']); rest = g.pj.sum() - car - mot
    kc, km = float(r['cars']) / reg, float(r['motorcycles']) / b['Motos']; bal = BAL[y][0] * KBEP
    Q.append(dict(year=y, registry_private_cars_suv_pickups=reg, household_cars=int(float(r['cars'])), household_share_cars=round(kc, 3), registry_motorcycles=b['Motos'], household_motorcycles=int(float(r['motorcycles'])), household_share_motorcycles=round(km, 3), gasoline_pj_chosen_legs=round(g.pj.sum(), 1), gasoline_pj_with_household_counts=round(car * kc + mot * km + rest, 1), gasoline_pj_balance=round(bal, 1)))
with open(os.path.join(JOB, 'fleet_check.csv'), 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, list(Q[0]), lineterminator='\n'); w.writeheader(); w.writerows(Q)
for q in Q: print(q)
