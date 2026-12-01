"""Step 1: sector_targets.csv, every sector figure and measure of Ecuador's NDC in force (ECU-01, second NDC
2026-2035) and long-term document (ECU-03, PLANMICC 2024-2070), with its reading status, the conversion to the
model's emission unit, the model and emission label it maps to, and how this job uses it. Figures carry the value of
the #13 table (_LAC_HUB/ndc_verify_20261121T233937Z/scenario_values.csv) where the table has the row; measures the
table lacks were read three times (third_readings.csv).
Model emission units: ECU_IPPU and ECU_WASTE Mt CO2e (A-O_Parametrization 'MtCO2e'; their 2022 history, 4.45 and
5.07, against the 2022 inventory of ECU-01 p.26, 4,245.78 and 4,790.54 kt), 1 kt = 0.001 Mt (SI prefixes kilo 10^3 and
mega 10^6, BIPM SI Brochure 9th edition, Table 7, source SI-01); ECU_USCUSS and ECU_AGR kt CO2e (ECU_AGR A-Xtra_Emissions
'Gg de Gas'; ECU_USCUSS 2022 history 25,829.5 against 25,823.20 kt of the same inventory), factor 1.
Usage: python -I step1_targets.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

TABLE = M.ROOT / '_LAC_HUB' / 'ndc_verify_20261121T233937Z' / 'scenario_values.csv'
tab = {r['value_id']: r for r in csv.DictReader(open(TABLE, encoding='utf-8')) if r['country'] in ('ECU', 'Ecuador')}
KT_TO_MT = 0.001
CONV_SRC = 'SI-01 Table 7 (kilo 10^3, mega 10^6)'
COLS = ['value_id', 'sector', 'scenario', 'year', 'quantity', 'value', 'unit', 'value_model_unit', 'model_unit',
        'conversion_factor', 'conversion_source', 'source_id', 'page', 'reading_status', 'model', 'emission_label',
        'lever', 'use', 'note']
rows = []


def fig(vid, sector, model, label, use, note=''):
    r = tab[vid]
    v = float(r['value_standard'])
    kt_model = model in ('ECU_USCUSS', 'ECU_AGR')
    fac = 1 if kt_model else KT_TO_MT
    rows.append(dict(value_id=vid, sector=sector, scenario=r['scenario'], year=r['year'], quantity='level', value=v,
                     unit='kt CO2e', value_model_unit=round(v * fac, 6), model_unit='kt CO2e' if kt_model else 'Mt CO2e',
                     conversion_factor=fac, conversion_source='same unit' if kt_model else CONV_SRC,
                     source_id=r['source_id'],
                     page=r['page'], reading_status=r['check_status'], model=model, emission_label=label, lever='',
                     use=use, note=note))


AGR_LABEL = 'none (ECU_AGR has no single CO2e label; CO2e_ labels by category)'
IPPU_LABEL = 'CO2e_CEM and CO2e_IPPU (process CO2; CO2e_HFC left out, see note)'
NO_IPPU_HFC = ('PLANMICC p.126 and p.128: HFC and other fluorinated gases were not modelled in the IPPU pathway; the '
               'model labels of the processes it covers are compared')
F35 = 'not used: a long-term value dated 2035 or earlier is overruled by the NDC (rule 4)'
F70 = 'not used: after the model horizon (2050)'
# Agriculture (CC 2070 'Metas del sector Agricultura', p.115 and p.117)
fig('ECU-T044', 'Agriculture', 'ECU_AGR', AGR_LABEL, F35)
fig('ECU-P111', 'Agriculture', 'ECU_AGR', AGR_LABEL, F35)
fig('ECU-P112', 'Agriculture', 'ECU_AGR', AGR_LABEL,
    'reported only: ECU_AGR values stay as they are (decision of 23 November); listed under Decisions for Luis')
fig('ECU-P113', 'Agriculture', 'ECU_AGR', AGR_LABEL, F70)
# LULUCF (Figura 26, p.125): net emissions
fig('ECU-T047', 'LULUCF', 'ECU_USCUSS', 'CO2e_CUT (net)', F35)
fig('ECU-P116', 'LULUCF', 'ECU_USCUSS', 'CO2e_CUT (net)', F35)
fig('ECU-P117', 'LULUCF', 'ECU_USCUSS', 'CO2e_CUT (net)', 'LTS 2050 level matched by scaling (rule 1b, rule 4)')
fig('ECU-P118', 'LULUCF', 'ECU_USCUSS', 'CO2e_CUT (net)', F70)
# IPPU (Figura 30, p.133)
fig('ECU-T052', 'IPPU', 'ECU_IPPU', IPPU_LABEL, F35, NO_IPPU_HFC)
fig('ECU-P121', 'IPPU', 'ECU_IPPU', IPPU_LABEL, F35, NO_IPPU_HFC)
fig('ECU-P122', 'IPPU', 'ECU_IPPU', IPPU_LABEL, 'LTS 2050 level matched by scaling (rule 1b, rule 4)', NO_IPPU_HFC)
fig('ECU-P123', 'IPPU', 'ECU_IPPU', IPPU_LABEL, F70, NO_IPPU_HFC)
# Waste (Figura 36, p.143)
fig('ECU-T056', 'Waste', 'ECU_WASTE', 'CO2e_WASTE', F35)
fig('ECU-P126', 'Waste', 'ECU_WASTE', 'CO2e_WASTE', F35)
fig('ECU-P127', 'Waste', 'ECU_WASTE', 'CO2e_WASTE', 'LTS 2050 level matched by scaling (rule 1b, rule 4)',
    'Figura 16 (p.97) labels 3,255 kt for waste in 2050 (ECU-P099, 2 of 3); the sector targets of p.143 are used '
    'because the plan names them as the sector targets (Metas del sector Residuos)')
fig('ECU-P128', 'Waste', 'ECU_WASTE', 'CO2e_WASTE', F70)
# Figura 16 sub-sector values (p.97): reported beside, never targets
for vid, sec, model, label in (('ECU-P082', 'LULUCF emissions', 'ECU_USCUSS', 'CO2e_CUT (gross part)'),
                               ('ECU-P083', 'LULUCF emissions', 'ECU_USCUSS', 'CO2e_CUT (gross part)'),
                               ('ECU-P102', 'LULUCF removals', 'ECU_USCUSS', 'CO2e_CUT (removal part)'),
                               ('ECU-P103', 'LULUCF removals', 'ECU_USCUSS', 'CO2e_CUT (removal part)'),
                               ('ECU-P086', 'Agriculture (livestock)', 'ECU_AGR', AGR_LABEL),
                               ('ECU-P087', 'Agriculture (livestock)', 'ECU_AGR', AGR_LABEL),
                               ('ECU-P090', 'Agriculture (crops)', 'ECU_AGR', AGR_LABEL),
                               ('ECU-P091', 'Agriculture (crops)', 'ECU_AGR', AGR_LABEL),
                               ('ECU-P094', 'IPPU', 'ECU_IPPU', IPPU_LABEL), ('ECU-P095', 'IPPU', 'ECU_IPPU', IPPU_LABEL),
                               ('ECU-P098', 'Waste', 'ECU_WASTE', 'CO2e_WASTE'), ('ECU-P099', 'Waste', 'ECU_WASTE', 'CO2e_WASTE')):
    fig(vid, sec, model, label, 'reported only: sub-sector chart labels of Figura 16; the sector targets of the '
        'sector chapters are the figures matched')


def measure(vid, sector, scen, year, quantity, value, unit, src, page, status, model, lever, use, note=''):
    rows.append(dict(value_id=vid, sector=sector, scenario=scen, year=year, quantity=quantity, value=value, unit=unit,
                     value_model_unit=value, model_unit=unit, conversion_factor=1, conversion_source='same unit',
                     source_id=src, page=page, reading_status=status, model=model, emission_label='', lever=lever,
                     use=use, note=note))


R3 = '3 of 3 (third_readings.csv)'
# LTS measures with a lever (PLANMICC Tabla 26, FASE II 2036-2050)
measure('ECU-M201', 'IPPU', 'LTS', 2050, 'clinker factor', 0.60, 'fraction', 'ECU-03', 'p.134', R3, 'ECU_IPPU',
        'InputActivityRatio PROD_CEM CLK_PROD (RAW_MAT_CEM takes 1 minus it)', 'loaded into LTS 2036-2050 (rule 1a)')
measure('ECU-M202', 'IPPU', 'LTS', 2050, 'cut of ceramics emissions against the base year', 0.10, 'fraction',
        'ECU-03', 'p.135', R3, 'ECU_IPPU', 'EmissionActivityRatio CERAMICS', 'loaded into LTS 2036-2050 (rule 1a)',
        'read as a cut of the emission factor per unit of ceramics produced')
measure('ECU-M203', 'IPPU', 'LTS', 2050, 'cut of lime emissions', 0.05, 'fraction', 'ECU-03', 'p.135', R3,
        'ECU_IPPU', 'EmissionActivityRatio LIME_PROD', 'loaded into LTS 2036-2050 (rule 1a)',
        'no base of comparison printed; read as a cut of the emission factor per unit of lime')
# LTS measures not loaded
measure('ECU-M204', 'IPPU', 'LTS', 2050, 'cut of HFC and PFC imports', 0.80, 'fraction', 'ECU-03', 'p.135', R3,
        'ECU_IPPU', 'SpecifiedAnnualDemand E5IPPUHFC* (lever exists)', 'not loaded: no base of comparison printed',
        'the cut cannot be turned into a demand without a base year or base scenario')
measure('ECU-M205', 'IPPU', 'LTS', 2050, 'CO2 used by carbon capture in cement', 300, 'kt CO2', 'ECU-03', 'p.134', R3,
        'ECU_IPPU', 'none (no capture technology in the model)', 'not loaded: no lever')
measure('ECU-M206', 'Waste', 'LTS', 2050, 'shares of solid waste by treatment (recycling and treatment 34%, organic '
        'waste in MBT plants 10%, landfill waste in landfills with biogas power 50%, open dumps 30%)', '', 'fraction',
        'ECU-03', 'p.144;p.145', '1 of 3', 'ECU_WASTE',
        'activity limits of COMPOST, INORG_RCY_OS, LANDFILL_ELEC, NO_CONTR_OD (a share of a waste flow, not a limit)',
        'not loaded: the lever needs a conversion of a share of a modelled flow into an activity limit')
measure('ECU-M207', 'LULUCF', 'LTS', 2050, 'conservation area 9 Mha; net deforestation cut 73.48% (12,194.5 ha per '
        'year); gross deforestation cut 50.30%', '', 'mixed', 'ECU-03', 'p.126', '1 of 3', 'ECU_USCUSS',
        'SpecifiedAnnualDemand of land-change fuels (areas per year, not rates or stocks)',
        'not loaded: the lever needs a conversion of rates and stocks into yearly land-change demands')
measure('ECU-M208', 'Agriculture', 'LTS', 2050, 'climate-smart livestock 50% of the herd; 20% of synthetic nitrogen '
        'replaced', '', 'fraction', 'ECU-03', 'p.116', '1 of 3', 'ECU_AGR', 'EmissionActivityRatio (SmartGrid rows)',
        'not loaded: ECU_AGR values stay as they are (decision of 23 November)')
for vid, what in (('ECU-T036', 'electricity share of industrial energy'), ('ECU-T037', 'waste share of industrial energy')):
    r = tab[vid]
    measure(vid, 'Energy (industry)', 'LTS', r['year'], what, float(r['value_standard']), 'fraction', r['source_id'],
            r['page'], r['check_status'], 'none of the sector models', 'none (fuel use of industry is in ECU_Energy)',
            'not loaded: no lever in the sector models (energy models are outside this job)')
measure('ECU-T054', 'IPPU', 'LTS', 2035, 'CO2 used by carbon capture in cement', 100, 'kt CO2', 'ECU-03', 'p.134',
        tab['ECU-T054']['check_status'], 'ECU_IPPU', 'none', F35)
# NDC: sector action lines without a quantity (ECU-01 Tabla 3, p.55)
for sector, model, lever in (('IPPU', 'ECU_IPPU', 'clinker factor; HFC demands and imports'),
                             ('Agriculture', 'ECU_AGR', 'EmissionActivityRatio (SmartGrid rows)'),
                             ('LULUCF', 'ECU_USCUSS', 'land-change demands (Efficiency rows)'),
                             ('Waste', 'ECU_WASTE', 'landfill gas power, composting, recycling, wastewater treatment limits')):
    measure(f'ECU-N-{sector[:4].upper()}', sector, 'NDC', 2035, 'sector action lines, no quantity', '', '', 'ECU-01',
            'p.55', '1 of 3 (no number to verify)', model, lever,
            'no published sector figure or quantified measure: the model\'s existing NDC measures stay, labelled '
            'ASSUMPTION (rule 1e)', 'the NDC target is economy-wide only (ECU-T001 to ECU-T005, p.52 to p.57)')
with open(M.JOB / 'sector_targets.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'rows')
