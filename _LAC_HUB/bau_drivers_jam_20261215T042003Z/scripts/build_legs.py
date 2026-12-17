# Builds sources.csv, manual_downloads.csv, transport_legs.csv, transport_bottom_up.csv, transport_bottom_up_by_class.csv
# Usage (from the job folder): python -I scripts/build_legs.py downloads/model_legs.csv   (that file comes from model_legs.py)
import csv, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
from sources_data import SRC, MAN

NS, NY = 'no source', 'not yet sourced'
CLS = {s[0]: s[3] for s in SRC}


def w(fn, cols, rows):
    with open(fn, 'w', newline='', encoding='utf8') as f:
        c = csv.DictWriter(f, cols, lineterminator='\n')
        c.writeheader()
        for r in rows:
            c.writerow({k: r.get(k, '') for k in cols})


S = ['source_id', 'title', 'issuer', 'source_class', 'year', 'url', 'download_file', 'pages_or_tables_used']
w('sources.csv', S, [dict(zip(S, s)) for s in SRC])
W = ['url', 'title', 'what_it_would_settle']
w('manual_downloads.csv', W, [dict(zip(W, x)) for x in MAN])

# energy content of a litre, MJ (IEA manual p.181: density kg/m3 times net calorific value GJ/t)
GL, DL = 740.7 / 1000 * 44.75, 843.9 / 1000 * 43.38


def mj(l100, fuel):
    return l100 / 100 * (GL if fuel == 'GSL' else DL)


EC = 'IEA energy contents of 33.15 MJ per litre of gasoline and 36.61 MJ per litre of diesel'
ml = pd.read_csv(sys.argv[1])
b = ml[(ml.year == 2021) & (ml.basis == 'compiled')]
NAME = {'Techs_Auto': 'Automobiles', 'Techs_Motos': 'Motorcycle', 'Techs_SUV': 'Pick up and jeep', 'Techs_Taxi': 'Taxi',
        'Techs_Buses_Micro': 'Minibus', 'Techs_Buses_Pub': 'Bus public', 'Techs_He_Freight': 'Heavy truck', 'Techs_Li_Freight': 'Light truck'}
m = {NAME[r.cls]: (r.fleet, r.km, r.occ) for r in b.itertuples()}
e = {r.tech: r.mj_km for r in b.itertuples()}
sh = {r.tech: r.share_resid for r in b.itertuples()}

# chosen fleets: registry count of 2018, licences of March 2017, public buses in daily service
CARS, TRK, MC = 536579, 122119, 20680
TAXI, MINI = 12762 + 2078, 897 + 4710 + 43
suv = round(CARS * 9 / 78)
auto = CARS - suv - TAXI
heavy = round(TRK * 1.74 / 13.31)
light = TRK - heavy
BUS = {2021: 206 + 6, 2022: 176 + 7, 2023: 163 + 6, 2024: 203 + 6}
KMBUS = round(29169529 / 383)
OCCTAXI = round(4 * 200 / 230, 2)
SEATS = 19504 / 368

L = []


def leg(vc, tech, lg, yr, mv, cv, unit, sid, page, pr, ch, why, cls=None, asm=''):
    L.append(dict(model='JAM_TRANSPORT', vehicle_class=vc, technology_or_fuel=tech, leg=lg, year=yr, model_value=mv, candidate_value=cv,
                  unit=unit, source_class=cls or CLS[sid], source_id=sid, page_or_table=page, value_as_printed=pr, chosen=ch,
                  choice_reason=why, assumption_sentence=asm))


V, ALL = 'vehicles', 'all'
P11 = 'p.11, table Registered Motor Vehicles in Jamaica'
F10 = 'printed p.13 (PDF p.25), Figure 10 (bar height measured on the page; the 2018 bars read within 1 percent of the printed 2018 count)'
F2 = 'printed p.4, Figure 2'
F45 = 'printed p.86, Figure 45'

# ---- fleet
leg('Automobiles', ALL, 'fleet', 2018, m['Automobiles'][0], auto, V, 'OUR-EV2021', P11, 'Motor Cars 536,579', 'yes', 'It is the latest count by type printed as a number on a public page; jeeps (9 in 78 of the cars and jeeps imported) and licensed taxis (14,840) are taken out because the model holds them as classes of their own.')
leg('Automobiles', ALL, 'fleet', 2020, m['Automobiles'][0], 596600, V, 'MSETT-EVP2023', F10, 'bar Passenger cars 2020, about 597 thousand', 'no', 'Later year, but the count is only a bar in a chart and not a printed number; it includes jeeps and taxis.')
for y, v in ((2015, 437800), (2016, 466900), (2017, 498100), (2019, 580000)):
    leg('Automobiles', ALL, 'fleet', y, m['Automobiles'][0], v, V, 'MSETT-EVP2023', F10, f'bar Passenger cars {y}, about {round(v / 1000)} thousand', 'no', 'Chart bar kept for the trend; it includes jeeps and taxis.')
leg('Automobiles', ALL, 'fleet', 2017, m['Automobiles'][0], 428297, V, 'IDB-EMOB2020', F45, 'Motor cars 428,297', 'no', 'Earlier year, and about 14 percent below the ministry chart for the same year without an explanation.')
leg('Automobiles', ALL, 'fleet', 2017, m['Automobiles'][0], 507797, V, 'GFEI-JAM2018', 'slide 7', 'Motor Cars 507,797', 'no', 'Earlier year, and the series jumps between 269,524 (2016) and 507,797 (2017).')
leg('Pick up and jeep', ALL, 'fleet', 2018, m['Pick up and jeep'][0], suv, V, 'OUR-EV2021', P11 + '; split from NREL-73380 ' + F2, 'Motor Cars 536,579; imports Car 69%, SUV 9%', 'yes', 'The registry counts jeeps as motor cars, so the share of jeeps in the imports of cars and jeeps (9 in 78) splits the printed count; pickups stay with the trucks, as in the registry.')
leg('Motorcycle', ALL, 'fleet', 2018, m['Motorcycle'][0], MC, V, 'OUR-EV2021', P11, 'Motor Cycle 20,680', 'yes', 'It is the latest count printed as a number on a public page; unregistered motorcycles are outside it.')
leg('Motorcycle', ALL, 'fleet', 2020, m['Motorcycle'][0], 20100, V, 'MSETT-EVP2023', F10, 'top bar 2020 (no legend entry), about 20 thousand', 'no', 'Chart bar without a legend entry; its 2018 height equals the printed motorcycle count.')
leg('Motorcycle', ALL, 'fleet', 2017, m['Motorcycle'][0], 58705, V, 'GFEI-JAM2018', 'slide 7', 'Motor Cycles 58,705', 'no', 'Earlier year and almost three times the count the regulator prints for 2018.')
leg('Motorcycle', ALL, 'fleet', 2017, m['Motorcycle'][0], 18596, V, 'IDB-EMOB2020', F45, 'Motorcycles 18,596', 'no', 'Earlier year than the count chosen.')
leg('Taxi', ALL, 'fleet', 2017, m['Taxi'][0], TAXI, V, 'AGD-TA2017', 'PDF p.13, Figure 1', 'Route Taxi 12,762; Hackney Carriage 2,078', 'yes', 'It is the latest count of licensed taxis by type printed by a national office, at 31 March 2017.')
leg('Taxi', ALL, 'fleet', 2016, m['Taxi'][0], 13291, V, 'UNICEF-CRSA2018', 'p.19, Table 2', 'Route Taxi 11,789; Hackney Carriage 1,502', 'no', 'Earlier year and only the licences outside the Kingston region.')
leg('Minibus', ALL, 'fleet', 2017, m['Minibus'][0], MINI, V, 'AGD-TA2017', 'PDF p.13, Figure 1', 'Stage Carriage 897; Contract Carriage 4,710; Express Carriage 43', 'yes', 'The licensed stage, contract and express carriages are the vehicles between a taxi and the public bus company, counted by a national office.')
for y, s1, p1, t in (
        (2021, 'PBE-2022', 'PDF p.265 and p.270', '264 daily (2021/22: 206); nine (9) units (2021/22 - 6 units)'),
        (2022, 'PBE-2023', 'PDF p.263 and p.268', '288 daily (2022/23: 176); 12 daily (2022/23: 7)'),
        (2023, 'PBE-2024', 'PDF p.243 and p.248', '289 daily (2023/24: 163); operating fleet of six (6) units'),
        (2024, 'PBE-2025', 'PDF p.245; the 6 units of Montego Bay from PBE-2024 PDF p.248', '294, compared to 203 in 2024/25; six (6) units')):
    leg('Bus public', 'diesel', 'fleet', y, m['Bus public'][0] if y == 2021 else '', BUS[y], V, s1, p1, t, 'yes', 'It is the number of buses in daily service of the two public bus companies, printed each year by the finance ministry; the fiscal year that starts in April stands for the calendar year.')
leg('Bus public', 'diesel', 'fleet', 2018, m['Bus public'][0], 368, V, 'AGD-JUTC2020', 'p.30, Figure 1 data table', 'Actual Avg. Buses Dispatched 368 (2018/19)', 'no', 'Earlier year; the buses in service fell by 44 percent to 2021/22.')
leg('Heavy truck', ALL, 'fleet', 2018, m['Heavy truck'][0], heavy, V, 'OUR-EV2021', P11 + '; split from NREL-73380 ' + F2 + ' (slices measured on the page)', 'Motor Trucks 122,119; imports Van 6%, LD Truck 6%, MD Truck 1%, Semi Truck and HD Truck below 1% each (measured 5.86, 5.71, 1.02, 0.50, 0.22)', 'yes', 'The registry prints one truck count, and the import record is the only public split of trucks by size: medium, heavy and semi trucks are 1.74 of the 13.31 points of vans and trucks.')
leg('Light truck', ALL, 'fleet', 2018, m['Light truck'][0], light, V, 'OUR-EV2021', P11 + '; split from NREL-73380 ' + F2 + ' (slices measured on the page)', 'Motor Trucks 122,119; imports Van 6%, LD Truck 6% (measured 5.86 and 5.71)', 'yes', 'It is the rest of the printed truck count after the medium, heavy and semi trucks: vans and light trucks, pickups included.')
leg('Heavy truck', ALL, 'fleet', 2020, m['Heavy truck'][0] + m['Light truck'][0], 125600, V, 'MSETT-EVP2023', F10, 'bar Vans, pickups, lorries & road tractors 2020, about 126 thousand', 'no', 'All trucks together, later year, chart bar only; the model value shown is both truck classes.')
leg('Heavy truck', ALL, 'fleet', 2017, m['Heavy truck'][0] + m['Light truck'][0], 111410, V, 'IDB-EMOB2020', F45, 'Motor trucks 111,410', 'no', 'All trucks together and an earlier year; the model value shown is both truck classes.')

# ---- km a year
K, P82 = 'km per vehicle a year', 'p.82'
T20 = 'A distance of 20,000 km represents the annual average distance that an individual travels'
leg('Automobiles', ALL, 'km a year', 2021, 20000, 20000, K, 'OUR-EV2021', P82, T20, 'yes', 'It is the only annual distance for a private vehicle printed by a national office.')
leg('Pick up and jeep', ALL, 'km a year', 2021, 20000, 20000, K, 'OUR-EV2021', P82, T20, 'yes', 'It is the only annual distance for a private vehicle printed by a national office, and jeeps are private vehicles.')
ldv = 580994 * (1 - .07 - .037)
leg('Automobiles', ALL, 'km a year', 2016, 20000, round(2887 * 2881355 / ldv), K, 'NREL-73380', 'printed p.4 and p.5, Table 2', 'LDV VKT per capita 2,887; population 2,881,355; stock 580,994 (7% motorcycles)', 'no', 'Computed back from fuel sales, so it cannot test the energy balance.')
leg('Automobiles', ALL, 'km a year', 2020, 20000, round(9367e6 / 708254), K, 'ECLAC-117', 'printed p.19 and p.23', '9,367 million in 2020; 708,254 registered vehicles in 2020', 'no', 'All vehicles together and computed back from fuel sales, so it cannot test the energy balance.')
leg('Automobiles', ALL, 'km a year', 2017, 20000, round(147.49 * 2881355 / 428297), K, 'IDB-EMOB2020', F45 + ' (population from NREL-73380 p.5)', 'Motor cars: VKT per capita 147.49; fleet 428,297', 'no', 'It gives under 1,000 km a year for a car, which cannot be right, and it starts from United States averages.')
leg('Taxi', 'gasoline', 'km a year', 2009, m['Taxi'][1], 69000, K, 'OUR-TAXI2009', 'PDF p.15, paragraph 4.8; PDF p.17, Table 5', 'total Km travelled per year is 69,000km', 'yes', 'It is the distance the national regulator set from the submissions of the operators, dead mileage included.')
leg('Taxi', 'gasoline', 'km a year', 2009, m['Taxi'][1], 60000, K, 'OUR-TAXI2009', 'PDF p.15, paragraph 4.7', '60,000 kilometres per year', 'no', 'Distance with passengers only; fuel is burned on the whole 69,000 km.')
leg('Bus public', 'diesel', 'km a year', 2016, m['Bus public'][1], KMBUS, K, 'UNICEF-CRSA2018', 'p.20, Table 3', '2016 - 2017: 29,169,529km; avg. buses dispatched 383', 'yes', 'It is the yearly distance of the bus company over its buses in service in the latest year printed, the same count of buses as the fleet leg.')
leg('Bus public', 'diesel', 'km a year', 2014, m['Bus public'][1], round(31662393 / 411), K, 'UNICEF-CRSA2018', 'p.20, Table 3', '2014 - 2015: 31,662,393km; avg. buses dispatched 411', 'no', 'Earlier year of the same table.')
leg('Heavy truck', ALL, 'km a year', 2017, m['Heavy truck'][1], round(990.86 * 2881355 / 111410), K, 'IDB-EMOB2020', F45 + ' (population from NREL-73380 p.5)', 'Motor trucks: VKT per capita 990.86; fleet 111,410', 'no', 'It starts from United States averages, the same table fails for cars, and it covers light and heavy trucks together.')
leg('Motorcycle', ALL, 'km a year', 2017, m['Motorcycle'][1], round(30.56 * 2881355 / 18596), K, 'IDB-EMOB2020', F45 + ' (population from NREL-73380 p.5)', 'Motorcycles: VKT per capita 30.56; fleet 18,596', 'no', 'It starts from United States averages and the same table fails for cars.')
for c in ('Motorcycle', 'Minibus', 'Heavy truck', 'Light truck'):
    leg(c, ALL, 'km a year', 2021, m[c][1], '', K, '', '', '', 'no', 'The national communications of Jamaica to the UNFCCC are the national documents expected to print vehicle distances by type, and they need a download by hand; the model value stays in the bottom-up estimate, flagged, and the regional table serves the class.', NY)

# ---- fuel per km
F49, MJK = 'printed p.87, Figure 49', 'MJ per km'


def fl(vc, t, l100, sid, pg, pr, ch, why, yr=2017):
    f = t[-3:]
    leg(vc, t + (' gasoline' if f == 'GSL' else ' diesel'), 'fuel per km', yr, e.get(t, ''), round(mj(l100, f), 4), MJK, sid, pg, pr, ch, why)


FR = 'the electric mobility framework that Cabinet approved in 2021'
for t in ('TRAUTGSL', 'TRAUTDSL'):
    fl('Automobiles', t, 9, 'IDB-EMOB2020', F49, 'Motor cars 9 L/100 Km', 'yes', f'It is the figure for this vehicle type in {FR}, converted with the {EC}.')
fl('Automobiles', 'TRAUTGSL', 9.0, 'NREL-73380', 'printed p.5, Table 2', 'LDV Fuel Economy 9.0 (L/100 km)', 'no', 'Same value for all light vehicles; the authors tuned it slightly so that gasoline use met sales.', 2016)
fl('Automobiles', 'TRAUTGSL', 9.5, 'ECLAC-117', 'printed p.21', '9.5 litres /100km for light gasoline vehicles', 'no', 'An assumption of the authors for three countries.', 2020)
fl('Automobiles', 'TRAUTGSL', 7.11, 'GFEI-JAM2018', 'slide 18', '2017: 7.11 lge/100km', 'no', 'Test-cycle value of newly registered vehicles, below the use of the whole fleet on the road.')
for t in ('TRSUVGSL', 'TRSUVDSL'):
    fl('Pick up and jeep', t, 9, 'IDB-EMOB2020', F49, 'Motor cars 9 L/100 Km', 'yes', f'The registry counts jeeps as motor cars, so the motor car figure of {FR} applies, converted with the {EC}.')
fl('Taxi', 'TRTAXGSL', 100 / 8.85, 'OUR-TAXI2009', 'PDF p.16, paragraph 4.12; PDF p.17, Table 5', 'Km travel per litre fuel 8.85', 'yes', f'It is the figure the national regulator set for a sedan taxi on Jamaican roads at low speed, converted with the {EC}.', 2009)
fl('Taxi', 'TRTAXGSL', 9, 'IDB-EMOB2020', F49, 'Motor cars 9 L/100 Km', 'no', 'A private car figure; a national figure for taxis exists.')
for t in ('TRMBSDSL', 'TRMBSGSL'):
    fl('Minibus', t, 19, 'IDB-EMOB2020', F49, 'Motor bus 19 L/100 Km', 'yes', f'It is the only figure for a bus in Jamaica printed by an official body, and its example vehicles (Toyota Coaster, Nissan Civilian) are minibuses; converted with the {EC}.')
fl('Bus public', 'TRBPUDSL', 19, 'IDB-EMOB2020', F49, 'Motor bus 19 L/100 Km', 'yes', f'It is the only figure for a bus in Jamaica printed by an official body, converted with the {EC}; it is low for a full-size city bus.')
fl('Heavy truck', 'TRYTKDSL', 19, 'IDB-EMOB2020', F49, 'Motor truck 19 L/100 Km', 'yes', f'It is the figure for trucks in {FR}, converted with the {EC}.')
leg('Heavy truck', 'gasoline (no such technology in the model)', 'fuel per km', 2017, '', round(mj(19, 'GSL'), 4), MJK, 'IDB-EMOB2020', F49, 'Motor truck 19 L/100 Km', 'yes', f'It is the figure for trucks in {FR}, converted with the {EC}.')
fl('Heavy truck', 'TRYTKDSL', 19.2, 'NREL-73380', 'printed p.5, Table 2', 'MDV/HDV Fuel Economy 19.2 (L/100 km)', 'no', 'Medium and heavy vehicles with buses; the framework figure is for trucks alone and is the same after rounding.', 2016)
for t in ('TRYLFGSL', 'TRYLFDSL'):
    fl('Light truck', t, 9.0, 'NREL-73380', 'printed p.5, Table 2', 'LDV Fuel Economy 9.0 (L/100 km)', 'yes', f'The light vehicles of this study include vans and light trucks, so it is the official figure that covers the class; converted with the {EC}.', 2016)
    fl('Light truck', t, 19, 'IDB-EMOB2020', F49, 'Motor truck 19 L/100 Km', 'no', 'One figure for all trucks, too high for vans and pickups.')
fl('Motorcycle', 'TRMOTGSL', 9, 'IDB-EMOB2020', F49, 'Motorcycles 9 L/100 Km', 'no', 'It repeats the motor car figure, which a motorcycle cannot use.')
leg('Motorcycle', 'TRMOTGSL gasoline', 'fuel per km', 2021, e['TRMOTGSL'], '', MJK, '', '', '', 'no', 'The only printed figure repeats the car figure; the model value stays in the bottom-up estimate, flagged, and the regional table serves the class.', NS)

# ---- fuel split of the class
T1, SU = 'printed p.4, Table 1', 'share of the class'
TT = {'Automobiles': ('TRAUTGSL', 'TRAUTDSL'), 'Pick up and jeep': ('TRSUVGSL', 'TRSUVDSL'), 'Light truck': ('TRYLFGSL', 'TRYLFDSL'), 'Heavy truck': ('', 'TRYTKDSL'), 'Minibus': ('TRMBSGSL', 'TRMBSDSL')}
for c, (gt, dt) in TT.items():
    ld = c in ('Automobiles', 'Pick up and jeep', 'Light truck')
    g, d = (.91, .09) if ld else (.09, .90)
    for nm, t, v in (('gasoline', gt, g), ('diesel', dt, d)):
        leg(c, (t + ' ' + nm).strip(), 'fuel split', 2017, round(sh.get(t, 0), 4), v, SU, 'NREL-73380', T1,
            f"{'LDV' if ld else 'MDV/HDV'}: Gasoline {round(g * 100)}%, Diesel {round(d * 100)}%", 'yes',
            'It is the only public split by fuel for this vehicle group in Jamaica, from the customs records of 2016 and 2017.')
leg('Taxi', 'TRTAXGSL gasoline', 'fuel split', 2009, 1, 1, SU, 'OUR-TAXI2009', 'PDF p.16, paragraph 4.12', '2003 Toyota Corolla has a fuel efficiency of 25 miles per US gallon', 'yes', 'The regulator builds the fare on a gasoline sedan.')
leg('Motorcycle', 'TRMOTGSL gasoline', 'fuel split', 2021, 1, '', SU, '', '', '', 'no', 'No page prints it; the model holds gasoline only, and the bottom-up estimate does the same.', NS)
leg('Bus public', 'TRBPUDSL diesel', 'fuel split', 2017, 1, 1, SU, 'NREL-73381', 'printed p.1', 'switching from a diesel bus to a BEB', 'yes', 'The study of the bus company fleet describes its buses as diesel.')
leg('all vehicles', 'gasoline', 'fuel split', 2020, '', .82, 'share of registered vehicles', 'ECLAC-117', 'printed p.19', 'Gasoline vehicles accounted for some 82% with the remainder being diesel', 'no', 'One share for the whole fleet with no split by class; kept as a check on the shares chosen by class.')

# ---- occupancy and load
O = 'persons per vehicle'
OC = 'occupancy or load'
leg('Taxi', ALL, OC, 2009, m['Taxi'][2], OCCTAXI, O, 'OUR-TAXI2009', 'PDF p.14 to p.17, Table 5', 'Number of seats 4; load factor 1; km operated per day 200; km travelled per day 230', 'yes', 'The regulator counts four passengers on 200 of the 230 km a day, so the average over the distance that burns fuel is 4 x 200 / 230.')
leg('Taxi', ALL, OC, 2009, m['Taxi'][2], 4, O, 'OUR-TAXI2009', 'PDF p.14, paragraphs 4.4 and 4.5', 'four; load factor 100%', 'no', 'Holds on the distance with passengers only.')
leg('Bus public', ALL, OC, 2021, m['Bus public'][2], round(.37 * SEATS, 1), O, 'PBE-2022', 'PDF p.265; seats per bus from AGD-JUTC2020 p.30', 'load factor of 35% (2021/22: 37%); Average Actual Seats 19,504; buses dispatched 368 (2018/19)', 'yes', 'It is the load factor of the bus company in the base year times its seats per bus (53.0), both printed by national offices.')
for y, v, s1, p1, t in ((2022, 54, 'PBE-2023', 'PDF p.263', '69% (2022/23: 54%)'), (2023, 56, 'PBE-2024', 'PDF p.243', '60% (2023/24: 56%)')):
    leg('Bus public', ALL, OC, y, '', round(v / 100 * SEATS, 1), O, s1, p1 + '; seats per bus from AGD-JUTC2020 p.30', t, 'no', 'Later year of the same series, shown because the pandemic held 2021/22 down.')
leg('Bus public', ALL, OC, 2018, m['Bus public'][2], round(.60 * SEATS, 1), O, 'AGD-JUTC2020', 'p.34, Table 8; p.30', 'Actual 60 (2018/19)', 'no', 'Year before the pandemic, not the base year.')
for c in ('Automobiles', 'Motorcycle', 'Pick up and jeep', 'Minibus'):
    leg(c, ALL, OC, 2021, m[c][2], '', O, '', '', '', 'no', 'No national or international official page read prints it for Jamaica; the regional table serves the class.', NS)
for c in ('Heavy truck', 'Light truck'):
    leg(c, ALL, OC, 2021, m[c][2], '', 'tonnes per vehicle', '', '', '', 'no', 'No national or international official page read prints it for Jamaica; the regional table serves the class.', NS)
w('transport_legs.csv', ['model', 'vehicle_class', 'technology_or_fuel', 'leg', 'year', 'model_value', 'candidate_value', 'unit', 'source_class', 'source_id', 'page_or_table', 'value_as_printed', 'chosen', 'choice_reason', 'assumption_sentence'], L)

# ---- bottom-up road fuel with the chosen legs
g9, d9, g19, d19, tx = mj(9, 'GSL'), mj(9, 'DSL'), mj(19, 'GSL'), mj(19, 'DSL'), mj(100 / 8.85, 'GSL')
LDV = [('GSL', .91, g9), ('DSL', .09, d9)]
HDV = [('GSL', .09, g19), ('DSL', .90, d19)]
BU, det = {}, []
for y in BUS:
    rows = [('Automobiles', auto, 20000, LDV, ''), ('Pick up and jeep', suv, 20000, LDV, ''), ('Light truck', light, m['Light truck'][1], LDV, 'km'),
            ('Heavy truck', heavy, m['Heavy truck'][1], HDV, 'km'), ('Minibus', MINI, m['Minibus'][1], HDV, 'km'), ('Bus public', BUS[y], KMBUS, [('DSL', 1, d19)], ''),
            ('Taxi', TAXI, 69000, [('GSL', 1, tx)], ''), ('Motorcycle', MC, m['Motorcycle'][1], [('GSL', 1, e['TRMOTGSL'])], 'km, fuel per km, fuel split')]
    t = {'GSL': 0, 'DSL': 0}
    for c, n, k, fs, flag in rows:
        for f, s, x in fs:
            pj = n * k * s * x / 1e9
            t[f] += pj
            mp = ml[(ml.year == y) & (ml.basis == 'compiled') & (ml.cls.map(NAME) == c) & ml.tech.str.endswith(f)].pj.sum()
            det.append(dict(year=y, vehicle_class=c, fuel={'GSL': 'gasoline', 'DSL': 'diesel'}[f], fleet=n, km_a_year=k, fuel_split=s, mj_per_km=round(x, 4), pj_chosen_legs=round(pj, 3), pj_model_legs=round(mp, 3), legs_kept_at_model_value=flag))
    BU[y] = t
w('transport_bottom_up_by_class.csv', list(det[0]), det)
NEB = {'GSL': {2021: 3872.0, 2022: 4419.0, 2023: 4469.0, 2024: 4111.8}, 'DSL': {2021: 2234.6, 2022: 2285.0, 2023: 2536.4, 2024: 1849.3}}
BIO, FAC = {2024: 253.2}, 0.006
JE = {'GSL': {2021: 20.866543, 2022: 22.576072, 2023: 23.629732, 2024: 24.08268}, 'DSL': {2021: 9.325291, 2022: 10.088478, 2023: 10.558755, 2024: 10.762739}}
NOTE = 'fleets held at their source year (registry 2018, licences 2017) except public buses; km and fuel per km held at their source year; model values kept for the km of motorcycle, minibus, heavy truck and light truck and for the fuel per km of motorcycle'
R = []
for f, nm in (('GSL', 'gasoline'), ('DSL', 'diesel')):
    for y in BUS:
        mod, ch = ml[(ml.year == y) & (ml.basis == 'compiled') & ml.tech.str.endswith(f)].pj.sum(), BU[y][f]
        labs = [(nm, NEB[f][y])] + ([('gasoline plus the liquid biofuels of the road row', NEB[f][y] + BIO[y])] if f == 'GSL' and y in BIO else [])
        for lab, k in labs:
            q = k * FAC
            R.append(dict(fuel=lab, year=y, pj_model_legs=round(mod, 3), pj_chosen_legs=round(ch, 3), balance_kboe=f'{k:,.1f}', balance_factor_gj_per_boe=6.0, pj_balance=round(q, 3), balance_source_id=f'NEB{y}',
                          diff_model_pj=round(mod - q, 3), diff_model_percent=round((mod / q - 1) * 100, 1), diff_chosen_pj=round(ch - q, 3), diff_chosen_percent=round((ch / q - 1) * 100, 1), pj_jam_energy_row=round(JE[f][y], 3), note=NOTE))
w('transport_bottom_up.csv', list(R[0]), R)
pd.set_option('display.width', 250)
print(pd.DataFrame(R).drop(columns=['note', 'balance_source_id', 'balance_factor_gj_per_boe']).to_string())
print(pd.DataFrame(det).query('year==2021').to_string())
print(dict(auto=auto, suv=suv, heavy=heavy, light=light, taxi=TAXI, mini=MINI, kmbus=KMBUS, occtaxi=OCCTAXI, occbus=round(.37 * SEATS, 1), seats=round(SEATS, 2)))
gs = (auto + suv + light) * .91 + (heavy + MINI) * .09 + TAXI + MC
print('gasoline share of registered vehicles with the chosen splits', round(gs / (CARS + TRK + MC + MINI), 3), 'rows', len(L))
