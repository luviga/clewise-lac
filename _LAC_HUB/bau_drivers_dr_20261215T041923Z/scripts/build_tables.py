"""Build every table of the DR job from values typed here as printed in the documents read,
and from the compiled model files (read only). Run from the job folder: python -I scripts/build_tables.py"""
import csv, os
import pandas as pd

M = '../../areas/DominicanRepublic/RD_ENERGY/'
B = M + 'B1_Output_Params/BAU/'
os.makedirs('work', exist_ok=True)
TEP = 41.868            # GJ per tep, see ASSUMPTION in sources and GAPS
YEARS = list(range(2018, 2025))


def w(name, head, rows):
    with open(name, 'w', newline='', encoding='utf-8') as h:
        c = csv.writer(h, lineterminator='\n'); c.writerow(head); c.writerows(rows)


def r(x, n=4):
    return round(x, n) if isinstance(x, float) else x


# ---------------------------------------------------------------- A1, model side
def piv(n, col='TECHNOLOGY'):
    d = pd.read_csv(B + n + '.csv')
    return d


iar, low, oar, rc, dem = (piv(n) for n in ('InputActivityRatio', 'TotalTechnologyAnnualActivityLowerLimit',
                                          'OutputActivityRatio', 'ResidualCapacity', 'SpecifiedAnnualDemand'))
g = lambda d, y, **k: d[(d.YEAR == y) & pd.concat([d[c] == v for c, v in k.items()], axis=1).all(axis=1)].Value.sum()
x = pd.read_excel(M + 'A1_Outputs/A-O_Demand.xlsx', sheet_name='Demand_Projection')
xs = pd.read_excel(M + 'A1_Outputs/A-O_AR_Model_Base_Year.xlsx', sheet_name='Transport')
sheet = {}
for _, q in xs.iterrows():
    sheet[q['Tech']] = q['Value.Fuel.I.1']

CL = {  # share row: (name, demand, class fuel, tech prefix)
    'Techs_Auto': ('Automobiles', 'E6TDPASPRI', 'TRAUT'), 'Techs_Motos': ('Motorcycle', 'E6TDPASPRI', 'TRMOT'),
    'Techs_SUV': ('Jeep', 'E6TDPASPRI', 'TRSUV'), 'Techs_Taxi': ('Taxi (conchos)', 'E6TDPASPRI', 'TRTAX'),
    'Techs_Buses_Pub': ('Bus public', 'E6TDPASPUB', 'TRBPU'), 'Techs_Buses_Micro': ('Minibus (guagua)', 'E6TDPASPUB', 'TRMBS'),
    'Techs_Buses_Tur': ('Bus tourism', 'E6TDPASTUR', 'TRBTUR'), 'Techs_He_Freight': ('Heavy truck', 'E6TDFREHEA', 'TRYTK'),
    'Techs_Li_Freight': ('Light truck', 'E6TDFRELIG', 'TRYLF')}
PLACE = {'Techs_Telef': 'Aerial Tramway', 'Techs_Trains': 'Rail', 'Techs_Bus_Efi': 'Bus diesel eficiente',
         'Techs_Trains_Freight': 'Rail Freight'}
leg = {}
share = {}
for _, q in x.iterrows():
    if q['Demand/Share'] == 'Share':
        t = q['Fuel/Tech']; share[t] = q[2018]
        if isinstance(q['Ref.Cap.BY'], (int, float)):
            leg[t] = (float(q['Ref.Cap.BY']), float(q['Ref.OAR.BY']), float(q['Ref.km.BY']))
wbdem = {q['Fuel/Tech']: q[2018] for _, q in x.iterrows() if str(q['Fuel/Tech']).startswith('E6')}

ident = []
for d in ('E6TDPASPRI', 'E6TDPASPUB', 'E6TDPASTUR', 'E6TDFREHEA', 'E6TDFRELIG'):
    ts = [t for t in leg if (t in CL and CL[t][1] == d) or (d == 'E6TDPASPUB' and t in ('Techs_Telef', 'Techs_Trains', 'Techs_Bus_Efi'))]
    s = sum(a * b * c / 1e9 for a, b, c in (leg[t] for t in ts))
    sh = sum(share[t] for t in ts)
    ident.append([d, r(wbdem[d], 6), r(s, 6), r(s - wbdem[d], 6), r(g(dem, 2018, FUEL=d), 6), r(sh, 6)])
w('work/identity_demand.csv', ['demand', 'workbook_2018', 'sum_fleet_x_occupancy_x_km', 'difference', 'compiled_2018',
                               'sum_of_share_column'], ident)

FU = {'DSL': 'diesel', 'GSL': 'gasoline', 'LPG': 'LPG', 'NGS': 'natural gas', 'ELE': 'electricity'}
inv, fuel_comp, fuel_legs = [], {}, {}
for t, (nm, d, pre) in CL.items():
    fl, oc, km = leg[t]
    techs = sorted(z for z in iar.TECHNOLOGY.unique() if z.startswith(pre) and not (pre == 'TRBPU' and 'TUR' in z))
    act = {z: g(low, 2018, TECHNOLOGY=z) for z in techs}
    cap = {z: g(rc, 2018, TECHNOLOGY=z) for z in techs}
    tot = sum(cap.values())
    for z in techs:
        f = z[len(pre):]
        ir = [iar[(iar.TECHNOLOGY == z) & (iar.YEAR == y)].Value.sum() for y in (2018, 2030, 2050)]
        inv.append([nm, int(fl), oc, int(km), 2018, z, FU.get(f, f), *map(r, ir), r(float(sheet.get(z, float('nan')))),
                    r(act[z]), r(cap[z]), r(cap[z] / tot), r(act[z] / (fl * km / 1e9))])
        if f in FU:
            for y in range(2018, 2051):
                fuel_comp[f, y] = fuel_comp.get((f, y), 0) + g(low, y, TECHNOLOGY=z) * g(iar, y, TECHNOLOGY=z)
            fuel_legs[f] = fuel_legs.get(f, 0) + fl * km / 1e9 * cap[z] / tot * ir[0]
w('work/inventory_a1.csv', ['class', 'fleet', 'occupancy_or_load', 'km_a_year', 'base_year', 'technology', 'fuel', 'MJ_per_km_2018',
                            'MJ_per_km_2030', 'MJ_per_km_2050', 'sheet_Transport_MJ_per_km', 'activity_floor_2018_Gvkm',
                            'residual_capacity_2018_Gvkm', 'share_of_class_by_capacity', 'activity_floor_over_fleet_x_km'], inv)
w('work/road_fuel_compiled.csv', ['fuel', 'year', 'PJ_at_activity_floors'],
  [[FU[f], y, r(v)] for (f, y), v in sorted(fuel_comp.items())])
gx = pd.read_excel(M + 'A2_Extra_Inputs/A-Xtra_Projections.xlsx', sheet_name='Projections')
gx.round(6).to_csv('work/model_growth_inputs.csv', index=False, lineterminator='\n')

# ---------------------------------------------------------------- A2, values as printed
DGII = {  # Cuadro 2.2.1, PDF p.5 of each bulletin
    2018: (909420, 101149, 449918, 431109, 2398511, 20746, 23013), 2019: (956994, 107147, 487157, 446833, 2573494, 21213, 23680),
    2020: (994301, 111891, 516912, 458762, 2695457, 21690, 24204), 2021: (1045414, 117803, 569102, 477365, 2874590, 22528, 25294),
    2022: (1085675, 123344, 621291, 497352, 3063704, 23920, 26394), 2023: (1121695, 130634, 678031, 521067, 3280646, 25534, 27567),
    2024: (1157870, 139043, 736171, 548382, 3531967, 26980, 28324), 2025: (1188583, 147479, 797851, 575928, 3846694, 28402, 29140)}
K = ('auto', 'bus', 'jeep', 'cargo', 'moto', 'dump', 'mach')
MODFLEET = {'auto': 881250, 'bus': None, 'jeep': 449918, 'cargo': 454019, 'moto': 2398511, 'dump': None, 'mach': 23013}
# BNEU Tomo V, Cuadro 2.1 (PDF p.11), vehicles by engine fuel 2018
BF = {'auto': dict(GSL=642392, DSL=43189, LPG=207765, NGS=15996, ELE=77), 'jeep': dict(GSL=308364, DSL=53910, LPG=86962, NGS=682),
      'bus': dict(GSL=45684, DSL=42315, LPG=13150), 'light': dict(GSL=99919, DSL=229648, LPG=67349),
      'truck': dict(GSL=367, DSL=33550, LPG=276), 'moto': dict(GSL=2398511), 'machdump': dict(GSL=2096, DSL=41663)}
# Cuadro 2.4 (PDF p.13): l per 100 km, m3 per 100 km, kWh per 100 km
BC = {'auto': dict(GSL=9.5, DSL=7.5, LPG=12.3, NGS=9.1, ELE=17.4), 'jeep': dict(GSL=10.0, DSL=9.0, LPG=13.0, NGS=10.0),
      'bus': dict(GSL=14.0, DSL=23.0, LPG=14.0), 'light': dict(GSL=16.0, DSL=13.0, LPG=16.1),
      'truck': dict(GSL=15.0, DSL=24.0, LPG=16.1), 'moto': dict(GSL=2.5), 'machdump': dict(GSL=18.0, DSL=22.0)}
# Cuadro 2.5 (PDF p.13): km a year
BK = {'auto': dict(GSL=9079, DSL=12986, LPG=16590, NGS=13893, ELE=9000), 'jeep': dict(GSL=9551, DSL=15000, LPG=13517, NGS=10433),
      'bus': dict(GSL=19102, DSL=19748, LPG=30721), 'light': dict(GSL=13372, DSL=20000, LPG=24577),
      'truck': dict(GSL=14327, DSL=18000, LPG=25191), 'moto': dict(GSL=2865), 'machdump': dict(GSL=14327, DSL=14500)}
# implied energy content: ktep / volume, from Cuadros 2.6 to 2.9 (PDF p.14 to 16), automobiles row
TV = {'GSL': 432.6e3 / (642392 * 9085 * .095 / 1e3), 'DSL': 36.8e3 / (43189 * 12986 * .075 / 1e3),
      'LPG': 248.1e3 / (207765 * 16590 * .123 / 1e3), 'NGS': 16.8e3 / (15996 * 13893 * .091 / 1e3)}   # tep per m3 (NGS: per thousand m3)
MJ = {f: v * TEP for f, v in TV.items()}                                                              # MJ per litre or per m3
MJ['ELE'] = 3.6
w('work/energy_content.csv', ['fuel', 'tep_per_m3_implied', 'MJ_per_litre_or_m3'],
  [[FU[f], r(TV.get(f, float('nan'))), r(MJ[f])] for f in MJ])
mjkm = lambda c, f: BC[c][f] / 100 * MJ[f]
KM = {'auto': 7500, 'jeep': 7500, 'taxi': 45000, 'bus': 44000, 'light': 9000, 'truck': 9000, 'dump': 9000, 'moto': 10500}
TAXI = 16000


def chosen(y):
    v = dict(zip(K, DGII[y]))
    fleet = {'auto': v['auto'] - TAXI, 'taxi': TAXI, 'jeep': v['jeep'], 'moto': v['moto'], 'bus': v['bus'],
             'light': v['cargo'] * 396916 / 431109, 'truck': v['cargo'] * 34193 / 431109, 'dump': v['dump']}
    tx = {'GSL': cap_taxi['GSL'], 'LPG': cap_taxi['LPG']}
    out, byc = {}, {}
    for c, n in fleet.items():
        if c == 'taxi':
            sp, cc = tx, 'auto'
        else:
            cc = 'machdump' if c == 'dump' else c
            s = sum(BF[cc].values()); sp = {f: a / s for f, a in BF[cc].items()}
        for f, s in sp.items():
            pj = n * s * KM[c] * mjkm(cc, f) / 1e9
            out[f] = out.get(f, 0) + pj; byc[c, f] = pj
    return out, byc, fleet


ct = {z: g(rc, 2018, TECHNOLOGY=z) for z in ('TRTAXGSL', 'TRTAXLPG')}
cap_taxi = {z[5:]: v / sum(ct.values()) for z, v in ct.items()}

# BNEU Cuadros 2.6 to 2.9: road fuel 2018, ktep. UN energy balances: road, oil products and natural gas, TJ
BAL18 = {'GSL': 1063.5, 'DSL': 1005.8, 'LPG': 493.0, 'NGS': 17.4, 'ELE': 0.01}
PG = {'GSL': 'PDF p.14 Cuadro 2.6', 'DSL': 'PDF p.15 Cuadro 2.7', 'LPG': 'PDF p.15 Cuadro 2.8', 'NGS': 'PDF p.16 Cuadro 2.9',
      'ELE': 'PDF p.16 Cuadro 2.9 (electricity)'}
# (road oil products, transport n.e.s. oil products, road natural gas). The n.e.s. line starts in 2021 in the revised editions;
# road plus n.e.s. for 2021 (90,928 + 21,393) equals the 112,321 TJ the 2021 edition first printed as road.
UN = {2018: (101580, 0, 652, 'UNSD-EB2019', 'PDF p.43'), 2019: (106514, 0, 643, 'UNSD-EB2020', 'PDF p.43'),
      2020: (96042, 0, 743, 'UNSD-EB2021', 'PDF p.43'), 2021: (90928, 21393, 588, 'UNSD-EB2022', 'PDF p.43'),
      2022: (93196, 21175, 775, 'UNSD-EB2023', 'PDF p.43'), 2023: (94038, 21598, 991, 'UNSD-EB2023', 'PDF p.44')}
bu, byclass = [], []
d_ = lambda a, b: (r(a - b, 2), r(100 * (a - b) / b, 1)) if b else ('', '')
for y in YEARS:
    ch, byc, fleet = chosen(y)
    for (c, f), v in sorted(byc.items()):
        byclass.append([y, c, FU[f], r(v, 3)])
    for f in ('DSL', 'GSL', 'LPG', 'NGS', 'ELE'):
        m, c = fuel_comp[f, y], ch.get(f, 0.)
        if y == 2018:
            b = BAL18[f] * TEP / 1000
            bu.append([FU[f], y, r(m, 2), r(fuel_legs[f], 2), r(c, 2), r(b, 2 if f != 'ELE' else 4), f'{BAL18[f]} ktep x {TEP} GJ per tep',
                       'DR-BNEU-T5', PG[f], *(d_(m, b) if f != 'ELE' else ('', '')), *(d_(c, b) if f != 'ELE' else ('', '')), ''])
        else:
            bu.append([FU[f], y, r(m, 2), '', r(c, 2), '', '', '', '', '', '', '', '',
                       'balance by fuel not yet sourced: the report server of the CNE refuses scripted export (manual_downloads.csv)'])
    m = sum(fuel_comp[f, y] for f in ('DSL', 'GSL', 'LPG')); c = sum(ch[f] for f in ('DSL', 'GSL', 'LPG'))
    ml = sum(fuel_legs[f] for f in ('DSL', 'GSL', 'LPG')) if y == 2018 else ''
    if y in UN:
        o, ne, n, s, pp = UN[y]; o += ne
        bu.append(['oil products, all road', y, r(m, 2), r(ml, 2), r(c, 2), o / 1000, 'terajoules as printed, no conversion', s, pp, *d_(m, o / 1000), *d_(c, o / 1000),
                   f'international check; printed: Road {UN[y][0]:,}' + (f' plus Transport, n.e.s {ne:,}' if ne else '')])
        bu.append(['natural gas, road (UN)', y, r(fuel_comp['NGS', y], 2), r(fuel_legs['NGS'], 2) if y == 2018 else '', r(ch['NGS'], 2), n / 1000,
                   'terajoules as printed, no conversion', s, pp, *d_(fuel_comp['NGS', y], n / 1000), *d_(ch['NGS'], n / 1000), 'international check'])
    else:
        bu.append(['oil products, all road', y, r(m, 2), '', r(c, 2), '', '', '', '', '', '', '', '', 'no balance for this year was opened'])
w('transport_bottom_up.csv', ['fuel', 'year', 'PJ_model_compiled_activity', 'PJ_model_legs_2018_fleet_x_km', 'PJ_chosen_legs', 'PJ_balance', 'balance_factor',
                              'balance_source_id', 'page_or_table', 'diff_model_PJ', 'diff_model_pct', 'diff_chosen_PJ', 'diff_chosen_pct', 'note'], bu)
w('work/bottom_up_by_class.csv', ['year', 'class', 'fuel', 'PJ_chosen_legs'], byclass)

# ---------------------------------------------------------------- transport_legs.csv
L = []
NAT, INT, NO, NY = 'national official', 'international official', 'no source', 'not yet sourced'


def leg_row(cl, tech, lg, y, mv, cv, unit, sc, sid, pg, vp, ch, why, ass=''):
    L.append(['RD_ENERGY', cl, tech, lg, y, mv, cv, unit, sc, sid, pg, vp, ch, why, ass])


REG = 'The registry prints this class every January for the year before, so anyone can read the same count and next year\'s value comes from the same table.'
for y, v in DGII.items():
    sid, pg = f'DR-DGII-{y}', 'PDF p.5 Cuadro 2.2.1'
    a, b, j, c, m, dv, mp = v
    by = lambda k: k if y == 2018 else ''
    leg_row('Automobiles', 'all', 'fleet', y, by(881250), a, 'vehicles', NAT, sid, pg, f'{a:,} (Automóviles)', 'yes', REG + ' It contains the conchos, which are taken out as the taxi class.')
    leg_row('Motorcycle', 'all', 'fleet', y, by(2398511), m, 'vehicles', NAT, sid, pg, f'{m:,} (Motocicletas)', 'yes', REG)
    leg_row('Jeep', 'all', 'fleet', y, by(449918), j, 'vehicles', NAT, sid, pg, f'{j:,} (Jeep)', 'yes', REG)
    leg_row('Bus public + Minibus (guagua) + Bus tourism', 'all', 'fleet', y, by(101149), b, 'vehicles', NAT, sid, pg, f'{b:,} (Autobuses)', 'yes', REG + ' The three bus classes of the model add to this count in 2018.')
    leg_row('Light truck', 'all', 'fleet', y, by(454019), round(c * 396916 / 431109), 'vehicles', NAT, sid + ';DR-BNEU-T5', pg + '; PDF p.9 Figura 2.3', f'{c:,} (Carga); 396,916 (Cargas livianas) of 396,916 + 34,193 in 2018', 'yes',
            'The registry count of cargo vehicles every year, split with the only printed light and heavy split, which adds exactly to the registry count of 2018.')
    leg_row('Heavy truck', 'all', 'fleet', y, by(23013), round(c * 34193 / 431109), 'vehicles', NAT, sid + ';DR-BNEU-T5', pg + '; PDF p.9 Figura 2.3', f'{c:,} (Carga); 34,193 (Camiones) of 396,916 + 34,193 in 2018', 'yes',
            'Trucks are the heavy part of the registry cargo class; dump trucks are added from their own registry row.')
    leg_row('Heavy truck', 'dump trucks', 'fleet', y, '', dv, 'vehicles', NAT, sid, pg, f'{dv:,} (Volteo)', 'yes', 'Dump trucks carry freight and have their own registry row, so they are added to the trucks.')
    leg_row('Heavy truck', 'heavy machinery', 'fleet', y, by(23013), mp, 'vehicles', NAT, sid, pg, f'{mp:,} (Máquinas Pesadas)', 'no',
            'Not chosen: this row counts excavators and similar machines, which carry no freight; it equals the model\'s heavy truck fleet of 2018.')
leg_row('Heavy truck', 'all', 'fleet', 2018, 23013, 43759, 'vehicles', NAT, 'DR-BNEU-T5', 'PDF p.9 Figura 2.3', '43,759 (Maquinas pesadas + volteo)', 'no', 'Not chosen: it mixes dump trucks with machinery.')
leg_row('all except motorcycles', 'all', 'fleet', 2025, '', 1784234, 'vehicles', NAT, 'DR-PRES-MARBETE', 'web page, first paragraph', '1,784,234 propietarios de vehículos de motor renovaron a tiempo', 'no',
        'Not chosen: no split by class is printed; it shows that about 64 percent of the 2,794,177 registered vehicles other than motorcycles renewed on time, so the registry counts more vehicles than circulate.')
leg_row('Taxi (conchos)', 'all', 'fleet', 2018, 17630, TAXI, 'vehicles', NAT, 'DR-PMUS', 'PDF p.32 Tabla 6; p.39', '16 000 (Conchos, Carro, Sindicatos)', 'yes',
        'The only printed count of conchos; it covers Greater Santo Domingo, so it is a floor for the country and is held in every year.')
for nm, n in (('Bus public', 4960), ('Minibus (guagua)', 95059), ('Bus tourism', 1130)):
    leg_row(nm, 'all', 'fleet', 2018, n, '', 'vehicles', NO, '', '', '', 'no', 'The split of buses by service is not printed; only the total is used, and the split does not change road fuel because the three classes share km and fuel per km.',
            f'ASSUMPTION: {n:,} of the 101,149 buses registered in 2018 are of the type {nm.lower()}, because the registry has one bus class and the model needs three; check: the three types add to the 101,149 buses of the DGII bulletin of 2018, Cuadro 2.2.1.')
leg_row('Bus public', 'all', 'fleet', 2018, 4960, 160, 'vehicles', NAT, 'DR-PMUS', 'PDF p.32 Tabla 6', '160 (Buses, OMSA)', 'no', 'Not chosen: Greater Santo Domingo only, state operator only.')
leg_row('Minibus (guagua)', 'all', 'fleet', 2018, 95059, 3000, 'vehicles', NAT, 'DR-PMUS', 'PDF p.32 Tabla 6', '3 000 (Minibuses o Microbuses, Sindicatos)', 'no', 'Not chosen: Greater Santo Domingo only.')

NAME = {'auto': 'Automobiles', 'jeep': 'Jeep', 'bus': 'Bus public + Minibus (guagua) + Bus tourism', 'light': 'Light truck', 'truck': 'Heavy truck', 'moto': 'Motorcycle', 'machdump': 'Heavy truck (dump trucks and machinery)'}
KMW = 'INTRANT\'s km a day times 300 days is printed on one page, is repeated the same way each year and does not depend on the fuel balance it is meant to check.'
for c, cl, mv, km, vp in (('auto', 'Automobiles', 7500, 7500, '7500 (Automóvil privado, 25 km/día)'), ('jeep', 'Jeep', 7500, 7500, '7.500 (Automóviles y jeeps)'),
                          ('moto', 'Motorcycle', 10500, 10500, '10500 (Motocicletas, 35 km/día)'), ('taxi', 'Taxi (conchos)', 45000, 45000, '150 km/día (Conchos); 300 días efectivos'),
                          ('bus', 'Bus public', 44000, 44000, '44000 (Minibús y microbús 180, Autobús 110 km/día)'), ('bus', 'Minibus (guagua)', 44000, 44000, '44000 (Minibús y microbús 180, Autobús 110 km/día)'),
                          ('bus', 'Bus tourism', 44000, 44000, '44.000 (Autobuses)'), ('light', 'Light truck', 9000, 9000, '9000 (Carga, 30 km/día)'), ('truck', 'Heavy truck', 9000, 9000, '9000 (Carga, 30 km/día)')):
    leg_row(cl, 'all', 'km a year', 2020, mv, km, 'km per vehicle a year', NAT, 'DR-INTRANT-PENME', 'PDF p.78 Tabla 4' if c in ('jeep',) or cl == 'Bus tourism' else 'PDF p.161 Anexo 4', vp, 'yes',
            KMW + (' 150 km a day times 300 days gives 45,000.' if c == 'taxi' else ' One value covers light and heavy cargo.' if 'truck' in cl else ''))
for c in BK:
    for f, k in BK[c].items():
        leg_row(NAME[c], FU[f], 'km a year', 2018, '', k, 'km per vehicle a year', NAT, 'DR-BNEU-T5', 'PDF p.13 Cuadro 2.5', f'{k:,}', 'no',
                'Not chosen: the document says km is its closing variable, fitted so that fuel equals the 2018 balance, so it cannot check a balance and changes with every edition of it.')
for c, f, k in (('light', 'DSL', 18926), ('light', 'LPG', 19089), ('auto', 'GSL', 9085)):
    leg_row(NAME[c], FU[f], 'km a year', 2018, '', k, 'km per vehicle a year', NAT, 'DR-BNEU-T5', PG[f], f'{k:,}', 'no', 'Not chosen: the same document prints another value for this cell in Cuadro 2.5; this is the one its fuel result uses.')
for cl, k in (('Automobiles', 17636), ('Jeep', 13122), ('Bus public + Minibus (guagua) + Bus tourism', 9397), ('Motorcycle', 2841), ('Light truck + Heavy truck', 10446)):
    leg_row(cl, 'all', 'km a year', 2010, '', k, 'km per vehicle a year', INT, 'DR-CCAC-SLCP', 'PDF p.47 Cuadro S22', f'{k:,}', 'no', 'Not chosen: obtained by dividing fuel sold by a default fuel per km, so it is not a distance measured or estimated on its own.')
leg_row('Automobiles', 'municipal fleet', 'km a year', 2020, 7500, 9000, 'km per vehicle a year', NAT, 'DR-INTRANT-PENME', 'PDF p.93 Tabla 5', '9.000 km/año*vehículo', 'no', 'Not chosen: the municipal fleet of Santo Domingo only.')

FW = 'The only national table that prints fuel per km for every class and fuel of the fleet in use.'
MAP = {'auto': [('Automobiles', 'TRAUT'), ('Taxi (conchos)', 'TRTAX')], 'jeep': [('Jeep', 'TRSUV')], 'moto': [('Motorcycle', 'TRMOT')],
       'bus': [('Bus public', 'TRBPU'), ('Minibus (guagua)', 'TRMBS'), ('Bus tourism', 'TRBTUR')], 'light': [('Light truck', 'TRYLF')],
       'truck': [('Heavy truck', 'TRYTK')], 'machdump': [('Heavy truck, dump trucks', 'TRYTK')]}
UNIT = {'GSL': 'lt/100 km', 'DSL': 'lt/100 km', 'LPG': 'lt/100 km', 'NGS': 'm3/100 km', 'ELE': 'kwh/100 km'}
for c, lst in MAP.items():
    for f in BC[c]:
        for cl, pre in lst:
            if cl.startswith('Taxi') and f in ('DSL', 'NGS', 'ELE'): continue
            z = pre + f; mv = iar[(iar.TECHNOLOGY == z) & (iar.YEAR == 2018)].Value.sum()
            leg_row(cl, FU[f], 'fuel per km', 2018, r(float(mv)) if mv else '', r(mjkm(c, f)), 'MJ per km', NAT, 'DR-BNEU-T5', 'PDF p.13 Cuadro 2.4', f'{BC[c][f]} {UNIT[f]}', 'yes',
                    FW + f' Converted with {MJ[f]:.2f} MJ per {"kWh" if f == "ELE" else "m3" if f == "NGS" else "litre"}' + (', the energy content its own fuel tables imply.' if f != 'ELE' else '.')
                    + (' Conchos are automobiles in the registry.' if cl.startswith('Taxi') else ''))
for cl, v in (('Automobiles and Jeep', .080), ('Bus public + Minibus (guagua) + Bus tourism', .098), ('Light truck + Heavy truck', .285), ('Motorcycle', .027)):
    leg_row(cl, 'all', 'fuel per km', 2020, '', v, 'litres per km', NAT, 'DR-INTRANT-PENME', 'PDF p.78 Tabla 4', f'{v:.3f}'.replace('.', ','), 'no', 'Not chosen: the mean of maker data for three to five new models per class, with no split by fuel.')
for cl, v in (('Automobiles', 8.59), ('Jeep', 11.00)):
    leg_row(cl, 'all', 'fuel per km', 2015, '', v, 'litres gasoline equivalent per 100 km', NAT, 'DR-MEM-GFEI', 'PDF p.31 Tabla No. 12', f'{v:.2f}', 'no', 'Not chosen: vehicles newly registered in 2015 only, not the fleet in use.')

leg_row('Automobiles', 'all', 'occupancy', 2018, 1.5, 1.4, 'persons per vehicle', NAT, 'DR-PMUS', 'PDF p.54, first paragraph (section 2.11)', '1,4 (pasajeros por carro personal)', 'yes', 'The capital\'s mobility plan prints it for the personal car; it covers Greater Santo Domingo.')
leg_row('Jeep', 'all', 'occupancy', 2018, 1.6, 1.4, 'persons per vehicle', NAT, 'DR-PMUS', 'PDF p.54, first paragraph (section 2.11)', '1,4 (pasajeros por carro personal)', 'yes', 'Jeeps are personal cars in the plan, which prints one value for both.')
for cl, mv in (('Bus public', 14.3), ('Minibus (guagua)', 4.6365)):
    leg_row(cl, 'all', 'occupancy', 2018, mv, 20, 'persons per vehicle', NAT, 'DR-PMUS', 'PDF p.54, first paragraph (section 2.11)', '20 personas a la vez (buses/guagua)', 'yes', 'The plan prints one value for buses and guaguas together; it covers Greater Santo Domingo.')
leg_row('Minibus (guagua)', 'all', 'occupancy', 2018, 4.6365, '12 to 16; 30 to 36', 'seats per vehicle', NAT, 'DR-PMUS', 'PDF p.38', '12 a 16 pasajeros (microbuses); 30 a 36 pasajeros (minibuses)', 'no', 'Not chosen: capacity, not persons carried.')
leg_row('Taxi (conchos)', 'all', 'occupancy', 2018, .25, '4; up to 6', 'persons per vehicle', NAT, 'DR-PMUS', 'PDF p.39', 'capacidad máxima 4 personas; hasta 6 pasajeros', 'no', 'Not chosen: the legal capacity and an observed maximum, not a mean.')
R2 = 'No national or international document read prints it for the country; the regional table gives the value.'
for cl, lg, mv, u in (('Taxi (conchos)', 'occupancy', .25, 'persons per vehicle'), ('Motorcycle', 'occupancy', 1.1, 'persons per vehicle'), ('Bus tourism', 'occupancy', 14.3, 'persons per vehicle'),
                      ('Heavy truck', 'load', 11.16, 'tonnes per vehicle'), ('Light truck', 'load', 1.86, 'tonnes per vehicle')):
    leg_row(cl, 'all', lg, 2018, mv, '', u, NO, '', '', '', 'no', R2)

PT = {'auto': 909420, 'jeep': 449918, 'bus': 101149, 'light': 396916, 'truck': 34193, 'moto': 2398511, 'machdump': 43759}  # printed totals
TMAP = {'auto': [('Automobiles', 'TRAUT')], 'jeep': [('Jeep', 'TRSUV')], 'moto': [('Motorcycle', 'TRMOT')], 'light': [('Light truck', 'TRYLF')], 'truck': [('Heavy truck', 'TRYTK')],
        'machdump': [('Heavy truck, dump trucks', 'TRYTK')], 'bus': [('Bus public', 'TRBPU'), ('Minibus (guagua)', 'TRMBS'), ('Bus tourism', 'TRBTUR')]}
for c, lst in TMAP.items():
    s = sum(BF[c].values())
    for cl, pre in lst:
        tot = rc[(rc.YEAR == 2018) & rc.TECHNOLOGY.str.startswith(pre)].Value.sum()
        for f, n in BF[c].items():
            leg_row(cl, FU[f], 'fuel split', 2018, r(g(rc, 2018, TECHNOLOGY=pre + f) / tot), r(n / PT[c], 5), 'share of class vehicles', NAT, 'DR-BNEU-T5', 'PDF p.11 Cuadro 2.1', f'{n:,} of {PT[c]:,}', 'yes',
                    'The only printed count of vehicles by engine fuel; the registry has no fuel field, so the 2018 shares are held in later years.')
for f, v in cap_taxi.items():
    leg_row('Taxi (conchos)', FU[f], 'fuel split', 2018, r(v), '', 'share of class vehicles', NO, '', '', '', 'no', 'No document prints conchos by fuel; the model shares stay in the bottom-up estimate and are flagged.',
            f'ASSUMPTION: {100 * v:.1f} percent of conchos run on {FU[f]}, because drivers for hire use the cheapest road fuel; check: automobiles as a whole are 22.8 percent LPG in the ministry\'s 2018 count (BNEU Tomo V, Cuadro 2.2), so conchos are above the mean.')
for cl, n, g_, l_ in (('Automobiles', 51.5, 9.2, 39.1), ('Jeep', 35.6, 61.6, 2.3), ('Bus public + Minibus (guagua) + Bus tourism', 24.5, 67.0, 8.0), ('Light truck + Heavy truck', 35.0, 50.3, 14.3)):
    for f, v in (('gasoline', n), ('diesel', g_), ('LPG', l_)):
        leg_row(cl, f, 'fuel split', 2010, '', v, 'percent of class vehicles', INT, 'DR-CCAC-SLCP', 'PDF p.46 Tabla S20', f'{v}', 'no', 'Not chosen: older, and derived from fuel sold divided by default fuel per km.')
w('transport_legs.csv', ['model', 'vehicle_class', 'technology_or_fuel', 'leg', 'year', 'model_value', 'candidate_value', 'unit', 'class', 'source_id', 'page_or_table', 'value_as_printed', 'chosen', 'choice_reason', 'assumption_sentence'], L)

# ---------------------------------------------------------------- parameters.csv
PRM = []


def p(sec, par, y, c, lo, hi, u, cls, sid, pg, vp, de, ch, why, ass=''):
    PRM.append(['DR', sec, par, y, c, lo, hi, u, cls, sid, pg, vp, de, why, ass, ch])


GD = {2019: 4.901183, 2020: -7.644778, 2021: 13.66, 2022: 5.27, 2023: 2.16, 2024: 4.77, 2025: 2.35}
q = pd.read_excel('downloads/pib_origen_2018.xlsx', sheet_name='PIBK_Trim_Acum', header=None)
row = q.index[q[0] == 'Producto Interno Bruto'][1]
for i, y in enumerate(range(2019, 2026)):
    v = float(q.iat[row, 8 + 4 * i]); assert abs(v - GD[y]) < .006, (y, v)
    p('economy', 'real GDP growth, observed', y, r(v, 2), '', '', 'percent a year', NAT, 'DR-BCRD-PIB', f'sheet PIBK_Trim_Acum, row {row + 1}, column E-D {y}', repr(round(v, 6)),
      'growth of the chained volume index of GDP, reference 2018, January to December; 2023 to 2025 preliminary', 'yes', 'The central bank\'s own national accounts, one public file updated every quarter.')
for y, v, lo, hi, vp in ((2026, 4.5, '', '', '4.50'), (2027, 4.75, 4.5, 5.0, '4.75; text p.6: entre 4.5 % y 5.0 %, con un valor central de 4.75 %'), (2028, 5.0, '', '', '5.00'), (2029, 5.0, '', '', '5.00'), (2030, 5.0, '', '', '5.00')):
    p('economy', 'real GDP growth, official projection', y, v, lo, hi, 'percent a year', NAT, 'DR-MHE-PANORAMA-AGO2026', 'PDF p.9 table Panorama Macroeconómico 2026-2030' + ('; PDF p.6' if y == 2027 else ''), vp,
      'real GDP growth agreed by the finance ministry and the central bank, revised 25 August 2026', 'yes', 'The latest official path, agreed with the central bank and published three times a year in the same table.')
p('economy', 'real GDP growth, held after the official path', '2031-2050', 5.0, '', '', 'percent a year', NAT, 'DR-MHE-PANORAMA-AGO2026', 'PDF p.9, column 2030', '5.00', 'last official rate held, the rule set for growth', 'yes', 'The rule holds the last published rate; the last official year is 2030.')
for y, v in ((2026, 3.75), (2027, 5.0), (2028, 5.0), (2029, 5.0), (2030, 5.0)):
    p('economy', 'real GDP growth, official projection', y, v, '', '', 'percent a year', NAT, 'DR-MHE-MFMP2026', 'PDF p.46 Cuadro 5', f'{v:.2f}', 'same series, revision of 27 March 2026', 'no', 'Not chosen: replaced by the August 2026 revision of the same table.')
b = pd.read_excel('downloads/BCRD_pib_dolares_2018.xls', header=None)
for i in range(len(b)):
    s = str(b.iat[i, 0])[:4]
    if s.isdigit() and 2013 <= int(s) <= 2025 and isinstance(b.iat[i, 1], (int, float)) and b.iat[i, 1] > 5000:
        p('population', 'total population', int(s), r(float(b.iat[i, 1]) * 1000, 0), '', '', 'persons', NAT, 'DR-BCRD-PERCAPITA', f'sheet PIB per Cápita, row {i + 1}, column Población (Miles)', f'{b.iat[i, 1]:.3f}',
          'mid-year population used by the central bank for GDP per person; it predates the statistics office\'s revision of June 2026', 'yes', 'The only national yearly series that could be opened, in the same file family as GDP.')
p('population', 'total population', 2026, 10.8e6, '', '', 'persons', NAT, 'DR-MHE-ONE2026', 'web page, section La población dominicana continuará creciendo', 'poco más de 10.8 millones de habitantes en 2026', 'statistics office, national projections 1950-2100, revision of June 2026, which takes in the 2022 census', 'yes', 'The statistics office\'s current projection, as released by its own ministry.')
p('population', 'total population', 2050, 12.3e6, '', '', 'persons', NAT, 'DR-MHE-ONE2026', 'web page, same section', '12.3 millones de habitantes en 2050', 'same', 'yes', 'The statistics office\'s current projection, as released by its own ministry.')
gp = 100 * ((12.3 / 10.8) ** (1 / 24) - 1)
p('population', 'population growth', '2026-2050', r(gp, 2), '', '', 'percent a year', NAT, 'DR-MHE-ONE2026', 'web page, same section', '10.8 millones (2026); 12.3 millones (2050)', 'constant yearly rate that joins the two printed values; the yearly table is to be put in its place when downloaded', 'yes', 'It uses only the two printed values and one formula, until the yearly table is opened.')
p('population', 'population growth', '2025-2050', .39, '', '', 'percent a year', NAT, 'DR-MHE-ONE2026', 'web page, same section', '3.9 por mil para 2025-2050', 'average rate printed in the same release', 'no', 'Not chosen: it does not join the two population values printed in the same release (10.8 million growing at 3.9 per thousand gives 11.9 million in 2050).')
p('population', 'total population by year', '2027-2049', '', '', '', 'persons', NY, '', '', '', 'statistics office, yearly table of the June 2026 revision', 'no', 'The site of the statistics office refuses automated download; listed in manual_downloads.csv.')
u = pd.read_csv('downloads/UN_WPP2024.csv.gz', low_memory=False); u = u[(u.Location == 'Dominican Republic') & (u.Variant == 'Medium') & u.Time.between(2018, 2050)]
for _, z in u.iterrows():
    p('population', 'total population', int(z.Time), r(float(z.PopTotal) * 1000, 0), '', '', 'persons', INT, 'UN-WPP2024', f'Location Dominican Republic, Variant Medium, Time {int(z.Time)}, column PopTotal', repr(float(z.PopTotal)), 'mid-year population, medium variant, thousands as printed', 'no', 'Not chosen: the national office publishes its own projection.')
for y, v, sid, pg, vp, de, ch, why in (
        (2018, 3214540, 'DR-BCRD-ENGIH2018', 'PDF p.19', '3,214,540 hogares', 'households, national income and expenditure survey 2018', 'yes', 'A count from a national survey of the model\'s base year.'),
        (2018, 3158726, 'DR-BNEU-T2', 'PDF p.8', '3,158,726 hogares', 'households 2018, statistics office projection of 2014, the count behind the 2018 firewood estimate', 'no', 'Not chosen for the household path; used where the ministry\'s own firewood estimate needs its own denominator.')):
    p('population', 'households', y, v, '', '', 'households', NAT, sid, pg, vp, de, ch, why)
for y, v, sid, pg, vp, cls in ((2013, 3.5, 'DR-ENDESA2013', 'PDF p.74, row Total', '3.5', NAT), (2014, 3.4, 'DR-MICS2014', 'PDF p.46', '3.4 miembros por hogar', NAT), (2018, 3.2, 'DR-BCRD-ENGIH2018', 'PDF p.19', '3.2', NAT), (2019, 3.0, 'DR-MICS2019', 'PDF p.56 Tabla SR.3.1', '3', NAT)):
    p('population', 'persons per household', y, v, '', '', 'persons per household', cls, sid, pg, vp, 'mean size of households in the survey', 'yes', 'Each survey prints its own mean; together they give the path.')
p('population', 'households and persons per household', 2022, '', '', '', '', NY, '', '', '', 'population and housing census 2022', 'no', 'The census volume is on the site of the statistics office, which refuses automated download; listed in manual_downloads.csv.')

E = {'total': ([1495.59, 1770.21, 2198.08, 2733.09], [1495.59, 1885.03, 2534.39, 3411.25], 'PDF p.224 Tabla 75', 'PDF p.225 Tabla 76', 'all sectors, final consumption plus the energy sector\'s own use'),
     'residential': ([440.58, 497.16, 598.54, 707.06], [440.58, 491.38, 591.18, 701.54], 'PDF p.227 Tabla 77', 'PDF p.227 Tabla 78', 'residential'),
     'commercial, services and public': ([384.83, 433.06, 523.57, 619.55], [384.83, 456.97, 577.57, 702.56], 'PDF p.230 Tabla 83', 'PDF p.230 Tabla 84', 'commerce, services and public'),
     'industry': ([605.69, 754.26, 948.69, 1184.64], [605.69, 842.70, 1184.53, 1659.40], 'PDF p.244 Tabla 117', 'PDF p.244 Tabla 118', 'industry'),
     'transport': ([4.92, 14.07, 40.89, 117.57], [4.92, 18.60, 85.38, 225.80], 'PDF p.262 Tabla 157', 'PDF p.262 Tabla 158', 'transport')}
PY = (2018, 2024, 2030, 2036)
for s, (te, al, pt, pa, de) in E.items():
    for y, a, c in zip(PY, te, al):
        hi, lo = (c, '') if c > a else ('', c if c < a else '')
        p('electricity', f'electricity demand, {s}', y, a, lo, hi, 'ktep', NAT, 'DR-CNE-PEN2022', pt + '; ' + pa, f'{a:,.2f} (tendencial); {c:,.2f} (alternativo)', f'net energy demand: {de}', 'yes', 'The national plan in force calls the tendential case its trend; the alternative case goes to the other side.')
    for (y0, a0), (y1, a1), c0, c1 in zip(zip(PY, te), list(zip(PY, te))[1:], al, al[1:]):
        v = 100 * ((a1 / a0) ** (1 / (y1 - y0)) - 1); h = 100 * ((c1 / c0) ** (1 / (y1 - y0)) - 1)
        p('electricity', f'electricity demand growth, {s}', f'{y0}-{y1}', r(v, 2), r(h, 2) if h < v else '', r(h, 2) if h > v else '', 'percent a year', NAT, 'DR-CNE-PEN2022', pt + '; ' + pa, f'{a0:,.2f} to {a1:,.2f}; {c0:,.2f} to {c1:,.2f}', 'yearly rate between two printed years', 'yes', 'One formula on two printed values.')
v = 100 * ((2733.09 / 2198.08) ** (1 / 6) - 1); h = 100 * ((3411.25 / 2534.39) ** (1 / 6) - 1)
p('electricity', 'electricity demand growth, held after the plan', '2037-2050', r(v, 2), '', r(h, 2), 'percent a year', NAT, 'DR-CNE-PEN2022', 'PDF p.224 Tabla 75; PDF p.225 Tabla 76', '2,198.08 to 2,733.09', 'rate of the last period of the plan, held', 'yes', 'The rule holds the last published rate; the plan ends in 2036 and prints every sixth year.')
for y, v in ((2025, 3940), (2030, 5070), (2038, 7595)):
    p('electricity', 'maximum power demand', y, v, '', '', 'MW', NAT, 'DR-MEM-PEN2038', 'web page, section Anticipar las necesidades del país', {2025: '3,940 MW establecidos como punto de partida', 2030: '5,070 MW para 2030', 2038: '7,595 MW hacia 2038'}[y], 'peak demand in the scenarios of the plan 2025-2038, not yet published', 'no', 'Not chosen: power, not energy, and the plan itself is not published.')

# firewood
hh18 = 3158726
for y, n, par, v, sid, pg, vp, de in (
        (2013, 'national', 'share with wood as main cooking fuel', 5.4, 'DR-ENDESA2013', 'PDF p.81 Cuadro 2.14.2', '5.4', 'percent of households'), (2013, 'urban', 'share with wood as main cooking fuel', 1.8, 'DR-ENDESA2013', 'PDF p.81 Cuadro 2.14.2', '1.8', 'percent of households'),
        (2013, 'rural', 'share with wood as main cooking fuel', 15.2, 'DR-ENDESA2013', 'PDF p.81 Cuadro 2.14.2', '15.2', 'percent of households'), (2013, 'national', 'share using wood beside the main fuel', 15.5, 'DR-ENDESA2013', 'PDF p.81 Cuadro 2.14.2', '15.5', 'percent of households'),
        (2013, 'national', 'share with LPG as main cooking fuel', 85.5, 'DR-ENDESA2013', 'PDF p.81 Cuadro 2.14.2', '85.5', 'percent of households'), (2013, 'national', 'share with charcoal as main cooking fuel', 4.0, 'DR-ENDESA2013', 'PDF p.81 Cuadro 2.14.2', '4.0', 'percent of households'),
        (2013, 'national', 'share with electricity as main cooking fuel', .2, 'DR-ENDESA2013', 'PDF p.81 Cuadro 2.14.2', '0.2', 'percent of households')):
    p('residential', f'{par}, {n}', y, v, '', '', 'percent', NAT, sid, pg, vp, de, 'yes', 'The only wave since 2010 that was opened and prints households rather than persons.')
for y, sid, pg, d in ((2013, 'DR-ENDESA2013', 'PDF p.81 Cuadro 2.14.2', dict(wood=(5.7, 2.0, 15.8), LPG=(88.5, 92.8, 76.4), charcoal=(3.5, 2.8, 5.6), electricity=(.3, .3, .1))),
                      (2014, 'DR-MICS2014', 'PDF p.104 Tabla CH.11', dict(wood=(7.2, 2.0, 22.8), LPG=(85.8, 91.5, 68.8), charcoal=(3.1, 2.3, 5.4), electricity=(1.5, 1.8, .5))),
                      (2019, 'DR-MICS2019', 'PDF p.194 Tabla TC.4.2', dict(wood=(4.5, 1.3, 14.0), charcoal=(1.6, 1.0, 3.3))), (2019, 'DR-MICS2019', 'PDF p.193 Tabla TC.4.1', dict(LPG=(90.1, 94.1, 78.3), electricity=(1.0, 1.0, 1.0)))):
    for fu, t in d.items():
        for n, v in zip(('national', 'urban', 'rural'), t):
            p('residential', f'share of persons in households with {fu} as main cooking fuel, {n}', y, v, '', '', 'percent', NAT, sid, pg, f'{v}', 'percent of household members, main fuel', 'yes', 'The same measure in three national surveys, so the change between waves can be read.')
p('residential', 'share with wood as main cooking fuel', '2018, 2021, 2022, 2024', '', '', '', 'percent', NY, '', '', '', 'ENHOGAR 2018, 2021, 2022, 2024 and census 2022, percent of households', 'no', 'The site of the statistics office refuses automated download; listed in manual_downloads.csv.')
for a, v in (('Fogon de piedra', 12.9), ('Fogon de goma', 1.1), ('Anafe', .4)):
    p('residential', f'share with a wood cooking device in use, {a}', 2018, v, '', '', 'percent', NAT, 'DR-BNEU-T2', 'PDF p.42 Cuadro 8.2', f'{v}%', 'percent of all households with at least one device of this type', 'yes', 'The survey that measured firewood use also counts the homes with a wood device.')
p('residential', 'firewood use of households', 2018, 292158, '', '', 'tep', NAT, 'DR-BNEU-T2', 'PDF p.8 Cuadro 2.1.1', '292,158', 'net energy, cooking 284,024 and water heating 8,133', 'yes', 'The only measured national value; it is also the value of the 2018 balance.')
HW = hh18 * .144; UHH = 292158 * TEP / HW
p('residential', 'firewood use per household that uses wood', 2018, r(UHH, 1), '', '', 'GJ per household a year', NAT, 'DR-BNEU-T2', 'PDF p.8 Cuadro 2.1.1; PDF p.42 Cuadro 8.2', '292,158 tep; 12.9% + 1.1% + 0.4% of 3,158,726 hogares',
  f'292,158 tep divided by {HW:,.0f} households with a wood device ({292158 / HW:.3f} tep each); homes that own two device types are counted twice, so the true value is this or higher', 'yes', 'Numerator and denominator come from the same national survey and count the same homes, including those that use wood beside LPG.')
UM = 292158 * TEP / (hh18 * .045)
p('residential', 'firewood use per household with wood as main fuel', 2018, r(UM, 1), '', '', 'GJ per household a year', NAT, 'DR-BNEU-T2;DR-MICS2019', 'PDF p.8 Cuadro 2.1.1; PDF p.194 Tabla TC.4.2', '292,158 tep; 4.5 (2019)', 'all residential firewood divided by the homes whose main fuel is wood, share of 2019', 'no', 'Not chosen: it loads the wood used beside LPG onto the few homes whose main fuel is wood, so it overstates use per home.')
p('transport', 'elasticity of passenger or freight activity to GDP', 'to 2036', '', '', '', '', NO, '', '', '', 'national plans read: energy plan 2022-2036, electric mobility plan 2020, mobility plan of Greater Santo Domingo', 'no', 'None of the three national plans prints one; the regional table gives the value.')
w('parameters.csv', ['country', 'sector', 'parameter', 'year_or_period', 'central', 'low', 'high', 'unit', 'class', 'source_id', 'page_or_table', 'value_as_printed', 'definition', 'choice_reason', 'assumption_sentence', 'chosen'], PRM)

# firewood check table: homes using wood = 14.4 percent in 2018 moved with the main fuel share (ministry's own update method)
pop = {a[3]: a[4] for a in PRM if a[2] == 'total population' and a[9] == 'DR-BCRD-PERCAPITA'}
mr = x[x['Fuel/Tech'] == 'E5RESFIR'].iloc[0]
FWR = []
for y, sh, size in ((2013, 5.7, 3.5), (2014, 7.2, 3.4), (2018, None, 3.2), (2019, 4.5, 3.0)):
    hh = pop[y] / size if y != 2018 else 3214540
    use = 14.4 if sh is None else 14.4 * sh / 4.5
    bal = {2018: 292158 * TEP / 1e6}.get(y, '')
    unb = {2018: 9.807, 2019: 18.831}.get(y, '')
    FWR.append([y, sh or '', size, round(hh), r(use, 1), r(hh * use / 100 * UHH / 1e6, 2), r(bal, 2), unb, r(float(mr[y]), 2) if y in mr.index and pd.notna(mr[y]) else ''])
w('work/firewood.csv', ['year', 'persons_with_wood_as_main_fuel_pct', 'persons_per_household', 'households', 'households_using_wood_pct', 'PJ_households_x_use', 'PJ_national_balance',
                        'PJ_UN_households_biofuels_and_waste_incl_charcoal', 'PJ_model_E5RESFIR'], FWR)
print('identity', *ident, sep='\n'); print({FU[f]: r(v, 2) for f, v in fuel_legs.items()}); print('energy content', MJ)
print(pd.read_csv('transport_bottom_up.csv').iloc[:, [0, 1, 2, 3, 4, 5, 9, 10, 11, 12]].to_string())
print(pd.DataFrame(FWR).to_string()); print('use per household', UHH, UM, HW, 'pop growth', gp)
print(pd.read_csv('work/bottom_up_by_class.csv').query('year==2018').to_string())
print('legs', len(L), 'params', len(PRM))
