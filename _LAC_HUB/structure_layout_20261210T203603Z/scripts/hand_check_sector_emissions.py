"""Hand check of results/sector_emissions.csv against the emissions tables of the sector jobs. Usage: python -I hand_check_sector_emissions.py <proof clone>"""
import csv, glob, sys
P = sys.argv[1].rstrip('/') + '/'
H = P + '_LAC_HUB/'
units = {r['model']: float(r['kt_per_unit']) for r in csv.DictReader(open(P + 'config/results/model_emission_units.csv', encoding='utf-8'))}
ours = {}
for r in csv.DictReader(open(P + 'results/sector_emissions.csv', encoding='utf-8')):
    ours[(r['model'], r['scenario'], r['emission'].upper(), int(r['year']))] = float(r['value'])
def kt(m, v): return v * units.get(m, 1.0)
srcs = []
def add(name, rows): srcs.append((name, rows))
f = glob.glob(H + 'sectors_cr_fix_*/emissions_final.csv')[0]
add('sectors_cr_fix emissions_final (kt)', [(r['model'], r['scenario'], r['emission'], int(r['year']), float(r['kt_CO2e']), 'kt') for r in csv.DictReader(open(f, encoding='utf-8'))])
f = glob.glob(H + 'sectors_gua_fix_*/emissions_final.csv')[0]
add('sectors_gua_fix emissions_final (Mt)', [(r['model'], r['scenario'], r['emission'], int(r['year']), float(r['value_Mt_CO2e']) * 1000, 'kt') for r in csv.DictReader(open(f, encoding='utf-8'))])
f = glob.glob(H + 'sectors_dr_*/emissions_final.csv')[0]
add('sectors_dr emissions_final (kt)', [(r['model'], r['scenario'], r['emission'], int(r['year']), float(r['kt_CO2e']), 'kt') for r in csv.DictReader(open(f, encoding='utf-8'))])
f = glob.glob(H + 'sectors_ecu_*/emissions_final.csv')[0]
add('sectors_ecu emissions_final (model unit)', [(r['model'], r['scenario'], r['emission'], int(r['year']), float(r['value_model_unit']), 'model') for r in csv.DictReader(open(f, encoding='utf-8')) if r['value_model_unit'] not in ('',)])
f = glob.glob(H + 'rules_fix2_*/sector_emissions_head_now.csv')[0]
add('rules_fix2 sector_emissions_head_now (model unit, now)', [(r['model'], r['scenario'], r['label'], int(r['year']), float(r['now']), 'model') for r in csv.DictReader(open(f, encoding='utf-8')) if r['now'] not in ('',) and r['year'].isdigit()])
out = []
for name, rows in srcs:
    n = eq = miss = 0; bad = []; ex = []
    for m, s, e, y, v, u in rows:
        k = (m, s, e.upper(), y)
        if k not in ours: miss += 1; continue
        o = ours[k] if u == 'model' else kt(m, ours[k])
        n += 1
        if abs(o - v) <= 1e-4 * max(1.0, abs(v)): eq += 1
        else: bad.append((k, v, o))
        if len(ex) < 3 and v != 0: ex.append((k, v, o))
    print(name, 'compared', n, 'equal', eq, 'not in ours', miss); print('  examples', ex); print('  differ', bad[:4])
