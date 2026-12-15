# Builds parameters.csv. Usage (from the job folder): python -I scripts/build_parameters.py
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sources_data import SRC

CLS = {s[0]: s[3] for s in SRC}
NS, NY = 'no source', 'not yet sourced'
Q = []


def par(sec, p, y, c, unit, sid, pg, pr, d, why, lo='', hi='', cls=None, asm=''):
    Q.append(dict(country='JAM', sector=sec, parameter=p, year_or_period=y, central=c, low=lo, high=hi, unit=unit, source_class=cls or CLS[sid],
                  source_id=sid, page_or_table=pg, value_as_printed=pr, definition=d, choice_reason=why, assumption_sentence=asm))


# ---- B1 GDP
G, GF, PC = 'real GDP growth, calendar year', 'real GDP growth, fiscal year (April to March)', 'percent a year'
for y, v in ((2021, 6.1), (2022, 7.6), (2023, 2.8)):
    par('economy', G, y, v, PC, 'STATIN-A50', 'row Gross Domestic Product at constant prices', str(v), 'GDP at constant 2015 prices, observed', 'The statistics institute publishes it for the calendar year, the year of the energy balance and of the model.')
for y, v in ((2024, -0.5), (2025, 0.1)):
    par('economy', G, y, v, PC, 'ESSJ2025', 'PDF p.2, row Growth in GDP at Constant (2015) Market Prices', str(v), 'growth of total value added at constant 2015 prices, observed (the row equals value added growth in 2021 to 2023, not GDP growth)', 'It is the latest calendar-year growth published; the annual GDP table of the statistics institute ends in 2023.')
for y, v, s, pg in (('2020/21', -11.1, 'FPP2023', 'PDF p.20, Table 2F'), ('2021/22', 8.2, 'FPP2023', 'PDF p.20, Table 2F'), ('2022/23', 4.7, 'FPP2024', 'PDF p.23, Table 2G'), ('2023/24', 1.9, 'FPP2025', 'PDF p.21, Table 2G'), ('2024/25', -0.5, 'FPP2026', 'PDF p.21, Table 2G'), ('2025/26', -1.2, 'IFPP2026', 'PDF p.13, Table 2C')):
    par('economy', GF, y, v, PC, s, pg, str(v), 'real GDP, outturn', 'The finance ministry prints it as the outturn of the year.')
par('economy', GF, '2026/27', 1.0, PC, 'IFPP2026', 'PDF p.13, Table 2C and text', '1.0; expand by 1.0 - 3.0 per cent', 'real GDP, official projection', 'It is the table value of the latest official path, and the range in the text gives low and high.', 1.0, 3.0)
for y, v in (('2027/28', 2.4), ('2028/29', 1.5), ('2029/30', 1.5)):
    par('economy', GF, y, v, PC, 'IFPP2026', 'PDF p.13, Table 2C', str(v), 'real GDP, official projection', 'It is the latest official path (November 2026) and replaces the paper of March 2026.')
for y, v in (('2026/27', -0.5), ('2027/28', 3.3), ('2028/29', 2.6), ('2029/30', 1.0)):
    par('economy', GF + ', earlier path', y, v, PC, 'FPP2026', 'PDF p.21, Table 2G', str(v), 'real GDP, official projection of March 2026', 'Candidate only; the paper of November 2026 replaces it.')
par('economy', GF + ', central bank range', '2026/27', '', PC, 'BOJ-NOV2026', 'paragraph on real GDP', 'within the range of 0.5 to 1.5 per cent', 'real GDP, projection of the central bank', 'Candidate only; one year and no central value.', 0.5, 1.5)
fy = {2025: -1.2, 2026: 1.0, 2027: 2.4, 2028: 1.5, 2029: 1.5}
for y in (2026, 2027, 2028, 2029):
    a, b = fy[y - 1], fy[y]
    par('economy', G + ', from the fiscal path', y, round(.25 * a + .75 * b, 2), PC, 'IFPP2026', 'PDF p.13, Table 2C', f'{a} ({y - 1}/{str(y)[2:]}); {b} ({y}/{str(y + 1)[2:]})', 'one quarter of the fiscal year that ends in March and three quarters of the one that starts in April', 'The model and the balance run on calendar years, and this step uses printed numbers only.')
par('economy', G + ', held after the official path', '2030 to 2050', 1.5, PC, 'IFPP2026', 'PDF p.13, Table 2C', '1.5 (2029/30)', 'last official rate, held', 'The rule decided for all countries holds the last official rate.')

# ---- B2 population and households
for y, v in ((2021, 2719.4), (2022, 2774.5), (2023, 2767.1), (2024, 2763.6), (2025, 2764.2)):
    par('population', 'total population', y, v, 'thousand persons', 'ESSJ2025', 'PDF p.3, row Population', f'{v:,.1f}r'.replace(',', ' '), 'national population estimate, revised', 'It is the latest national series, published after the 2022 census.')
MED = {2025: (2845, .28), 2030: (2872, .19), 2035: (2884, .08), 2040: (2877, -.04), 2045: (2855, -.15), 2050: (2819, -.25)}
LOW = {2025: 2801.387, 2030: 2798.293, 2035: 2769.680, 2040: 2718.661, 2045: 2648.779, 2050: 2561.647}
HIGH = {2025: 2919, 2030: 2973, 2035: 3017, 2040: 3049, 2045: 3065, 2050: 3059}
for y, (v, g) in MED.items():
    par('population', 'projected population', y, v, 'thousand persons', 'V2030-POP', 'PDF p.6, Table 1 (medium); PDF p.60 (low); PDF p.59 (high)', f'{v * 1000:,}; low {round(LOW[y] * 1000):,}; high {HIGH[y] * 1000:,}', 'projection 2000-2050 of STATIN, PIOJ and UWI: medium, low and high variants', 'It is the only national projection to 2050, and the medium variant is its central case.', LOW[y], HIGH[y])
    par('population', 'projected population growth', f'{y - 4} to {y}', g, PC, 'V2030-POP', 'PDF p.6, Table 1', str(g), 'annual growth rate printed beside the projected population', 'The growth rates apply from the national estimate of 2025 (2,764.2 thousand), because the projected level of 2025 is 2.9 percent above it.')
for y, v in ((2025, 2837.077), (2030, 2808.954), (2035, 2755.934), (2040, 2676.1), (2045, 2574.08), (2050, 2454.94)):
    par('population', 'projected population, United Nations', y, v, 'thousand persons', 'UN-WPP2024', 'row Jamaica, TPopulation1July', str(v), 'mid-year population, medium variant', 'Candidate only; a national projection exists and comes first.')
SZ = ((2017, 3.0, 'JSLC2023', 'PDF p.5', '2.6 down from 3.0 in 2017'), (2018, 2.9, 'JSLC2018', 'PDF p.4', '2.9'), (2019, 2.7, 'JSLC2019', 'PDF p.4', '2.7 from 2.9 in 2018'), (2021, 2.8, 'JSLC2021', 'PDF p.6', '2.8'), (2022, 2.9, 'MICS2022', 'PDF p.49', '2.9'), (2023, 2.6, 'JSLC2023', 'PDF p.5', '2.6'))
for y, v, s, pg, t in SZ:
    par('households', 'persons per household', y, v, 'persons', s, pg, t, 'mean household size', 'It is the national household survey of the year.')
par('households', 'number of households', 2011, 881089, 'households', 'CENSUS2011', 'Table 1.5, row JAMAICA', '881,089', 'households counted in the census', 'It is the last census with a published household table.')
for y, p_, h, s, pg in ((2021, 2719.4, 2.8, 'JSLC2021', 'PDF p.6'), (2022, 2774.5, 2.9, 'MICS2022', 'PDF p.49'), (2023, 2767.1, 2.6, 'JSLC2023', 'PDF p.5')):
    par('households', 'number of households, derived', y, int(round(p_ * 1000 / h, -3)), 'households', s, f'{pg}; population from ESSJ2025 PDF p.3', f'{h}; {p_} thousand', 'population over persons per household', 'No office prints the number of households after 2011, and both inputs are printed national numbers.')

# ---- B3 electricity
IRP = {2021: 4304, 2022: 4415, 2023: 4466, 2024: 4500, 2025: 4515, 2026: 4537, 2027: 4553, 2028: 4572, 2029: 4590, 2030: 4610, 2031: 4619, 2032: 4629, 2033: 4641, 2034: 4653, 2035: 4667, 2036: 4715, 2037: 4764, 2038: 4814, 2039: 4864, 2040: 4916}
for y, v in IRP.items():
    par('electricity', 'electricity demand projection', y, v, 'GWh', 'IRP2022', 'p.37, Table 4-1, column Expected', f'{v:,}', 'net generation needed, losses included, after distributed generation and with electric vehicles; not sales; expected growth scenario', 'It is the expected case of the plan in force.')
par('electricity', 'electricity demand growth, held after the plan', '2041 to 2050', round((4916 / 4864 - 1) * 100, 2), PC, 'IRP2022', 'p.37, Table 4-1', '4,864 (2039); 4,916 (2040)', 'growth in the last year of the table', 'The rule decided for all countries holds the last official rate.')
par('electricity', 'electricity demand projection, value in the text', 2041, 5119, 'GWh', 'IRP2022', 'p.36', '5119 GWh in 2041', 'value for 2041 in the text', 'Candidate only; it is 4.1 percent above the table value of 2040, a break the plan does not explain.')
for y, v in ((2021, 4303955), (2022, 4424771), (2023, 4664859), (2024, 4590936), (2025, 4413014)):
    par('electricity', 'net generation, observed', y, round(v / 1000, 1), 'GWh', 'ES2025', 'p.15, Table 8, row Total Net Generation', f'{v:,}', 'observed net generation (MWh as printed), the same quantity as the plan demand', 'It is the ministry statistic to set beside the plan.')

# ---- B4 firewood
HH, T = 'share of households by main cooking fuel', 881089
for f, n in (('LPG', 709096), ('electricity', 15508), ('wood', 78987), ('charcoal', 53895), ('kerosene', 680)):
    par('residential', 'main cooking fuel: ' + f, 2011, round(n / T * 100, 1), 'percent', 'CENSUS2011', 'Table 1.5, row JAMAICA', f'{n:,} of 881,089', HH, 'It is the census count.')
for f, n in (('LPG', 4912), ('electricity', 177), ('wood', 412), ('charcoal', 320)):
    par('residential', 'main cooking fuel, cluster survey: ' + f, 2011, round(n / 5960 * 100, 1), 'percent', 'MICS2011', 'variable HC6', f'{n} of 5960', 'share of interviewed households, unweighted', 'Candidate only; the census of the same year counts every household.')
par('residential', 'main cooking fuel: LPG', 2018, 84.5, 'percent', 'JSLC2018', 'PDF p.7', '84.5 per cent', HH, 'It is the national survey of the year.')
for f, v in (('LPG', 85.8), ('electricity', 1.5), ('wood', 5.0), ('charcoal', 6.2)):
    par('residential', 'main cooking fuel: ' + f, 2019, v, 'percent', 'VNR2022', 'printed p.148', f'{v} per cent', HH, 'It is the national survey of the year, printed by the planning institute.')
HM = 'share of household members by main cooking fuel of the household'
for a, vals in (('', (89.0, 3.0, 2.2, 2.3, 1.2)), (', urban', (92.1, 3.0, 0.8, 1.6, 1.0)), (', rural', (85.7, 3.1, 3.6, 3.0, 1.5))):
    for f, v in zip(('LPG', 'electricity', 'wood', 'charcoal', 'coal or lignite'), vals):
        st = f in ('LPG', 'electricity')
        par('residential', 'main cooking fuel: ' + f + a, 2022, v, 'percent', 'MICS2022', 'PDF p.106, Table TC.4.1' if st else 'PDF p.108, Table TC.4.2', str(v), HM + (' (by stove type)' if st else ''), 'It is the latest national survey with the fuel table, and the only one with urban and rural shares.')
par('residential', 'households cooking with wood', 2011, 78987, 'households', 'CENSUS2011', 'Table 1.5, row JAMAICA', '78,987', 'census count', 'It is the census count.')
par('residential', 'households cooking with wood, derived', 2019, int(round(.05 * 2734100 / 2.7, -2)), 'households', 'VNR2022', 'printed p.148; household size JSLC2019 PDF p.4; population ESSJ2023 PDF p.3', '5.0 per cent; 2.7; 2 734.1r', 'survey share times population over household size', 'It uses printed national numbers only.')
par('residential', 'households cooking with wood, derived', 2022, int(round(.022 * 2774500 / 2.9, -2)), 'households', 'MICS2022', 'PDF p.108, Table TC.4.2; PDF p.49; population ESSJ2025 PDF p.3', '2.2; 2.9; 2 774.5r', 'share of household members times population over household size', 'It uses printed national numbers only.')
par('residential', 'wood use per household cooking with wood', 'any', '', 'GJ per household a year', '', '', '', 'wood burned in a year by a household whose main fuel is wood', 'The national study of 2014 behind the balance (Fuelwood Demand, Supply and Potentials Study, for the Petroleum Corporation of Jamaica) is named in the balance notes and has no public copy; the regional table serves until it is obtained.', cls=NY)
par('residential', 'wood use per person cooking with wood, candidate', 1988, 1.0, 'cubic metre of air-dried wood per person a year', 'ESMAP-090-88', 'printed p.8, paragraph 2.12', 'an average of 1 m3/person/yr of air dried wood', 'estimate from other countries that the authors apply to Jamaica', 'Candidate only; it is not a Jamaican measurement.')
for y, k in ((2021, 290.0), (2022, 290.0), (2023, 352.8), (2024, 290.0)):
    par('residential', 'residential firewood in the balance', y, round(k * .006, 3), 'PJ', f'NEB{y}', 'row 3.3 Residential, column Firewood', str(k), 'thousand BOE as printed, converted at 6.0 GJ per BOE', 'It is the value of the publisher, to set beside households times use.')

# ---- B5 and conversion
par('transport', 'elasticity of passenger or freight activity to GDP', 'any', '', 'ratio', '', '', '', 'change of activity over change of GDP', 'No national transport or energy plan read prints one; the regional run supplies it.', cls=NS)
par('conversion', 'energy of one barrel of oil equivalent in the balance', 2021, 6.0, 'GJ per BOE', 'NEB2021', 'rows 2.1.1 and 2.1.2, column Electricity; net generation from ES2025 p.15', '688.0; 1,894.0; 4,303,955 MWh', '4,303,955 MWh x 3.6 GJ over 2,582.0 thousand BOE', 'The balance prints no factor, and its own electricity rows beside the generation in megawatt-hours give one.')
par('conversion', 'energy of one barrel of oil equivalent in the energy statistics', 2021, round(2543 * 3.6 / 1576, 2), 'GJ per BOE', 'ES2025', 'p.13, Table 5, Natural Gas', '2,543 (000 MWh); 1,576 (000 BOE)', 'factor implied by the natural gas rows of the statistics', 'Candidate only; it belongs to another publication and would lower every balance value by 3.2 percent.')
par('conversion', 'energy of one litre of gasoline', 'any', round(.7407 * 44.75, 2), 'MJ per litre', 'IEA-ESM2005', 'PDF p.181', '740.7; 44.75', 'density (kg/m3) times net calorific value (GJ/t)', 'No national page read prints it, and the agency table gives density and calorific value together.')
par('conversion', 'energy of one litre of diesel', 'any', round(.8439 * 43.38, 2), 'MJ per litre', 'IEA-ESM2005', 'PDF p.181', '843.9; 43.38', 'density (kg/m3) times net calorific value (GJ/t)', 'No national page read prints it, and the agency table gives density and calorific value together.')

cols = ['country', 'sector', 'parameter', 'year_or_period', 'central', 'low', 'high', 'unit', 'source_class', 'source_id', 'page_or_table', 'value_as_printed', 'definition', 'choice_reason', 'assumption_sentence']
with open('parameters.csv', 'w', newline='', encoding='utf8') as f:
    c = csv.DictWriter(f, cols, lineterminator='\n')
    c.writeheader()
    c.writerows(Q)
print(len(Q), 'rows')
for r in Q:
    if 'derived' in r['parameter'] or 'fiscal path' in r['parameter'] or 'held' in r['parameter'] or r['sector'] == 'conversion':
        print(r['parameter'], r['year_or_period'], r['central'], r['unit'])
