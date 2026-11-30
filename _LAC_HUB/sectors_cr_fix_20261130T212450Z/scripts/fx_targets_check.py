"""Step 4: sector_targets_check.csv with the measures and checks only (cr_targets_check.py of the original job without
the published totals and without the scaling table; the totals are compared in published_totals_comparison.csv).
Published values are read from the original job's sector_targets.csv; solved emissions from runs/<tag>/emissions.csv;
compiled inputs from B1_Output_Params of the clone.
Rows: CR-SM-CLK-2030 and CR-SM-CLK-2035 (clinker ratio, loaded), CR-T047 and CR-T048 (HFC demand against its 2020 to
2022 average, reported, not loaded), CR-SM-SAN-2035 (sanitation share, checked), CR-T058 condition (land labels
negative from 2025 to 2035).
Usage: python -I fx_targets_check.py <run tag>"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_lib as L  # noqa: E402
import csv
import sys
from collections import defaultdict

tag = sys.argv[1]
J = M.JOB
T = {r['value_id']: r for r in csv.DictReader(open(M.ROOT / '_LAC_HUB' / 'sectors_cr_20261130T070101Z' / 'sector_targets.csv', encoding='utf-8'))}
lab = defaultdict(float)
for r in csv.DictReader(open(J / 'runs' / tag / 'emissions.csv', encoding='utf-8')):
    lab[(r['model'], r['scenario'], r['emission'], int(r['year']))] += float(r['value']) * M.KT_PER_UNIT[r['model']]


def comp(model, scen, par, col, item):
    t = L.keyed(M.ROOT / M.MODELS[model][0] / 'B1_Output_Params' / scen / f'{par}.csv')
    return {L.year_of(k): L.num(v) for k, v in t.items() if L.kget(k, col) == item}


def label_sum(model, scen, labels, y):
    return sum(lab[(model, scen, e, y)] for e in labels)


rows = []
for vid in ('CR-SM-CLK-2030', 'CR-SM-CLK-2035'):
    y, v = int(T[vid]['year']), float(T[vid]['value'])
    for sc in ('NDC', 'LTS'):
        got = comp('CR_IPPU', sc, 'InputActivityRatio', 'FUEL', 'CLK_PROD')[y]
        rows.append([vid, 'measure', 'CR_IPPU', '', sc, y, 'clinker per unit of cement', v, got, 'ratio', '',
                     'equal' if abs(got - v) < 1e-9 else 'differs', 'loaded on the clinker input ratio of cement'])
gases = ('E5IPPUREFR_AC_HFC32', 'E5IPPUREFR_AC_HFC125', 'E5IPPUREFR_AC_HFC134a', 'E5IPPUREFR_AC_HFC143a',
         'E5IPPUREFR_AC_HFC152a', 'E5IPPUREFR_AC_HFC23', 'E5IPPUFIRE_PROT_HFC125', 'E5IPPUAEROSOLS_HFC152a',
         'E5IPPUFLUOR_GLASS_HFC152a')
dem = {sc: defaultdict(float) for sc in ('BAU', 'NDC', 'LTS')}
for sc in dem:
    for g in gases:
        for y, v in comp('CR_IPPU', sc, 'SpecifiedAnnualDemand', 'FUEL', g).items():
            dem[sc][y] += v
base = sum(dem['BAU'][y] for y in (2020, 2021, 2022)) / 3
for vid in ('CR-T047', 'CR-T048'):
    y, v = int(T[vid]['year']), float(T[vid]['value'])
    for sc in ('NDC', 'LTS'):
        red = 1 - dem[sc][y] / base
        rows.append([vid, 'measure', 'CR_IPPU', '', sc, y, 'HFC demand (kg) against its 2020 to 2022 average', v,
                     round(red, 4), 'fraction', '', 'reported, not loaded',
                     'the Kigali baseline adds 65 percent of the HCFC baseline, which the model does not hold, so the '
                     'published cut is not comparable with this HFC-only figure'])
san = float(T['CR-SM-SAN-2035']['value'])
for sc in ('NDC', 'LTS'):
    def lo(t):
        return comp('CR_WASTE', sc, 'TotalTechnologyAnnualActivityLowerLimit', 'TECHNOLOGY', t).get(2035, 0.0)
    treated, sewer, septic = lo('PTAR_OLD') + lo('PTAR_NEW'), lo('SEWERWW'), lo('SEPT_SYST')
    share = treated / (sewer + septic)
    rows.append(['CR-SM-SAN-2035', 'measure', 'CR_WASTE', '', sc, 2035,
                 'people on sewers with treatment over people on sewers and septic systems', san, round(share, 4),
                 'share', round((share - san) / san * 100, 2), 'checked', 'denominator not defined by the NDC'])
for sc in ('NDC', 'LTS'):
    vals = {y: label_sum('CR_AFOLU', sc, M.AFOLU_LAND, y) for y in range(2025, 2036)}
    worst = max(vals.values())
    rows.append(['CR-T058', 'condition', 'CR_AFOLU', 'land labels', sc, '2025 to 2035',
                 'land labels net emission, highest year', '< 0', round(worst, 2), 'kt CO2e', '',
                 'negative in every year' if worst < 0 else 'not negative in every year',
                 'the printed 76938 Gg CO2e is not used (its unit cannot hold)'])
with open(J / 'sector_targets_check.csv', 'w', newline='', encoding='utf-8') as fh:
    w_ = csv.writer(fh, lineterminator='\n')
    w_.writerow(['value_id', 'kind', 'model', 'emission_label', 'scenario', 'year', 'quantity', 'published', 'solved',
                 'unit', 'difference_percent', 'result', 'note'])
    w_.writerows(rows)
for r in rows:
    print(r[:12])
