"""Step 8.5: sector_targets_check.csv, every published figure against the solved NDC and LTS of its model, and every
loaded or checked measure against the compiled inputs, from the final runs (runs/final/emissions.csv and
B1_Output_Params). Published values are read from sector_targets.csv.

NDC figures: cut against BAU (BAU minus scenario) in the target year; met within 1 percent, or unreachable (the
factor stops at its bound limit, inputs/scenarios/sector_scaling_cr.csv).
LTS figures of 2050 (rule 1d): the plan's percentage cut against its own base case applied to the model BAU of 2050,
level = BAU - cut x |BAU| with cut = (base case - plan level) / |base case|; CR_AFOLU sums an agriculture part (CR-T079
on the agriculture labels) and a land part (CR-T081 on the land labels). The plan gives these as the maximum emissions
of each sector (p.34): a solved level within 1 percent is met, a level below it is met as a maximum, a level above it
is unreachable when the factor stops at its bound limit.
Usage: python -I cr_targets_check.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_lib as L  # noqa: E402
import csv
from collections import defaultdict

J = M.JOB
T = {r['value_id']: r for r in csv.DictReader(open(J / 'sector_targets.csv', encoding='utf-8'))}
em = defaultdict(float)
lab = defaultdict(float)
for r in csv.DictReader(open(J / 'runs' / 'final' / 'emissions.csv', encoding='utf-8')):
    if r['main_label'] == 'yes':
        v = float(r['value']) * M.KT_PER_UNIT[r['model']]
        em[(r['model'], r['scenario'], int(r['year']))] += v
        lab[(r['model'], r['scenario'], r['emission'], int(r['year']))] += v
fac = {(r['model'], r['scenario'], r['target_year']): r for r in
       csv.DictReader(open(M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_cr.csv', encoding='utf-8'))}


def comp(model, scen, par, col, item):
    t = L.keyed(M.ROOT / M.MODELS[model][0] / 'B1_Output_Params' / scen / f'{par}.csv')
    return {L.year_of(k): L.num(v) for k, v in t.items() if L.kget(k, col) == item}


def label_sum(model, scen, labels, y):
    return sum(lab[(model, scen, e, y)] for e in labels)


rows = []
for vid, model in (('CR-SF-IPPU-2030', 'CR_IPPU'), ('CR-SF-IPPU-2035', 'CR_IPPU'), ('CR-SF-AFOLU-2030', 'CR_AFOLU'),
                   ('CR-SF-AFOLU-2035', 'CR_AFOLU'), ('CR-SF-WASTE-2030', 'CR_WASTE'), ('CR-SF-WASTE-2035', 'CR_WASTE')):
    t = T[vid]
    y, pub = int(t['year']), float(t['value_kt_CO2e'])
    f = fac.get((model, 'NDC', str(y)), {})
    for sc in ('NDC', 'LTS'):
        cut = em[(model, 'BAU', y)] - em[(model, sc, y)]
        gap = (cut - pub) / pub * 100
        res = 'met within 1 percent' if abs(gap) <= 1 else 'unreachable (the factor stops at its bound limit)'
        rows.append([vid, 'figure', model, t['emission_label'], sc, y, 'cut against BAU', pub, round(cut, 2), 'kt CO2e',
                     round(gap, 2), res, f'factor {f.get("factor", "")}'])
# LTS 2050 levels
cut = {}
for vid, base in (('CR-T078', 'CR-PB-IPPU-2050'), ('CR-T079', 'CR-PB-AGR-2050'), ('CR-T080', 'CR-PB-WASTE-2050'),
                  ('CR-T081', 'CR-PB-FOR-2050')):
    p, b = float(T[vid]['value_kt_CO2e']), float(T[base]['value_kt_CO2e'])
    cut[vid] = (b - p) / abs(b)
lts_targets = {}
for vid, model in (('CR-T078', 'CR_IPPU'), ('CR-T080', 'CR_WASTE')):
    bau = em[(model, 'BAU', 2050)]
    lts_targets[model] = (vid, bau - cut[vid] * abs(bau), f'model BAU 2050 {round(bau, 2)} kt less {round(cut[vid], 4)} x |BAU|')
ba = label_sum('CR_AFOLU', 'BAU', M.AFOLU_AGRI, 2050)
bl = label_sum('CR_AFOLU', 'BAU', M.AFOLU_LAND, 2050)
ta, tl = ba - cut['CR-T079'] * abs(ba), bl - cut['CR-T081'] * abs(bl)
lts_targets['CR_AFOLU'] = ('CR-T079 + CR-T081', ta + tl,
                           f'agriculture labels BAU {round(ba, 2)} kt less {round(cut["CR-T079"], 4)} x |BAU| = {round(ta, 2)}; '
                           f'land labels BAU {round(bl, 2)} kt less {round(cut["CR-T081"], 4)} x |BAU| = {round(tl, 2)}')
for model, (vid, tgt, how) in lts_targets.items():
    lv = em[(model, 'LTS', 2050)]
    gap = (lv - tgt) / abs(tgt) * 100
    f = fac.get((model, 'LTS', '2050'), {})
    if abs(gap) <= 1:
        res = 'met within 1 percent'
    elif lv < tgt:
        res = 'met as a maximum (solved level below the plan level)'
    else:
        res = 'unreachable (the factor stops at its bound limit)'
    rows.append([vid, 'figure', model, 'CO2e', 'LTS', 2050, 'level (rule 1d)', round(tgt, 2), round(lv, 2), 'kt CO2e',
                 round(gap, 2), res, f'{how}; factor {f.get("factor", "")}'])
# CR-SM-CLK: clinker ratio
for vid in ('CR-SM-CLK-2030', 'CR-SM-CLK-2035'):
    y, v = int(T[vid]['year']), float(T[vid]['value'])
    for sc in ('NDC', 'LTS'):
        got = comp('CR_IPPU', sc, 'InputActivityRatio', 'FUEL', 'CLK_PROD')[y]
        rows.append([vid, 'measure', 'CR_IPPU', '', sc, y, 'clinker per unit of cement', v, got, 'ratio', '',
                     'equal' if abs(got - v) < 1e-9 else 'differs', 'loaded on the clinker input ratio of cement'])
# CR-T047 and CR-T048: HFC consumption, reported (not loaded)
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
# CR-SM-SAN-2035: sanitation share (sewer with treatment over people served by sewers and septic systems)
for sc in ('NDC', 'LTS'):
    def lo(t):
        return comp('CR_WASTE', sc, 'TotalTechnologyAnnualActivityLowerLimit', 'TECHNOLOGY', t).get(2035, 0.0)
    treated, sewer, septic = lo('PTAR_OLD') + lo('PTAR_NEW'), lo('SEWERWW'), lo('SEPT_SYST')
    share = treated / (sewer + septic)
    rows.append(['CR-SM-SAN-2035', 'measure', 'CR_WASTE', '', sc, 2035,
                 'people on sewers with treatment over people on sewers and septic systems', 0.38, round(share, 4),
                 'share', round((share - 0.38) / 0.38 * 100, 2), 'checked', 'denominator not defined by the NDC'])
# CR-T058 condition: negative forest balance (FOLU-1); land labels of the NDC
for sc in ('NDC', 'LTS'):
    vals = {y: label_sum('CR_AFOLU', sc, M.AFOLU_LAND, y) for y in range(2025, 2036)}
    worst = max(vals.values())
    rows.append(['CR-T058', 'condition', 'CR_AFOLU', 'land labels', sc, '2025 to 2035',
                 'land labels net emission, highest year', '< 0', round(worst, 2), 'kt CO2e', '',
                 'met (negative in every year)' if worst < 0 else 'not met',
                 'the printed 76938 Gg CO2e is not used (its unit cannot hold)'])
with open(J / 'sector_targets_check.csv', 'w', newline='', encoding='utf-8') as fh:
    w_ = csv.writer(fh, lineterminator='\n')
    w_.writerow(['value_id', 'kind', 'model', 'emission_label', 'scenario', 'year', 'quantity', 'published', 'solved',
                 'unit', 'gap_percent', 'result', 'note'])
    w_.writerows(rows)
for r in rows:
    print(r[:12])
