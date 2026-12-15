"""Write sources.csv, parameters.csv, firewood_check.csv and manual_downloads.csv from the downloaded documents.
Usage: python -I build_parameters.py <job folder> <ECU_Energy folder>. Reads the model only; writes csv files in the job folder."""
import sys, os, csv, openpyxl, pandas as pd, warnings
warnings.filterwarnings('ignore')
J, M = sys.argv[1], sys.argv[2]
D = os.path.join(J, 'downloads')
NAT, INT, NS = 'national official', 'international official', 'no source'


def es(x, n=0):
    """Spanish number format, as INEC, the electricity plan and the balance print it."""
    return f'{x:,.{n}f}'.replace(',', ' ').replace('.', ',').replace(' ', '.')


def save(name, cols, rows):
    with open(os.path.join(J, name), 'w', newline='', encoding='utf-8') as g:
        w = csv.DictWriter(g, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})
    print(name, len(rows))


GJ_BEP = 3.6 / 0.6196  # 10^3 kWh = 0,6196 BEP (BEN 2025, PDF p.158)
GJ_GAL = {'diesel': 1.0015 / 42 * GJ_BEP, 'gasoline': 0.8934 / 42 * GJ_BEP}

# ------------------------------------------------------------------ sources
I = 'https://www.ecuadorencifras.gob.ec/documentos/web-inec/'
T = I + 'Estadisticas_Economicas/Estadistica%20de%20Transporte/'
SC = ['source_id', 'title', 'issuer', 'class', 'year', 'url', 'download_file', 'pages_or_tables_used']
S = [
 ('ECU-B01', 'Balance Energetico Nacional 2025', 'Ministerio de Ambiente y Energia', NAT, 2026, 'https://www.geoenergia.gob.ec/wp-content/uploads/2026/09/Balance-Energe%CC%81tico-Nacional-2025.pdf', 'BEN_2025.pdf', 'PDF p.33 (Figura 1.20, use by type of transport, 2025); p.59 (Tabla 2.11, firewood, kton); p.134 to 138 (Tablas 7.7 to 7.11, matrices 2021 to 2025, kBEP); p.158 (Factores de Conversion)'),
 ('ECU-B02', 'Balance Energetico Nacional 2024', 'Ministerio de Ambiente y Energia', NAT, 2025, 'https://www.ambienteyenergia.gob.ec/wp-content/uploads/2025/09/BEN_24_compressed-comprimido-1.pdf', 'BEN_2024.pdf', 'PDF p.33 (Figura 1.20, use by type of transport, 2024)'),
 ('ECU-B03', 'Balance Energetico Nacional 2023', 'Ministerio de Energia y Minas', NAT, 2024, 'https://www.geoenergia.gob.ec/wp-content/uploads/downloads/2024/08/Balance-Energetico-Nacional-2023.pdf', 'BEN_2023.pdf', 'PDF p.33 (Figura 1.20, use by type of transport, 2023)'),
 ('ECU-B04', 'Balance Energetico Nacional 2022', 'Ministerio de Energia y Minas', NAT, 2023, 'https://www.celec.gob.ec/wp-content/uploads/2023/08/Balance-Energetico-Nacional-BEN-2022_.pdf', 'BEN_2022.pdf', 'PDF p.33 (Figura 1.20, use by type of transport, 2022)'),
 ('ECU-B05', 'Balance Energetico Nacional 2021', 'Ministerio de Energia y Minas', NAT, 2022, 'https://www.ambienteyenergia.gob.ec/wp-content/uploads/2022/08/Balance_Energe%CC%81tico_Nacional_2021-VF_opt.pdf', 'BEN_2021.pdf', 'PDF p.58 (Tabla 2.12, firewood 2011 to 2021, kton)'),
 ('ECU-T21', 'Estadisticas de Transporte 2021, tabulados', 'Instituto Nacional de Estadistica y Censos (INEC), data of the Agencia Nacional de Transito', NAT, 2022, T + 'ESTRA_2021/2021_TABULADOS%20ESTRA.xlsx', 'ESTRA_2021_tabulados.xlsx', 'sheet 14 (registered vehicles by class, fuel and use)'),
 ('ECU-T22', 'Estadisticas de Transporte 2022, tabulados', 'INEC, data of the Agencia Nacional de Transito', NAT, 2023, T + 'ESTRA_2022/2022_TABULADOS%20ESTRA.xlsx', 'ESTRA_2022_tabulados.xlsx', 'sheet 15 (registered vehicles by class, fuel and use)'),
 ('ECU-T23', 'Estadisticas de Transporte 2023, tabulados', 'INEC, data of the Agencia Nacional de Transito', NAT, 2024, T + 'ESTRA/2023/2023_TABULADOS_ESTRA.xlsx', 'ESTRA_2023_tabulados.xlsx', 'sheet 15 (registered vehicles by class, fuel and use)'),
 ('ECU-T24', 'Estadisticas de Transporte 2024, tabulados', 'INEC, data of the Agencia Nacional de Transito', NAT, 2025, T + 'ESTRA/2024/2024_ESTRA_TABULADOS_EXCEL.zip', 'ESTRA_2024_vehiculos.xlsx', 'first workbook of the zip, sheet 17 (registered vehicles by class, fuel and service)'),
 ('ECU-T25', 'Estadisticas de Transporte 2025, tabulados', 'INEC, data of the Agencia Nacional de Transito', NAT, 2026, T + 'ESTRA/2025/2025_ESTRA_TABULADOS_EXCEL.zip', 'ESTRA_2025_vehiculos.xlsx', 'first workbook of the zip, sheets 12 and 14 (passenger and load capacity by class), sheet 17 (registered vehicles by class, fuel and service)'),
 ('ECU-L01', 'Propuesta para la fijacion de las tarifas del transporte (publico y comercial) del canton Cayambe 2024', 'Empresa Publica Municipal de Movilidad de Cayambe (EPMMC)', NAT, 2024, 'https://epmmc.gob.ec/wp-content/uploads/2026/08/PRODUCTO_1_PROPUESTA_TARIFAS_INTRACANTONAL-1.pdf', 'EPMMC_tarifas_2026.pdf', 'PDF p.52 (Tabla 20, bus fuel a day), p.53 (Tabla 22, bus km), p.105 (Tabla 43, taxi km), p.107 (Tabla 46, taxi km per gallon), p.127 (school van km), p.129 (school van km per gallon)'),
 ('ECU-L02', 'Technical report on the floor tariffs of heavy freight transport, Direccion de Estudios y Proyectos, 2022 (certified copy of 24 February 2023)', 'Agencia Nacional de Transito (ANT)', NAT, 2022, 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/e2NhcnBldGE6J2VzY3JpdG8nLCB1dWlkOidlZmUzMzAxOS01YzhjLTQzNDItYjQxZS03N2UwYjc4Y2UwZDIucGRmJ30=', 'MTOP_acuerdo_RO.pdf', 'PDF p.24 (Tabla 3, km a month declared by 165 freight operators)'),
 ('ECU-L03', 'Eficiencia energetica y movilidad en America Latina y el Caribe, LC/W.602/Rev.1', 'Economic Commission for Latin America and the Caribbean (United Nations)', INT, 2014, 'https://repositorio.cepal.org/server/api/core/bitstreams/089ed98f-ceaf-440b-a54a-96ad29fb584f/content', 'CEPAL_EE_movilidad_ALC.pdf', 'PDF p.160 (mean km a year of trucks in Brazil)'),
 ('ECU-L04', 'Fuel Economy in Major Car Markets: Technology and Policy Drivers 2005-2017', 'International Energy Agency', INT, 2019, 'https://iea.blob.core.windows.net/assets/66965fb0-87c9-4bc7-990d-a509a1646956/Fuel_Economy_in_Major_Car_Markets.pdf', 'IEA_fuel_economy_major_car_markets.pdf', 'PDF p.17 (Table 1, tested fuel use of new light vehicles, 2017)'),
 ('ECU-G01', 'Series historicas retropoladas 1965-2024p', 'Banco Central del Ecuador', NAT, 2026, 'https://contenido.bce.fin.ec/documentos/informacioneconomica/cuentasnacionales/anuales/retropolacion_1965_2024p.xlsx', 'BCE_retropolacion_1965_2024p.xlsx', 'sheets Serie VAB real and Variacion anual VAB, column TOTAL PIB, rows 67 to 70 (2021 to 2024)'),
 ('ECU-G02', 'Programacion Macroeconomica 2026-2030, Septiembre 2026', 'Banco Central del Ecuador', NAT, 2026, 'https://contenido.bce.fin.ec/documentos/Administracion/IPM_Ecuador.pdf', 'BCE_IPM_Ecuador.pdf', 'PDF p.46 (Figura 31, real GDP 2024 to 2030), p.48 (Tabla 9, growth 2024 to 2030), p.70 (Tabla 13, effect of El Nino on growth in 2027)'),
 ('ECU-P01', 'Estimaciones y Proyecciones de Poblacion, revision 2024 (tabulados, version 2)', 'INEC', NAT, 2025, I + 'Poblacion_y_Demografia/Proyecciones_Poblacionales/censo_2022/revision_2024_areas/Tabulados_Estimacion_Proyeccion_v2.xlsx', 'INEC_poblacion_v2.xlsx', 'sheet 1.1, row 117 (Total Nacional), column Total of each year'),
 ('ECU-P02', 'Panorama sociodemografico del Ecuador, boletin nacional, Censo 2022', 'INEC', NAT, 2023, I + 'Censo2022/Boletin_Nacional_Censo2022.html', 'CENSO2022_boletin.html', 'charts on the main cooking fuel (censuses 2001, 2010, 2022), on clean cooking fuels by area (2010, 2022) and on household size by area; the values are in the data of the charts'),
 ('ECU-E01', 'Plan Maestro de Electricidad 2023-2032', 'Ministerio de Energia y Minas', NAT, 2024, 'https://cdn.climatepolicyradar.org/navigator/ECU/2024/the-master-plan-for-electricity-2023-2032_49b8a5eaf08a1cbe18e617e7f43f3f7c.pdf', 'PME_2023_2032.pdf', 'PDF p.114 to 118 (use by consumer group, trend case), p.122 (Tablas 3-10 and 3-11, sales, base case), p.132 (Tabla 3-23, GDP cases), p.133 (Tabla 3-24, energy at delivery substations, base case)'),
]
save('sources.csv', SC, [dict(zip(SC, s)) for s in S])

# ------------------------------------------------------------------ parameters
PC = ['country', 'sector', 'parameter', 'year_or_period', 'central', 'low', 'high', 'unit', 'class', 'source_id',
      'page_or_table', 'value_as_printed', 'definition', 'choice_reason', 'assumption_sentence']
P = []


def par(sector, parameter, year, central, unit, cls, sid, page, printed, definition, reason, low='', high='', assume=''):
    P.append({'country': 'ECU', 'sector': sector, 'parameter': parameter, 'year_or_period': year, 'central': central,
              'low': low, 'high': high, 'unit': unit, 'class': cls, 'source_id': sid, 'page_or_table': page,
              'value_as_printed': printed, 'definition': definition, 'choice_reason': reason, 'assumption_sentence': assume})


# GDP
wb = openpyxl.load_workbook(os.path.join(D, 'BCE_retropolacion_1965_2024p.xlsx'), read_only=True, data_only=True)


def last(sheet):
    o = {}
    for i, r in enumerate(wb[sheet].iter_rows(values_only=True, max_row=71), 1):
        v = [x for x in r if x is not None]
        if i >= 60 and v and str(v[0])[:4].isdigit():
            o[int(str(v[0])[:4])] = (i, v[-1])
    return o


gr, lv = last('Variación anual VAB'), last('Serie VAB real')
R = 'It is the national accounts series of the central bank itself, revised every year and open to any reader.'
for y in (2021, 2022, 2023, 2024):
    k = ' (provisional)' if y == 2024 else ''
    par('economy', 'real GDP growth', y, round(gr[y][1], 3), 'percent a year', NAT, 'ECU-G01', f'sheet Variacion anual VAB, row {gr[y][0]}, TOTAL PIB', f'{gr[y][1]:.3f}', 'observed growth of GDP in chained volume, 2018 = 100' + k, R)
    par('economy', 'real GDP level', y, round(lv[y][1], 3), 'million USD chained 2018', NAT, 'ECU-G01', f'sheet Serie VAB real, row {lv[y][0]}, TOTAL PIB', f'{lv[y][1]:.3f}', 'observed GDP in chained volume, 2018 = 100' + k, R)
for y, g, l in ((2025, '3,7', '117.228'), (2026, '2,7', '120.389'), (2027, '2,5', '123.425'), (2028, '2,8', '126.926'), (2029, '2,3', '129.871'), (2030, '2,2', '132.722')):
    k = 'observed, preliminary' if y == 2025 else 'projection of the central bank, central case'
    par('economy', 'real GDP growth', y, float(g.replace(',', '.')), 'percent a year', NAT, 'ECU-G02', 'PDF p.48, Tabla 9, row PIB', g, f'growth of GDP in chained volume, 2018 = 100; {k}', 'It is the latest official path and it runs year by year to 2030.', low=1.1 if y == 2027 else '')
    par('economy', 'real GDP level', y, float(l.replace('.', '')), 'million USD chained 2018', NAT, 'ECU-G02', 'PDF p.46, Figura 31', l, f'GDP in chained volume, 2018 = 100; {k}', 'It is the level printed beside the growth rates of the same path.')
par('economy', 'effect of a strong El Nino on real GDP growth', 2027, -1.4, 'percentage points on the central case', NAT, 'ECU-G02', 'PDF p.70, Tabla 13, Escenario Fuerte, PIB 2027', '-1,4', 'gives the low value of growth in 2027: 2.5 minus 1.4 = 1.1 percent; the moderate case prints -0,5 (2.0 percent); no high case is printed', 'The strong case is the lower end of the range the central bank prints for 2027.')
par('economy', 'real GDP growth', '2031-2050', 2.2, 'percent a year', NAT, 'ECU-G02', 'PDF p.48, Tabla 9, PIB 2030', '2,2', 'last official rate, held', 'The last official rate is held after the last official year, 2030.',
    assume='ASSUMPTION: real GDP of Ecuador grows 2.2 percent a year from 2031 to 2050, the rate of the last year of the official projection, because the official projection ends in 2030; check: the central bank gives a mean of 2.5 percent a year for 2027 to 2030, and the national energy balance prints a mean growth of 1.5 percent a year for 2015 to 2025 (Tabla 6.1).')

# population
ws = openpyxl.load_workbook(os.path.join(D, 'INEC_poblacion_v2.xlsx'), read_only=True, data_only=True)['1.1']
rows = {i: r for i, r in enumerate(ws.iter_rows(values_only=True, max_row=117), 1) if i in (14, 15, 117)}
yc = {int(x): j for j, x in enumerate(rows[14]) if x is not None and str(x).strip().isdigit()}
pop = {}
for y, j in yc.items():
    jt = next(k for k in range(j, j + 3) if rows[15][k] == 'Total')
    pop[y] = rows[117][jt]
assert pop[2024] == 17966573 and pop[2050] == 21141923
for y in range(2021, 2051):
    par('population', 'total population', y, int(pop[y]), 'persons', NAT, 'ECU-P01', f'sheet 1.1, row 117 Total Nacional, {y} Total', str(pop[y]), 'resident population, national; estimates to the census of 2022 and projections after it', 'It is the official projection of the statistics institute and it reaches 2050, so no rate has to be held.')

# households and cooking fuel
H = {2001: {'gas': (2433573, '84.5'), 'electricity': (22929, '0.8'), 'wood': (375101, '13'), 'other': (15622, '0.5'), 'none': (32710, '1.1')},
     2010: {'gas': (3466737, '91'), 'electricity': (16223, '0.4'), 'wood': (259216, '6.8'), 'biogas': (515, '0'), 'other': (445, '0'), 'none': (67412, '1.8')},
     2022: {'gas': (4760232, '91.7'), 'electricity': (169094, '3.3'), 'wood': (183512, '3.5'), 'biogas': (322, '0'), 'other': (318, '0'), 'none': (75349, '1.5')}}
LAB = {'gas': 'gas (cylinder or piped, LPG)', 'electricity': 'electricity', 'wood': 'firewood or charcoal', 'biogas': 'biogas', 'other': 'other fuels (petrol, kerosene, diesel)', 'none': 'does not cook'}
AR = {2010: {'urban': (18751, '0.8'), 'rural': (240910, '17.7')}, 2022: {'urban': (12585, '0.4'), 'rural': (171245, '9.1')}}
CR = 'The census counts every household and asks the same question in 2001, 2010 and 2022.'
CH = 'chart Combustible utilizado para cocinar, Censos 2001-2022'
for y in (2010, 2022):
    par('households', 'number of households', y, sum(v[0] for v in H[y].values()), 'households', NAT, 'ECU-P02', CH, ' + '.join(str(v[0]) for v in H[y].values()), 'sum of the households in all answers to the cooking fuel question', CR)
    for a, p in (('urban', {2010: '3.7', 2022: '3.2'}[y]), ('rural', {2010: '3.9', 2022: '3.3'}[y])):
        par('households', f'persons per household, {a}', y, float(p), 'persons', NAT, 'ECU-P02', 'chart of mean household size by area', p, f'mean household size, {a} area', CR)
for y in (2001, 2010, 2022):
    for k, (n, s) in H[y].items():
        df = 'households that do not cook' if k == 'none' else 'households whose main cooking fuel is ' + LAB[k]
        if y == 2001:
            df += '; the census before 2010, for context'
        par('residential', f'households by main cooking fuel: {LAB[k]}', y, n, 'households', NAT, 'ECU-P02', CH, str(n), df, CR)
        par('residential', f'share of households by main cooking fuel: {LAB[k]}', y, float(s), 'percent of households', NAT, 'ECU-P02', CH, s, df + '; share of all households', CR)
    for a, (n, s) in AR.get(y, {}).items():
        w = 100 * H[y]['wood'][0] / (H[y]['wood'][0] + H[y]['other'][0])
        par('residential', f'households cooking with fuels that are not clean, {a}', y, n, 'households', NAT, 'ECU-P02', 'chart of clean cooking fuels by area, Censos 2010-2022', str(n), f'firewood, charcoal, petrol, kerosene and diesel together; firewood and charcoal are {w:.1f} percent of them in the country', CR)
        par('residential', f'share of households cooking with fuels that are not clean, {a}', y, float(s), 'percent of households', NAT, 'ECU-P02', 'chart of clean cooking fuels by area, Censos 2010-2022', s, f'share of the {a} households', CR)
par('households', 'persons per household after the census of 2022', '2023-2050', '', 'persons', NS, '', '', '', 'turns population into households', 'The official population projection counts persons, so the household count after 2022 needs a household size.',
    assume='ASSUMPTION: the mean household stays at the size of the census of 2022, 3.2 persons in urban and 3.3 persons in rural areas, because the official population projection counts persons and not households; check: the census of 2010 prints 3.7 and 3.9, so a constant size gives fewer households than a continued fall would.')

# electricity
t310 = [16941, 18310, 19914, 21289, 22334, 23537, 24746, 25969, 27121, 28282]
t311 = [8262, 8623, 9059, 9527, 9873, 10285, 10744, 11232, 11687, 12162]
t324 = [28719, 30269, 32132, 33932, 35271, 36882, 38576, 40333, 41991, 43689]
sal = [a + b for a, b in zip(t310, t311)]
for k, y in enumerate(range(2023, 2033)):
    par('electricity', 'electricity sales of the distribution companies, base case', y, sal[k], 'GWh', NAT, 'ECU-E01', 'PDF p.122, Tablas 3-10 and 3-11, Total general', f'{es(t310[k])} + {es(t311[k])}', 'sales to final customers by the CNEL units plus the other distribution companies, losses excluded (not generation); the plan calls Hypothesis 2 its Caso Base', 'Sales are the base case of the plan measured at the customer, which is what a final demand row needs.')
    par('electricity', 'energy at delivery substations, base case (candidate, not chosen)', y, t324[k], 'GWh', NAT, 'ECU-E01', 'PDF p.133, Tabla 3-24, Caso Base', es(t324[k]), 'energy delivered by the transmission system to the distribution companies, distribution losses included', 'Not chosen: it includes distribution losses, which the model adds itself.')
rate = round(100 * (sal[-1] / sal[-2] - 1), 2)
par('electricity', 'growth of electricity sales after the plan', '2033-2050', rate, 'percent a year', NAT, 'ECU-E01', 'PDF p.122, Tablas 3-10 and 3-11, 2031 and 2032', f'{es(t310[-2])} + {es(t311[-2])}; {es(t310[-1])} + {es(t311[-1])}', 'growth of sales from 2031 to 2032, base case, held', 'The last official rate is held after the last year of the plan, 2032.',
    assume=f'ASSUMPTION: electricity sales grow {rate} percent a year from 2033 to 2050, the growth of the last year of the electricity plan, because the plan ends in 2032; check: the plan prints 4.0 percent for 2032 at the delivery substations, and the national energy balance prints a mean growth of electricity use of 3.3 percent a year for 2015 to 2025 (Tabla 4.3).')
G = {'residential': [8079, 8286, 8615, 8905, 8974, 9239, 9595, 9980, 10269, 10561],
     'commercial': [3994, 4148, 4309, 4476, 4649, 4829, 5016, 5210, 5411, 5621],
     'industrial': [8026, 8491, 8983, 9504, 10056, 10639, 11256, 11909, 12599, 13330],
     'other': [2701, 2831, 2968, 3112, 3263, 3421, 3586, 3760, 3941, 4132],
     'public lighting': [1556, 1620, 1687, 1756, 1829, 1904, 1983, 2065, 2150, 2238]}
TOTG = [24355, 25377, 26562, 27753, 28769, 30032, 31436, 32923, 34371, 35883]
for k in range(10):
    assert abs(sum(v[k] for v in G.values()) - TOTG[k]) <= 2, (k, sum(v[k] for v in G.values()), TOTG[k])
PG = {'residential': 114, 'commercial': 115, 'industrial': 115, 'other': 116, 'public lighting': 117}
for g, v in G.items():
    for k, y in enumerate(range(2023, 2033)):
        pg = f'PDF p.{PG[g]}, text' if y == 2032 else 'PDF p.118, Figura 3-22 (table under the chart, read from the image)'
        par('electricity', f'electricity use by consumer group, trend case: {g}', y, v[k], 'GWh', NAT, 'ECU-E01', pg, es(v[k]), 'trend case (Hypothesis 1); the plan prints no split by consumer group for its base case', 'It is the only split by consumer group the plan prints, so it gives shares and not the total.')
par('electricity', 'GDP growth behind the demand cases', '2023-2032', 4.0, 'percent a year', NAT, 'ECU-E01', 'PDF p.132, Tabla 3-23', '3,00%; 4,00%; 5,00%', 'mean GDP growth of the low, medium and high cases; the plan prints no electricity demand for the low and high cases, so the demand rows have no range', 'It is the only range the plan prints.', low=3.0, high=5.0)

# firewood, elasticity, factors
W1 = {2015: 591, 2016: 573, 2017: 556, 2018: 537, 2019: 513, 2020: 487, 2021: 460, 2022: 431, 2023: 402, 2024: 372, 2025: 341}
W0 = {2011: 738, 2012: 696, 2013: 662, 2014: 653}
BL = [(y, k, 'ECU-B05', 'PDF p.58, Tabla 2.12, RESIDENCIAL') for y, k in W0.items()] + [(y, k, 'ECU-B01', 'PDF p.59, Tabla 2.11, RESIDENCIAL') for y, k in W1.items()]
for y, k, s, pg in BL:
    par('residential', 'residential firewood in the national balance', y, k, 'kton', NAT, s, pg, str(k), 'firewood use of the residential sector', 'It is the official balance series, from the latest edition that covers the year.')
par('residential', 'firewood use per household', 'any', '', 'kg per household a year', NS, '', '', '', 'wood used in a year by a household that cooks with wood', 'National official publications print firewood for the whole sector; the regional table sets the use per household.')
par('transport', 'elasticity of passenger or freight activity to GDP', 'any', '', 'ratio', NS, '', '', '', 'change of passenger-km or tonne-km for a one percent change of GDP', 'The balance prints an elasticity for all energy use only (BEN 2025, Tabla 6.8); the regional table sets the transport value.')
F = 'PDF p.158, Factores de Conversion'
FR = 'It is the conversion table of the publisher of the balance.'
par('all', 'energy of one BEP', 'all years', round(GJ_BEP, 4), 'GJ per BEP', NAT, 'ECU-B01', F, '0,6196', '10^3 kWh of electricity = 0,6196 BEP, so 1 BEP = 3.6 / 0.6196 GJ', FR)
par('transport', 'energy of one gallon of diesel', 'all years', round(GJ_GAL['diesel'] * 1000, 2), 'MJ per US gallon', NAT, 'ECU-B01', F, '1,0015', '1 kBBL of diesel = 1,0015 kBEP and 1 kBBL = 42 thousand gallons', FR)
par('transport', 'energy of one gallon of gasoline', 'all years', round(GJ_GAL['gasoline'] * 1000, 2), 'MJ per US gallon', NAT, 'ECU-B01', F, '0,8934', '1 kBBL of gasoline = 0,8934 kBEP and 1 kBBL = 42 thousand gallons', FR)
par('residential', 'energy of one kton of firewood', 'all years', round(2.594 * GJ_BEP, 3), 'TJ per kton', NAT, 'ECU-B01', F, '2,5940', '1 kton of firewood = 2,5940 kBEP', FR)
save('parameters.csv', PC, P)

# ------------------------------------------------------------------ firewood beside the model row
dem = pd.read_excel(os.path.join(M, 'A1_Outputs', 'A-O_Demand.xlsx'), sheet_name='Demand_Projection').set_index('Fuel/Tech')
dem.columns = [str(c) for c in dem.columns]
fw = [{'year': 2010, 'households_cooking_with_wood': 259216, 'note': 'census year; the balance editions read start in 2011'}]
for y, k, s, pg in BL:
    e = k * 2.594 * GJ_BEP / 1000
    r = {'year': y, 'balance_kton': k, 'balance_pj': round(e, 3), 'source_id': s, 'model_row_E5RESFIR_pj': round(float(dem.loc['E5RESFIR', str(y)]), 3) if y >= 2021 else ''}
    if y == 2022:
        r.update(households_cooking_with_wood=183512, balance_tonnes_per_census_household=round(k * 1000 / 183512, 2), balance_gj_per_census_household=round(e * 1e6 / 183512, 1), note='balance divided by census: a check, not a source')
    if y == 2011:
        r.update(balance_tonnes_per_census_household=round(k * 1000 / 259216, 2), balance_gj_per_census_household=round(e * 1e6 / 259216, 1), note='balance of 2011 divided by the households of the census of 2010: a check, not a source')
    fw.append(r)
save('firewood_check.csv', ['year', 'households_cooking_with_wood', 'balance_kton', 'balance_pj', 'source_id', 'model_row_E5RESFIR_pj', 'balance_tonnes_per_census_household', 'balance_gj_per_census_household', 'note'], fw)

# ------------------------------------------------------------------ manual downloads
MC = ['url', 'title', 'what_it_would_settle']
MD = [
 ('https://unfccc.int/sites/default/files/resource/e.%202024.12.27_NID_5CN1RBT_v7_final.pdf', 'Documento del Inventario Nacional de gases de efecto invernadero del Ecuador, year 2022 (December 2024)', 'Whether the road transport chapter prints km a year or fuel per km by vehicle class. The site refuses automated download.'),
 ('https://unfccc.int/sites/default/files/resource/ECUADOR_%20CN4_%20BUR2.pdf', 'Cuarta Comunicacion Nacional y Segundo Informe Bienal de Actualizacion del Ecuador (December 2022)', 'The same question; it also describes the national mitigation action for freight and passenger transport. The site refuses automated download, and so does the page of UNDP.'),
 ('https://www.geoenergia.gob.ec (no direct address known; the institute succeeds INER)', 'Clasificacion por consumo y eficiencia energetica por modo de transporte (Diaz, Corral, Guayanlema and Quintana, INER, 2014)', 'Km per gallon by vehicle class and a first mean of km a year of the national fleet: fuel per km of SUVs, pickups, motorcycles and trucks, and km a year of all private classes.'),
 ('https://cajarecursosdus.lideresparagobernar.org/uploads/content/documentos/2021-03-22-marco-electromovilidad-en-ecuador-dtv-iige_1617901553.pdf', 'Marco de la electromovilidad en Ecuador (IIGE, March 2021)', 'Km a year and energy per km used by the national energy institute for taxis, buses and light vehicles. The server refuses automated download.'),
 ('https://publications.iadb.org/publications/spanish/document/Costos-de-la-electromovilidad-en-America-Latina-y-el-Caribe.pdf', 'Costos de la electromovilidad en America Latina y el Caribe (Inter-American Development Bank)', 'International official values of km a year and fuel per km by class. The site refuses automated download.'),
 ('https://publications.iadb.org/publications/spanish/document/El_transporte_automotor_de_cargas_en_Am%C3%A9rica_Latina.pdf', 'El transporte automotor de cargas en America Latina, IDB-TN-1877 (Inter-American Development Bank)', 'Km a year, load and fuel use of trucks in the region. Not tried, because it sits on the same site as the line above.'),
 ('https://www.cuenca.gob.ec/system/files/Informe%20Huellas%20-%20Ciudad%20Cuenca.pdf', 'Evaluacion de la huella de carbono y huella hidrica, canton Cuenca', 'Km and fuel use by vehicle class in a large city. The server did not answer.'),
 ('https://www.eea.gob.ec/static/pdf/20260429PlanExpansion.pdf', 'Acuerdo MAE-MAE-2026-0049-AM, adjustments to the Plan Maestro de Electricidad 2023-2032 (April 2026)', 'Whether the adjustment changes the demand projection of the plan. The server did not answer.'),
 ('https://www.ambiente.gob.ec/wp-content/uploads/downloads/2021/09/Balance-Energetico-Nacional-2020-Web.pdf', 'Balance Energetico Nacional 2020', 'Residential firewood of 2010, the year of the census. The secure connection failed.'),
]
save('manual_downloads.csv', MC, [dict(zip(MC, x)) for x in MD])
