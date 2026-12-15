# Builds transport_inventory.csv, transport_legs.csv and transport_bottom_up.csv for Guatemala.
# Run from the repository root: python -I <job folder>/scripts/build_transport.py <job folder>
import sys, csv, pandas as pd, openpyxl
J = sys.argv[1].rstrip('/') + '/'; M = 'areas/Guatemala/GUA_ENERGY/'; B = M + 'B1_Output_Params/BAU/'
sys.stdout.reconfigure(encoding='utf-8')
def par(n, pre=('TR', 'Techs')):
    d = pd.read_csv(B + n + '.csv'); return d[d.TECHNOLOGY.astype(str).str.startswith(pre)]
iar = par('InputActivityRatio').pivot_table(index=['TECHNOLOGY', 'FUEL'], columns='YEAR', values='Value')
ll = par('TotalTechnologyAnnualActivityLowerLimit').pivot_table(index='TECHNOLOGY', columns='YEAR', values='Value')
dem = pd.read_csv(B + 'SpecifiedAnnualDemand.csv').pivot_table(index='FUEL', columns='YEAR', values='Value')
ws = openpyxl.load_workbook(M + 'A1_Outputs/A-O_Demand.xlsx', data_only=True)['Demand_Projection']
H = [c.value for c in ws[1]]
rows = [dict(zip(H, r)) for r in ws.iter_rows(min_row=2, max_row=44, values_only=True)]
CL = {'Techs_Auto': ('Automobiles', 'TRAUT', 'E6TDPASPRI'), 'Techs_Motos': ('Motorcycle', 'TRMOT', 'E6TDPASPRI'),
      'Techs_Buses_Pri': ('Bus private', 'TRBPR', 'E6TDPASPRI'), 'Techs_Buses_Micro': ('Minibus', 'TRMBS', 'E6TDPASPRI'),
      'Techs_Buses_Pub': ('Bus public', 'TRBPU', 'E6TDPASPUB'), 'Techs_He_Freight': ('Heavy truck', 'TRYTK', 'E6TDFREHEA'),
      'Techs_Li_Freight': ('Light truck', 'TRYLF', 'E6TDFRELIG')}
leg = {r['Fuel/Tech']: (r['Ref.Cap.BY'], r['Ref.OAR.BY'], r['Ref.km.BY']) for r in rows if r['Fuel/Tech'] in CL}
# Identity 1: demand = sum of fleet x occupancy x km
print('IDENTITY 1'); S = {}
for t, (n, p, d) in CL.items(): f, o, k = leg[t]; S[d] = S.get(d, 0) + f * o * k / 1e9
for d, v in S.items(): print(d, round(v, 6), 'compiled', dem.loc[d, 2018], 'diff', round(v - dem.loc[d, 2018], 6))
def fuel_of(c): return {'DSL': 'diesel', 'GSL': 'gasoline', 'ELE': 'electricity', 'LPG': 'LPG'}.get(c[2:5], 'other')
def pref(t): return next((c for c, v in CL.items() if t.startswith(v[1])), None)
inv = []
for (t, fu), r in iar.iterrows():
    c = pref(t)
    if not t.startswith('TR') or c is None: continue
    tot = ll.loc[[x for x in ll.index if x.startswith(CL[c][1])], 2018].sum(); f, o, k = leg[c]
    inv.append(dict(model='GUA_ENERGY', base_year=2018, vehicle_class=CL[c][0], fleet=f, occupancy_or_load=o, km_per_year=k, technology=t,
        fuel_code=fu, fuel=fuel_of(fu), MJ_per_km_2018=round(r[2018], 4), MJ_per_km_2030=round(r[2030], 4), MJ_per_km_2050=round(r[2050], 4),
        activity_2018_Gvkm=round(ll.loc[t, 2018], 6) if t in ll.index else '', share_of_class_activity_2018=round(ll.loc[t, 2018] / tot, 4) if t in ll.index else '',
        class_activity_from_legs_Gvkm=round(f * k / 1e9, 6), class_lower_limit_sum_Gvkm=round(tot, 6)))
pd.DataFrame(inv).to_csv(J + 'transport_inventory.csv', index=False)
# Sourced legs -----------------------------------------------------------
GNCV, DNCV, GD, DD = 44.3, 43.0, 0.7407, 0.8439          # UNSD heating values (TJ per kt), IEA densities (kg per litre)
KMPL = 7.37; GMJ = GNCV * GD / KMPL
print('gasoline MJ per litre', round(GNCV * GD, 3), 'MJ per km at 7.37 km per litre', round(GMJ, 4))
SAT = {  # automobiles, vans and SUVs, jeeps, pick-ups, motorcycles, trucks, buses, total
 2021: (839328, 601295, 21823, 683435, 1961880, 188864, 117382, 4472894, 'TR2021', 'PDF p.29, Tabla 7 (December 2021)'),
 2022: (855434, 665011, 22492, 714230, 2190578, 201880, 118203, 4829864, 'TR2022', 'PDF p.31, Tabla 7 (31 December 2022)'),
 2023: (880905, 733555, 23111, 749271, 2441095, 218113, 121019, 5233637, 'TR2023', 'PDF p.32, Tabla 7 (30 November 2023)'),
 2024: (911790, 818327, 24072, 791091, 2791574, 238120, 123864, 5771508, 'TR2024', 'PDF p.27, Tabla 7 (31 December 2024)'),
 2025: (944557, 906314, 25252, 843512, 3207467, 261340, 126681, 6395738, 'TR2025', 'PDF p.31, Grafico 21 (31 December 2025)'),
 2026: (981422, 984819, 26582, 892992, 3633104, 281521, 131016, 7021099, 'TR2026', 'PDF p.30, Grafico 21 (31 October 2026)')}
busT = sum(leg[c][0] for c in ('Techs_Buses_Pri', 'Techs_Buses_Micro', 'Techs_Buses_Pub'))
def fleet(c, y):
    if y not in SAT: return ll.loc[c, y] * 1e9 / leg[c][2]           # fleet by type not printed: model fleet kept
    s = SAT[y]
    return {'Techs_Auto': s[0] + s[1] + s[2], 'Techs_Li_Freight': s[3], 'Techs_Motos': s[4], 'Techs_He_Freight': s[5]}.get(c) or s[6] * leg[c][0] / busT
KM = {'Techs_Auto': 14900, 'Techs_Li_Freight': 14900, 'Techs_He_Freight': 51000}
FK = {'TRAUTGSL': GMJ, 'TRYLFGSL': GMJ}
un = pd.read_csv(J + 'downloads/UNSD_API_energy_320.csv', dtype=str); un['v'] = un.OBS_VALUE.astype(float)
def uv(c, t, y):
    x = un[(un.COMMODITY == c) & (un.TRANSACTION == t) & (un.TIME_PERIOD == str(y))].v; return float(x.iloc[0]) if len(x) else None
BAL = {'gasoline': ('4652', '1221', GNCV / 1000, '44.3 TJ per thousand tonnes'), 'diesel': ('4670', '1221', DNCV / 1000, '43.0 TJ per thousand tonnes'),
       'LPG': ('4630', '1225', 47.3 / 1000, '47.3 TJ per thousand tonnes (transport not elsewhere specified)'), 'electricity': ('7000', '1221', 0.0036, '3.6 TJ per GWh')}
NAT = {2022: {'gasoline': 6862931.42 + 9172387.51, 'diesel': 14320277.34}, 2024: {'gasoline': 10251266.70 + 8249100.34, 'diesel': 15787660.56 + 181434.42}}
out, det = [], []
for y in range(2018, 2025):
    a, b = {}, {}
    for (t, fu), r in iar.iterrows():
        c = pref(t)
        if not t.startswith('TR') or c is None or t not in ll.index: continue
        f = fuel_of(fu); tot = ll.loc[[x for x in ll.index if x.startswith(CL[c][1])], y].sum(); sh = ll.loc[t, y] / tot
        m = ll.loc[t, y] * r[y]; g = fleet(c, y) * KM.get(c, leg[c][2]) / 1e9 * sh; s = g * FK.get(t, r[y])
        a[f] = a.get(f, 0) + m; b[f] = b.get(f, 0) + s
        if m or s: det.append(dict(year=y, vehicle_class=CL[c][0], technology=t, fuel=f, fleet_used=round(fleet(c, y)), fleet_origin='registry' if y in SAT else 'model value kept',
            km_used=KM.get(c, leg[c][2]), km_origin='sourced' if c in KM else 'model value kept', MJ_per_km_used=round(FK.get(t, r[y]), 4), fuel_per_km_origin='sourced' if t in FK else 'model value kept',
            fuel_share_used=round(sh, 4), PJ_model_legs=round(m, 3), PJ_chosen_legs=round(s, 3)))
    for f in ('gasoline', 'diesel', 'LPG', 'electricity'):
        c, t, k, txt = BAL[f]; q = uv(c, t, y); p = None if q is None else q * k
        nb = NAT.get(y, {}).get(f); npj = None if nb is None else nb * 158.987 * (GD * GNCV if f == 'gasoline' else DD * DNCV) / 1e9
        d = lambda v: ('', '') if not p else (round(v - p, 3), round(100 * (v - p) / p, 1))
        out.append(dict(fuel=f, year=y, PJ_model_legs=round(a.get(f, 0), 3), PJ_chosen_legs=round(b.get(f, 0), 3), PJ_balance='' if p is None else round(p, 3),
            balance_quantity_as_printed='' if q is None else q, balance_factor=txt if q is not None else '', balance_source_id='UNSDAPI' if q is not None else '',
            diff_model_PJ=d(a.get(f, 0))[0], diff_model_pct=d(a.get(f, 0))[1], diff_chosen_PJ=d(b.get(f, 0))[0], diff_chosen_pct=d(b.get(f, 0))[1],
            PJ_national_consumption_all_uses='' if npj is None else round(npj, 2), national_consumption_source_id='' if npj is None else {2022: 'INEMEM2022', 2024: 'INEMEM2024'}[y]))
pd.DataFrame(out).to_csv(J + 'transport_bottom_up.csv', index=False); pd.DataFrame(det).to_csv(J + 'transport_bottom_up_detail.csv', index=False)
print('IDENTITY 2 (2018):', [(o['fuel'], o['PJ_model_legs']) for o in out if o['year'] == 2018]); print(pd.DataFrame(out).drop(columns=['balance_factor', 'balance_source_id', 'national_consumption_source_id']).to_string())
# Legs table ---------------------------------------------------------------
L = []; COL = 'model,class,technology_or_fuel,leg,year,model_value,candidate_value,unit,source_class,source_id,page_or_table,value_as_printed,chosen,choice_reason,assumption_sentence'.split(',')
def add(c, tech, lg, y, mv, cv, u, k, s, p, v, ch, why, asm=''): L.append(dict(zip(COL, ['GUA_ENERGY', c, tech, lg, y, mv, cv, u, k, s, p, v, ch, why, asm])))
NO, NI, NS, NY = 'national official', 'international official', 'no source', 'not yet sourced'
n = lambda x: f'{x:,}'
why = 'The registry count by vehicle type is printed every month by the national transit directorate, so anyone can find it and repeat it.'
CC = {'Automobiles': ((0, 1, 2), 'Automoviles + Camionetas, camionetillas y paneles + Jeep'), 'Light truck': ((3,), 'Pick-up'), 'Motorcycle': ((4,), 'Motocicletas'), 'Heavy truck': ((5,), 'Camiones, cabezales y transporte de carga'), 'Bus private + Minibus + Bus public': ((6,), 'Autobuses, buses, microbuses')}
C17 = {'Automobiles': (750031, 401376, 21451), 'Light truck': (593618,), 'Motorcycle': (1297219,), 'Heavy truck': (157065,), 'Bus private + Minibus + Bus public': (116704,)}
mf = {v[0]: leg[c][0] for c, v in CL.items()}; mf['Bus private + Minibus + Bus public'] = busT
for c, (ix, lab) in CC.items():
    add(c, 'all', 'fleet', 2018, mf[c], '', 'vehicles', NY, '', '', '', 'no', 'The registry table by vehicle type for 2018 sits on the tax office page that refuses downloads (manual_downloads.csv); the model value stays for 2018 to 2020.')
    add(c, 'all', 'fleet', 2017, '', sum(C17[c]), 'vehicles', NI, 'CEPAL2018', 'PDF p.14 Cuadro 2 and p.25 Cuadro 5 (June 2017)', lab + ': ' + '; '.join(f'{x:,}'.replace(',', ' ') for x in C17[c]), 'no', 'Not chosen: it is a 2017 count, before the base year.')
    for y, s in SAT.items(): add(c, 'all', 'fleet', y, '', sum(s[i] for i in ix), 'vehicles', NO, s[8], s[9], lab + ': ' + '; '.join(n(s[i]) for i in ix), 'yes', why)
add('All vehicles', 'all', 'fleet', 2018, '', 3478158, 'vehicles', NO, 'TR2018', 'PDF p.21, table by department (30 November 2018)', 'TOTAL 3,478,158', 'no', 'Not chosen for any class: total only, not split by type; kept as a check on the base year.')
add('All vehicles', 'all', 'fleet', 2020, '', 4096800, 'vehicles', NO, 'TR2020', 'PDF p.20, table by department (31 December 2020)', 'TOTAL 4,096,800', 'no', 'Not chosen for any class: total only, not split by type.')
for c in ('Bus private', 'Minibus', 'Bus public'):
    add(c, 'all', 'fleet', 2018, mf[c], '', 'vehicles', NS, '', '', '', 'no', 'The registry prints one group for buses and minibuses; the model split of the group is applied to the registry total.',
        f'{c} is {100*mf[c]/busT:.1f} percent of the buses and minibuses of Guatemala ({n(mf[c])} of {n(busT)} vehicles, 2018), because the national registry counts them as one group and private, minibus and public services differ in size and use. Check: the registry counts 117,382 vehicles in the group in December 2021 (Policia Nacional Civil, Boletin estadistico 12-2021, Tabla 7).')
mk = {v[0]: leg[c][2] for c, v in CL.items()}; mo = {v[0]: leg[c][1] for c, v in CL.items()}
for c in ('Automobiles', 'Light truck'):
    add(c, 'all', 'km a year', 2016, mk[c], 14900, 'km per vehicle a year', NI, 'CEPAL2018', 'PDF p.29', '14,900 km al año por auto', 'yes', 'It is the only distance an official body prints and applies to cars, pick-ups and vans of Guatemala, though it was measured in Mexico.')
    add(c, 'all', 'km a year', 2009, '', 14167, 'km per vehicle a year', NI, 'CEPAL2018', 'PDF p.29', '14,167 km al año por automóvil en 2009', 'no', 'Not chosen: a Mexican value for 2009 that the same page averages into 14,900.')
    add(c, 'all', 'km a year', 2010, '', 15606, 'km per vehicle a year', NI, 'CEPAL2018', 'PDF p.29', '15,606 km al año en 2010', 'no', 'Not chosen: a Mexican value for 2010 that the same page averages into 14,900.')
add('Minibus', 'all', 'km a year', 2016, mk['Minibus'], 14900, 'km per vehicle a year', NI, 'CEPAL2018', 'PDF p.29', '14,900 km al año por auto', 'no', 'Not chosen: the page multiplies it by a count that includes minibuses, but the value describes private cars, not passenger service.')
add('Heavy truck', 'all', 'km a year', 2023, mk['Heavy truck'], 51000, 'km per vehicle a year', NI, 'JICA2023', 'PDF p.179 (Apendice 10-13), Figura 10.2.2', 'GTM 51 (1000 kilómetros / por vehículo)', 'yes', 'It is the only distance printed for trucks in Guatemala; it describes freight companies, so it is likely high for the whole registry.')
add('Heavy truck', 'all', 'km a year', 2023, '', 45000, 'km per vehicle a year', NI, 'JICA2023', 'PDF p.179 (Apendice 10-13), Figura 10.2.2', 'Promedio C.A. 45 (1000 kilómetros / por vehículo)', 'no', 'Not chosen: the Central American average, while the same figure prints Guatemala.')
for c in ('Motorcycle', 'Bus private', 'Minibus', 'Bus public'):
    add(c, 'all', 'km a year', 2018, mk[c], '', 'km per vehicle a year', NS, '', '', '', 'no', 'Left to the regional table; the model value stays in the bottom-up estimate.')
names = {'TRAUTDSL': 'Automobiles', 'TRAUTGSL': 'Automobiles', 'TRMOTGSL': 'Motorcycle', 'TRBPRDSL': 'Bus private', 'TRMBSDSL': 'Minibus', 'TRMBSGSL': 'Minibus', 'TRBPUDSL': 'Bus public', 'TRYTKDSL': 'Heavy truck', 'TRYLFDSL': 'Light truck', 'TRYLFGSL': 'Light truck'}
for t, c in names.items():
    mv = round(float(iar.loc[t].iloc[0][2018]), 4); p = CL[next(k for k, v in CL.items() if v[0] == c)][1]
    if t in FK:
        add(c, t, 'fuel per km', 2016, mv, round(GMJ, 4), 'MJ per km', NI, 'CEPAL2018', 'PDF p.26, text under Cuadro 7', 'un rendimiento de 7.37 km/litro', 'yes', 'It is the only fuel economy printed for the fleet of Guatemala and allows for its age; converted with 0.7407 kg per litre (IEA) and 44.3 MJ per kg (UNSD).')
        add(c, t, 'fuel per km', 2016, '', round(GNCV * GD / 10.54, 4), 'MJ per km', NI, 'CEPAL2018', 'PDF p.26, text under Cuadro 7', '10.54 km/litro', 'no', 'Not chosen: the value for new vehicles, before the age correction the same page applies.')
    elif t == 'TRMOTGSL':
        add(c, t, 'fuel per km', 2016, mv, '', 'MJ per km', NI, 'CEPAL2018', 'PDF p.26, Cuadro 6', 'Motocicletas 0,42 km/l', 'no', 'Not chosen: 0.42 km per litre cannot be right for a motorcycle (it would be about 78 MJ per km), so the printed unit is wrong and the value is left to the regional table.')
    else: add(c, t, 'fuel per km', 2018, mv, '', 'MJ per km', NS, '', '', '', 'no', 'Left to the regional table; the model value stays in the bottom-up estimate.')
    tot = ll.loc[[x for x in ll.index if x.startswith(p)], 2018].sum(); sh = ll.loc[t, 2018] / tot
    if sh < 0.9999 and t.endswith('DSL'):
        add(c, t, 'fuel split', 2018, round(sh, 4), '', 'share of class vehicle-km', NS, '', '', '', 'no', 'No office prints the fuel by vehicle type; the model split stays.',
            f'Diesel vehicles drive {100*sh:.1f} percent of the vehicle-km of the class {c.lower()} in Guatemala (2018) and gasoline vehicles the rest, because the registry does not publish fuel by vehicle type. Check: over all classes the shares give about DSLVEH thousand diesel vehicles, against 398 000 in 2017 in the Tercera Comunicacion Nacional sobre Cambio Climatico (Cuadro 6-1).')
dv = 0
for c, v in CL.items():
    tt = [x for x in ll.index if x.startswith(v[1])]; dv += leg[c][0] * ll.loc[[x for x in tt if x.endswith('DSL')], 2018].sum() / ll.loc[tt, 2018].sum()
for r in L: r['assumption_sentence'] = r['assumption_sentence'].replace('DSLVEH', f'{dv/1000:.0f}')
print('diesel vehicles implied by the model split', round(dv), 'of', sum(leg[c][0] for c in leg))
add('All vehicles', 'diesel', 'fuel split', 2017, '', 398000, 'vehicles', NO, 'TCN2021', 'PDF p.663, Cuadro 6-1', 'Parque vehicular motor diésel (unidades) 398 000', 'no', 'Not chosen for a class: a national count over all vehicle types; used as the check on the split.')
add('All vehicles', 'gasoline', 'fuel split', 2017, '', 2950000, 'vehicles', NO, 'TCN2021', 'PDF p.663, Cuadro 6-1', 'Parque vehicular motor gasolina (unidades) 2 950 000', 'no', 'Not chosen for a class: a national count over all vehicle types; used as the check on the split.')
for c in ('Automobiles', 'Motorcycle', 'Bus private', 'Minibus', 'Bus public'):
    add(c, 'all', 'occupancy or load', 2018, mo[c], '', 'persons per vehicle', NY, '', '', '', 'no', 'The national road plan 2018-2032 has a section on occupancy rates, but its page refuses downloads (manual_downloads.csv); it does not enter the fuel estimate.')
for c in ('Heavy truck', 'Light truck'):
    add(c, 'all', 'occupancy or load', 2018, mo[c], '', 'tonnes per vehicle', NS, '', '', '', 'no', 'Left to the regional table; it does not enter the fuel estimate.')
pd.DataFrame(L, columns=COL).to_csv(J + 'transport_legs.csv', index=False, encoding='utf-8')
print(pd.DataFrame(L).groupby(['source_class', 'chosen']).size())
print('2018 lower limits against class activity:'); print(pd.DataFrame(inv).groupby('vehicle_class')[['class_activity_from_legs_Gvkm', 'class_lower_limit_sum_Gvkm']].first())
