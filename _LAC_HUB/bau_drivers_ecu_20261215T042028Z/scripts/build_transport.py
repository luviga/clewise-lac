"""Write transport_legs.csv, transport_bottom_up.csv and transport_class_check.csv.
Inputs: fleet_registered.csv (fleet.py), balance_road.csv (balance.py), values read from the documents in sources.csv.
Usage: python -I build_transport.py <job folder> <ECU_Energy folder>. No leg is adjusted to the balance."""
import sys, os, csv, pandas as pd, warnings
warnings.filterwarnings('ignore')
J, M = sys.argv[1], sys.argv[2]
NAT, INT, NS, NY = 'national official', 'international official', 'no source', 'not yet sourced'
GJ_BEP = 3.6 / 0.6196
GAL = {'diesel': 1.0015 / 42 * GJ_BEP, 'gasoline': 0.8934 / 42 * GJ_BEP}  # GJ per US gallon
PJ = lambda kbep: kbep * GJ_BEP / 1000


def save(name, rows):
    with open(os.path.join(J, name), 'w', newline='', encoding='utf-8') as g:
        w = csv.DictWriter(g, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


fl = pd.read_csv(os.path.join(J, 'fleet_registered.csv'))
fl = fl[~fl.vehicle_class.str.startswith('total')]
EN = {'autobus': 'Bus (autobus)', 'automovil': 'Automobile (automovil)', 'suv': 'SUV', 'camioneta': 'Pickup (camioneta)',
      'motocicleta': 'Motorcycle (motocicleta)', 'furgoneta': 'Van (furgoneta)', 'camion': 'Truck (camion)',
      'trailer': 'Tractor trailer (trailer)', 'tanquero': 'Tanker (tanquero)', 'volqueta': 'Dump truck (volqueta)',
      'otra clase': 'Other class (otra clase)'}
SID = {2021: 'ECU-T21', 2022: 'ECU-T22', 2023: 'ECU-T23', 2024: 'ECU-T24', 2025: 'ECU-T25'}
LC = ['model', 'class_of_vehicle', 'technology_or_fuel', 'leg', 'year', 'model_value', 'candidate_value', 'unit', 'class', 'source_id',
      'page_or_table', 'value_as_printed', 'chosen', 'choice_reason', 'assumption_sentence', 'definition']
L = []


def leg(c, f, l, y, v, u, cls, sid, page, pr, ch, why, df):
    L.append(dict(zip(LC, ['ECU_Energy', c, f, l, y, 'none: the model has no vehicle classes', v, u, cls, sid, page, pr, ch, why, '', df])))


HIRE = ', rental service'
# fleet
WF = 'The national registry is the only count by class and fuel, published every year in the same table.'
DF = ('vehicles registered in the year (matriculated); vehicles that did not renew the registration are left out, so it is neither the stock '
      'ever registered nor a traffic count; the rows by fuel give the fuel split of the class')
for r in fl.itertuples():
    leg(EN[r.vehicle_class], r.fuel, 'fleet', r.year, r.total, 'vehicles', NAT, SID[r.year], f'sheet {r.sheet}, row {r.row}, Total', r.total, 'yes', WF, DF)
    if r.vehicle_class in ('automovil', 'furgoneta', 'camion', 'trailer', 'tanquero') and r.rental:
        leg(EN[r.vehicle_class] + HIRE, r.fuel, 'fleet', r.year, r.rental, 'vehicles', NAT, SID[r.year], f'sheet {r.sheet}, row {r.row}, Alquiler', r.rental, 'yes', WF, DF + '; service Alquiler (vehicles for hire), already inside the total of the class')

# km and fuel per km from the fare study of one canton
CAY = 'fare study of the canton Cayambe, survey of operators, 2024, held for all years'
U, E = 'km per vehicle a year', 'MJ per km'
leg(EN['autobus'], 'all', 'km a year', 2024, 55490, U, NAT, 'ECU-L01', 'PDF p.53, Tabla 22', '55.490', 'yes', 'It is the only official document read that prints the km a bus runs in a year.', CAY + '; buses inside the canton, intercity buses are not covered')
leg(EN['automovil'] + HIRE, 'all', 'km a year', 2024, 44001.36, U, NAT, 'ECU-L01', 'PDF p.105, Tabla 43', '44.001,36', 'yes', 'It is the only official document read that prints the km a taxi runs in a year.', CAY + '; taxis')
leg(EN['furgoneta'] + HIRE, 'all', 'km a year', 2024, 21966.48, U, NAT, 'ECU-L01', 'PDF p.127', '21.966,48', 'yes', 'It is the only official document read that prints the km a van for hire runs in a year.', CAY + '; school and institutional vans')
KM = {'bus': 55490, 'taxi': 44001.36, 'van': 21966.48}
MJ = {'bus': GAL['diesel'] * 1000 * (30 * 28 * 12) / 55490, 'taxi': GAL['gasoline'] * 1000 / 35, 'van': GAL['diesel'] * 1000 / 35}
leg(EN['autobus'], 'diesel', 'fuel per km', 2024, round(MJ['bus'], 3), E, NAT, 'ECU-L01', 'PDF p.52, Tabla 20, and p.53, Tabla 22', '30 gl; 28; 12; 55.490', 'yes', 'It follows from the fuel and the km printed for the same buses in the same study.', CAY + '; 30 gallons a day, 28 days a month, 12 months over 55,490 km = 5.50 km per gallon')
leg(EN['automovil'] + HIRE, 'gasoline', 'fuel per km', 2024, round(MJ['taxi'], 3), E, NAT, 'ECU-L01', 'PDF p.107, Tabla 46', '35', 'yes', 'It is the only official document read that prints the fuel use of automobiles on the road.', CAY + '; 35 km per gallon')
leg(EN['furgoneta'] + HIRE, 'diesel', 'fuel per km', 2024, round(MJ['van'], 3), E, NAT, 'ECU-L01', 'PDF p.129', '35', 'yes', 'It is the only official document read that prints the fuel use of vans on the road.', CAY + '; 35 km per gallon, with the diesel price in the same table')
leg(EN['automovil'] + ', private', 'gasoline', 'fuel per km', 2024, round(MJ['taxi'], 3), E, NAT, 'ECU-L01', 'PDF p.107, Tabla 46', '35', 'yes', 'Taxis and private cars are one registry class with one fuel, and the value is from the road in Ecuador.', CAY + '; taxi value used for the same class of car')
leg(EN['automovil'] + ', private', 'gasoline', 'fuel per km', 2017, round(8.1 / 100 / 3.785412 * GAL['gasoline'] * 1000, 3), E, INT, 'ECU-L04', 'PDF p.17, Table 1, Peru', '8.1', 'no', 'Not chosen: it is a laboratory test of new cars in Peru, not of the cars on the road in Ecuador.', 'litres of gasoline equivalent per 100 km, new light vehicles sold in 2017, converted with the balance factor for gasoline')

# freight km from the national survey
DM = 'km a month declared by freight operators, routes longer than 100 km, vehicles above 3.5 t, times 12; '
for c in ('camion', 'trailer', 'tanquero'):
    n_ = EN[c] + HIRE
    leg(n_, 'all', 'km a year', 2022, 6640 * 12, U, NAT, 'ECU-L02', 'PDF p.24, Tabla 3, Promedio', '6640', 'yes', 'It is a survey of 165 operators by the national transit agency, sized to represent the sector.', DM + 'mean of the four route lengths')
    for a, b in (('100-200 km', 4755), ('200-300 km', 5505), ('300-400 km', 7254), ('over 400 km', 9045)):
        leg(n_, 'all', 'km a year', 2022, b * 12, U, NAT, 'ECU-L02', f'PDF p.24, Tabla 3, {a}', b, 'no', 'Not chosen: it covers one route length only, and the registry does not split trucks by route.', DM + f'routes of {a}')
    leg(n_, 'all', 'km a year', 2014, 125000, U, INT, 'ECU-L03', 'PDF p.160', '125 mil km', 'no', 'Not chosen: it is the mean of trucks in Brazil, and a national survey exists.', 'mean km a year of trucks in Brazil, report of 2014')

# legs without a value
DOC = 'the INER report of 2014 on fuel use by mode, in manual_downloads.csv, is the official document that would settle it'
WN = 'No value is set until the official document is read; the regional table serves meanwhile.'
for c in ('automovil', 'suv', 'camioneta', 'motocicleta', 'furgoneta', 'camion', 'trailer', 'tanquero', 'volqueta'):
    priv = ', private' if c in ('automovil', 'furgoneta', 'camion', 'trailer', 'tanquero') else ''
    leg(EN[c] + priv, 'all', 'km a year', '', '', U, NY, '', '', '', 'no', WN, DOC + ('; the freight survey covers routes over 100 km only' if c == 'volqueta' else ''))
for c in ('suv', 'camioneta', 'motocicleta', 'camion', 'trailer', 'tanquero', 'volqueta'):
    leg(EN[c], 'all', 'fuel per km', '', '', E, NY, '', '', '', 'no', WN, DOC)
leg(EN['furgoneta'] + ', private', 'gasoline', 'fuel per km', '', '', E, NY, '', '', '', 'no', WN, DOC)
for l, u in (('km a year', U), ('fuel per km', E)):
    leg(EN['otra clase'], 'all', l, '', '', u, NS, '', '', '', 'no', 'The class mixes special vehicles, so its fuel stays in the reported difference.', 'special vehicles')

# occupancy and load: only capacities are printed
for c, t, n_, r in (('autobus', 1360990, 29683, 5), ('automovil', 4157635, 831342, 6), ('furgoneta', 696421, 63037, 7), ('motocicleta', 1891704, 1027569, 8), ('suv', 3495951, 661733, 9)):
    leg(EN[c], 'all', 'occupancy or load', 2025, round(t / n_, 2), 'seats per vehicle', NAT, 'ECU-T25', f'sheet 12, row {r}', f'{t}; {n_}', 'no', 'Not chosen: it is the capacity of the vehicle, not the persons on board.', 'registered passenger capacity divided by vehicles')
for c, t, n_, r in (('camioneta', '583459.77', 511620, 5), ('camion', '808265.94', 141383, 6), ('tanquero', '38745.41', 3302, 7), ('trailer', '508567.04', 18650, 8), ('volqueta', '238855.46', 14502, 9)):
    leg(EN[c], 'all', 'occupancy or load', 2025, round(float(t) / n_, 2), 'tonnes of capacity per vehicle', NAT, 'ECU-T25', f'sheet 14, row {r}', f'{t}; {n_}', 'no', 'Not chosen: it is the capacity of the vehicle, not the load carried.', 'registered load capacity divided by vehicles')
for c in EN:
    leg(EN[c], 'all', 'occupancy or load', '', '', 'persons or tonnes per vehicle', NS, '', '', '', 'no', 'Road fuel is fleet times km times fuel per km, so the estimate does not need it; the regional table serves if the model gains passenger-km and tonne-km.', 'mean persons or tonnes on board')
save('transport_legs.csv', L)

# ------------------------------------------------------------------ bottom-up by fuel and year
bal = pd.read_csv(os.path.join(J, 'balance_road.csv')).set_index(['year', 'row'])
dem = pd.read_excel(os.path.join(M, 'A1_Outputs', 'A-O_Demand.xlsx'), sheet_name='Demand_Projection').set_index('Fuel/Tech')
dem.columns = [str(c) for c in dem.columns]
m = lambda row, y: float(dem.loc[row, str(y)])


def n(c, f, y, col='total'):
    return int(fl[(fl.vehicle_class == c) & (fl.fuel == f) & (fl.year == y)][col].sum())


B, C = [], []
FIG = {2022: (49045.5, 6.0, 8.4, 'ECU-B04'), 2023: (52995, 6.0, 8.0, 'ECU-B03'), 2024: (54626, 5.9, 8.1, 'ECU-B02'), 2025: (56408, 5.79, 8.56, 'ECU-B01')}
FC = {'gasoline': ('gasoline_kbep', 'E5TROGSL', 'E5TCAGSL', 'gasoline'), 'diesel': ('diesel_kbep', 'E5TRODSL', 'E5TCADSL', 'diesel'),
      'LPG': ('lpg_kbep', 'E5TROLPG', None, 'LPG'), 'electricity': ('electricity_kbep', 'E5TROELE', None, 'electric')}
NOTE = {'gasoline': 'taxis only: the other classes have no official km a year or fuel per km, so the difference is mostly coverage',
        'diesel': 'buses and vans for hire only: the other classes have no official km a year or fuel per km, so the difference is mostly coverage',
        'LPG': 'the registered LPG vehicles are too few to use this fuel, so most of it is used by vehicles registered with another fuel',
        'electricity': 'the balance includes trolleybus, metro, tram and cable car'}
for y in range(2021, 2026):
    bus, taxi, van = n('autobus', 'diesel', y), n('automovil', 'gasoline', y, 'rental'), n('furgoneta', 'diesel', y, 'rental')
    e = {'bus': bus * KM['bus'] * MJ['bus'] / 1e9, 'taxi': taxi * KM['taxi'] * MJ['taxi'] / 1e9, 'van': van * KM['van'] * MJ['van'] / 1e9}
    val, cov = {'diesel': e['bus'] + e['van'], 'gasoline': e['taxi']}, {'diesel': bus + van, 'gasoline': taxi}
    for f, (c, pr, fr, reg) in FC.items():
        tot = int(fl[(fl.fuel == reg) & (fl.year == y)].total.sum())
        bp, bf = PJ(bal.loc[(y, 'TERRESTRE PASAJEROS'), c]), PJ(bal.loc[(y, 'TERRESTRE CARGA'), c])
        b, mp, mf, v = bp + bf, m(pr, y), m(fr, y) if fr else 0.0, val.get(f)
        B.append({'fuel': f, 'year': y, 'pj_model_legs': 'not computable: no vehicle classes in the model',
                  'pj_model_passenger_row': round(mp, 3), 'pj_model_freight_row': round(mf, 3), 'pj_model_rows_total': round(mp + mf, 3),
                  'pj_chosen_legs_covered_classes': round(v, 3) if v else 'not computable', 'vehicles_covered': cov.get(f, 0), 'vehicles_registered': tot,
                  'vehicles_covered_pct': round(100 * cov.get(f, 0) / tot, 1),
                  'pj_balance_passenger': round(bp, 3), 'pj_balance_freight': round(bf, 3), 'pj_balance': round(b, 3),
                  'balance_factor': '5.8102 GJ per BEP', 'source_id': 'ECU-B01', 'page': f'PDF p.{int(bal.loc[(y, "TERRESTRE CARGA"), "pdf_page"])}',
                  'model_minus_balance_pj': round(mp + mf - b, 3), 'model_minus_balance_pct': round(100 * ((mp + mf) / b - 1), 1),
                  'chosen_minus_balance_pj': round(v - b, 3) if v else '', 'chosen_minus_balance_pct': round(100 * (v / b - 1), 1) if v else '',
                  'balance_left_gj_per_uncovered_vehicle': round((b - v) * 1e6 / (tot - cov[f]), 1) if v else '', 'note': NOTE[f]})
    if y in FIG:
        t, sb, st, sid = FIG[y]
        for name, sh, ev, nn, g, k in (('buses', sb, e['bus'], bus, GAL['diesel'], KM['bus']), ('taxis', st, e['taxi'], taxi, GAL['gasoline'], KM['taxi'])):
            b = PJ(t * sh / 100)
            C.append({'year': y, 'vehicle_class': name, 'vehicles': nn, 'pj_bottom_up': round(ev, 2), 'balance_transport_total_kbep': t, 'balance_share_pct': sh,
                      'pj_balance_class': round(b, 2), 'difference_pj': round(ev - b, 2), 'difference_pct': round(100 * (ev / b - 1), 1),
                      'bottom_up_gallons_per_vehicle': round(ev * 1e6 / g / nn), 'balance_gallons_per_vehicle': round(b * 1e6 / g / nn),
                      'km_implied_by_balance_at_chosen_fuel_per_km': round(k * b / ev), 'source_id': sid, 'page': 'PDF p.33, Figura 1.20'})
save('transport_bottom_up.csv', B)
save('transport_class_check.csv', C)
pd.set_option('display.width', 260)
pd.set_option('display.max_columns', 40)
print(pd.DataFrame(B).drop(columns=['pj_model_legs', 'balance_factor', 'source_id', 'page', 'note']).to_string())
print(pd.DataFrame(C).to_string())
