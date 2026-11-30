"""sector_targets_check.csv: every published figure against the solved NDC (and LTS) of its model, and every loaded
measure against the compiled NDC, from the final runs (runs/final/emissions.csv, B1_Output_Params).
Usage: python -I dr_targets_check.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_lib as L  # noqa: E402
import csv

J = M.JOB
em = {}
for r in csv.DictReader(open(J / 'runs' / 'final' / 'emissions.csv', encoding='utf-8')):
    if r['main_label'] == 'yes':
        em[(r['model'], r['scenario'], int(r['year']))] = float(r['value']) * 1000


def comp(model, scen, par, col, item):
    t = L.keyed(M.ROOT / M.MODELS[model][0] / 'B1_Output_Params' / scen / f'{par}.csv')
    return {L.year_of(k): L.num(v) for k, v in t.items() if L.kget(k, col) == item}


rows = []
for vid, model, pub in (('DR-SF-AFOLU', 'RD_AFOLU', 2039.24), ('DR-SF-IPPU', 'RD_IPPU', 191.71),
                        ('DR-SF-WASTE', 'RD_WASTE', 289.2)):
    for sc in ('NDC', 'LTS'):
        cut = em[(model, 'BAU', 2030)] - em[(model, sc, 2030)]
        gap = (cut - pub) / pub * 100
        rows.append([vid, 'figure', model, M.MODELS[model][4], sc, 2030, 'cut against BAU', pub, round(cut, 2),
                     'kt CO2e', round(gap, 3), 'met within 1 percent' if abs(gap) <= 1 else 'unreachable', ''])
for vid, part in (('DR-T038', 'DR-SF-AFOLU'), ('DR-SF-AGR', 'DR-SF-AFOLU'), ('DR-T040', 'DR-SF-WASTE'),
                  ('DR-T042', 'DR-SF-WASTE')):
    rows.append([vid, 'figure (part)', '', '', 'NDC', 2030, 'cut against BAU', '', '', 'kt CO2e', '',
                 f'checked through {part}', 'the model has one CO2e label for the sector; parts are not compared on their own'])
# DR-SM-01 HFC imports at least 5 percent below BAU in 2030
red = []
for gas in ('HFC32', 'HFC125', 'HFC134a', 'HFC143a'):
    b = comp('RD_IPPU', 'BAU', 'SpecifiedAnnualDemand', 'FUEL', f'E5IPPUREFR_AC_{gas}')[2030]
    n = comp('RD_IPPU', 'NDC', 'SpecifiedAnnualDemand', 'FUEL', f'E5IPPUREFR_AC_{gas}')[2030]
    red.append((b, n))
share = 1 - sum(n for _, n in red) / sum(b for b, _ in red)
rows.append(['DR-SM-01', 'measure', 'RD_IPPU', '', 'NDC', 2030, 'HFC demand below BAU (all four HFC)', 0.05,
             round(share, 4), 'share', '', 'met (minimum)' if share >= 0.05 else 'not met', 'loaded as a minimum'])
# DR-SM-02 valorisation 7 percent in 2035
for sc in ('NDC', 'LTS'):
    r_ = comp('RD_WASTE', sc, 'TotalTechnologyAnnualActivityLowerLimit', 'TECHNOLOGY', 'INORG_RCY_OS')[2035]
    t_ = comp('RD_WASTE', sc, 'SpecifiedAnnualDemand', 'FUEL', 'E5TSWTSW')[2035]
    rows.append(['DR-SM-02', 'measure', 'RD_WASTE', '', sc, 2035, 'recycled inorganic waste over municipal solid waste',
                 0.07, round(r_ / t_, 4), 'share', '', 'met (minimum)' if r_ / t_ >= 0.07 else 'not met',
                 'loaded as a minimum'])
# DR-T037 zero net mangrove loss: wetland area after 2030 not below 2030
for sc in ('NDC', 'LTS'):
    w = comp('RD_AFOLU', sc, 'TotalTechnologyAnnualActivityLowerLimit', 'TECHNOLOGY', 'LU_WET')
    w30 = w[2030] if 2030 in w else None
    low = min(v for y, v in w.items() if y >= 2030) if w30 is not None else None
    ok = w30 is not None and low >= w30 - 1e-9
    rows.append(['DR-T037', 'measure', 'RD_AFOLU', '', sc, 2030, 'wetland area (LU_WET lower limit) after 2030, least value',
                 w30, low, 'Mha', '', 'met (minimum)' if ok else 'not met',
                 'wetland area rows of the model NDC kept, not scaled'])
with open(J / 'sector_targets_check.csv', 'w', newline='', encoding='utf-8') as fh:
    w_ = csv.writer(fh, lineterminator='\n')
    w_.writerow(['value_id', 'kind', 'model', 'emission_label', 'scenario', 'year', 'quantity', 'published', 'solved',
                 'unit', 'gap_percent', 'result', 'note'])
    w_.writerows(rows)
for r in rows:
    print(r[:12])
