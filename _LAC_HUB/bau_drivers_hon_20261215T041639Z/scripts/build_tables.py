"""Build transport_legs.csv, transport_bottom_up.csv, parameters.csv, firewood_check.csv and model_inventory.csv.

usage: python -I build_tables.py <clone root> <job folder>
Reads the compiled BAU files of HON_ENERGY (read only), the values read on the pages
(data_read.py) and the survey results (ephpm_cooking.csv, ephpm_vehicles.csv)."""
import sys, os, csv, math
import pandas as pd, openpyxl
ROOT, JOB = sys.argv[1:3]
exec(open(os.path.join(JOB, 'scripts', 'data_read.py'), encoding='utf-8').read())
M = os.path.join(ROOT, 'areas', 'Honduras', 'HON_ENERGY'); B = os.path.join(M, 'B1_Output_Params', 'BAU')
rd = lambda n: pd.read_csv(os.path.join(B, n + '.csv'))
def out(name, rows, cols):
    with open(os.path.join(JOB, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    print(name, len(rows))
r6 = lambda x: '' if x is None or x == '' else float('%.6g' % x)

# ---- model side -------------------------------------------------------------------------
ws = openpyxl.load_workbook(os.path.join(M, 'A1_Outputs', 'A-O_Demand.xlsx'), data_only=True)['Demand_Projection']
H = {c.value: i for i, c in enumerate(ws[1])}; CL = {}; DEM = {}; dem = None
for row in ws.iter_rows(min_row=2, values_only=True):
    if row[0] == 'Demand' and str(row[1]).startswith('E6TD'): dem = row[1]; DEM[dem] = row[H[2018]] if 2018 in H else row[10]
    elif row[0] == 'Share': CL[row[1]] = dict(dem=dem, name=row[2], fleet=row[H['Ref.Cap.BY']], occ=row[H['Ref.OAR.BY']], km=row[H['Ref.km.BY']])
iar, oar, res, sad = rd('InputActivityRatio'), rd('OutputActivityRatio'), rd('ResidualCapacity'), rd('SpecifiedAnnualDemand')
val = lambda d, **k: d.loc[(d[list(k)] == pd.Series(k)).all(axis=1), 'Value'].sum()
E5 = {t: iar[(iar.TECHNOLOGY == t) & (iar.YEAR == 2018)].FUEL.iloc[0] for t in CL}
TECH = {t: sorted(set(oar[oar.FUEL == f].TECHNOLOGY)) for t, f in E5.items()}
FU = lambda f: {'DSL': 'diesel', 'GSL': 'gasoline', 'LPG': 'LPG', 'ELE': 'electricity', 'HYD': 'hydrogen'}[f[2:5]]
split, inv = {}, []
for t in CL:
    tot = sum(val(res, TECHNOLOGY=x, YEAR=2018) for x in TECH[t])
    for x in TECH[t]:
        rc = val(res, TECHNOLOGY=x, YEAR=2018)
        if rc > 0: split.setdefault(t, {})[x] = rc / tot
        for f in sorted(set(iar[iar.TECHNOLOGY == x].FUEL)):
            inv.append(dict(model='HON_ENERGY', vehicle_class=CL[t]['name'], technology=x, fuel=FU(f), base_year=2018, fleet=CL[t]['fleet'], occupancy_or_load=CL[t]['occ'], km_a_year=CL[t]['km'],
                fuel_per_km_2018=r6(val(iar, TECHNOLOGY=x, FUEL=f, YEAR=2018)), fuel_per_km_2030=r6(val(iar, TECHNOLOGY=x, FUEL=f, YEAR=2030)), fuel_per_km_2050=r6(val(iar, TECHNOLOGY=x, FUEL=f, YEAR=2050)), base_year_share_of_class=r6(rc / tot)))
out('model_inventory.csv', inv, list(inv[0]))
print('IDENTITY 1: demand = sum fleet x occupancy x km')
for d in DEM:
    s = sum(c['fleet'] * c['occ'] * c['km'] for c in CL.values() if c['dem'] == d) / 1e9
    print('  ', d, 'workbook %.6f compiled %.6f sum %.6f' % (DEM[d], val(sad, FUEL=d, YEAR=2018), s))
IAR = {x: iar[(iar.TECHNOLOGY == x) & (iar.YEAR == 2018)].iloc[0] for t in split for x in split[t]}
def model_fuel(y):
    """class activity from the compiled demand, fixed class shares and fuel split of the base year"""
    o = {'gasoline': 0, 'diesel': 0, 'LPG': 0}; act = {}
    for t, c in CL.items():
        share = c['fleet'] * c['occ'] * c['km'] / 1e9 / DEM[c['dem']]
        act[t] = val(sad, FUEL=c['dem'], YEAR=y) * share / c['occ']
        for x, s in split[t].items(): o[FU(IAR[x].FUEL)] += act[t] * s * IAR[x].Value
    return o, act
lo = rd('TotalTechnologyAnnualActivityLowerLimit')
print('IDENTITY 2: 2018 road fuel, activity x fuel per km'); print('  ', model_fuel(2018)[0])
fl = {}
for t in split:
    for x in split[t]: fl[FU(IAR[x].FUEL)] = fl.get(FU(IAR[x].FUEL), 0) + val(lo, TECHNOLOGY=x, YEAR=2018) * IAR[x].Value
print('   at the compiled activity floors', fl)
leg2 = {}
for t, c in CL.items():
    for x, s in split[t].items(): leg2[FU(IAR[x].FUEL)] = leg2.get(FU(IAR[x].FUEL), 0) + c['fleet'] * c['km'] / 1e9 * s * IAR[x].Value
print('   fleet x km x split x fuel per km', leg2)

# ---- chosen legs ------------------------------------------------------------------------
A, MO, SU, BT, BP, MI, TX, HE, LI = ('Techs_Auto', 'Techs_Motos', 'Techs_SUV', 'Techs_Buses_Tur', 'Techs_Buses_Pub', 'Techs_Buses_Micro', 'Techs_Taxi', 'Techs_He_Freight', 'Techs_Li_Freight')
MAP = {A: [('Turismo', 1)], SU: [(k, i) for k in ('Camioneta', 'Jeep', 'PickUp') for i in (0, 1)], BP: [('Autobus', 0), ('Autobus', 1)], MI: [('Microbus', 0), ('Microbus', 1)],
       TX: [('Turismo', 0)], HE: [(k, i) for k in ('Cabezal', 'Volqueta', 'Grua') for i in (0, 1)], LI: [(k, i) for k in ('Camion', 'Panel', 'Furgoneta') for i in (0, 1)]}
def fleet(t, y):
    d = BCH[y][2]
    if t == MO: return d['Motos'], 'Motocicletas %s' % format(d['Motos'], ',')
    if t not in MAP: return None, ''
    it = [(k, i, d[k][i]) for k, i in MAP[t]]
    return sum(v for *_, v in it), '; '.join('%s (%s) %s' % ({'PickUp': 'Pick up', 'Camion': 'Camión', 'Autobus': 'Autobús', 'Microbus': 'Microbús', 'Grua': 'Grúa'}.get(k, k), ('Alquiler', 'Particular')[i], format(v, ',')) for k, i, v in it)
KM = {A: (30, 'vehículos eléctricos de uso particular: un recorrido diario de 30 km'), SU: (30, 'vehículos eléctricos de uso particular: un recorrido diario de 30 km'), MO: (20, 'motocicletas: un recorrido de 20 km por día'), MI: (60, 'microbuses: un recorrido de 60 km por día'),
      HE: (50, 'camiones de carga: recorrido por día de 50 km'), LI: (50, 'camiones de carga: recorrido por día de 50 km')}
T1 = 'PDF p.26-27 (printed 26-27), Tabla 1'
FE = {'TRAUTGSL': 93.7, 'TRSUVGSL': 103.1, 'TRSUVDSL': 100.1, 'TRMOTGSL': 42.2, 'TRBPUDSL': 460.6, 'TRMBSDSL': 330.4, 'TRMBSGSL': 187.4, 'TRTAXGSL': 93.7, 'TRTAXLPG': 90.6}
FEN = {'TRAUTGSL': 'Turismo (Gasolina)', 'TRSUVGSL': 'Camionetas y SUV (Gasolina) and Pick Up and JEEPS (Gasolina)', 'TRSUVDSL': 'Camionetas y SUV (Diésel) and Pick Up and JEEPS (Diésel)', 'TRMOTGSL': 'Motocicleta (Gasolina)', 'TRBPUDSL': 'Bus (Diésel)', 'TRMBSDSL': 'Microbús (Diésel)', 'TRMBSGSL': 'Microbús (Gasolina)', 'TRTAXGSL': 'Taxi (Gasolina)', 'TRTAXLPG': 'Taxi (GLP)'}
SP = {A: {'TRAUTGSL': (311.8, 311.8)}, SU: {'TRSUVGSL': (165.9 + 240.2, 585.4), 'TRSUVDSL': (26.2 + 153.1, 585.4)}, MO: {'TRMOTGSL': (848.8, 848.8)}, BP: {'TRBPUDSL': (32.7, 32.7)}, MI: {'TRMBSDSL': (11.2, 18.8), 'TRMBSGSL': (7.6, 18.8)}, TX: {'TRTAXGSL': (38.0, 50.1), 'TRTAXLPG': (12.1, 50.1)}}
SPV = {'TRAUTGSL': 'Turismo: Gasolina 311.8 thousand, no other fuel above zero', 'TRSUVGSL': 'Gasolina 165.9 and 240.2 thousand; Diésel 26.2 and 153.1 thousand', 'TRSUVDSL': 'Diésel 26.2 and 153.1 thousand; Gasolina 165.9 and 240.2 thousand', 'TRMOTGSL': 'Motocicleta: Gasolina 848.8 thousand, electric 0.0', 'TRBPUDSL': 'Bus: Diésel 32.7 thousand, other fuels 0.0', 'TRMBSDSL': 'Diésel 11.2 thousand; Gasolina 7.6 thousand', 'TRMBSGSL': 'Gasolina 7.6 thousand; Diésel 11.2 thousand', 'TRTAXGSL': 'Gasolina 38.0 thousand; GLP 12.1 thousand', 'TRTAXLPG': 'GLP 12.1 thousand; Gasolina 38.0 thousand'}
OC = {A: (2.0, 'Turismo'), SU: (2.0, 'Camionetas y SUV; Pick Up and JEEPS'), MO: (2.0, 'Motocicleta'), BP: (45.0, 'Bus'), MI: (25.0, 'Microbús'), TX: (4.0, 'Taxi')}
L = []
def leg(t, tech, what, y, mv, cv, unit, cls, sid, pg, vp, ch, why, ass=''):
    L.append(dict(model='HON_ENERGY', vehicle_class=CL[t]['name'], technology_or_fuel=tech, leg=what, year=y, model_value=r6(mv), candidate_value=r6(cv), unit=unit, source_class=cls, source_id=sid, page_or_table=pg, value_as_printed=vp, chosen=ch, choice_reason=why, assumption_sentence=ass))
NO, IO, NS = 'national official', 'international official', 'no source'
WHYF = 'The central bank prints the registry count of vehicles in circulation by plate and type for every year from 2018 to 2025 in one table, so the same page gives the same number next year.'
EXTRA = {A: ' Private cars are Turismo with a private plate.', SU: ' The class takes camionetas, jeeps and pick-ups together, the grouping that gives the model value.', MO: '', BP: ' Both plates are taken because the registry prints no route type.', MI: '', TX: ' Taxis are Turismo with a hire plate, which also covers rental cars.',
         HE: ' Tractor heads, tippers and cranes have an engine; the 24,236 trailers of 2018 are a separate row and are left out.', LI: ' Trucks (Camión) and closed goods vans are the single-unit goods vehicles of the table.'}
INE = {2018: (361578, 401423, 180529, 71210, 68516, 46057, 752250), 2019: (379626, 413591, 199665, 74510, 71800, 47652, 857349), 2020: (390908, 424524, 214443, 77325, 74314, 48532, 951209), 2021: (405075, 436860, 241251, 88869, 82365, 50085, 1084706)}
for t, c in CL.items():
    for y in YEARS:
        v, txt = fleet(t, y)
        if v is None: continue
        leg(t, 'all', 'fleet', y, c['fleet'] if y == 2018 else None, v, 'vehicles', NO, BCH[y][0], BCH[y][1], txt, 'yes', WHYF + EXTRA[t])
    for y, (tu, pj, ca, cm, pe, bu, mt) in INE.items():
        x = {A: (tu, 'Turismo %s' % format(tu, ',')), SU: (pj + ca, 'Pick up y Jeep %s; Camionetas de lujo y trabajo %s' % (format(pj, ','), format(ca, ','))), LI: (cm, 'Camión %s' % format(cm, ',')), HE: (pe, 'Vehículos pesados %s' % format(pe, ',')), BP: (bu, 'Buses y similares %s' % format(bu, ',')), MO: (mt, 'Motocicletas %s' % format(mt, ','))}.get(t)
        if x: leg(t, 'all', 'fleet', y, c['fleet'] if y == 2018 else None, x[0], 'vehicles', NO, 'SEN-ENME2023', 'PDF p.15, Tabla 1 (INE)', x[1], 'no', {HE: 'The category includes trailers, semitrailers and tanks without an engine (INE glossary), so it does not count trucks. Its 2019 value is the number the model holds for heavy and for light trucks.', BP: 'The category mixes buses, minibuses and goods vans.', A: 'Hire and private cars are not separated and the series stops in 2021.'}.get(t, 'The series stops in 2021.'))
    s19 = {A: 311800, SU: 585400, MO: 848800, BP: 32700, MI: 18800, TX: 50100}.get(t)
    if s19: leg(t, 'all', 'fleet', 2019, None, s19, 'vehicles', NO, 'SEN-ELECTROMOV', T1, {A: '311.8 thousand', SU: '165.9 + 26.2 + 240.2 + 153.1 thousand', MO: '848.8 thousand', BP: '32.7 thousand', MI: '11.2 + 7.6 thousand', TX: '38.0 + 12.1 thousand'}[t], 'no', 'One year only, and the study says it split the registry data with its own assumptions.')
    if t == BT: leg(t, 'all', 'fleet', 2018, c['fleet'], None, 'vehicles', NS, '', '', '', 'no', 'The registry tables have one bus type and no tourism type; the model value is kept in the sourced estimate and flagged.', 'Tourism buses are part of the 31,216 buses in circulation in 2018 (hire and private plates), because the vehicle registry records one bus type only; check: the energy secretariat puts the whole bus fleet of 2019 at 32.7 thousand.')
    if t in KM:
        d, q = KM[t]
        leg(t, 'all', 'km a year', 2024, c['km'], d * 365, 'km per vehicle a year', NO, 'ODS-PIEG2026-ANX', 'PDF p.36 (Página 36 de 56), section C.2.3', q, 'yes', 'It is the only national document read that prints a distance for this type of vehicle; daily distance times 365.' + (' The same figure serves pick-ups and jeeps because the plan gives one value for private vehicles.' if t == SU else '') + (' The plan gives one value for cargo trucks and no split by size.' if t in (HE, LI) else ''))
    else: leg(t, 'all', 'km a year', 2018, c['km'], None, 'km per vehicle a year', NS, '', '', '', 'no', 'No national document read prints a distance for this type of vehicle; left to the regional table, model value kept in the sourced estimate and flagged.')
    for x, s in split[t].items():
        f = FU(IAR[x].FUEL); mv = IAR[x].Value
        if x in FE: leg(t, f, 'fuel per km', 2019, mv, FE[x] * 0.036, 'MJ per km', NO, 'SEN-ELECTROMOV', T1, '%s: %s kWh/100 km' % (FEN[x], FE[x]), 'yes', 'It is the only national document read that prints fuel use per distance by vehicle type and fuel; kWh per 100 km times 0.036 gives MJ per km.')
        else: leg(t, f, 'fuel per km', 2018, mv, None, 'MJ per km', NS, '', '', '', 'no', 'The national table has no row for this vehicle and fuel; left to the regional table, model value kept in the sourced estimate and flagged.' if not (t == A) else 'The national table gives all private cars as gasoline, so this technology has no activity in the sourced estimate.')
        if t in SP: 
            n, dd = SP[t].get(x, (0, 1)); leg(t, f, 'fuel split', 2019, s, n / dd, 'share of the class', NO, 'SEN-ELECTROMOV', T1, SPV.get(x, 'Turismo (Diésel): no row printed'), 'yes', 'The same table counts each type by fuel from registry data.')
        else: leg(t, f, 'fuel split', 2018, s, None, 'share of the class', NS, '', '', '', 'no', 'No national document read prints this class by fuel; left to the regional table, model value kept in the sourced estimate and flagged.')
    if t in OC: leg(t, 'all', 'occupancy or load', 2019, c['occ'], OC[t][0], 'persons per vehicle', NO, 'SEN-ELECTROMOV', T1, '%s: Factor de carga %s pasaj/vehíc' % (OC[t][1], OC[t][0]), 'yes', 'It is the only national document read that prints passengers per vehicle by type.' + (' The figure equals a seat count, so it may overstate average occupancy; fuel does not depend on it.' if t in (BP, MI, TX) else ''))
    else: leg(t, 'all', 'occupancy or load', 2018, c['occ'], None, 'tonnes per vehicle' if t in (HE, LI) else 'persons per vehicle', NS, '', '', '', 'no', 'No national document read prints this value; left to the regional table.')
out('transport_legs.csv', L, list(L[0]))

# ---- bottom-up --------------------------------------------------------------------------
G = ['gasoline', 'diesel', 'LPG']; BU = []; DET = []
def sourced_fuel(y):
    o = dict.fromkeys(G, 0.0)
    for t, c in CL.items():
        n = fleet(t, y)[0] or c['fleet']; km = KM[t][0] * 365 if t in KM else c['km']
        sp = {x: a / b for x, (a, b) in SP[t].items()} if t in SP else split[t]
        for x, s in sp.items():
            e = FE[x] * 0.036 if x in FE else IAR[x].Value; pj = n * km / 1e9 * s * e; o[FU(IAR[x].FUEL)] += pj
            DET.append(dict(year=y, vehicle_class=c['name'], fuel=FU(IAR[x].FUEL), fleet=n, km_a_year=km, fuel_split=r6(s), mj_per_km=r6(e), pj=r6(pj),
                model_value_kept=' '.join(k for k, b in (('fleet', t == BT), ('km', t not in KM), ('fuel per km', x not in FE), ('split', t not in SP)) if b)))
    return o
for y in YEARS:
    m, s = model_fuel(y)[0], sourced_fuel(y)
    for i, f in enumerate(G):
        k = BAL[y][i]; b = k * KBEP
        BU.append(dict(fuel=f, year=y, pj_model_legs=round(m[f], 2), pj_chosen_legs=round(s[f], 2), balance_kbep_as_printed=k, pj_per_kbep=round(KBEP, 7), pj_balance=round(b, 2), balance_source_id=BAL[y][3], balance_page=BAL[y][4], balance_coverage=BAL[y][5],
            diff_model_pj=round(m[f] - b, 2), diff_model_pct=round(100 * (m[f] / b - 1), 1), diff_chosen_pj=round(s[f] - b, 2), diff_chosen_pct=round(100 * (s[f] / b - 1), 1)))
    tb = sum(BAL[y][:3]) * KBEP; tm, ts = sum(m.values()), sum(s[g] for g in G)
    BU.append(dict(fuel='total', year=y, pj_model_legs=round(tm, 2), pj_chosen_legs=round(ts, 2), balance_kbep_as_printed=round(sum(BAL[y][:3]), 2), pj_per_kbep=round(KBEP, 7), pj_balance=round(tb, 2), balance_source_id=BAL[y][3], balance_page=BAL[y][4], balance_coverage='sum of the three fuels; ' + BAL[y][5],
        diff_model_pj=round(tm - tb, 2), diff_model_pct=round(100 * (tm / tb - 1), 1), diff_chosen_pj=round(ts - tb, 2), diff_chosen_pct=round(100 * (ts / tb - 1), 1)))
out('transport_bottom_up.csv', BU, list(BU[0])); out('transport_bottom_up_detail.csv', DET, list(DET[0]))
for r in BU: print('  ', r['year'], r['fuel'], r['pj_model_legs'], r['pj_chosen_legs'], r['pj_balance'], r['diff_model_pct'], r['diff_chosen_pct'])
