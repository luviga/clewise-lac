"""Steps 1 and 8.5: published sector values of Jamaica and their check against the solved scenarios.
Writes in the job folder:
  sector_targets.csv        every sector row of Jamaica in the #13 table (and the NDC forestry measures the table lacks),
                            what it maps to in the models and how it is used;
  third_readings.csv        three readings of each value used that the table lacks or holds as 2 of 3;
  sector_targets_check.csv  each value used or reported, against the solved value of the model (Output.csv of each
                            B1 runner solve, read every run).
Usage: python -I targets_tables.py"""
import csv
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jamlib as J  # noqa: E402

TABLE = J.ROOT / '_LAC_HUB' / 'ndc_verify_20261121T233937Z' / 'scenario_values.csv'
SCOUT = J.ROOT / '_LAC_HUB' / 'ndc_scout_20261121T204620Z' / 'targets_JAM.csv'
LAND_NDC = 1.0990   # Mha, NDC 3.0 p.9 (10,990 km2 of landmass)
LAND_LTS = 1.0991   # Mha, LTS p.30 (total area 10,991 km2)

# use of every Jamaica sector row: value_id -> (sector, quantity, model, label or lever, use)
USE = {
    'JAM-T005': ('economy-wide incl. forestry', 'cut against base year', '', '', 'report only: economy-wide target, no sector figure'),
    'JAM-T006': ('economy-wide incl. forestry', 'cut against BAU', '', '', 'report only: economy-wide target, no sector figure'),
    'JAM-T007': ('economy-wide incl. forestry', 'cut against base year', '', '', 'report only: economy-wide target, no sector figure'),
    'JAM-T008': ('economy-wide incl. forestry', 'cut against BAU', '', '', 'report only: economy-wide target, no sector figure'),
    'JAM-T011': ('energy and cement', 'cut against base year', '', '', 'report only: energy and cement, not a sector model of this job'),
    'JAM-T012': ('energy and cement', 'cut against BAU', '', '', 'report only: energy and cement, not a sector model of this job'),
    'JAM-T013': ('economy-wide incl. forestry', 'cut against base year', '', '', 'report only: economy-wide target, no sector figure'),
    'JAM-T014': ('economy-wide incl. forestry', 'cut against BAU', '', '', 'report only: economy-wide target, no sector figure'),
    'JAM-T015': ('economy-wide incl. forestry', 'cut against base year', '', '', 'report only: economy-wide target, no sector figure'),
    'JAM-T016': ('economy-wide incl. forestry', 'cut against BAU', '', '', 'report only: economy-wide target, no sector figure'),
    'JAM-T032': ('IPPU cement', 'level against base', '', '', 'not modelled: Jamaica has no IPPU model'),
    'JAM-T033': ('IPPU cement', 'cut', '', '', 'not modelled: Jamaica has no IPPU model'),
    'JAM-T034': ('forestry', 'measure', 'JAM_AFOLU', 'none', 'no lever: the model has no protected-area quantity; protection keeps the BAU mangrove area'),
    'JAM-T035': ('forestry', 'measure', 'JAM_AFOLU', 'none', 'no lever: restoration and protection are one area; the restored part is loaded through JAM-T039'),
    'JAM-T036': ('forestry', 'measure', 'JAM_AFOLU', 'E5BOSDEN demand, LU_DEN band', 'loaded in NDC (+0.025277 Mha by 2035)'),
    'JAM-T037': ('forestry', 'measure', 'JAM_AFOLU', 'none', 'no lever: urban trees are not a land class of the model'),
    'JAM-T038': ('forestry', 'measure', 'JAM_AFOLU', 'none', 'no lever and no year: tree cover within Local Planning Areas'),
    'JAM-T039': ('forestry', 'measure', 'JAM_AFOLU', 'E5BOSMAN demand, LU_MAN band', 'loaded in NDC (+0.0022 Mha by 2030)'),
    'JAM-T040': ('forestry', 'measure', 'JAM_AFOLU', 'E5BOSMAN demand, LU_MAN band', 'loaded in NDC (+0.0010 Mha more by 2035)'),
    'JAM-T041': ('forestry', 'measure', 'JAM_AFOLU', 'none', 'no lever: seagrass is not a land class of the model'),
    'JAM-T042': ('forestry', 'measure', 'JAM_AFOLU', 'none', 'no lever: conservation keeps the BAU area'),
    'JAM-T043': ('forestry', 'measure', 'JAM_AFOLU', 'LU_FOR', 'held back by #13 (no year); checked: no scenario loses forest against 2021'),
    'JAM-T044': ('water', 'measure', '', 'none', 'no lever: non-revenue water is not in the waste model'),
    'JAM-P008': ('energy and cement', 'projection', '', '', 'report only (mixed sectors)'),
    'JAM-P009': ('energy and cement', 'projection', '', '', 'report only (mixed sectors)'),
    'JAM-P010': ('energy and cement', 'projection', '', '', 'report only (mixed sectors)'),
    'JAM-P011': ('energy and cement', 'projection', '', '', 'report only (mixed sectors)'),
    'JAM-P012': ('energy, cement and forestry', 'projection', '', '', 'report only (mixed sectors)'),
    'JAM-P013': ('energy, cement and forestry', 'projection', '', '', 'report only (mixed sectors)'),
    'JAM-P014': ('energy, cement and forestry', 'projection', '', '', 'report only (mixed sectors)'),
    'JAM-T087': ('IPPU cement', 'measure', '', '', 'not modelled: Jamaica has no IPPU model'),
    'JAM-T088': ('IPPU cement', 'measure', '', '', 'not modelled: Jamaica has no IPPU model'),
    'JAM-T089': ('industry energy', 'measure', '', '', 'not a sector model of this job (energy model)'),
    'JAM-T090': ('IPPU cement fuel', 'measure', '', '', 'not modelled in a sector model of this job'),
    'JAM-T091': ('industry energy', 'measure', '', '', 'not a sector model of this job (energy model)'),
    'JAM-T092': ('IPPU', 'cut against base year', '', '', 'not modelled: Jamaica has no IPPU model'),
    'JAM-T093': ('forestry', 'measure', 'JAM_AFOLU', 'LU_FOR', 'dated 2030: overruled by the NDC, which holds forest values (rule 4); reported'),
    'JAM-T094': ('forestry', 'measure', 'JAM_AFOLU', 'none', 'dated 2030 and no lever (the model has no deforestation flow)'),
    'JAM-T095': ('forestry', 'measure', 'JAM_AFOLU', 'LU_FOR', 'checked in LTS 2050 against 2021 (first model year for 2020)'),
    'JAM-T096': ('forestry', 'measure', 'JAM_AFOLU', 'E5BOSMAN demand, LU_MAN band', 'loaded in LTS after 2035 (+0.004 Mha above BAU by 2050)'),
    'JAM-T097': ('forestry', 'measure', 'JAM_AFOLU', 'E5BOSSEC demand, LU_SEC band', 'loaded in LTS after 2035 (+150 ha per year on top of NDC)'),
    'JAM-T098': ('agriculture', 'cut against base year', 'JAM_AFOLU', 'CO2e of T5*GAN', 'dated 2030: overruled by the NDC, which holds livestock values (rule 4); reported'),
    'JAM-T099': ('agriculture', 'cut against base year', 'JAM_AFOLU', 'none', 'dated 2030 and gas-specific: the model has no CH4 label'),
    'JAM-T100': ('agriculture', 'measure with sequestration figure', 'JAM_AFOLU', 'EmissionActivityRatio LU_CROP (CO2eO)', 'loaded in LTS after 2035 (27 kt CO2e per year by 2050)'),
    'JAM-T101': ('waste', 'measure', 'JAM_WASTE', 'none', 'no year printed (held out by #13 scout); reported'),
    'JAM-T102': ('waste', 'cut', 'JAM_WASTE', 'CO2e_WASTE', 'held back by #13 (no year); reported'),
    'JAM-T103': ('waste', 'measure', 'JAM_WASTE', 'none', 'no year printed; reported'),
}


def read_table():
    t = pd.read_csv(TABLE)
    t = t[t.country == 'Jamaica'].set_index('value_id')
    s = pd.read_csv(SCOUT).rename(columns={'target_id': 'value_id', 'target_year': 'year', 'document_kind': 'scenario'}).set_index('value_id')
    return t, s


def activity(model, scen):
    f = J.ROOT / J.MODELS[model] / 'Executables' / f'{scen}_0' / f'{scen}_0_Output.csv'
    d = pd.read_csv(f, low_memory=False, usecols=['Technology', 'Emission', 'Year', 'TotalTechnologyAnnualActivity',
                                                   'AnnualTechnologyEmission'])
    a = d[d.TotalTechnologyAnnualActivity.notna()].groupby(['Technology', 'Year']).TotalTechnologyAnnualActivity.sum()
    e = d[d.AnnualTechnologyEmission.notna()].groupby(['Technology', 'Emission', 'Year']).AnnualTechnologyEmission.sum()
    return a, e


def main():
    t, s = read_table()
    rows = []
    for vid, (sector, qty, model, lever, use) in USE.items():
        if vid in t.index:
            r = t.loc[vid]
            val, unit, year, src, page, status, scen = r.value_standard, r.unit_standard, r.year, r.source_id, r.page, r.check_status, r.scenario
        else:
            r = s.loc[vid]
            val, unit, year, src, page = r.value, r.unit, r.year, r.source_id, r.page
            status = 'not in the #13 table: three readings in third_readings.csv' if vid in READ3 else 'not in the #13 table'
            scen = r.scenario
        kt = ''
        if isinstance(unit, str) and unit.lower().startswith('kt co2'):
            kt = val
        elif isinstance(unit, str) and unit.lower().startswith('mtco2'):
            kt = float(val) * 1000
        if vid in READ3 and vid in t.index:
            status = f'{status}; third reading agrees (third_readings.csv)'
        rows.append([vid, sector, scen, '' if pd.isna(year) else int(year), qty, val, unit, kt, src, page, status,
                     model, 'CO2e' if model == 'JAM_AFOLU' else ('CO2e_WASTE' if model == 'JAM_WASTE' else ''), lever, use])
    rows.append(['JAM-LTS-p89', 'waste', 'reference', 2050, 'reference projection', 1.3, 'MtCO2e', 1300, 'JAM-02', 'p.89',
                 'own reading (report only; reference trajectory of the waste sector, rule 3)', 'JAM_WASTE', 'CO2e_WASTE',
                 '', 'reported beside the model BAU; also confirms that the model emission unit is Mt CO2e'])
    J.write_csv(J.JOB / 'sector_targets.csv',
                ['value_id', 'sector', 'scenario', 'year', 'quantity', 'value', 'unit', 'value_kt_CO2e', 'source_id', 'page',
                 'reading_status', 'model', 'emission_label', 'lever', 'use'], rows)
    # third readings
    tr = []
    for vid, (r1, r2, r3, page, unit, year) in READ3.items():
        tr.append([vid, 'JAM-01' if vid < 'JAM-T045' else 'JAM-02', page, r1, r2, r3, unit, year,
                   'agree' if r1 == r2 == r3 else 'disagree'])
    J.write_csv(J.JOB / 'third_readings.csv', ['value_id', 'source_id', 'page', 'reading_1_scout', 'reading_2_page_text',
                                                'reading_3_blind_reader', 'unit', 'year', 'result'], tr)
    # checks on the solved scenarios
    act, emi = {}, {}
    for sc in J.SCEN:
        act[sc], emi[sc] = activity('JAM_AFOLU', sc)
    A = lambda sc, tech, y: float(act[sc].get((tech, y), 0.0))  # noqa: E731
    ck = []

    def add(vid, sc, qty, pub, sol, unit, status):
        gap = '' if pub in ('', None) or sol in ('', None) or float(pub) == 0 else round(100 * (float(sol) - float(pub)) / abs(float(pub)), 2)
        ck.append([vid, sc, 'JAM_AFOLU', qty, pub, '' if sol in ('', None) else round(float(sol), 6), unit, gap, status])

    add('JAM-T036', 'NDC', 'LU_DEN activity NDC minus BAU, 2035', 0.025277, A('NDC', 'LU_DEN', 2035) - A('BAU', 'LU_DEN', 2035), 'Mha', 'measure loaded')
    add('JAM-T039', 'NDC', 'LU_MAN activity NDC minus BAU, 2030', 0.0022, A('NDC', 'LU_MAN', 2030) - A('BAU', 'LU_MAN', 2030), 'Mha', 'measure loaded')
    add('JAM-T040', 'NDC', 'LU_MAN activity NDC minus BAU, 2035', 0.0032, A('NDC', 'LU_MAN', 2035) - A('BAU', 'LU_MAN', 2035), 'Mha', 'measure loaded')
    add('JAM-T096', 'LTS', 'LU_MAN activity LTS minus BAU, 2050', 0.004, A('LTS', 'LU_MAN', 2050) - A('BAU', 'LU_MAN', 2050), 'Mha', 'measure loaded')
    add('JAM-T097', 'LTS', 'LU_SEC activity LTS minus NDC, 2050', 0.00225, A('LTS', 'LU_SEC', 2050) - A('NDC', 'LU_SEC', 2050), 'Mha', 'measure loaded')
    seq = float(emi['LTS'].get(('LU_CROP', 'CO2eO', 2050), 0)) - float(emi['BAU'].get(('LU_CROP', 'CO2eO', 2050), 0))
    add('JAM-T100', 'LTS', 'LU_CROP emissions LTS minus BAU, 2050 (label CO2eO)', -0.027, seq, 'Mt CO2e', 'measure loaded; label CO2eO is outside the compared CO2e label')
    for sc in ('BAU', 'NDC', 'LTS'):
        add('JAM-T095', sc, 'LU_FOR activity 2050 minus 2021 (2021 for 2020)', 0.03 * LAND_LTS,
            A(sc, 'LU_FOR', 2050) - A(sc, 'LU_FOR', 2021), 'Mha',
            'checked: at least the published value' if A(sc, 'LU_FOR', 2050) - A(sc, 'LU_FOR', 2021) >= 0.03 * LAND_LTS else 'below the published value')
    add('JAM-T093', 'NDC', 'LU_FOR activity 2030 over 2021, minus 1', 0.05, A('NDC', 'LU_FOR', 2030) / A('NDC', 'LU_FOR', 2021) - 1, 'fraction', 'reported (overruled by the NDC, rule 4)')
    live = {sc: {y: sum(float(emi[sc].get((tch, 'CO2e', y), 0)) for tch in ('T5CARBOVGAN', 'T5CARPOLGAN', 'T5CARPORGAN', 'T5LECGAN', 'T5OTRCARGAN'))
                 for y in (2021, 2030)} for sc in J.SCEN}
    add('JAM-T098', 'NDC', 'livestock CO2e 2030 over 2021, minus 1 (cut shown negative)', -0.14, live['NDC'][2030] / live['NDC'][2021] - 1, 'fraction', 'reported (overruled by the NDC, rule 4)')
    for sc in J.SCEN:
        for y in (2021, 2050):
            pass
    ck.append(['JAM-T043', 'all', 'JAM_AFOLU', 'lowest LU_FOR activity 2025-2055 minus 2021', '0', round(min(
        min(A(sc, 'LU_FOR', y) for y in range(2025, 2056)) - A(sc, 'LU_FOR', 2021) for sc in J.SCEN), 6), 'Mha', '',
        'checked: no loss of forest against 2021 in any scenario' if min(min(A(sc, 'LU_FOR', y) for y in range(2025, 2056)) - A(sc, 'LU_FOR', 2021) for sc in J.SCEN) >= 0 else 'forest loss in a scenario'])
    # waste: no dated figure; BAU against the reference projection
    w = pd.read_csv(J.JOB / 'emissions_after.csv')
    wb = w[(w.model == 'JAM_WASTE') & (w.scenario == 'BAU') & (w.part == 'total') & (w.year == 2050)].emissions.iloc[0]
    ck.append(['JAM-LTS-p89', 'BAU', 'JAM_WASTE', 'waste CO2e 2050, model BAU against the LTS reference projection', 1.3,
               round(wb, 6), 'Mt CO2e', round(100 * (wb - 1.3) / 1.3, 2), 'reported (reference projection, rule 3)'])
    J.write_csv(J.JOB / 'sector_targets_check.csv', ['value_id', 'scenario', 'model', 'quantity', 'published', 'solved', 'unit',
                                                     'gap_percent', 'status'], ck)
    print(len(rows), 'targets,', len(tr), 'third readings,', len(ck), 'checks')
    for c in ck:
        print(c)


# three readings: scout check 1 | own reading of the page text | blind reader (independent agent, pages only)
READ3 = {
    'JAM-T034': ('67 percent by 2033', '67 percent by 2033', '67 percent by 2033', 'p.7', 'percent of mangroves', 2033),
    'JAM-T035': ('7000 ha by 2027', '7000 ha by 2027', '7000 ha by 2027', 'p.7', 'ha', 2027),
    'JAM-T036': ('7.7 to 10 percent of land by 2035', '7.7 to 10 percent of land by 2035', '7.7 to 10 percent of land by 2035', 'p.7', 'percent of land', 2035),
    'JAM-T037': ('3000000 trees in five years', '3000000 trees in five years', '3000000 trees in five years', 'p.7', 'trees', ''),
    'JAM-T039': ('2200 ha by 2030', '2200 ha by 2030', '2200 ha by 2030', 'p.17', 'ha', 2030),
    'JAM-T040': ('1000 ha by 2035', '1000 ha by 2035', '1000 ha by 2035', 'p.17', 'ha', 2035),
    'JAM-T042': ('30 percent by 2033', '30 percent by 2033', '30 percent by 2033', 'p.16', 'percent of forested wetlands', 2033),
    'JAM-T096': ('4000 ha by 2050', '4000 ha by 2050', '4000 ha by 2050', 'p.15;p.80;p.81', 'ha', 2050),
}

if __name__ == '__main__':
    main()
