# Builds every table of the job folder from the values read on the cited pages and from the compiled model files (read only).
# Run from the job folder: python -I scripts/build.py
import csv, os, warnings
import openpyxl, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
T1 = os.path.join(REPO, 'areas', 'CostaRica', 'CR_ENERGY', 't1_confection')
BAU = os.path.join(T1, 'B1_Output_Params', 'BAU')
NAT, INT, NOS, NYS = 'national official', 'international official', 'no source', 'not yet sourced'
YEARS = [2021, 2022, 2023, 2024, 2025]
BU_YEARS = [2021, 2022, 2023, 2024]
GAL = 3.7854  # litres per gallon as printed in DSE 2013, PDF p.31


def num(s):
    """Number as printed in Spanish notation: spaces group thousands, comma is the decimal mark."""
    return float(s.replace(' ', '').replace(' ', '').replace('%', '').replace(',', '.'))


# ------------------------------------------------------------------ sources
S = {}
def src(i, title, issuer, year, url, f, pages, note=''):
    S[i] = dict(source_id=i, title=title, issuer=issuer, class_of_source=NAT, year=year, URL=url, download_file_name=f,
                pages_or_tables_used=pages + (f' ({note})' if note else ''))
ARCH = 'opened through the web archive copy of '
INEC = 'Instituto Nacional de Estadistica y Censos (INEC)'
A = 'https://admin.inec.cr/sites/default/files/'
for a, b, u, p in (('1920', '2019-2020', '2022-11/reanuario2019-2020_0_2.pdf', 'PDF p.361 Cuadro 11.6 (cooking fuel 2019)'),
                   ('2021', '2020-2021', '2022-10/reanuario2020-2021.pdf', 'PDF p.386 Cuadro 11.6 (cooking fuel 2020)'),
                   ('2122', '2021-2022', '2023-09/reanuario2021-2022.pdf', 'PDF p.397 Cuadro 10.16 (fleet 2021, 2022); p.420 Cuadro 11.6 (cooking fuel 2021, 2022); p.369 Cuadro 9.1 (households 2021, 2022)'),
                   ('2223', '2022-2023', '2024-10/reanuario2022-2023_0.pdf', 'PDF p.353 Cuadro 11.1 (households 2023)'),
                   ('2324', '2023-2024', '2025-11/reanuario2023-2024.pdf', 'PDF p.433 Cuadro 12.18 (fleet 2023, 2024); p.472 Cuadro 13.6 (cooking fuel 2023)'),
                   ('2425', '2024-2025', '2026-09/reanuario2024-2025.pdf', 'PDF p.505 Cuadro 12.18 (fleet 2025); p.525 Cuadro 13.6 (cooking fuel 2024, 2025); p.464 and p.465 Cuadro 11.1 (households 2024, 2025)')):
    src('CR-INEC-AE' + a, 'Anuario Estadistico ' + b, INEC, 2000 + int(b[-2:]) if a != '2122' else 2023, A + u, f'INEC_anuario_{b}.pdf', p)
for k, y in (('CR-INEC-AE1920', 2021), ('CR-INEC-AE2021', 2022), ('CR-INEC-AE2223', 2024), ('CR-INEC-AE2324', 2025), ('CR-INEC-AE2425', 2026)):
    S[k]['year'] = y
src('CR-INEC-POB', 'Estimaciones y proyecciones nacionales de poblacion 1950-2100', INEC, 2024, A + '2024-09/mepoblaceppnac%201950%20-%202100.pdf',
    'INEC_proyecciones_metodologia.pdf', 'PDF p.43 Cuadro 3.11 (2021, 2022); p.54 Cuadro 4.1 (2023 to 2050)')
src('CR-DSE-2013', 'Encuesta de consumo energetico nacional en el sector transporte (julio a noviembre 2013)',
    'Ministerio de Ambiente y Energia (MINAE), Direccion Sectorial de Energia', 2013, 'https://sepse.go.cr/documentos/Encuesta_de_transporte_2013.pdf',
    'DSE_Encuesta_transporte_2013.pdf', 'PDF p.21 Cuadro 2; p.25 Cuadro 4; p.26 Cuadro 5 and section 4.2.1; p.31 conversion lines; p.35 Cuadro 10; p.36 Cuadro 11', ARCH + '23 October 2021')
src('CR-RTV-2021', 'Anuario 2021, Revision Tecnica Vehicular', 'Riteve SyC, operator of the mandatory technical inspection for the transport ministry (MOPT)', 2022,
    'https://www.rtv.co.cr/wp-content/uploads/AnuarioRiteve2021.pdf', 'Riteve_AnuarioRiteve2021.pdf', 'PDF p.18 fuel by vehicle type; p.19 km by vehicle type', ARCH + '2022')
src('CR-RTV-2018', 'Anuario 2018, Revision Tecnica Vehicular', 'Riteve SyC, operator of the mandatory technical inspection for the transport ministry (MOPT)', 2019,
    'https://www.rtv.co.cr/wp-content/uploads/AnuarioRiteve2018.pdf', 'Riteve_AnuarioRiteve2018.pdf', 'PDF p.42 km by vehicle type', ARCH + '2022')
src('CR-ARESEP-2015', 'Servicio de Autobus: metodologia ordinaria vigente para el calculo de las tarifas y cambios propuestos',
    'Autoridad Reguladora de los Servicios Publicos (ARESEP)', 2015,
    'https://www.dhr.go.cr/defensoria_transparente/participacion_ciudadana/modelo_tarifas_autobuses/presentacion%20aresep/presentacion_aresep_metodologia_ordinaria_autobuses.pdf',
    'ARESEP_metodologia_presentacion.pdf', 'PDF p.25, fuel coefficient of the tariff model in force')
src('CR-MINAE-BUS', 'Resultados del proyecto piloto de buses electricos en el GAM', 'Ministerio de Ambiente y Energia (MINAE)', 2021,
    'https://minae.go.cr/energia/proyecto%20piloto%20de%203%20buses%20ele%C2%B4ctricos/6.Resultados%20del%20proyecto%20piloto%20de%20buses%20ele%C2%B4ctricos%20en%20el%20GAM.pdf',
    'MINAE_piloto_buses.pdf', 'PDF p.20, results on route 70')
src('CR-PNE-2015', 'VII Plan Nacional de Energia 2015-2030', 'Ministerio de Ambiente y Energia (MINAE), Direccion Sectorial de Energia', 2015,
    'https://solarthermalworld.org/wp-content/uploads/2015/11/plan_nacional_energia_costa_rica_2015-2030.pdf', 'PNE_2015-2030.pdf', 'PDF p.107, fuel economy of new imported vehicles')
src('CR-BEN2022', 'Balance Energetico Nacional de Costa Rica, Informe 2022', 'Ministerio de Ambiente y Energia (MINAE), Direccion Nacional de Energia', 2025,
    'https://www.minae.go.cr/energia/ben/Informe%20Balance%20de%20Energia%202022.pdf', 'BEN_2022.pdf', 'PDF p.41 Tabla 4 (litres and TJ); p.43 (firewood TJ and kt); p.57 matrix rows 33-a and 36')
src('CR-BEN2018', 'Balance Energetico Nacional de Costa Rica, periodo 2018 (workbook)', 'Secretaria de Planificacion del Subsector Energia (SEPSE)', 2019,
    'https://sepse.go.cr/documentos/Balance_Energetico_2018.xlsx', 'SEPSE_Balance_2018.xlsx', 'sheet bal2018, row 33 Residencial, rows 50 to 63 Terrestre', ARCH + '21 July 2023')
src('CR-SEPSE-RES2018', 'Caracterizacion del consumo energetico en el sector residencial, informe final', 'Universidad de Costa Rica for SEPSE, Ministerio de Ambiente y Energia (MINAE)', 2019,
    'https://sepse.go.cr/documentos/Estudio-para-la-caracterizacion-del-consumo-energetico-en-el-sector-residencial.pdf', 'SEPSE_residencial_2018.pdf',
    'PDF p.87 Tabla 21; p.89 Tabla 22', ARCH + '19 October 2021')
src('CR-DSE-RES2012', 'Encuesta de consumo energetico nacional en el sector residencial 2012', 'Ministerio de Ambiente y Energia (MINAE), Direccion Sectorial de Energia', 2012,
    'https://sepse.go.cr/documentos/Encuesta_Residencial_2012.pdf', 'SEPSE_Encuesta_residencial_2012.pdf', 'PDF p.45 (main cooking fuel); p.65 (use per dwelling); p.66 (any use)', ARCH + '7 March 2022')
src('CR-MH-MFMP2026S', 'Marco Fiscal de Mediano Plazo 2026-2031, edition sent with the 2027 budget (September 2026)', 'Ministerio de Hacienda', 2026,
    'https://www.hacienda.go.cr/docs/ProyPto27_MFMP2531.pdf', 'MFMP_2026-2031_sept2026.pdf', 'PDF p.56 Cuadro 21 (2026 to 2031); p.63 Grafico 20 (2019 to 2025)', ARCH + '2 October 2026')
src('CR-MH-MFMP2026A', 'Marco Fiscal de Mediano Plazo 2026-2031, first edition (April 2026)', 'Ministerio de Hacienda', 2026,
    'https://www.hacienda.go.cr/docs/MFMP_GC_SPNF_2026_2031.pdf', 'MFMP_2026-2031.pdf', 'PDF p.82 Cuadro 36', ARCH + '16 July 2026')
src('CR-BCCR-OCT2026', 'Comunicado CP-BCCR-026-2026, Informe de Politica Monetaria de octubre 2026', 'Banco Central de Costa Rica (BCCR)', 2026,
    'https://www.bccr.fi.cr/content/dam/bccr/comunicacion-y-prensa/comunicados-de-prensa/cp-bccr-026-2026-ipm-octubre-2026.pdf', 'cp-bccr-026-2026-ipm-octubre-2026.pdf', 'PDF p.1')
src('CR-BCCR-MA2025', 'Memoria Anual 2025', 'Banco Central de Costa Rica (BCCR)', 2026,
    'https://www.bccr.fi.cr/content/dam/bccr/bccr-espanol/publicaciones/memoria-anual/memoria-anual-2025.pdf', 'memoria-anual-2025.pdf', 'PDF p.17 (2025, 2024 and the 2020 to 2024 average)')
src('CR-ICE-PEG2024', 'Plan de Expansion de la Generacion Electrica 2024-2040', 'Instituto Costarricense de Electricidad (ICE)', 2025,
    'https://www.grupoice.com/wps/wcm/connect/20b300e4-c4df-4994-b1b1-372726fa4f3b/PLAN+DE+EXPANSION+DE+LA+GENERACION+ELECTRICA+2024-2040.pdf?MOD=AJPERES&CVID=pFal9fj',
    'PEG_2024-2040.pdf', 'PDF p.77 Tabla 6.2; p.78 Tabla 6.3')

# ------------------------------------------------------------------ model values (read only)
g = lambda f: pd.read_csv(os.path.join(BAU, f + '.csv'))
iar = g('InputActivityRatio'); oar = g('OutputActivityRatio'); low = g('TotalTechnologyAnnualActivityLowerLimit'); rc = g('ResidualCapacity'); dem = g('SpecifiedAnnualDemand')
val = lambda d, t, y: float(d[(d.TECHNOLOGY == t) & (d.YEAR == y)].Value.sum())
ws = openpyxl.load_workbook(os.path.join(T1, 'A1_Outputs', 'A-O_Demand.xlsx'), data_only=True)['Demand_Projection']
rows = [r for r in ws.iter_rows(values_only=True)]
hdr = list(rows[0]); y21 = hdr.index(2021)
share, dmd, cur = {}, {}, None
for r in rows[1:]:
    if r[0] == 'Demand': cur = r[1]; dmd[cur] = r[y21]
    elif r[0] == 'Share': share[r[1]] = dict(demand=cur, name=r[2], fleet=r[3], occ=r[4], km=r[5], share=r[y21])
CLASSES = {'TRNMIC': 'Microbuses', 'TRNBUS': 'Buses', 'TRNTAX': 'Taxis', 'TRNMOT': 'Motorcycles', 'TRNSED': 'Sedans', 'TRNSUV': 'SUVs', 'TRNFREHEA': 'Heavy freight', 'TRNFRELIG': 'Light freight'}
FU = {'DSL': 'diesel', 'GSL': 'gasoline', 'LPG': 'LPG', 'ELE': 'electricity', 'NGS': 'natural gas', 'HYD': 'hydrogen'}
bs = openpyxl.load_workbook(os.path.join(T1, 'A1_Outputs', 'A-O_AR_Model_Base_Year.xlsx'), data_only=True)['Transport']
sheet = {}
for r in list(bs.iter_rows(values_only=True))[1:]:
    for fu_, va_ in ((r[0], r[2]), (r[4], r[6])):
        if fu_ and fu_ != 'none': sheet[(r[8], fu_)] = va_
techs = {c: [] for c in CLASSES}
for (t, f), d in iar[iar.TECHNOLOGY.str.startswith('TRN') & iar.FUEL.str.startswith('E4')].groupby(['TECHNOLOGY', 'FUEL']):
    c = next((c for c in sorted(CLASSES, key=len, reverse=True) if t.startswith(c)), None)
    if c: techs[c].append((t, f, {int(r.YEAR): r.Value for r in d.itertuples()}))
def write(name, cols, data):
    with open(os.path.join(HERE, name), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols, lineterminator='\n'); w.writeheader(); w.writerows(data)

inv, mshare = [], {}
for c in CLASSES:
    tot = sum(val(low, t, 2021) for t in {x[0] for x in techs[c]})
    for t, f, v in techs[c]:
        s = val(low, t, 2021) / tot; mshare[(c, t)] = s
        inv.append(dict(model='CR_ENERGY', demand=share[c]['demand'], vehicle_class=CLASSES[c], technology=t, fuel=FU[f[2:5]], base_year=2021, fleet=round(share[c]['fleet'], 1), occupancy_or_load=share[c]['occ'], km_a_year=share[c]['km'],
                        base_share_of_class_activity=round(s, 5), activity_2021_gvkm=round(val(low, t, 2021), 5), residual_capacity_2021_gvkm=round(val(rc, t, 2021), 5),
                        fuel_per_km_2021=v[2021], fuel_per_km_2030=v[2030], fuel_per_km_2050=v[2050], base_year_sheet_value=sheet.get((t, f), ''),
                        sheet_equals_compiled='yes' if (t, f) in sheet and abs(sheet[(t, f)] - v[2021]) < 6e-5 else ('no' if (t, f) in sheet else 'not in sheet')))
for c in ('TRNPASRAI', 'TRNFRERAI'):
    inv.append(dict(model='CR_ENERGY', demand=share[c]['demand'], vehicle_class=share[c]['name'] + ' (placeholder, left out of the road estimate)', technology=c, fuel='', base_year=2021, fleet=share[c]['fleet'],
                    occupancy_or_load=share[c]['occ'], km_a_year=share[c]['km'], base_share_of_class_activity='', activity_2021_gvkm=round(val(low, c, 2021), 5)))
write('model_inventory.csv', list(inv[0]), inv)

# identities of step A1
ident = []
for d in ('DEMTRNPASPUB', 'DEMTRNPASPRI', 'DEMTRNFREHEA', 'DEMTRNFRELIG'):
    tot = sum((s['fleet'] * s['occ'] * s['km'] / 1e9) if c in CLASSES else s['fleet'] for c, s in share.items() if s['demand'] == d)
    ident.append(dict(check='demand equals sum of fleet x occupancy or load x km', item=d, left=round(dmd[d], 6), right=round(tot, 6), difference_pct=round(100 * (tot / dmd[d] - 1), 5)))
def model_fuel(y, how):
    out = {}
    for c in CLASSES:
        for t, f, v in techs[c]:
            act = val(low, t, y) if how == 'floor' else share[c]['fleet'] * share[c]['km'] / 1e9 * mshare[(c, t)]
            out[(c, FU[f[2:5]])] = out.get((c, FU[f[2:5]]), 0) + act * v[y]
    return out
fl, tr = model_fuel(2021, 'floor'), model_fuel(2021, 'legs')
for fu in ('diesel', 'gasoline', 'LPG', 'electricity'):
    a_ = sum(v for k, v in fl.items() if k[1] == fu); b_ = sum(v for k, v in tr.items() if k[1] == fu)
    ident.append(dict(check='road fuel: activity floors x fuel per km against fleet x km x share x fuel per km (PJ, 2021)', item=fu, left=round(a_, 4), right=round(b_, 4), difference_pct=round(100 * (b_ / a_ - 1), 3)))
write('identity_check.csv', list(ident[0]), ident)

# ------------------------------------------------------------------ values as printed
FLEET = {  # INEC: automobile, buses, <3500 kg, >3500 kg, taxis, special equipment, motorcycles
    2021: ('CR-INEC-AE2122', 'PDF p.397 Cuadro 10.16', '1 018 788', '17 566', '207 131', '42 914', '10 005', '306 160'),
    2022: ('CR-INEC-AE2122', 'PDF p.397 Cuadro 10.16', '1 077 769', '17 498', '224 295', '45 334', '9 777', '353 689'),
    2023: ('CR-INEC-AE2324', 'PDF p.433 Cuadro 12.18', '1 075 375', '17 359', '223 654', '45 256', '9 682', '352 839'),
    2024: ('CR-INEC-AE2324', 'PDF p.433 Cuadro 12.18', '1 156 078', '18 546', '240 913', '47 039', '9 005', '394 437'),
    2025: ('CR-INEC-AE2425', 'PDF p.505 Cuadro 12.18', '1 195 714', '19 050', '249 739', '49 287', '8 144', '423 834')}
DSE_CAR, DSE_JEEP = 598523, 203562
RTV = dict(route=8731, tourism=7011, students=9777, special=5205, truck=24459, semi=11108)
KM = dict(route=58999, tourism=32843, students=19773, special=39405, truck=26979, semi=42877)
p_route = RTV['route'] / sum(RTV[k] for k in ('route', 'tourism', 'students', 'special'))
p_car = DSE_CAR / (DSE_CAR + DSE_JEEP)
km_other = sum(RTV[k] * KM[k] for k in ('tourism', 'students', 'special')) / sum(RTV[k] for k in ('tourism', 'students', 'special'))
km_heavy = (RTV['truck'] * KM['truck'] + RTV['semi'] * KM['semi']) / (RTV['truck'] + RTV['semi'])
MJL = {'diesel': 34584.99e6 / 967799496, 'gasoline': (21305.96e6 + 22192.75e6) / (635349517 + 657103729), 'LPG': 1446.56e6 / 56626646.75}
CONV = {'diesel': '967 799 496.00; 34 584.99', 'gasoline': '635 349 517.00; 657 103 729.00; 21 305.96; 22 192.75'}

L = []
def leg(c, fuel, legn, year, mv, cv, unit, cls, sid='', page='', printed='', chosen='no', why='', assume=''):
    L.append(dict(model='CR_ENERGY', **{'class': CLASSES[c]}, technology_or_fuel=fuel, leg=legn, year=year, model_value=mv, candidate_value=cv, unit=unit, source_class=cls, source_id=sid,
                  page_or_table=page, value_as_printed=printed, chosen=chosen, choice_reason=why, assumption_sentence=assume))
CF = {c: {} for c in CLASSES}
def mfleet(c, y): return round(share[c]['fleet'], 1) if y == 2021 else round(val(low, c, y) * 1e9 / share[c]['km'], 0)
circ = 'vehicles in circulation (those that paid the yearly insurance and circulation duty)'
for y in YEARS:
    sid, pg, auto, bus, lig, hea, tax, mot = FLEET[y]
    for c, pr in (('TRNTAX', tax), ('TRNMOT', mot), ('TRNFREHEA', hea), ('TRNFRELIG', lig)):
        CF[c][y] = num(pr)
        leg(c, 'all', 'fleet', y, mfleet(c, y), num(pr), 'vehicles', NAT, sid, pg, pr, 'yes', f'The statistics institute prints the transport ministry count of {circ} for this class every year.')
    d2 = ' | PDF p.21 Cuadro 2'
    for c, q, nm in (('TRNSED', p_car, 'automobile'), ('TRNSUV', 1 - p_car, 'jeep')):
        CF[c][y] = num(auto) * q
        leg(c, 'all', 'fleet', y, mfleet(c, y), round(CF[c][y]), 'vehicles', NAT, sid + ' | CR-DSE-2013', pg + d2, auto + ' | 598523; 203562', 'yes',
            f'The yearly count of private cars and four-wheel-drive vehicles in circulation is split by the only national survey that separates the two ({100*q:.1f} percent {nm}, 2013).')
    for c, q, nm in (('TRNBUS', p_route, 'public route buses'), ('TRNMIC', 1 - p_route, 'tourism, student and special service buses')):
        CF[c][y] = num(bus) * q
        leg(c, 'all', 'fleet', y, mfleet(c, y), round(CF[c][y]), 'vehicles', NAT, sid + ' | CR-RTV-2021', pg + ' | PDF p.18', bus + ' | 8.731; 7.011; 9.777; 5.205', 'yes',
            f'The yearly count of buses and microbuses in circulation is split by the technical inspections of 2021 ({100*q:.1f} percent {nm}).')
for c, pr, cl in (('TRNTAX', '18.723', 'taxis'), ('TRNMOT', '174.535', 'motorcycles'), ('TRNFRELIG', '173.306', 'light freight'), ('TRNFREHEA', '24.459; 11.108', 'trucks and tractor units'), ('TRNBUS', '8.731', 'public route buses')):
    v = sum(float(x.replace('.', '')) for x in pr.split('; '))
    leg(c, 'all', 'fleet', 2021, mfleet(c, 2021), v, 'inspections', NAT, 'CR-RTV-2021', 'PDF p.18', pr, 'no', f'Not chosen: it counts inspections of {cl}, not vehicles (the same table has 18,723 taxi inspections against 10,005 taxis in circulation).')
for c, pr in (('TRNSED', '598523'), ('TRNSUV', '203562'), ('TRNTAX', '11662'), ('TRNMOT', '238138'), ('TRNFREHEA', '36941'), ('TRNFRELIG', '161489'), ('TRNBUS', '5292'), ('TRNMIC', '10566')):
    leg(c, 'all', 'fleet', 2013, '', num(pr), 'vehicles', NAT, 'CR-DSE-2013', 'PDF p.21 Cuadro 2', pr, 'no', 'Not chosen: it is the fleet of June 2013, eight years before the base year.')

# km a year
CK = {}
R19 = 'PDF p.19'
for c, pr, nm in (('TRNBUS', '58.999', 'public route transport'), ('TRNTAX', '46.880', 'taxis'), ('TRNMOT', '7.413', 'motorcycles'), ('TRNSED', '12.095', 'automobiles'), ('TRNSUV', '12.095', 'automobiles'), ('TRNFRELIG', '15.455', 'light freight')):
    CK[c] = float(pr.replace('.', ''))
    leg(c, 'all', 'km a year', 2021, share[c]['km'], CK[c], 'km per vehicle a year', NAT, 'CR-RTV-2021', R19, pr, 'yes', f'The technical inspection prints the yearly distance of {nm} from odometer readings for the base year itself.')
CK['TRNMIC'], CK['TRNFREHEA'] = km_other, km_heavy
leg('TRNMIC', 'all', 'km a year', 2021, share['TRNMIC']['km'], round(km_other), 'km per vehicle a year', NAT, 'CR-RTV-2021', 'PDF p.19 and p.18', '32.843; 19.773; 39.405; 7.011; 9.777; 5.205', 'yes',
    'The class groups tourism, student and special service buses, so their three printed distances are averaged with the printed number of inspections of each.')
leg('TRNMIC', 'all', 'km a year', 2021, share['TRNMIC']['km'], 32843, 'km per vehicle a year', NAT, 'CR-RTV-2021', R19, '32.843', 'no', 'Not chosen: it covers tourism buses only, a third of the inspections of the class.')
leg('TRNFREHEA', 'all', 'km a year', 2021, share['TRNFREHEA']['km'], round(km_heavy), 'km per vehicle a year', NAT, 'CR-RTV-2021', 'PDF p.19 and p.18', '26.979; 42.877; 24.459; 11.108', 'yes',
    'The fleet count above 3,500 kg has no separate line for tractor units, so the printed distances of trucks and tractor units are averaged with the printed number of inspections of each.')
leg('TRNFREHEA', 'all', 'km a year', 2021, share['TRNFREHEA']['km'], 26979, 'km per vehicle a year', NAT, 'CR-RTV-2021', R19, '26.979', 'no', 'Not chosen: it covers rigid trucks only, and tractor units are 31 percent of the heavy inspections and run 42,877 km.')
for c, pr in (('TRNBUS', '65460'), ('TRNTAX', '48704'), ('TRNMOT', '7327'), ('TRNSED', '14773'), ('TRNSUV', '14773'), ('TRNFRELIG', '17413'), ('TRNFREHEA', '32599'), ('TRNMIC', '45876')):
    leg(c, 'all', 'km a year', 2018, '', num(pr), 'km per vehicle a year', NAT, 'CR-RTV-2018', 'PDF p.42', pr, 'no', 'Not chosen: it measures 2018, before the base year and before the fall in travel of 2020 and 2021' + (' (tourism buses only).' if c == 'TRNMIC' else (' (rigid trucks only).' if c == 'TRNFREHEA' else '.')))
for c, pr in (('TRNBUS', '862,3'), ('TRNTAX', '1289,0'), ('TRNMOT', '502,9'), ('TRNSED', '416,8'), ('TRNSUV', '424,7'), ('TRNFRELIG', '547,5'), ('TRNFREHEA', '1288,7'), ('TRNMIC', '713,4')):
    leg(c, 'all', 'km a year', 2013, '', round(num(pr) * 52), 'km per vehicle a year', NAT, 'CR-DSE-2013', 'PDF p.35 Cuadro 10', pr, 'no', 'Not chosen: weekly distance of 2013 (times 52) of vehicles met at fuel stations, which over-represents those that drive most.')

# fuel split (technical inspection 2021)
SPL = {'TRNSED': ('759.630; 80.973; 2.480; 2.082; 642; 845.807', 759630, 80973, 2480, 2082, 642, 845807),
       'TRNSUV': ('759.630; 80.973; 2.480; 2.082; 642; 845.807', 759630, 80973, 2480, 2082, 642, 845807),
       'TRNMOT': ('174.367; 29; 139; 174.535', 174367, 29, 0, 0, 139, 174535),
       'TRNFRELIG': ('54.562; 118.265; 473; 173.306', 54562, 118265, 473, 1, 5, 173306),
       'TRNTAX': ('11.518; 6.308; 853; 42; 18.723', 11518, 6308, 853, 42, 2, 18723),
       'TRNFREHEA': ('24.450; 11.108; 24.459', 6, 24450 + 11108, 3, 0, 0, 24459 + 11108),
       'TRNBUS': ('8.727; 8.731', 0, 8727, 0, 4, 0, 8731),
       'TRNMIC': ('9.761; 6.982; 5.204; 9.777; 7.011; 5.205', 42, 9761 + 6982 + 5204, 4, 0, 0, 21993)}
CS = {}
for c, v in SPL.items():
    tot = v[6]
    CS[c] = {'gasoline': v[1] / tot, 'diesel': v[2] / tot, 'LPG': v[3] / tot, 'hybrid': v[4] / tot, 'electricity': v[5] / tot}
    for fu in ('gasoline', 'diesel', 'LPG', 'hybrid', 'electricity'):
        tl = [t for (cc, t) in mshare if cc == c and (('HYB' in t) if fu == 'hybrid' else (t[len(c):] == {'gasoline': 'GSL', 'diesel': 'DSL', 'LPG': 'LPG', 'electricity': 'ELE'}[fu]))]
        ms = sum(mshare[(c, t)] for t in tl)
        if CS[c][fu] == 0 and ms == 0: continue
        n = {'gasoline': 1, 'diesel': 2, 'LPG': 3, 'hybrid': 4, 'electricity': 5}[fu]
        leg(c, fu, 'fuel split', 2021, round(ms, 5), round(CS[c][fu], 5), 'share of the class', NAT, 'CR-RTV-2021', 'PDF p.18', v[0], 'yes',
            'The technical inspection prints vehicles by type and fuel for the base year' + ('; the same split serves sedans and SUVs because it prints them together.' if c in ('TRNSED', 'TRNSUV') else '.'))
for c, pr in (('TRNSED', ('58,3%; 39,3%', '2,4%')), ('TRNSUV', ('36,2%; 40,7%', '22,9%')), ('TRNFRELIG', ('36,2%; 13,6%', '49,4%')), ('TRNTAX', ('44,85%; 19,38%', '30,81%'))):
    for fu, p in zip(('gasoline', 'diesel'), pr):
        leg(c, fu, 'fuel split', 2013, '', round(sum(num(x) for x in p.split('; ')) / 100, 4), 'share of the class', NAT, 'CR-DSE-2013', 'PDF p.26 Cuadro 5', p, 'no', 'Not chosen: survey of 2013, while the inspection count of 2021 covers the whole inspected fleet in the base year.')

# fuel per km
YLD = {'TRNSED': '51,38', 'TRNSUV': '44,59', 'TRNMOT': '74,82', 'TRNTAX': '50,76', 'TRNFRELIG': '41,58', 'TRNFREHEA': '11,00', 'TRNMIC': '30,28'}
IF31 = {('TRNSED', 'diesel'): '47.32', ('TRNSUV', 'diesel'): '52.49', ('TRNFRELIG', 'diesel'): '42.47', ('TRNTAX', 'diesel'): '50.96', ('TRNSED', 'gasoline'): '51.42; 51.56', ('TRNSUV', 'gasoline'): '48.09; 37.02',
        ('TRNFRELIG', 'gasoline'): '43.99; 31.90', ('TRNTAX', 'gasoline'): '52.02; 46.28', ('TRNMOT', 'gasoline'): '66.78; 82.48'}
CE, flagged = {}, []
mi = {}
for c in CLASSES:
    for t, f, v in techs[c]: mi[(c, t, FU[f[2:5]])] = v
def miar(c, fu, y=2021): return mi.get((c, c + {'gasoline': 'GSL', 'diesel': 'DSL', 'LPG': 'LPG', 'electricity': 'ELE'}[fu], fu), {}).get(y, '')
for c, pr in YLD.items():
    for fu in ('gasoline', 'diesel'):
        if miar(c, fu) == '': continue
        CE[(c, fu)] = MJL[fu] * GAL / num(pr)
        leg(c, fu, 'fuel per km', 2013, miar(c, fu), round(CE[(c, fu)], 4), 'MJ per km', NAT, 'CR-DSE-2013 | CR-BEN2022', 'PDF p.36 Cuadro 11 | PDF p.41 Tabla 4', pr + ' | ' + CONV[fu], 'yes',
            'The energy ministry survey prints km per gallon by vehicle type in one table; it is turned into MJ with the litres and terajoules the 2022 balance prints for the fuel.')
        if (c, fu) in IF31:
            q = [float(x) for x in IF31[(c, fu)].split('; ')]
            leg(c, fu, 'fuel per km', 2013, miar(c, fu), round(sum(MJL[fu] * GAL / x for x in q) / len(q), 4), 'MJ per km', NAT, 'CR-DSE-2013 | CR-BEN2022', 'PDF p.31 conversion lines | PDF p.41 Tabla 4', IF31[(c, fu)] + ' | ' + CONV[fu], 'no',
                'Not chosen: the values by fuel stand only in the program lines of the survey, not in a results table' + (' (regular and super averaged).' if len(q) > 1 else '.'))
CE[('TRNBUS', 'diesel')] = 0.42 * MJL['diesel']
leg('TRNBUS', 'diesel', 'fuel per km', 2015, miar('TRNBUS', 'diesel'), round(CE[('TRNBUS', 'diesel')], 4), 'MJ per km', NAT, 'CR-ARESEP-2015 | CR-BEN2022', 'PDF p.25 | PDF p.41 Tabla 4', '0,42 | ' + CONV['diesel'], 'yes',
    'The regulator applied this consumption in litres per km to every public bus route when it set fares.')
leg('TRNBUS', 'diesel', 'fuel per km', 2021, miar('TRNBUS', 'diesel'), round(0.55 * MJL['diesel'], 4), 'MJ per km', NAT, 'CR-MINAE-BUS | CR-BEN2022', 'PDF p.20 | PDF p.41 Tabla 4', '0.55 | ' + CONV['diesel'], 'no',
    'Not chosen: measured on the diesel buses of one San Jose route at 11.86 km per hour, so it does not cover the country.')
leg('TRNBUS', 'diesel', 'fuel per km', 2013, miar('TRNBUS', 'diesel'), round(MJL['diesel'] * GAL / 30.28, 4), 'MJ per km', NAT, 'CR-DSE-2013 | CR-BEN2022', 'PDF p.36 Cuadro 11 | PDF p.41 Tabla 4', '30,28 | ' + CONV['diesel'], 'no',
    'Not chosen: the survey had no answer for buses and gave them the value of microbuses (p.31 of the document says so).')
leg('TRNBUS', 'electricity', 'fuel per km', 2021, miar('TRNBUS', 'electricity'), round(0.92 * 3.6, 3), 'MJ per km', NAT, 'CR-MINAE-BUS', 'PDF p.20', '0.92', 'yes', 'The only national measurement of an electric bus in service, in kWh per km (times 3.6).')
leg('TRNSED', 'gasoline', 'fuel per km', 2014, miar('TRNSED', 'gasoline'), round(MJL['gasoline'] / 13.5, 4), 'MJ per km', NAT, 'CR-PNE-2015 | CR-BEN2022', 'PDF p.107 | PDF p.41 Tabla 4', '13 y 14 | ' + CONV['gasoline'], 'no', 'Not chosen: it describes new imported vehicles of 2008 to 2014, not the fleet in use (middle of the printed range 13 to 14 km per litre).')
for c in ('TRNSED', 'TRNSUV', 'TRNTAX', 'TRNFRELIG', 'TRNMIC', 'TRNFREHEA'):
    if CS[c]['LPG'] > 0:
        CE[(c, 'LPG')] = None; flagged.append((c, 'LPG'))
        leg(c, 'LPG', 'fuel per km', 2021, miar(c, 'LPG'), '', 'MJ per km', NOS, why='No national office prints the consumption of vehicles on LPG; the regional table is to supply it, and the bottom-up estimate '
            + ('leaves these vehicles out meanwhile, because the model holds no LPG taxi.' if miar(c, 'LPG') == '' else 'keeps the model value meanwhile.'))
for c in ('TRNSED', 'TRNSUV', 'TRNTAX', 'TRNMOT', 'TRNFRELIG'):
    if c in ('TRNSED', 'TRNSUV', 'TRNTAX'):
        leg(c, 'hybrid', 'fuel per km', 2021, mi.get((c, c + 'HYBGSL', 'gasoline'), {}).get(2021, ''), '', 'MJ per km', NOS, why='No national office prints the consumption of hybrid vehicles; the regional table is to supply it, and the bottom-up estimate keeps the model value meanwhile.')
    leg(c, 'electricity', 'fuel per km', 2021, miar(c, 'electricity'), '', 'MJ per km', NOS, why='No national office prints the consumption of this electric vehicle class; the regional table is to supply it, and the bottom-up estimate keeps the model value meanwhile.')

# occupancy and load
OC = {'TRNSED': '1,5', 'TRNSUV': '1,6', 'TRNMOT': '1,1', 'TRNTAX': '1,2'}
for c, pr in OC.items():
    leg(c, 'all', 'occupancy or load', 2013, share[c]['occ'], num(pr), 'persons per vehicle', NAT, 'CR-DSE-2013', 'PDF p.25 Cuadro 4', pr, 'yes', 'The energy ministry survey prints the average number of occupants observed by vehicle type' + (', driver included.' if c == 'TRNTAX' else '.'))
for c, pr in (('TRNBUS', '1,9'), ('TRNMIC', '1,5')):
    leg(c, 'all', 'occupancy or load', 2013, share[c]['occ'], num(pr), 'persons per vehicle', NAT, 'CR-DSE-2013', 'PDF p.25 Cuadro 4', pr, 'no', 'Not chosen: occupants were counted at the fuel pump, where buses carry no passengers.')
    leg(c, 'all', 'occupancy or load', 2021, share[c]['occ'], '', 'persons per vehicle', NOS, why='No national office prints the average number of passengers on board; the regional table is to supply it.')
leg('TRNBUS', 'all', 'occupancy or load', 2021, share['TRNBUS']['occ'], 3.71, 'boardings per km', NAT, 'CR-MINAE-BUS', 'PDF p.20', '3.71', 'no', 'Not chosen: it counts passengers boarding per km on one route, not passengers on board.')
for c, pr in (('TRNFREHEA', '11,16'), ('TRNFRELIG', '1,86')):
    leg(c, 'all', 'occupancy or load', 2013, share[c]['occ'], num(pr), 'tonnes of capacity per vehicle', NAT, 'CR-DSE-2013', 'PDF p.26 section 4.2.1', pr, 'no', 'Not chosen: the survey prints it as average capacity, not as the load carried, so it would overstate tonne-km.')
    leg(c, 'all', 'occupancy or load', 2021, share[c]['occ'], '', 'tonnes per vehicle', NOS, why='No national office prints the average load carried; the regional table is to supply it.')
LC = ['model', 'class', 'technology_or_fuel', 'leg', 'year', 'model_value', 'candidate_value', 'unit', 'source_class', 'source_id', 'page_or_table', 'value_as_printed', 'chosen', 'choice_reason', 'assumption_sentence']
write('transport_legs.csv', LC, L)

# ------------------------------------------------------------------ bottom-up road fuel
BAL = {('diesel', 2022): ('34,439.70', 34439.70), ('gasoline', 2022): ('21,305.96; 22,192.76', 21305.96 + 22192.76), ('LPG', 2022): ('1,446.56', 1446.56)}
def chosen_fuel(y):
    out = {}
    for c in CLASSES:
        act = CF[c][y] * CK[c] / 1e9
        for fu in ('gasoline', 'diesel', 'LPG', 'electricity'):
            s = CS[c][fu]
            if s == 0: continue
            e = CE.get((c, fu))
            if e is None: e = miar(c, fu)
            if e == '': continue
            out[(c, fu)] = out.get((c, fu), 0) + act * s * e
        if CS[c]['hybrid'] > 0:
            for fu in ('gasoline', 'electricity'):
                e = mi.get((c, c + 'HYBGSL', fu), {}).get(y)
                if e is not None: out[(c, fu)] = out.get((c, fu), 0) + act * CS[c]['hybrid'] * e
    return out
B, BC = [], []
for y in BU_YEARS:
    m, h = model_fuel(y, 'floor'), chosen_fuel(y)
    for c in CLASSES:
        for fu in ('diesel', 'gasoline', 'LPG', 'electricity'):
            if m.get((c, fu)) or h.get((c, fu)):
                BC.append(dict(year=y, vehicle_class=CLASSES[c], fuel=fu, pj_model_legs=round(m.get((c, fu), 0), 4), pj_chosen_legs=round(h.get((c, fu), 0), 4)))
    for fu in ('diesel', 'gasoline', 'LPG', 'electricity'):
        a_ = sum(v for k, v in m.items() if k[1] == fu); b_ = sum(v for k, v in h.items() if k[1] == fu)
        r = dict(fuel=fu, year=y, pj_model_legs=round(a_, 3), pj_chosen_legs=round(b_, 3), pj_balance='', balance_factor='', balance_source_id='', balance_page='', balance_as_printed='', balance_class=NYS,
                 model_minus_balance_pj='', model_minus_balance_pct='', chosen_minus_balance_pj='', chosen_minus_balance_pct='',
                 note='The balance of this year could not be opened. ' if y != 2022 else '')
        if fu == 'electricity' and y == 2022:
            r.update(balance_class=NAT, balance_source_id='CR-BEN2022', balance_page='PDF p.57 row 33-a', balance_as_printed='0.00', pj_balance=0.0, balance_factor='terajoules as printed, no conversion', note='The balance prints no electricity in road transport. ')
        elif (fu, y) in BAL:
            pr, tj = BAL[(fu, y)]; p = tj / 1000
            r.update(pj_balance=round(p, 3), balance_factor='terajoules as printed, no conversion', balance_source_id='CR-BEN2022', balance_page='PDF p.57 row 33-a', balance_as_printed=pr, balance_class=NAT,
                     model_minus_balance_pj=round(a_ - p, 3), model_minus_balance_pct=round(100 * (a_ / p - 1), 1), chosen_minus_balance_pj=round(b_ - p, 3), chosen_minus_balance_pct=round(100 * (b_ / p - 1), 1))
        r['note'] += 'Fleet of the year; km and fuel split of 2021 and fuel per km of 2013 (buses 2015) held.' + (' LPG fuel per km is the model value.' if fu == 'LPG' else '') + (' Electric and hybrid fuel per km are the model values.' if fu == 'electricity' else '')
        B.append(r)
write('transport_bottom_up.csv', list(B[0]), B)
write('transport_bottom_up_by_class.csv', list(BC[0]), BC)

# ------------------------------------------------------------------ parameters
Q = []
def par(sector, p, per, c, unit, cls, sid='', page='', printed='', definition='', why='', lo='', hi='', assume=''):
    Q.append(dict(country='CR', sector=sector, parameter=p, year_or_period=per, central=c, low=lo, high=hi, unit=unit, **{'class': cls}, source_id=sid, page_or_table=page, value_as_printed=printed, definition=definition, choice_reason=why, assumption_sentence=assume))
d = 'Growth of real GDP, calendar year, national accounts with reference year 2022'
w = 'The newest official document that prints the whole revised series; its 2020 to 2024 rates average the 3.7 percent the central bank prints in its 2025 annual report.'
for y, pr in ((2021, '8,2'), (2022, '5,5'), (2023, '4,8'), (2024, '4,1'), (2025, '4,6')):
    par('economy', 'real GDP growth, observed', y, num(pr), 'percent a year', NAT, 'CR-MH-MFMP2026S', 'PDF p.63 Grafico 20 a', pr, d + ', central bank data printed by the finance ministry', w)
for y, pr in ((2024, '4,1'), (2025, '4,6')):
    par('economy', 'real GDP growth, observed (check)', y, num(pr), 'percent a year', NAT, 'CR-BCCR-MA2025', 'PDF p.17', pr, d, 'Not the row to use: it confirms the chosen series with the central bank document.')
par('economy', 'real GDP growth, average (check)', '2020-2024', 3.7, 'percent a year', NAT, 'CR-BCCR-MA2025', 'PDF p.17', '3,7', d + ', average of the five years before 2025', 'Not the row to use: it confirms the chosen series.')
for y, pr in ((2026, '3,2'), (2027, '3,3'), (2028, '3,6')):
    par('economy', 'real GDP growth, official projection', y, num(pr), 'percent a year', NAT, 'CR-BCCR-OCT2026', 'PDF p.1', pr, d + ', projection of October 2026', 'The central bank is the author of the projection and this is its latest release.')
for y, pr in ((2029, '3,6'), (2030, '3,8'), (2031, '3,7')):
    par('economy', 'real GDP growth, official projection', y, num(pr), 'percent a year', NAT, 'CR-MH-MFMP2026S', 'PDF p.56 Cuadro 21', pr, d + ', projection of the medium-term fiscal framework built on central bank data', 'The finance ministry carries the official path three years beyond the central bank release.')
par('economy', 'real GDP growth, held', '2032-2050', 3.7, 'percent a year', NAT, 'CR-MH-MFMP2026S', 'PDF p.56 Cuadro 21', '3,7', d + ', the rate of 2031 held', 'The last official year is 2031 and its rate is held to 2050.')
for y, pr in ((2026, '3,4'), (2027, '3,5'), (2028, '3,5')):
    par('economy', 'real GDP growth, official projection (candidate)', y, num(pr), 'percent a year', NAT, 'CR-MH-MFMP2026S', 'PDF p.56 Cuadro 21', pr, d, 'Not chosen: it rests on the July 2026 projection that the central bank replaced in October.')
for y, pr in ((2026, '3.5'), (2027, '3.6'), (2028, '3.7'), (2029, '3.9'), (2030, '4.0'), (2031, '4.0')):
    par('economy', 'real GDP growth, official projection (candidate)', y, float(pr), 'percent a year', NAT, 'CR-MH-MFMP2026A', 'PDF p.82 Cuadro 36', pr, d, 'Not chosen: first edition of the framework, replaced in September 2026.')
POP = {2021: '5 077 667', 2022: '5 104 907', 2023: '5 135 912', 2024: '5 164 860', 2025: '5 191 823', 2026: '5 217 295', 2027: '5 241 449', 2028: '5 263 912', 2029: '5 284 616', 2030: '5 303 115', 2031: '5 319 393', 2032: '5 334 186',
       2033: '5 348 122', 2034: '5 361 936', 2035: '5 375 045', 2036: '5 387 338', 2037: '5 398 339', 2038: '5 407 991', 2039: '5 416 650', 2040: '5 423 898', 2041: '5 429 961', 2042: '5 434 572', 2043: '5 438 002', 2044: '5 439 639',
       2045: '5 439 395', 2046: '5 436 984', 2047: '5 432 644', 2048: '5 426 003', 2049: '5 417 124', 2050: '5 405 872'}
for y, pr in POP.items():
    par('population', 'total population', y, int(num(pr)), 'persons', NAT, 'CR-INEC-POB', 'PDF p.43 Cuadro 3.11' if y < 2023 else 'PDF p.54 Cuadro 4.1', pr, 'Resident population at 30 June, ' + ('estimate' if y < 2023 else 'projection') + ' of July 2024', 'The statistics institute publishes one national projection, year by year beyond 2050.')
HH = {2021: ('CR-INEC-AE2122', 'PDF p.369 Cuadro 9.1', '1 666 276', '3,09'), 2022: ('CR-INEC-AE2122', 'PDF p.369 Cuadro 9.1', '1 734 039', '3,00'), 2023: ('CR-INEC-AE2223', 'PDF p.353 Cuadro 11.1', '1 790 029', '2,94'),
      2024: ('CR-INEC-AE2425', 'PDF p.464 Cuadro 11.1', '1 821 955', '2,91'), 2025: ('CR-INEC-AE2425', 'PDF p.465 Cuadro 11.1', '1 889 698', '2,8')}
for y, (sid, pg, h, m) in HH.items():
    par('population', 'households', y, int(num(h)), 'households', NAT, sid, pg, h, 'Households of the national household survey of July, without domestic staff and lodgers', 'The yearly household survey prints the number.')
    par('population', 'persons per household', y, num(m), 'persons per household', NAT, sid, pg, m, 'Members per household, same survey and coverage', 'The yearly household survey prints the number.')
EL = '''2021 10 239 10 239 10 239 4.9 4.9 4.9
2022 10 644 10 644 10 644 4.0 4.0 4.0
2023 11 131 11 131 11 131 4.6 4.6 4.6
2024 11 437 11 598 11 762 2.8 4.2 5.7
2025 11 797 11 991 12 168 3.2 3.4 3.4
2026 12 146 12 354 12 540 3.0 3.0 3.1
2027 12 527 12 672 12 829 3.1 2.6 2.3
2028 12 763 13 022 13 268 1.9 2.8 3.4
2029 12 990 13 366 13 707 1.8 2.6 3.3
2030 13 197 13 695 14 144 1.6 2.5 3.2
2031 13 379 14 011 14 562 1.4 2.3 3.0
2032 13 544 14 320 14 972 1.2 2.2 2.8
2033 13 704 14 621 15 374 1.2 2.1 2.7
2034 13 864 14 915 15 760 1.2 2.0 2.5
2035 14 010 15 196 16 118 1.1 1.9 2.3
2036 14 143 15 460 16 458 1.0 1.7 2.1
2037 14 267 15 705 16 777 0.9 1.6 1.9
2038 14 369 15 932 17 057 0.7 1.4 1.7
2039 14 458 16 139 17 327 0.6 1.3 1.6
2040 14 544 16 327 17 575 0.6 1.2 1.4'''
for ln in EL.split('\n'):
    t = ln.split(); y = int(t[0]); e = [t[i] + ' ' + t[i + 1] for i in (1, 3, 5)]; r = t[7:]
    proj = y > 2023
    par('electricity', 'national electricity sales' + (', medium case of the plan' if proj else ', observed'), y, int(num(e[1])), 'GWh', NAT, 'CR-ICE-PEG2024', 'PDF p.77 Tabla 6.2', '; '.join(e) if proj else e[1],
        'Energy sold to final users of the national system, no split by sector' + ('; low and high are the plan low and high cases' if proj else ''), 'The plan of the national operator is the only official path and the medium case is its reference.', int(num(e[0])) if proj else '', int(num(e[2])) if proj else '')
    par('electricity', 'growth of national electricity sales', y, float(r[1]), 'percent a year', NAT, 'CR-ICE-PEG2024', 'PDF p.78 Tabla 6.3', '; '.join(x + '%' for x in r) if proj else r[1] + '%', 'Yearly change of the sales above' + (' (low; medium; high)' if proj else ''), 'Printed beside the sales in the same plan.', float(r[0]) if proj else '', float(r[2]) if proj else '')
par('electricity', 'growth of national electricity sales, held', '2041-2050', 1.2, 'percent a year', NAT, 'CR-ICE-PEG2024', 'PDF p.78 Tabla 6.3', '0.6%; 1.2%; 1.4%', 'Rate of 2040 held (low; medium; high)', 'The last year of the plan is 2040 and its rate is held to 2050.', 0.6, 1.4)
CK_ = {2019: ('CR-INEC-AE1920', 'PDF p.361 Cuadro 11.6', '1 578 161', '784 883', '722 245', '62 982'), 2020: ('CR-INEC-AE2021', 'PDF p.386 Cuadro 11.6', '1 581 585', '763 433', '745 012', '65 758'),
       2021: ('CR-INEC-AE2122', 'PDF p.420 Cuadro 11.6', '1 650 361', '782 001', '794 770', '64 455'), 2022: ('CR-INEC-AE2122', 'PDF p.420 Cuadro 11.6', '1 722 602', '827 279', '829 089', '59 796'),
       2023: ('CR-INEC-AE2324', 'PDF p.472 Cuadro 13.6', '1 778 254', '846 195', '869 876', '54 413'), 2024: ('CR-INEC-AE2425', 'PDF p.525 Cuadro 13.6', '1 808 710', '850 413', '905 823', '45 820'),
       2025: ('CR-INEC-AE2425', 'PDF p.525 Cuadro 13.6', '1 873 372', '858 433', '967 356', '39 884')}
HV = 3708.65 / 204  # MJ per kg, from the terajoules and kilotonnes of firewood printed in the 2022 balance
USE = 195.88 * 12   # kg per dwelling that uses wood, a year
F = []
for y, (sid, pg, tot, ele, gas, wood) in CK_.items():
    T = num(tot)
    dd = 'occupied dwellings by main energy source for cooking, national household survey of July; wood includes charcoal; urban and rural are not printed'
    par('residential', 'dwellings cooking mainly with wood or charcoal', y, int(num(wood)), 'dwellings', NAT, sid, pg, wood, 'Number of ' + dd, 'The yearly household survey prints the number in the same table every year.')
    for nm, v in (('wood or charcoal', wood), ('gas (LPG)', gas), ('electricity', ele)):
        par('residential', f'share of dwellings cooking mainly with {nm}', y, round(100 * num(v) / T, 2), 'percent of occupied dwellings', NAT, sid, pg, v + '; ' + tot, 'Share of ' + dd, 'Division of two numbers printed in one table.')
    F.append(dict(survey_year=y, occupied_dwellings=int(T), wood_dwellings=int(num(wood)), wood_share_pct=round(100 * num(wood) / T, 2), gas_share_pct=round(100 * num(gas) / T, 2), electricity_share_pct=round(100 * num(ele) / T, 2),
                  use_kg_per_dwelling_a_year=round(USE, 1), heating_value_mj_per_kg=round(HV, 2), computed_firewood_pj=round(num(wood) * USE * HV / 1e9, 3),
                  balance_pj={2022: 3.709}.get(y, ''), balance_note={2022: 'all firewood of the country, printed under other uses not identified; the residential row of the balance is 0.00 (source CR-BEN2022, PDF p.57)'}.get(y, 'balance of this year not opened'), model_row_pj=0.0))
F.insert(0, dict(survey_year=2018, wood_dwellings='', computed_firewood_pj='', balance_pj=2.454, balance_note='residential firewood, 2,453.82 TJ (source CR-BEN2018, row 33); the household survey of 2018 was not opened', model_row_pj=''))
write('firewood_check.csv', ['survey_year', 'occupied_dwellings', 'wood_dwellings', 'wood_share_pct', 'gas_share_pct', 'electricity_share_pct', 'use_kg_per_dwelling_a_year', 'heating_value_mj_per_kg', 'computed_firewood_pj', 'balance_pj', 'balance_note', 'model_row_pj'], F)
par('residential', 'firewood use per dwelling that uses wood', 2018, round(USE, 1), 'kg a year', NAT, 'CR-SEPSE-RES2018', 'PDF p.89 Tabla 22', '195,88', 'Average of dwellings that use wood, urban and rural together, 195.88 kg a month times 12; moisture not stated', 'The latest national survey that weighs it, with the same question as the survey of 2012.')
par('residential', 'firewood use per dwelling that uses wood (candidate)', 2012, round(306.81 * 12, 1), 'kg a year', NAT, 'CR-DSE-RES2012', 'PDF p.65', '306,81', 'Same definition, 306.81 kg a month times 12', 'Not chosen: the survey of 2018 is later and reports the fall since 2012.')
par('residential', 'firewood use per dwelling that uses wood, urban (candidate)', 2018, 1728.0, 'kg a year', NAT, 'CR-SEPSE-RES2018', 'PDF p.89 Tabla 22', '144,00', 'Urban dwellings that use wood, kg a month times 12', 'Not chosen: the cooking fuel table has no urban and rural split to apply it to.')
par('residential', 'firewood use per dwelling that uses wood, rural (candidate)', 2018, 2610.0, 'kg a year', NAT, 'CR-SEPSE-RES2018', 'PDF p.89 Tabla 22', '217,50', 'Rural dwellings that use wood, kg a month times 12', 'Not chosen: the cooking fuel table has no urban and rural split to apply it to.')
par('residential', 'heating value of firewood', 2022, round(HV, 2), 'MJ per kg', NAT, 'CR-BEN2022', 'PDF p.43', '3 708. 65; 204', 'Terajoules divided by kilotonnes of firewood', 'It follows from two numbers the balance prints on one line.')
par('residential', 'dwellings that use firewood, any use (candidate)', 2012, 11.2, 'percent of dwellings', NAT, 'CR-DSE-RES2012', 'PDF p.66', '11,2', 'Dwellings that use wood for cooking, as main or second fuel', 'Not chosen: it counts second stoves, while the yearly household survey counts the main fuel.')
par('residential', 'dwellings cooking mainly with firewood (candidate)', 2012, 9.1, 'percent of dwellings', NAT, 'CR-DSE-RES2012', 'PDF p.45', '9,1', 'Dwellings that cook with wood', 'Not chosen: one wave only, while the household survey of the statistics institute repeats every year.')
par('residential', 'dwellings that use firewood, any use (candidate)', 2018, 1.15, 'percent of dwellings', NAT, 'CR-SEPSE-RES2018', 'PDF p.87 Tabla 21', '1,15', 'Dwellings that use wood', 'Not chosen: small sample, a quarter of the share the household survey of the statistics institute prints for 2019.')
par('residential', 'firewood in the national balance, residential', 2018, 2.454, 'PJ', NAT, 'CR-BEN2018', 'sheet bal2018 cell D33', '2453.82', 'Final use of firewood in dwellings', 'Check value for dwellings times use per dwelling.')
par('residential', 'firewood in the national balance, not identified', 2022, 3.709, 'PJ', NAT, 'CR-BEN2022', 'PDF p.57 row 36', '3,708.65', 'All firewood of the country, printed under other uses not identified', 'Check value: the 2022 balance prints no residential firewood.')
for fu, per in (('diesel', '34 584.99 TJ over 967 799 496 litres'), ('gasoline', 'regular and super together'), ('LPG', '1 446.56 TJ over 56 626 646.75 litres')):
    par('transport', f'energy content of {fu}', 2022, round(MJL[fu], 3), 'MJ per litre', NAT, 'CR-BEN2022', 'PDF p.41 Tabla 4', {**CONV, 'LPG': '56 626 646.75; 1 446.56'}[fu], 'Terajoules divided by litres sold to transport (' + per + ')', 'It is the factor the publisher of the balance used, read from its own table.')
par('transport', 'elasticity of passenger or freight activity to GDP', '', '', '', NOS, definition='The VII national energy plan and the generation expansion plan were searched and print none', why='No national plan read prints an elasticity; the regional table is to supply it.')
PC = ['country', 'sector', 'parameter', 'year_or_period', 'central', 'low', 'high', 'unit', 'class', 'source_id', 'page_or_table', 'value_as_printed', 'definition', 'choice_reason', 'assumption_sentence']
write('parameters.csv', PC, Q)

# GDP cells of the model and what replaces them
proj = openpyxl.load_workbook(os.path.join(T1, 'A2_Extra_Inputs', 'A-Xtra_Projections.xlsx'), data_only=True)['Projections']
new = {int(q['year_or_period']): q['central'] for q in Q if q['parameter'] in ('real GDP growth, observed', 'real GDP growth, official projection')}
G = []
for r in list(proj.iter_rows(values_only=True))[1:]:
    y = r[0]; G.append(dict(year=y, model_gdp_growth_pct=r[1], e_passenger=round(r[2], 4), e_freight=round(r[3], 4), e_public=round(r[6], 4), sourced_gdp_growth_pct=new.get(y, 3.7), difference_points=round(new.get(y, 3.7) - r[1], 3)))
write('gdp_model_against_sourced.csv', list(G[0]), G)
write('gdp_cells.csv', ['file', 'sheet', 'holds', 'read_by', 'replaced_by'], [
    dict(file='A2_Extra_Inputs/A-Xtra_Projections.xlsx', sheet='Projections', holds='column Variation_GDP 2022 to 2050, with e_Passenger, e_Freight and e_Public', read_by='A2_Compiler_CostaRica.py, the four transport demands', replaced_by='parameters.csv, real GDP growth 2022 to 2050'),
    dict(file='_GDP_Ref.xlsx', sheet='GDP', holds='GDP level 2018 to 2050 and growth; not Costa Rica data', read_by='B1_Base_Scenarios_Adj_Parallel_CostaRica.py, only to divide cost results by GDP', replaced_by='the same growth series applied to a Costa Rica GDP level; the level was not part of this job'),
    dict(file='_GDP_Ref.xlsx', sheet='Elasticities and Intensities', holds='elasticities 2019 to 2024 and electricity and fossil intensities', read_by='not read by the A2 compiler or the B1 runner', replaced_by='none needed'),
    dict(file='A2_Extra_Inputs/NDC_CR_20250623.xlsx', sheet='Projections', holds='a copy of the columns of A-Xtra_Projections.xlsx', read_by='no script of the model names this file', replaced_by='same as A-Xtra_Projections.xlsx if it is kept'),
    dict(file='A1_Outputs/A-O_Demand.xlsx', sheet='Demand_Projection', holds='no GDP value; the projection mode of four rows names GDP coupling', read_by='A2_Compiler_CostaRica.py', replaced_by='no change')])
write('sources.csv', ['source_id', 'title', 'issuer', 'class_of_source', 'year', 'URL', 'download_file_name', 'pages_or_tables_used'], [S[k] for k in S])
M = [('https://www.minae.go.cr/energia/ben/', 'Balance Energetico Nacional de Costa Rica, 2021, 2023 and 2024 (MINAE)', 'road diesel, gasoline and LPG of 2021, 2023 and 2024 beside the bottom-up estimate; residential firewood of those years'),
     ('https://sepse.go.cr/wp-content/uploads/2022/12/Balance_Energetico_Nacional_2021_221110.xlsx', 'Balance Energetico Nacional 2021, workbook (SEPSE)', 'road fuel of the base year; the host name no longer resolves and the web archive holds no copy'),
     ('https://repositorio.mopt.go.cr/collections/8f9fcd96-94b8-4399-b3ba-6a9e108095c6', 'Anuario Estadistico del Sector Obras Publicas y Transportes 2021, 2022, 2023 (MOPT)', 'fleet by type and fuel from the ministry itself, bus passengers and freight; the site asks for a browser check'),
     ('https://repositorio.mopt.go.cr/', 'Plan Nacional de Transportes 2011-2035 (MOPT)', 'elasticity of passenger and freight activity to GDP, average load of trucks, occupancy of buses'),
     ('http://www.pgrweb.go.cr/DOCS/NORMAS/1/NOVIGEN/S/2010-2019/2015-2019/2016/13D46/15E3D3.HTML', 'RJD-035-2016, ordinary fare method for buses (ARESEP), Cuadro 14 and Cuadro 15', 'bus diesel use per km by type of route in force since 2016; the page opens but its tables are images that are missing'),
     ('https://www.rtv.co.cr/wp-content/uploads/AnuarioRiteve2020.pdf', 'Anuario 2020, Revision Tecnica Vehicular (Riteve SyC)', 'km by vehicle type in 2020'),
     ('https://inec.cr/wwwisis/documentos/INEC/CensosBorrar/2011%20-%20Censo%20Nacional%20de%20Poblaci%F3n%20y%20Vivienda/Caracteristicas_Viviendas_TOMO_I.pdf', 'Censo 2011, Caracteristicas de las viviendas, tomo I (INEC)', 'cooking fuel by urban and rural area in 2011; the site refuses scripts'),
     ('https://inec.cr/', 'Censo 2022 and household survey tables 2010 to 2018, dwellings by cooking fuel and area (INEC)', 'the wood share before 2019 and its urban and rural split'),
     ('https://unfccc.int/sites/default/files/resource/DIN%201990-2021%20(6).pdf', 'Inventario nacional de emisiones 1990-2021 (Instituto Meteorologico Nacional)', 'a second national value of fuel per km and distance by vehicle class; the site asks for a browser check'),
     ('https://gee.bccr.fi.cr/indicadoreseconomicos/Cuadros/frmVerCatCuadro.aspx?idioma=1&CodCuadro=5782', 'National accounts database, real GDP (BCCR)', 'unrounded growth rates 2021 to 2025')]
write('manual_downloads.csv', ['URL', 'title', 'what_it_would_settle'], [dict(zip(('URL', 'title', 'what_it_would_settle'), m)) for m in M])

if __name__ == '__main__':
    print('legs', len(L), 'parameters', len(Q), 'sources', len(S))
    print(pd.DataFrame(ident).to_string()); pd.set_option('display.width', 220)
    print(pd.DataFrame(B)[['fuel', 'year', 'pj_model_legs', 'pj_chosen_legs', 'pj_balance', 'model_minus_balance_pct', 'chosen_minus_balance_pct']].to_string())
    x = pd.DataFrame(BC); print(x[x.year == 2022].to_string()); print(pd.DataFrame(F).iloc[:, :10].to_string())
    print('flagged', flagged, 'km', round(km_other), round(km_heavy), 'MJ/l', MJL, 'HV', HV)
