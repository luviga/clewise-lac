"""Result tables from the solves: sector_baseline.csv, emissions_baseline.csv, solve_status.csv, emissions_final.csv,
sector_targets_check.csv, scaling_cells.csv, measure_cells.csv and inputs/scenarios/sector_scaling_gua.csv.
Emissions are AnnualEmissions of the label of each model (GUA_IPPU CO2e_IPPU, GUA_WASTE CO2e_WASTE, GUA_AFOLU co2e), in
Mt CO2e. Cumulative cuts are BAU minus the scenario summed over 2019 to 2050.
Usage: python -I gua_tables.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

import gua_lib as L

W = M.JOB / 'work'
LABEL = {'GUA_IPPU': 'CO2e_IPPU', 'GUA_WASTE': 'CO2e_WASTE', 'GUA_AFOLU': 'co2e'}
PCT = {r['sector']: float(r['percentage_cut']) for r in csv.DictReader(open(M.JOB / 'endbe_reference.csv', encoding='utf-8'))}
FACT = {'GUA_IPPU': (1.08017, 0.996725), 'GUA_WASTE': (1.0, 1.174178), 'GUA_AFOLU': (4.827499, 2.041978)}
KIGALI = 1.217998   # Mt CO2e, OZ-01


def rd(name):
    return list(csv.DictReader(open(W / name, encoding='utf-8')))


def w(path, head, rows):
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        x = csv.writer(fh, lineterminator='\n')
        x.writerow(head)
        x.writerows(rows)


def em_table(rows):
    out = {}
    for r in rows:
        out[(r['model'], r['scenario'], r['emission'], int(r['year']))] = float(r['value'])
    return out


def main():
    align = {}
    for r in csv.DictReader(open(M.ROOT / '_LAC_HUB' / 'align_20261124T021708Z' / 'sector_baseline.csv', encoding='utf-8')):
        vals = list(r.values())
        align[(vals[0].split('/')[-1], vals[1])] = (vals[2], vals[3])
    base = rd('base_status_b1.csv') + rd('base_status_afolu.csv')
    w(M.JOB / 'sector_baseline.csv', ['model', 'scenario', 'status', 'objective', 'align_status', 'align_objective', 'same_objective'],
      [[r['model'], r['scenario'], r['status'], r['objective'], *align.get((r['model'], r['scenario']), ('', '')),
        ('yes' if (r['model'], r['scenario']) in align and abs(float(align[(r['model'], r['scenario'])][1]) - float(r['objective'])) < 1e-3 else
         ('no' if (r['model'], r['scenario']) in align else ''))] for r in base])
    eb = rd('base_emissions_b1.csv') + rd('base_emissions_afolu.csv')
    w(M.JOB / 'emissions_baseline.csv', ['model', 'scenario', 'emission', 'year', 'value_Mt_CO2e'],
      [[r['model'], r['scenario'], r['emission'], r['year'], r['value']] for r in eb if r['emission'] == LABEL[r['model']]])
    fin = rd('final_status.csv')
    bobj = {(r['model'], r['scenario'] if r['scenario'] != 'NDP' else 'NDC'): (r['status'], r['objective']) for r in base}
    w(M.JOB / 'solve_status.csv', ['model', 'scenario', 'status', 'objective', 'baseline_status', 'baseline_objective'],
      [[r['model'], r['scenario'], r['status'], r['objective'], *bobj.get((r['model'], r['scenario']), ('', ''))] for r in fin])
    ef = rd('final_emissions.csv')
    w(M.JOB / 'emissions_final.csv', ['model', 'scenario', 'emission', 'year', 'value_Mt_CO2e'],
      [[r['model'], r['scenario'], r['emission'], r['year'], r['value']] for r in ef if r['emission'] == LABEL[r['model']]])
    E = em_table(ef)
    e = lambda m, s, y: E.get((m, s, LABEL[m], y), 0.0)  # noqa: E731
    cum = lambda m, s: sum(e(m, s, y) for y in range(2019, 2051))  # noqa: E731
    chk, scal = [], []
    # NDC figures
    for m, vid, pub in (('GUA_IPPU', 'GUA-T026', 0.8944), ('GUA_AFOLU', 'GUA-T031', 15.895)):
        sol = e(m, 'BAU', 2035) - e(m, 'NDC', 2035)
        gap = abs(sol - pub) / pub * 100
        res = 'met' if gap <= 1 else 'unreachable'
        chk.append([m, 'NDC', 2035, vid, 'cut against BAU', LABEL[m], round(sol, 4), pub, round(gap, 3), res, FACT[m][0],
                    FACT[m][0] if res == 'unreachable' else ''])
    # LTS cumulative figures
    for m, vid, sec in (('GUA_IPPU', 'GUA-T063', 'Industry'), ('GUA_WASTE', 'GUA-T066', 'Waste'),
                        ('GUA_AFOLU', 'GUA-T064+GUA-T065', 'AFOLU (agriculture + LULUCF)')):
        target = PCT[sec] * cum(m, 'BAU')
        sol = cum(m, 'BAU') - cum(m, 'LTS')
        gap = abs(sol - target) / target * 100
        res = 'met' if gap <= 1 else 'unreachable'
        chk.append([m, 'LTS', '2019-2050', vid, f'cumulative cut ({PCT[sec]:.4f} of the model cumulative BAU {cum(m, "BAU"):.2f})',
                    LABEL[m], round(sol, 3), round(target, 3), round(gap, 3), res, FACT[m][1], FACT[m][1] if res == 'unreachable' else ''])
    # measures and conditions
    comp = {s: L.read_folder(M.ROOT / M.AFOLU / '1_Parameters' / s) for s in ('NDC',)}
    lim = lambda t, y: next((v for (p, k), v in comp['NDC'].items() if p == 'TotalTechnologyAnnualActivityLowerLimit' and dict(k).get('TECHNOLOGY') == t and dict(k).get('YEAR') == str(y)), None)  # noqa: E731
    d35, r35 = lim('Deforestacion', 2035), lim('Restauracion', 2035)
    chk.append(['GUA_AFOLU', 'NDC', 2035, 'GUA-M01', 'measure loaded: gross deforestation (Mha)', 'Deforestacion', d35, 0.020833, round(abs(d35 - 0.020833) / 0.020833 * 100, 4), 'loaded, equal' if abs(d35 - 0.020833) < 1e-9 else 'differs', '', ''])
    chk.append(['GUA_AFOLU', 'NDC', 2035, 'GUA-M02', 'check: forest gain at or above 0.022994 Mha', 'Restauracion', r35, 0.022994, '', 'pass' if r35 >= 0.022994 else 'fail', '', ''])
    chk.append(['GUA_AFOLU', 'NDC', 2035, 'GUA-M03', 'check: net deforestation at or below 0 (gain minus gross deforestation at or above 0)', 'Restauracion - Deforestacion', round(r35 - d35, 6), 0.002161, '', 'pass' if r35 - d35 >= 0 else 'fail', '', ''])
    ip = L.read_folder(M.ROOT / 'Guatemala' / 'GUA_IPPU' / 'B1_Output_Params' / 'NDC')
    ear = {dict(k)['TECHNOLOGY']: v for (p, k), v in ip.items() if p == 'EmissionActivityRatio' and 'HFC' in dict(k).get('TECHNOLOGY', '') and dict(k).get('YEAR') == '2030'}
    def hfc(y):
        return sum(v * ear['REFR_AC_' + dict(k)['FUEL'].split('_')[-1]] for (p, k), v in ip.items()
                   if p == 'SpecifiedAnnualDemand' and 'HFC' in dict(k).get('FUEL', '') and dict(k).get('YEAR') == str(y))
    for y, fr in ((2024, 1.0), (2029, 0.9), (2035, 0.7)):
        chk.append(['GUA_IPPU', 'NDC', y, 'GUA-M04', f'check: HFC use in CO2e at or below {fr} of the Kigali baseline 1.218 Mt (model quantity: emissions, not consumption)',
                    'HFC demand x emission factor', round(hfc(y), 4), round(fr * KIGALI, 4), '', 'pass' if hfc(y) <= fr * KIGALI else 'fail', '', ''])
    w(M.JOB / 'sector_targets_check.csv', ['model', 'scenario', 'year', 'value_id', 'quantity', 'labels', 'solved_Mt_or_value', 'published_Mt_or_value', 'gap_percent', 'result', 'factor', 'factor_limit_physical_bounds'], chk)
    # scaling table
    sc = []
    c = {(r[0], r[1]): r for r in chk}
    ippu_n, afolu_n = c[('GUA_IPPU', 'NDC')], c[('GUA_AFOLU', 'NDC')]
    ippu_l, waste_l, afolu_l = c[('GUA_IPPU', 'LTS')], c[('GUA_WASTE', 'LTS')], c[('GUA_AFOLU', 'LTS')]
    sc.append(['Guatemala', 'GUA_IPPU', 'IPPU', 'NDC', 2035, 1.08017, 'GUA-T026', ippu_n[6], 0.8944, ippu_n[8],
               f'ASSUMPTION: from 2025 to 2050 the HFC demands and activity limits of NDC move to BAU plus 1.0802 times their difference from BAU, because the HFC-134a demand reaches 0 Mt in 2050 at that factor, so the cut against BAU in 2035 is {ippu_n[6]:.3f} Mt CO2e against the 0.8944 Mt CO2e of NDC 3.0 (Cuadro 1, p.27); the model has no other IPPU measure in its NDC.'])
    sc.append(['Guatemala', 'GUA_IPPU', 'IPPU', 'LTS', '2019-2050', 0.996725, 'GUA-T063', ippu_l[6], ippu_l[7], ippu_l[8],
               f'ASSUMPTION: LTS equals NDC through 2035; from 2036 to 2050 the NDC difference from BAU continues on its 2030 to 2035 straight line, scaled by a factor rising from 1 in 2035 to 0.9967 in 2050, because the HFC-125 demand reaches 0 Mt in 2050; the cumulative cut 2019-2050 is {ippu_l[6]:.2f} Mt CO2e against {ippu_l[7]:.2f} Mt CO2e, which is 28.73 percent of the model cumulative BAU, the share of the 103 Mt industry cut in the 358.5 Mt cumulative industry reference of the long-term strategy (p.34, p.35).'])
    sc.append(['Guatemala', 'GUA_WASTE', 'Waste', 'NDC', 2035, 1.0, '', '', '', '',
               'NDC keeps the waste routes and wastewater demands of the model from 2026 to 2050 with factor 1; NDC 3.0 gives waste no figure and no measure (Cuadro 2, p.29).'])
    sc.append(['Guatemala', 'GUA_WASTE', 'Waste', 'LTS', '2019-2050', 1.174178, 'GUA-T066', waste_l[6], waste_l[7], waste_l[8],
               f'ASSUMPTION: LTS equals NDC through 2035; from 2036 to 2050 the NDC difference from BAU continues on its 2030 to 2035 straight line, scaled by a factor rising from 1 in 2035 to 1.1742 in 2050, because uncontrolled dumping reaches 0 Mt of waste in 2047; the cumulative cut 2019-2050 is {waste_l[6]:.2f} Mt CO2e against {waste_l[7]:.2f} Mt CO2e, which is 186.6 percent of the model cumulative BAU, the share of the 186 Mt waste cut in the 99.7 Mt cumulative waste reference of the long-term strategy (p.50).'])
    sc.append(['Guatemala', 'GUA_AFOLU', 'AFOLU', 'NDC', 2035, 4.827499, 'GUA-T031', afolu_n[6], 15.895, afolu_n[8],
               'From 2025 to 2050 gross deforestation follows a straight line from 0.038674 Mha in 2024 to 0.020833 Mha in 2035 and holds after (NDC 3.0, Cuadro 3, p.33), and every other land and practice limit in which NDC differs from BAU moves to BAU plus 4.8275 times that difference, so that co2e is 15.895 Mt CO2e below BAU in 2035 (NDC 3.0, Cuadro 1, p.27, with 0 for agriculture, Cuadro 2, p.29).'])
    sc.append(['Guatemala', 'GUA_AFOLU', 'AFOLU', 'LTS', '2019-2050', 2.041978, 'GUA-T064;GUA-T065', afolu_l[6], afolu_l[7], afolu_l[8],
               'LTS equals NDC through 2035; from 2036 to 2050 each limit runs on a straight line from its NDC 2035 value to the 2050 value of the long-term case of the model, and its difference from BAU is scaled by a factor rising from 1 in 2035 to 2.0420 in 2050, so that the cumulative cut 2019-2050 is 50.64 percent of the model cumulative BAU, the share of the 753 Mt agriculture and 1,236 Mt land use cuts in their 3,927.9 Mt cumulative reference of the long-term strategy (p.41, p.45, p.46).'])
    w(M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_gua.csv', ['country', 'model', 'sector', 'scenario', 'target_year', 'factor', 'value_id_matched', 'solved_value', 'published_value', 'gap_percent', 'assumption_sentence'], sc)
    # merged cell tables
    rows = []
    for f in sorted(W.glob('scaling_cells_GUA_*.csv')):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            if r['model'] == 'GUA_AFOLU':
                rows.append([r['model'], r['scenario'], r['workbook'], r['sheet'], r['cell'], r['parameter'], 'TECHNOLOGY=' + r['technology'], r['year'], r['bau_value'], r['old_value'], r['factor'], r['new_value'], r['rule']])
            else:
                rows.append([r['model'], 'NDC' if f.stem.endswith('_ndc') else 'LTS', r['workbook'], r['sheet'], r['cell'], r['parameter'], r['key'], r['year'], r['bau_value'], r['old_value'], r['factor'], r['new_value'], r['bound']])
    w(M.JOB / 'scaling_cells.csv', ['model', 'scenario', 'workbook', 'sheet', 'cell', 'parameter', 'key', 'year', 'bau_value', 'old_value', 'factor', 'new_value', 'note'], rows)
    m = list(csv.reader(open(W / 'measure_cells_GUA_AFOLU.csv', encoding='utf-8')))
    w(M.JOB / 'measure_cells.csv', m[0], m[1:])
    for r in chk:
        print(*r)


main()
