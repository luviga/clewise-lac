"""Step 1: sector_targets.csv of the LAC_SECTORS_HON job folder (published sector figures and measures of the NDC 3.0
of Honduras, how each is used) and work/targets_model.csv (the figure of each model and year in the model's unit).

Rule 1d: the NDC 3.0 sector paths start from its own BAU (Tabla 2 p.24, a linear projection of the 2011-2020 series),
not from the inventory the models follow (BTR1: the models reproduce its 2022 values: IPPU 2,087.33 kt, waste
2,563 kt against 2,566.06, agriculture 6.3 Mt against 6,261.81 kt). Each sector figure is therefore matched as the
NDC's percentage cut against its own sector BAU, applied to the model BAU of the same year:
    model target = published cut / NDC sector BAU x |model BAU|
(the absolute value because the LULUCF BAU of HON_AFOLU is a net removal while the NDC's LULUCF BAU is a net source).
Units: HON_IPPU and HON_WASTE solve in kt CO2e, HON_AFOLU in Mt CO2e (factor 0.001 from kt).
Usage: python -I step1_targets.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

import hon_lib as L
import hon_scale as SC

BAU_DOC = {('agriculture', 2030): 6924, ('agriculture', 2035): 7169, ('ippu', 2030): 3062, ('ippu', 2035): 3550,
           ('waste', 2030): 3173, ('waste', 2035): 3501, ('land', 2030): 28062, ('land', 2035): 42432}
UNIT = {'HON_AFOLU': ('Mt CO2e', 0.001), 'HON_IPPU': ('kt CO2e', 1.0), 'HON_WASTE': ('kt CO2e', 1.0)}
LABEL_TEXT = {'agriculture': 'sum of the agricultural CO2e category labels (CO2e_LULUCF_FERMEN, _GESTI, _GESTI_N2O, '
              '_DIREC, _INDIR, _DOLO, _PIEDRA, _UREA, _ACCIONES) plus the rice term of CO2e_LULUCF (AG_RIC); no '
              'single agriculture label',
              'land': 'CO2e_LULUCF without its rice term (AG_RIC)', 'ippu': 'CO2e_IPPU', 'waste': 'CO2e_WASTE'}
FIG = [  # value id, sector, group, model, year, published kt, page, reading status
    ('HON-T010', 'Agriculture', 'agriculture', 'HON_AFOLU', 2030, 4534.3, 'p.25', '3 of 3 (third reading added)'),
    ('HON-T011', 'Agriculture', 'agriculture', 'HON_AFOLU', 2035, 6801.5, 'p.25', '3 of 3 (third reading added)'),
    ('HON-T012', 'IPPU', 'ippu', 'HON_IPPU', 2030, 503.8, 'p.25', '3 of 3'),
    ('HON-T013', 'IPPU', 'ippu', 'HON_IPPU', 2035, 755.7, 'p.25', '3 of 3 (third reading added)'),
    ('HON-T014', 'Waste', 'waste', 'HON_WASTE', 2030, 503.8, 'p.25', '3 of 3'),
    ('HON-T015', 'Waste', 'waste', 'HON_WASTE', 2035, 755.7, 'p.25', '3 of 3 (third reading added)'),
    ('HON-T016', 'LULUCF', 'land', 'HON_AFOLU', 2030, 503.8, 'p.25', '3 of 3'),
    ('HON-T017', 'LULUCF', 'land', 'HON_AFOLU', 2035, 755.7, 'p.25', '3 of 3 (third reading added)'),
]
MEASURES = [  # value id, sector, year, quantity, value, unit, page, status, model, lever, use
    ('HON-S01; HON-S03', 'IPPU', 2030, 'clinker factor of cement', 0.676, 'fraction', 'p.28; HON-05 p.272',
     '3 of 3', 'HON_IPPU', 'InputActivityRatio PROD_CEM CLK_PROD (RAW_MAT_CEM = 1 - factor; PROD_CLK_TRAD cap)',
     'loaded (rule 1a): 0.75 - 0.074'),
    ('HON-S02; HON-S03', 'IPPU', 2035, 'clinker factor of cement', 0.665, 'fraction', 'p.28; HON-05 p.272',
     '3 of 3', 'HON_IPPU', 'InputActivityRatio PROD_CEM CLK_PROD', 'loaded (rule 1a): 0.75 - 0.085'),
    ('HON-T046', 'Waste', 2030, 'per capita solid waste generation, cut against the baseline', 0.05, 'fraction',
     'p.31', '3 of 3', 'HON_WASTE', 'SpecifiedAnnualDemand E5TSWTSW', 'loaded (rule 1a): BAU generation x 0.95'),
    ('HON-T047', 'Waste', 2035, 'per capita solid waste generation, cut against the baseline', 0.10, 'fraction',
     'p.31', '3 of 3', 'HON_WASTE', 'SpecifiedAnnualDemand E5TSWTSW', 'loaded (rule 1a): BAU generation x 0.90'),
    ('HON-S04', 'Waste', 2030, 'rate of use of recoverable solid waste (organic included)', 0.22, 'fraction', 'p.32',
     '3 of 3', 'HON_WASTE', 'lower limits of the separation chains (INORG_*, ORG_*, COMPOST, INORG_RCY_OS)',
     'loaded (rule 1a)'),
    ('HON-S05', 'Waste', 2035, 'rate of use of recoverable solid waste (organic included)', 0.30, 'fraction', 'p.32',
     '3 of 3', 'HON_WASTE', 'lower limits of the separation chains', 'loaded (rule 1a)'),
    ('HON-T036', 'Agriculture', 2035, 'livestock measure, cumulative cut to 2035', 2100.0, 'kt CO2e', 'p.29', '3 of 3',
     'HON_AFOLU', 'none of its own (livestock rows belong to the agriculture group)',
     'checked, not matched: the agriculture figures of p.25 set the one agriculture factor; the model cut of the '
     'livestock labels 2025-2035 is reported beside it'),
    ('HON-T043', 'LULUCF', 2030, 'LULUCF net emissions 1 percent below BAU', 0.01, 'fraction', 'p.30', '3 of 3',
     'HON_AFOLU', 'CO2e_LULUCF', 'not used separately: read as the same target as HON-T016 (p.25 states every sector '
                                 'percentage against the national BAU: 1 percent of 50,381.3 = 503.8 kt)'),
    ('HON-T044', 'LULUCF', 2035, 'net loss of forest cover in conservation areas reduced', 0.70, 'fraction', 'p.38',
     '3 of 3', 'HON_AFOLU', 'none: the model has no conservation-area split of forest loss', 'not loaded (no lever)'),
    ('HON-T045', 'Waste', 2035, 'sanitary landfill capacity of Tegucigalpa', 8000000.0, 't', 'p.31', '3 of 3',
     'HON_WASTE', 'none: a total capacity over 25 years of one site, the model holds yearly flows',
     'not loaded (no lever); the landfill route exists in BAU and NDC'),
    ('HON-S06', 'IPPU', 2035, 'HFC consumption against the Kigali baseline (90 percent in 2029, 70 percent in 2035)',
     '0.90; 0.70', 'fraction', 'p.28', '3 of 3', 'HON_IPPU', 'SpecifiedAnnualDemand of the HFC gases',
     'not loaded: the baseline quantity is not stated in the NDC; the model\'s own HFC measures stay and are scaled'),
    ('HON-T038', 'Agriculture', 2035, 'coffee farms with efficient nitrogen fertiliser management', 3300.0, 'farms',
     'p.29', '2 of 3', 'HON_AFOLU', 'none (farms are not a model quantity)', 'not loaded (no lever)'),
    ('none', 'Agriculture', 2035, 'area of agriculture with reduced nitrogen fertiliser use', 0.127, 'fraction', 'p.30',
     '1 of 3', 'HON_AFOLU', 'none (no fertiliser area share in the model)', 'not loaded (no lever)'),
    ('none', 'Agriculture', 2035, 'drip irrigation area', 20000.0, 'ha', 'p.30', '1 of 3', 'HON_AFOLU',
     'none (no irrigation technology)', 'not loaded (no lever)'),
    ('none', 'Waste', 2035, 'disposal sites with methane use (3 in 2030, 4 in 2035)', 4.0, 'sites', 'p.32', '1 of 3',
     'HON_WASTE', 'none (sites are not a model quantity)', 'not loaded (no lever)'),
    ('none', 'Waste', 2035, 'wastewater treatment plants diagnosed and compliant (80 percent 2030, 90 percent 2035)',
     0.90, 'fraction', 'p.32', '1 of 3', 'HON_WASTE', 'none (plants are not a model quantity)',
     'not loaded (no lever)'),
    ('none', 'LULUCF', 2035, 'land under official conservation schemes increased', 0.02, 'fraction', 'p.38',
     '1 of 3', 'HON_AFOLU', 'none (conservation schemes cover forest and non-forest land; no such split)',
     'not loaded (no lever)'),
]


def main():
    bau_rows = {}
    for r in csv.DictReader(open(M.JOB / 'work' / 'bau_emissions.csv', encoding='utf-8')):
        bau_rows.setdefault(r['model'], []).append((r['emission'], int(r['year']), float(r['value'])))
    rows, tm = [], []
    for vid, sector, g, m, y, kt, page, st in FIG:
        unit, conv = UNIT[m]
        pct = kt / BAU_DOC[(g, y)]
        b = SC.label_value(bau_rows[m], SC.LABELS[(m, g)], y)
        target = pct * abs(b)
        rows.append([vid, sector, 'NDC', y, 'cut against BAU', kt, 'kt CO2e', round(kt * conv, 6), unit, conv,
                     'kt to Mt: 0.001 (SI prefixes)' if conv != 1 else 'same unit', 'HON-01', page, st, m,
                     LABEL_TEXT[g], f'rule 1c group {g}',
                     f'matched (rule 1d) as {pct:.6f} of the model BAU: {kt} / {BAU_DOC[(g, y)]} (NDC sector BAU, '
                     f'Tabla 2 p.24) x |model BAU {b:.4f}| = {target:.4f} {unit}',
                     'LTS equals NDC in this year (rule 4)'])
        tm.append([vid, m, g, y, round(pct, 8), BAU_DOC[(g, y)], kt, round(b, 6), round(target, 6), unit])
    for vid, sector, y, q, v, unit, page, st, m, lever, use in MEASURES:
        rows.append([vid, sector, 'NDC', y, q, v, unit, '', '', '', '', 'HON-01' if 'HON-05' not in page else
                     'HON-01; HON-05', page, st, m, '', lever, use, ''])
    L.write_csv(M.JOB / 'sector_targets.csv', ['value_id', 'sector', 'scenario', 'year', 'quantity', 'value', 'unit',
                                               'value_model_unit', 'model_unit', 'conversion_factor',
                                               'conversion_source', 'source_id', 'page', 'reading_status', 'model',
                                               'emission_label', 'lever', 'use', 'note'], rows)
    L.write_csv(M.JOB / 'work' / 'targets_model.csv', ['value_id', 'model', 'group', 'year', 'share_of_ndc_bau',
                                                       'ndc_sector_bau_kt', 'published_kt', 'model_bau',
                                                       'model_target', 'unit'], tm)
    for r in tm:
        print(r)


main()
