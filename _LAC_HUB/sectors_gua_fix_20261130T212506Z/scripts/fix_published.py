"""Step 4 of LAC_SECTORS_GUA_FIX: published totals compared with the solved values (rule N1: they drive no input).
Inputs: the published totals of the original job (sector_targets.csv), the strategy's cumulative references
(endbe_reference.csv), the document reference values of published_totals_inputs.csv in this job folder (page,
value and the sentence on each document's basis), and the solved emissions of this job (work/final_emissions.csv).
Model quantities, Mt CO2e, label per model (GUA_IPPU CO2e_IPPU, GUA_WASTE CO2e_WASTE, GUA_AFOLU co2e):
  cut      model BAU minus the scenario in the year;      percent  that cut over the model BAU, times 100;
  cumcut   model BAU minus the scenario summed over 2019 to 2050;
  econ     the cut of the three sector models together over their BAU together, times 100;
  none     no model quantity (the label does not separate the sector).
Difference = model minus published; percentage = difference over the published value, times 100 (blank when the
published value is 0). Writes published_totals_comparison.csv and sector_targets_check.csv (measures and checks).
Usage: python -I fix_published.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import machine as M  # noqa: E402
import csv

import gua_lib as L

LABEL = {'GUA_IPPU': 'CO2e_IPPU', 'GUA_WASTE': 'CO2e_WASTE', 'GUA_AFOLU': 'co2e'}
E = {}
for r in csv.DictReader(open(M.WORK / 'final_emissions.csv', encoding='utf-8')):
    if r['emission'] == LABEL.get(r['model']):
        E[(r['model'], r['scenario'], int(r['year']))] = float(r['value'])


def e(m, s, y):
    return E[(m, s, y)]


def quantity(kind, models, year, scen):
    ms = models.split('+')
    if kind == 'cut':
        return sum(e(m, 'BAU', year) - e(m, scen, year) for m in ms)
    if kind == 'percent':
        return 100 * sum(e(m, 'BAU', year) - e(m, scen, year) for m in ms) / sum(e(m, 'BAU', year) for m in ms)
    if kind == 'cumcut':
        return sum(e(m, 'BAU', y) - e(m, scen, y) for m in ms for y in range(2019, 2051))
    if kind == 'econ':
        return quantity('percent', 'GUA_IPPU+GUA_WASTE+GUA_AFOLU', year, scen)
    return None


def fmt(x, n=4):
    return '' if x is None else round(x, n)


def main():
    rows = []
    for r in csv.DictReader(open(M.JOB / 'published_totals_inputs.csv', encoding='utf-8')):
        pub = float(r['published_value_model_unit'])
        y = int(r['year'])
        q = {s: quantity(r['model_quantity'], r['model'], y, s) if r['model'] else None for s in ('NDC', 'LTS')}
        d = {s: (q[s] - pub) if q[s] is not None else None for s in q}
        p = {s: (100 * d[s] / pub) if d[s] is not None and pub != 0 else None for s in q}
        rows.append([r['value_id'], r['document'], r['page'], r['quantity_printed'], r['value_printed'], r['unit_printed'],
                     r['published_value_model_unit'], r['model_unit'], r['document_reference'], r['document_reference_page'],
                     r['model'], r['model_label'], r['model_quantity_definition'], y if r['year_span'] == '' else r['year_span'],
                     fmt(q['NDC']), fmt(q['LTS']), fmt(d['NDC']), fmt(d['LTS']), fmt(p['NDC'], 2), fmt(p['LTS'], 2),
                     r['document_basis']])
    with open(M.JOB / 'published_totals_comparison.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['value_id', 'document', 'page', 'quantity_printed', 'value_printed', 'unit_printed', 'published_value_model_unit',
                    'model_unit', 'document_reference', 'document_reference_page', 'model', 'model_label', 'model_quantity',
                    'year', 'model_NDC', 'model_LTS', 'difference_NDC', 'difference_LTS', 'percent_NDC', 'percent_LTS',
                    'document_basis'])
        w.writerows(rows)
    for r in rows:
        print(r[0], r[13], r[6], r[14], r[15], r[18], r[19])
    checks()


def checks():
    """Measures and checks of the original job, on the compiled inputs of this job."""
    kig = None
    for r in csv.DictReader(open(M.ORIG_JOB / 'sector_targets_check.csv', encoding='utf-8')):
        if r['value_id'] == 'GUA-M04' and r['year'] == '2024':
            kig = float(r['published_Mt_or_value'])   # 1.0 x the Kigali baseline, Mt CO2e (OZ-01)
    chk = []
    for s in ('NDC', 'LTS'):
        comp = L.read_folder(M.ROOT / M.AFOLU / '1_Parameters' / s)

        def lim(t, y, p='TotalTechnologyAnnualActivityLowerLimit'):
            return next((v for (pp, k), v in comp.items() if pp == p and dict(k).get('TECHNOLOGY') == t and dict(k).get('YEAR') == str(y)), None)
        years = range(2025, 2036) if s == 'LTS' else range(2025, 2051)
        bad = [(y, p) for y in years for p in ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit')
               if abs(lim('Deforestacion', y, p) - (0.038674 + (0.020833 - 0.038674) * (y - 2024) / 11 if y <= 2035 else 0.020833)) > 1e-6]
        d35, r35 = lim('Deforestacion', 2035), lim('Restauracion', 2035)
        chk.append(['GUA_AFOLU', s, '2025-2050' if s == 'NDC' else '2025-2035', 'GUA-M01',
                    'measure loaded: gross deforestation (Mha), lower and upper limit, straight line from 0.038674 in 2024 to 0.020833 in 2035, held after',
                    'Deforestacion', d35, 0.020833, len(bad), 'equal' if not bad else 'differs'])
        chk.append(['GUA_AFOLU', s, 2035, 'GUA-M02', 'check: forest gain at or above 0.022994 Mha', 'Restauracion', r35, 0.022994, '',
                    'pass' if r35 >= 0.022994 else 'fail'])
        chk.append(['GUA_AFOLU', s, 2035, 'GUA-M03', 'check: net deforestation at or below 0 (gain minus gross deforestation at or above 0)',
                    'Restauracion - Deforestacion', round(r35 - d35, 6), 0, '', 'pass' if r35 - d35 >= 0 else 'fail'])
    for s in ('NDC', 'LTS'):
        ip = L.read_folder(M.ROOT / 'Guatemala' / 'GUA_IPPU' / 'B1_Output_Params' / s)
        ear = {dict(k)['TECHNOLOGY']: v for (p, k), v in ip.items() if p == 'EmissionActivityRatio' and 'HFC' in dict(k).get('TECHNOLOGY', '') and dict(k).get('YEAR') == '2030'}

        def hfc(y):
            return sum(v * ear['REFR_AC_' + dict(k)['FUEL'].split('_')[-1]] for (p, k), v in ip.items()
                       if p == 'SpecifiedAnnualDemand' and 'HFC' in dict(k).get('FUEL', '') and dict(k).get('YEAR') == str(y))
        for y, fr in ((2024, 1.0), (2029, 0.9), (2035, 0.7)):
            chk.append(['GUA_IPPU', s, y, 'GUA-M04', f'check: HFC use in CO2e at or below {fr} of the Kigali baseline {kig:.3f} Mt (model quantity: emissions, not consumption)',
                        'HFC demand x emission factor', round(hfc(y), 4), round(fr * kig, 4), '', 'pass' if hfc(y) <= fr * kig else 'fail'])
    with open(M.JOB / 'sector_targets_check.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'scenario', 'year', 'value_id', 'quantity', 'labels', 'model_value', 'published_value', 'cells_differing', 'result'])
        w.writerows(chk)
    for c in chk:
        print(*c)


main()
