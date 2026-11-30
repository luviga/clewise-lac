"""Configuration rows of steps 4, 6, 9 and decision (b):
  config/scenarios/rules/stage_controller.csv  locked_upper_after_release for the six countries (decision b)
  config/scenarios/technology_types.csv         capacity_target_plant: Costa Rica PP_SPV_DG (lever distributed_capacity)
  config/scenarios/rules/build_rate_limits.csv  largest single-year capacity addition by technology group (decision i)
  inputs/scenarios/scenario_values.csv          storage and distributed capacity targets (step 4), Honduras r = 0.47
                                                (step 9.1), Ecuador renewable share under rule E part 6 (note column)
Appends rows (the files are not rewritten) and replaces the Honduras r row. Usage: py -I step9_config.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

R = M.ROOT


def append(path, fields, rows, key):
    have = set()
    if path.exists():
        with open(path, encoding='utf-8', newline='') as fh:
            for r in csv.DictReader(fh):
                have.add(tuple(r.get(k, '') for k in key))
    new = not path.exists()
    with open(path, 'a', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
        if new:
            w.writeheader()
        n = 0
        for r in rows:
            if tuple(str(r.get(k, '')) for k in key) not in have:
                w.writerow(r)
                n += 1
    print(path.name, n, 'rows added')


# decision (b)
sc = R / 'config/scenarios/rules/stage_controller.csv'
fields = ['stage', 'name', 'country', 'value', 'unit', 'used_by', 'description']
desc = ('ASSUMPTION (decision b, hub 19): in a scenario whose power plant share pins are released after cap_start_year '
        '(energy emission cap), the biomass, biogas, bagasse and geothermal plants keep their controller (BAU share) '
        'upper limit, because no published resource limit of these fuels bounds them and without the limit least cost '
        'moved all fossil generation to biomass in one year (LAC_ALIGN, Dominican LTS)')
append(sc, fields, [dict(stage=3, name='locked_upper_after_release', country=c, value='yes', unit='yes or no',
                         used_by='stage3_apply.py', description=desc)
                    for c in ('CostaRica', 'DominicanRepublic', 'Ecuador', 'Guatemala', 'Honduras', 'Jamaica')],
       ('name', 'country'))

# capacity-target plant (step 4)
tt = R / 'config/scenarios/technology_types.csv'
append(tt, ['group', 'technology', 'match', 'country', 'value', 'used_by', 'description'],
       [dict(group='capacity_target_plant', technology='PP_SPV_DG', match='name', country='CostaRica',
             value='distributed_capacity', used_by='stage3_apply.py',
             description='distributed solar with a published capacity target (CR-T042, CR-T043): not an orphan of the '
                         'controller in the scenarios that carry the target, so its capacity can run')],
       ('group', 'technology', 'country'))

# decision (i)
br = R / 'config/scenarios/rules/build_rate_limits.csv'
bf = ['country', 'technology_group', 'technologies', 'largest_addition_mw', 'year_of_addition', 'years_examined',
      'source_id', 'note']
brows = [
    ('DominicanRepublic', 'solar', 'PPPVT|PPPVD', '269.60', 2023, '2000-2024', 'OC_MEM2024', 'OC Memoria Anual 2024 Tabla 36 p.126'),
    ('DominicanRepublic', 'wind', 'PPWNDON', '187.00', 2019, '2000-2024', 'OC_MEM2024', 'Tabla 36 p.126'),
    ('DominicanRepublic', 'hydro', 'PPHDAM|PPDHYD', '89.62', 2012, '2000-2024', 'OC_MEM2024', 'Tabla 36 p.126'),
    ('DominicanRepublic', 'biomass', 'PPBIM|PPDBIM', '30.00', 2017, '2000-2024', 'OC_MEM2024', 'Tabla 36 p.126 (San Pedro Bio-Energy)'),
    ('DominicanRepublic', 'coal', 'PPCOA', '782.00', 2019, '2000-2024', 'OC_MEM2024', 'Tabla 36 p.126 (Punta Catalina)'),
    ('DominicanRepublic', 'oil engines and turbines', 'PPICEFOI|PPICEGASFOI|PPAFOI|PPADSL|PPDDSL|PPDFOI|PPDGSL|PPDGLP|PPCCFOIDSL|PPCCTDSL',
     '225.20', 2013, '2000-2024', 'OC_MEM2024', 'Tabla 36 p.126 internal combustion engines; the 376.05 MW step of 2012 crosses the break between Tablas 35 and 36 (new agents) and is not used'),
    ('DominicanRepublic', 'natural gas', 'PPCCTNGS|PPCCTNGSDSL|PPANGS|PPDNGS', '359.25', 2017, '2000-2024', 'OC_MEM2024', 'Tabla 36 p.125 combined cycle'),
    ('DominicanRepublic', 'biogas', 'PPDBGS', '', '', '2000-2024', 'OC_MEM2024', 'no limit: the record does not report biogas apart'),
    ('Honduras', 'solar', 'PPPVT|PPPVD', '59.9', 2018, '2015-2024', 'CEPAL_SICA2024', 'Cuadro 53 p.71 (from ENEE December bulletins)'),
    ('Honduras', 'wind', 'PPWNDON', '50.0', 2017, '2015-2024', 'CEPAL_SICA2024', 'Cuadro 53 p.71'),
    ('Honduras', 'hydro', 'PPHDAM|PPHROR', '110.8', 2020, '2015-2024', 'CEPAL_SICA2024', 'Cuadro 53 p.71'),
    ('Honduras', 'biomass', 'PPBIM', '37.5', 2016, '2015-2024', 'CEPAL_SICA2023', 'Cuadro 53 p.71 Cogeneracion'),
    ('Honduras', 'geothermal', 'PPGEO', '35.0', 2017, '2015-2024', 'CEPAL_SICA2024', 'Cuadro 53 p.71'),
    ('Honduras', 'fossil', 'PPCOA|PPCOK|PPFOI|PPGTDSL|PPGTGLP|PPICEDSL|PPNGS', '234.9', 2024, '2015-2024', 'CEPAL_SICA2024', 'Cuadro 53 p.71 Termica'),
    ('Honduras', 'biogas', 'PPBGS', '', '', '2015-2024', 'CEPAL_SICA2024', 'no limit: the record does not report biogas apart'),
    ('Honduras', 'nuclear', 'PPNUC', '', '', '2015-2024', 'CEPAL_SICA2024', 'no limit: no nuclear plant in the record'),
]
append(br, bf, [dict(zip(bf, r)) for r in brows], ('country', 'technology_group'))

# scenario values: storage and distributed capacity (step 4) and Honduras r (step 9.1)
sv = R / 'inputs/scenarios/scenario_values.csv'
with open(sv, encoding='utf-8', newline='') as fh:
    rows = list(csv.DictReader(fh))
svf = list(rows[0])
for r in rows:
    if r['country'] == 'Honduras' and r['lever'] == 'energy_emission_reduction_vs_bau':
        r['value'] = '0.47'
        r['note'] = ('ASSUMPTION (hub 15): energy emissions in 2050 are 47 percent below the model BAU energy emissions '
                     'of 2050 (r = 0.47), on a straight line from the solved NDC energy emissions of 2035. The NDC 3.0 '
                     'submitted on 21 January 2026 gives no 2050 value (p.14: after 2035 the long-term strategy is '
                     'guidance towards 2050 and is being consolidated), so r rests on the hub decision; #19 had lowered '
                     'it to 0.37 because the electric vehicle ceilings of the fleet targets made 0.47 infeasible.')
    if r['country'] == 'Ecuador' and r['lever'] == 'new_renewable_capacity':
        r['note'] = (r['note'] + '; rule E part 6: the share the capacity rule computes from these capacities (1.35 in '
                     '2032, capped at 1.0) exceeds the published PLANMICC share of Ecuador (0.89, ECU-T028 plus ECU-T030), '
                     'so the published share is used in NDC and LTS; the computed value is the more ambitious value not used')
add = []
for sc_ in ('NDC', 'LTS'):
    lts = sc_ == 'LTS'
    add += [
        dict(country='CostaRica', scenario=sc_, lever='distributed_capacity', lever_kind='PP_SPV_DG', year=2030,
             value=250, unit='MW', source_id='CR-01', value_id='CR-T042',
             note='NDC 3.0 p.50: 250 MW of installed distributed renewable capacity by 2030' + ('; LTS equals NDC' if lts else '')),
        dict(country='CostaRica', scenario=sc_, lever='distributed_capacity', lever_kind='PP_SPV_DG', year=2035,
             value=300, unit='MW', source_id='CR-01', value_id='CR-T043',
             note='NDC 3.0 p.50: 300 MW of installed distributed renewable capacity by 2035' + ('; LTS equals NDC' if lts else '; held after')),
        dict(country='Honduras', scenario=sc_, lever='storage_capacity', lever_kind='STOELE', year=2035, value=215,
             unit='MW', source_id='HON-08', value_id='HON-T093',
             note='PIEG 2026-2035 p.12 p.89 p.93 (plan cited by the NDC p.26): 215 MW of new stand-alone battery storage in 2026-2035; held after' + ('; LTS equals NDC' if lts else '')),
        dict(country='Jamaica', scenario=sc_, lever='storage_capacity', lever_kind='STOELE', year=2041, value=493,
             unit='MW', source_id='JAM-07', value_id='JAM-T120',
             note='IRP 2022 p.15 p.62 (plan cited by the NDC p.5): 493 MW of 2-hour battery storage by 2041; held after' + ('; LTS equals NDC' if lts else '')),
    ]
add.append(dict(country='CostaRica', scenario='LTS', lever='distributed_capacity', lever_kind='PP_SPV_DG', year=2050,
                value=450, unit='MW', source_id='', value_id='CR-T042|CR-T043',
                note='ASSUMPTION (rule E part 4): the National Decarbonization Plan gives no distributed capacity dated '
                     'after 2035; LTS continues the NDC pace between CR-T042 (250 MW in 2030) and CR-T043 (300 MW in '
                     '2035), 10 MW a year, to 450 MW in 2050'))
have = {(r['country'], r['scenario'], r['lever'], r['year']) for r in rows}
rows += [r for r in add if (r['country'], r['scenario'], r['lever'], str(r['year'])) not in have]
with open(sv, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=svf, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('scenario_values.csv', len(rows), 'rows')
