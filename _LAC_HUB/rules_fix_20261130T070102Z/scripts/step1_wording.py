"""Step 1.3: rewrite every cell the wording check (R11) flags in the tracked input tables, to the ASSUMPTION
wording rule: value with unit and coverage, the reason in plain words with every constant, a public check where one
exists; no process, history, file or failed-search words. Each replacement names the table, the exact old cell text
(every cell equal to it is replaced) and the new text. Line endings of each table are kept.
Writes wording_cells.csv (file, row, column, before, after) in the job folder (appends; one row per cell).
Usage: py -I step1_wording.py [--dry-run]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import io
import sys

DRY = '--dry-run' in sys.argv
OUT = M.JOB / 'wording_cells.csv'

NO_ETH = ('ASSUMPTION: 0 percent ethanol in gasoline in {c} from 2018 through 2024 in every scenario and in BAU in '
          'every year, because the national energy balance of the model carries no ethanol supply in those years; {why}')
NO_BIO = ('ASSUMPTION: 0 percent biodiesel in diesel in {c} in every scenario and year, because the national energy '
          'balance of the model carries no biodiesel supply and {why}')
OLD_ETH = ('ASSUMPTION: no ethanol is blended before the published policy; the share is 0 in history and in BAU because '
           '{why}; the job holds no national record of a blend by year for {c}, so 0 is the level the national energy '
           'balance of the model (which carries no ethanol supply in history) rests on')
OLD_BIO = ('ASSUMPTION: no biodiesel is blended before the published policy; the share is 0 in history and in BAU '
           'because {why}; the job holds no national record of a blend by year for {c}, so 0 is the level the national '
           'energy balance of the model (which carries no biodiesel supply in history) rests on')

R = []  # (table, old, new)
B = 'inputs/scenarios/blend_shares.csv'
for c, why_old, why_new in (
        ('Costa Rica', 'the NDC 3.0 (CR-01 p.41) places the national blending of ethanol in gasoline as a measure from 2027',
         'the NDC 3.0 (CR-01 p.41) places national ethanol blending as a measure from 2027.'),
        ('Guatemala', 'the NDC 3.0 (GUA-01 p.27, p.46, p.106) states that the E10 blend started in 2026',
         'the NDC 3.0 (GUA-01 p.27, p.46, p.106) states that the E10 blend started in 2026.'),
        ('Honduras', 'the NDC 3.0 (HON-01 p.27) sets the biofuel share of transport as a measure for 2030',
         'the NDC 3.0 (HON-01 p.27) sets the biofuel share of transport energy as a measure for 2030.')):
    R.append((B, OLD_ETH.format(c=c, why=why_old), NO_ETH.format(c=c, why=why_new)))
for c, why_old, why_new in (
        ('Costa Rica', 'no Costa Rica document in the source register sets a biodiesel blend',
         'the NDC 3.0 (CR-01) sets no biodiesel blend.'),
        ('Guatemala', 'no Guatemala document in the source register sets a biodiesel blend',
         'the NDC 3.0 (GUA-01) sets no biodiesel blend.')):
    R.append((B, OLD_BIO.format(c=c, why=why_old), NO_BIO.format(c=c, why=why_new)))
R.append((B, OLD_BIO.format(c='Honduras', why='the NDC 3.0 (HON-01 p.27) sets the biofuel share of transport as a measure for 2030'),
          'ASSUMPTION: 0 percent biodiesel in diesel in Honduras from 2018 through 2024 in every scenario and in BAU in '
          'every year, because the national energy balance of the model carries no biodiesel supply in those years; the '
          'NDC 3.0 (HON-01 p.27) sets the biofuel share of transport energy as a measure for 2030.'))
R.append((B, 'ASSUMPTION (rule E part 4): the National Decarbonization Plan (CR-02) gives no ethanol share dated after 2035 '
             '(its 2022 value CR-T087 is overruled by the NDC); LTS continues the NDC pace between CR-T020 (0.10 in 2027) '
             'and CR-T021 (0.15 in 2030), 0.0167 a year, from 0.15 in 2035 to 0.40 in 2050, below the physical maximum of '
             '0.85 (E85, the highest blend the NDC names, CR-01 p.41 CR-T022)',
          'ASSUMPTION: 0.40 ethanol by volume in gasoline in Costa Rica LTS in 2050, the NDC pace continued: CR-T020 '
          '(0.10 in 2027) to CR-T021 (0.15 in 2030) is 0.0167 a year, so the share runs from 0.15 in 2035 to 0.40 in '
          '2050, below 0.85 (E85, the highest blend the NDC names, CR-01 p.41, CR-T022). The National Decarbonization '
          'Plan (CR-02) states no ethanol share dated after 2035; its 2022 value (CR-T087) is older than the NDC.'))
R.append((B, 'ASSUMPTION (rule E part 4): the long-term document (GUA-04) gives no ethanol share dated after 2035; the two '
             'published NDC values of the lever (0.10 in 2026 and 0.10 in 2035, GUA-T014) are equal, so the level is held '
             'flat to 2050',
          'ASSUMPTION: 0.10 ethanol by volume in gasoline in Guatemala LTS from 2035 to 2050, the NDC level held: the two '
          'published NDC values (0.10 in 2026 and 0.10 in 2035, GUA-T014) are equal, so the NDC pace is zero, and the '
          'long-term strategy (GUA-04) states no ethanol share dated after 2035.'))
R.append((B, 'ASSUMPTION (rule E part 4): no long-term document of a Honduran government body gives a biofuel share dated '
             'after 2035 (lts_search.csv); the two published NDC values (0.05 in 2030 and 0.05 in 2035, HON-T024) are '
             'equal, so the level is held flat to 2050',
          'ASSUMPTION: 0.05 of transport final energy from biofuels in Honduras LTS from 2035 to 2050, the NDC level held: '
          'the two published NDC values (0.05 in 2030 and 0.05 in 2035, HON-T024) are equal, so the NDC pace is zero, and '
          'the published long-term documents of Honduras state no biofuel share dated after 2035.'))
OLD_PATH = ('ASSUMPTION: the blend path of {f} in {g} ({path}) is the one the B1 runner configuration '
            '(Config_MOMF_T1_AB.yaml) held for {c} before this job, applied to the policy scenarios; it rests on the '
            'national blending programme as the model authors configured it, and no document in the job source register '
            'gives the {c} share by year; the runner scales no {c} technology with it (the technology list of the rule '
            'is empty for {c}), so it reaches no model input')
ETH_PATH = '0 to 2023, 9.98 percent in 2024, 9.99 percent in 2025, 10 percent from 2026'
BIO_PATH = '0 to 2025, 1 percent in 2026, rising to 5 percent in 2030'
R.append((B, OLD_PATH.format(f='ethanol', g='gasoline', path=ETH_PATH, c='Ecuador'),
          'ASSUMPTION: ethanol in Ecuador gasoline by volume in every scenario: 0 through 2023, 0.0998 in 2024, 0.0999 in '
          '2025 and 0.10 from 2026, the ceiling of 10 percent anhydrous bioethanol that Executive Decree 675 of 2015 sets '
          'for Ecopais gasoline (Registro Oficial 512, 1 June 2015, Art. 1) reached in 2026. The decree states the share '
          'as a percentage of the gasoline without naming the basis, so it is read by volume, the usual basis of blend '
          'mandates; no Ecuador technology takes a blend share, so the value reaches no model input.'))
R.append((B, OLD_PATH.format(f='biodiesel', g='diesel', path=BIO_PATH, c='Ecuador'),
          'ASSUMPTION: biodiesel in Ecuador diesel by volume in every scenario: 0 through 2025, 0.01 in 2026 rising '
          'straight to 0.05 in 2030 and held after, a ramp to the 5 percent blend that Executive Decree 1303 of 2012 sets '
          'for automotive diesel (IEA policies database, Biodiesel blending mandate, Decree 1303). The decree summary '
          'names no basis, so the share is read by volume, the usual basis of blend mandates; no Ecuador technology takes '
          'a blend share, so the value reaches no model input.'))
R.append((B, OLD_PATH.format(f='ethanol', g='gasoline', path=ETH_PATH, c='Jamaica'),
          'ASSUMPTION: ethanol in Jamaica gasoline by volume in every scenario: 0 through 2023, 0.0998 in 2024, 0.0999 in '
          '2025 and 0.10 from 2026, a ramp to an E10 blend (10 percent ethanol by volume). No technology of the Jamaica '
          'models takes a blend share, so the value reaches no model input.'))
R.append((B, OLD_PATH.format(f='biodiesel', g='diesel', path=BIO_PATH, c='Jamaica'),
          'ASSUMPTION: biodiesel in Jamaica diesel by volume in every scenario: 0 through 2025, 0.01 in 2026 rising '
          'straight to 0.05 in 2030 and held after, a ramp to a B5 blend (5 percent biodiesel by volume). No technology of '
          'the Jamaica models takes a blend share, so the value reaches no model input.'))

P = 'inputs/scenarios/biofuel_prices.csv'
for fuel_old, fuel_new in (('biodiesel producer price, Germany, net of tariff and energy tax', 'biodiesel (B100) lower heating value 119550 Btu per US gallon = 33.32 MJ per litre'),
                           ('wholesale ethanol, Omaha, United States', 'ethanol (E100) lower heating value 76330 Btu per US gallon = 21.27 MJ per litre')):
    old = (f'OECD-FAO Agricultural Outlook 2025-2034 world price ({fuel_old}); the dataset labels the unit US dollars per '
           'barrel, while the Outlook (Figure 8.6, p.127) plots the same series in US dollars per hectolitre, the unit used '
           f'here; AFDC fuel properties p.1: {fuel_new}; the rule divides the price by 0.1 x the heating value to give US '
           'dollars per GJ (million US dollars per PJ); held after 2034; ASSUMPTION: the world price stands for the '
           'import-parity price, with no freight added; no source in the register states a freight cost of biofuels to '
           'Central America')
    new = (f'OECD-FAO Agricultural Outlook 2025-2034 world price ({fuel_old}); the dataset labels the unit US dollars per '
           'barrel, while the Outlook (Figure 8.6, p.127) plots the same series in US dollars per hectolitre, the unit used '
           f'here; AFDC fuel properties p.1: {fuel_new}; the rule divides the price by 0.1 x the heating value to give US '
           'dollars per GJ (million US dollars per PJ); held after 2034. ASSUMPTION: the world price stands for the '
           'import-parity price in Central America and the Caribbean with no freight added, because the published '
           'series are prices at the exporting market and no freight cost of biofuels to the region is published with '
           'them.')
    R.append((P, old, new))

V = 'inputs/scenarios/scenario_values.csv'
E6 = ('rule E part 6: the share the capacity rule computes from these capacities (1.3469 in 2032, capped at 1.0) '
      'exceeds the published PLANMICC share of Ecuador (0.89, ECU-T028 plus ECU-T030), so the published share is used '
      'in NDC and LTS; the computed value is the more ambitious value not used')
E6N = ('the share the capacity rule computes from these capacities (1.3469 in 2032, capped at 1.0) exceeds the '
       'published PLANMICC share of Ecuador (0.89, ECU-T028 plus ECU-T030); NDC and LTS use the published share, the '
       'conservative of the two, and the computed value is the more ambitious value not used')
for head in ('Plan Maestro de Electricidad 2023-2032 p.159 (plan cited by the NDC p.14 and p.102): 4034 MW of new hydro by 2032; capacity rule; ',
             'Plan Maestro de Electricidad 2023-2032 p.159: 1683 MW of new non-conventional renewables (hydro excluded) by 2032; capacity rule; ',
             'LTS equals NDC through 2035 (Plan Maestro de Electricidad p.159); '):
    R.append((V, head + E6, head + E6N))
J6 = ('rule E part 6: the share the capacity rule computes from these capacities (0.775 in 2041) exceeds the published '
      'NDC share in force (0.63 from 2035, JAM-T029), so NDC holds 0.63; the computed value is the more ambitious value '
      'not used')
J6N = ('the share the capacity rule computes from these capacities (0.775 in 2041) exceeds the published NDC share in '
       'force (0.63 from 2035, JAM-T029); NDC holds 0.63, the conservative of the two, and the computed value is the '
       'more ambitious value not used')
for head in ('Integrated Resource Plan 2022 p.15 p.62 p.89 (plan cited by the NDC p.5): 344 MW of new wind 2022-2041; capacity rule after the last NDC year; ',
             'Integrated Resource Plan 2022 p.15 p.62 p.89: 1143 MW of new solar PV 2022-2041; capacity rule; ',
             'Integrated Resource Plan 2022 p.15 p.62: 34.3 MW of new hydro (12 small plants) built 2027-2033 and in service in 2041; capacity rule; '):
    R.append((V, head + J6, head + J6N))
R.append((V, 'ASSUMPTION: energy emissions in 2050 are 40 percent below the model BAU energy emissions of 2050 (r = 0.40), '
             'on a straight line from the solved NDC energy emissions of 2035. Hub 15 set r = 0.47; with 0.47 the check '
             'suite (P2) proves the cap unreachable in 2047-2050: with the published fleet shares (HON-T026 to T029 and '
             'the SEN electromobility strategy in LTS) and the 5 percent biofuel share, the least emissions of the '
             'tightened activities exceed the cap (11.54 Mt against 10.20 Mt in 2050). r = 0.40 is the largest value in '
             'steps of 0.01 that P2 allows (work/hon_r_search.csv). The NDC 3.0 submitted on 21 January 2026 gives no '
             '2050 value (p.14: after 2035 the long-term strategy is guidance towards 2050 and is being consolidated).',
          'ASSUMPTION: energy emissions in 2050 are 40 percent below the model BAU energy emissions of 2050 (r = 0.40), '
          'on a straight line from the solved NDC energy emissions of 2035. A cut of 47 percent cannot be reached: with '
          'the published fleet shares (HON-T026 to T029 and the SEN electromobility strategy in LTS) and the 5 percent '
          'biofuel share, the least emissions the other limits allow exceed that cap in 2047 to 2050 (11.54 Mt against '
          '10.20 Mt in 2050), and 0.40 is the largest value in steps of 0.01 that stays within reach. The NDC 3.0 '
          'submitted on 21 January 2026 gives no 2050 value (p.14: after 2035 the long-term strategy is guidance '
          'towards 2050 and is being consolidated).'))
R.append((V, 'ASSUMPTION (rule E part 4): the National Decarbonization Plan gives no distributed capacity dated after 2035; '
             'LTS continues the NDC pace between CR-T042 (250 MW in 2030) and CR-T043 (300 MW in 2035), 10 MW a year, to '
             '450 MW in 2050',
          'ASSUMPTION: 450 MW of distributed solar capacity in Costa Rica LTS in 2050, the NDC pace continued: CR-T042 '
          '(250 MW in 2030) to CR-T043 (300 MW in 2035) is 10 MW a year, so capacity runs from 300 MW in 2035 to 450 MW '
          'in 2050; the National Decarbonization Plan states no distributed capacity dated after 2035.'))

S = 'inputs/scenarios/sector_scaling_ecu.csv'
R.append((S, 'ASSUMPTION: NDC keeps the livestock and crop emission factors of the scenario workbook from 2025 to 2050 '
             'unchanged (factor 1), because the values of this model stay as they are; the second NDC (ECU-01, Tabla 3 '
             'p.55) names sustainable livestock and crop systems without a sector quantity.',
          'ASSUMPTION: NDC keeps the livestock and crop emission factors of the model from 2025 to 2050 unchanged '
          '(factor 1), because the second NDC (ECU-01, Tabla 3 p.55) names sustainable livestock and crop systems without '
          'a sector quantity to scale them to.'))
R.append((S, 'ASSUMPTION: LTS equals NDC in every value from 2021 to 2050 (factor 1), because the values of this model '
             'stay as they are; PLANMICC sets 17,257 kt CO2e for agriculture in 2050 (p.115).',
          'ASSUMPTION: LTS equals NDC in every value from 2021 to 2050 (factor 1): PLANMICC sets 17,257 kt CO2e for '
          'agriculture in 2050 (p.115), and the NDC measures of the model already keep the sum of its ten CO2e category '
          'labels below that level, so no further scaling applies.'))

C = 'config/scenarios/rules/stage_controller.csv'
R.append((C, 'ASSUMPTION (decision b, hub 19): in a scenario whose power plant share pins are released after '
             'cap_start_year (energy emission cap), the biomass, biogas, bagasse and geothermal plants keep their '
             'controller (BAU share) upper limit, because no published resource limit of these fuels bounds them and '
             'without the limit least cost moved all fossil generation to biomass in one year (LAC_ALIGN, Dominican LTS)',
          'ASSUMPTION: in a scenario whose power plant share pins are released after cap_start_year (energy emission '
          'cap), the biomass, biogas, bagasse and geothermal plants keep their controller (BAU share) upper limit, '
          'because no published resource limit of these fuels bounds them, and without the limit least cost moves all '
          'fossil generation to biomass in one year (Dominican LTS: biomass from 1 PJ to 114 PJ).'))
K = 'config/scenarios/scenario_catalogue.csv'
R.append((K, 'nationally determined contribution scenario run by the pipeline (renamed by LAC_STRUCTURE_TABLES; old name in '
             'rename_plan.csv of that job)',
          'nationally determined contribution scenario run by the pipeline: the full commitment, conditional part '
          'included'))
R.append((K, 'long-term strategy scenario run by the pipeline (renamed by LAC_STRUCTURE_TABLES; old name in rename_plan.csv '
             'of that job)',
          'long-term strategy scenario run by the pipeline: equal to NDC through 2035, then the long-term values'))
T = 'config/scenarios/technology_types.csv'
R.append((T, 'gasoline mixer: takes 1 - b of pure gasoline and b of ethanol per unit of blended gasoline (b: ethanol share '
             'of blend_shares.csv)',
          'gasoline mixer: takes 1 - b of pure gasoline and b of ethanol per unit of blended gasoline (b: ethanol share '
          'of the blend share table as a share of the energy)'))
L = 'config/scenarios/rules/build_rate_limits.csv'
R.append((L, 'Tabla 36 p.126 internal combustion engines; the 376.05 MW step of 2012 crosses the break between Tablas 35 '
             'and 36 (new agents) and is not used',
          'Tabla 36 p.126 internal combustion engines; the 376.05 MW step of 2012 crosses the break between Tablas 35 '
          'and 36 (new market participants enter) and is not used'))
H = 'config/gates/thresholds.csv'
for old, new in (
        ('name of the controller value in config/scenarios/rules/stage_controller.csv that holds the last history year',
         'name of the controller value of the stage controller table (config/scenarios/rules) that holds the last history year'),
        ('result columns of results_summary.csv read as energy emissions',
         'result columns of the extracted results summary read as energy emissions'),
        ('file name of the extracted results in a job folder; the latest merged job that holds one is read',
         'file name of the extracted results; the newest dated folder that holds one is read'),
        ('file name of the value registers of the merged job folders; every job folder that holds one is read',
         'file name of the tables of values written into model inputs (before and after); every dated folder that holds one is read'),
        ('file name of the table of loaded published values; the latest merged job that holds one is read',
         'file name of the table of loaded published values; the newest dated folder that holds one is read'),
        ('parameters stage3_apply.py and stage3_emission_cap.py may write; a FINAL value that differs from the _0 file is credited to those scripts',
         'parameters the Stage 3 rules and the emission cap may write; a FINAL value that differs from the _0 file is credited to those rules'),
        ('relative tolerance when a register value is looked up in the compiled file (registers keep the workbook digits)',
         'relative tolerance when a recorded value is looked up in the compiled file (the records keep the digits of the scenario configuration)'),
        ('text of the register unit column that says the compiler converts the workbook value; such rows are not compared with the compiled file',
         'text of the unit column of a recorded value that says the compiler converts the configured value; such rows are not compared with the compiled file')):
    R.append((H, old, new))


def rewrite(rel, reps):
    p = M.ROOT / rel
    raw = p.read_bytes().decode('utf-8')
    crlf = '\r\n' in raw
    rows = list(csv.reader(io.StringIO(raw, newline='')))
    hdr = rows[0]
    log, used = [], set()
    for i, r in enumerate(rows[1:], start=2):
        for j, cell in enumerate(r):
            for k, (old, new) in enumerate(reps):
                if cell == old:
                    r[j] = new
                    used.add(k)
                    log.append(dict(file=rel, row=i, column=hdr[j], before=old, after=new))
    miss = [reps[k][0][:80] for k in range(len(reps)) if k not in used]
    if miss:
        raise SystemExit(f'{rel}: replacement text not found: {miss}')
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\r\n' if crlf else '\n')
    w.writerows(rows)
    if not DRY:
        p.write_bytes(buf.getvalue().encode('utf-8'))
    return log


logs = []
for rel in dict.fromkeys(t for t, _, _ in R):
    logs += rewrite(rel, [(o, n) for t, o, n in R if t == rel])
print(len(logs), 'cells rewritten' + (' (dry run)' if DRY else ''))
for rel in dict.fromkeys(x['file'] for x in logs):
    print(' ', rel, sum(1 for x in logs if x['file'] == rel))
if not DRY:
    new = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['file', 'row', 'column', 'before', 'after'], lineterminator='\n')
        if new:
            w.writeheader()
        w.writerows(logs)
