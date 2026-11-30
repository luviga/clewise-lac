"""Step 3.1: write inputs/scenarios/blend_shares.csv, the one table of biofuel blend shares that the B1 runners read
(lac_tables.blend_shares). Rows hold published values (rule E), the national history where a record exists, or
labelled ASSUMPTIONs. The rule that reads the table interpolates linearly between the years of a country,
scenario and fuel, holds the last value after the last year and the first value before the first year.

fuel: ethanol (share of ethanol in the gasoline sold), biodiesel (share of biodiesel in the diesel sold).
Usage: py -I build_blend_table.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

OUT = M.ROOT / 'inputs' / 'scenarios' / 'blend_shares.csv'
F = ['country', 'scenario', 'fuel', 'year', 'share', 'source_id', 'value_id', 'note']
rows = []


def add(c, s, f, y, v, src='', vid='', note=''):
    rows.append(dict(country=c, scenario=s, fuel=f, year=y, share=v, source_id=src, value_id=vid, note=note))


NO_HIST = ('ASSUMPTION: no {fuel} is blended before the published policy; the share is 0 in history and in BAU '
           'because {why}; the job holds no national record of a blend by year for {country}, so 0 is the level '
           'the national energy balance of the model (which carries no {fuel} supply in history) rests on')

# ---------------------------------------------------------------- Costa Rica (CR-T020, CR-T021; NDC 3.0 p.41)
why_cr = 'the NDC 3.0 (CR-01 p.41) places the national blending of ethanol in gasoline as a measure from 2027'
for s in ('BAU', 'NDC', 'LTS'):
    add('CostaRica', s, 'ethanol', 2018, 0.0, note=NO_HIST.format(fuel='ethanol', why=why_cr, country='Costa Rica'))
    add('CostaRica', s, 'biodiesel', 2018, 0.0,
        note=NO_HIST.format(fuel='biodiesel', why='no Costa Rica document in the source register sets a biodiesel '
                                                   'blend', country='Costa Rica'))
for s in ('NDC', 'LTS'):
    add('CostaRica', s, 'ethanol', 2024, 0.0, note='last history year: equal to BAU (history identical in every '
                                                   'scenario); straight line to the first published year')
    add('CostaRica', s, 'ethanol', 2027, 0.10, 'CR-01', 'CR-T020', 'NDC 3.0 p.41: 10 percent ethanol by volume in '
        'gasoline by 2027' + ('' if s == 'NDC' else '; LTS equals NDC through 2035'))
    add('CostaRica', s, 'ethanol', 2030, 0.15, 'CR-01', 'CR-T021', 'NDC 3.0 p.41: 15 percent ethanol by volume in '
        'gasoline by 2030; held after' + ('' if s == 'NDC' else '; LTS equals NDC through 2035'))
add('CostaRica', 'LTS', 'ethanol', 2035, 0.15, 'CR-01', 'CR-T021', 'LTS equals NDC through 2035 (CR-T021 held)')
add('CostaRica', 'LTS', 'ethanol', 2050, 0.40, '', 'CR-T020|CR-T021',
    'ASSUMPTION (rule E part 4): the National Decarbonization Plan (CR-02) gives no ethanol share dated after '
    '2035 (its 2022 value CR-T087 is overruled by the NDC); LTS continues the NDC pace between CR-T020 (0.10 in '
    '2027) and CR-T021 (0.15 in 2030), 0.0167 a year, from 0.15 in 2035 to 0.40 in 2050, below the physical '
    'maximum of 0.85 (E85, the highest blend the NDC names, CR-01 p.41 CR-T022)')

# ---------------------------------------------------------------- Guatemala (GUA-T014; NDC 3.0 p.27, p.46, p.106)
why_gua = ('the NDC 3.0 (GUA-01 p.27, p.46, p.106) states that the E10 blend started in 2026')
for s in ('BAU', 'NDC', 'LTS'):
    add('Guatemala', s, 'ethanol', 2018, 0.0, note=NO_HIST.format(fuel='ethanol', why=why_gua, country='Guatemala'))
    add('Guatemala', s, 'biodiesel', 2018, 0.0,
        note=NO_HIST.format(fuel='biodiesel', why='no Guatemala document in the source register sets a biodiesel '
                                                   'blend', country='Guatemala'))
for s in ('NDC', 'LTS'):
    add('Guatemala', s, 'ethanol', 2024, 0.0, note='last history year: equal to BAU; straight line to 2026')
    add('Guatemala', s, 'ethanol', 2026, 0.10, 'GUA-01', 'GUA-T014', 'NDC 3.0 p.46 (Cuadro 14, T-1), p.27 and '
        'p.106: E10, a minimum of 10 percent ethanol in gasoline, started in 2026' +
        ('' if s == 'NDC' else '; LTS equals NDC through 2035'))
    add('Guatemala', s, 'ethanol', 2035, 0.10, 'GUA-01', 'GUA-T014', 'NDC 3.0 p.46: E10 maintained to 2035; held '
        'after' + ('' if s == 'NDC' else '; LTS equals NDC through 2035'))
add('Guatemala', 'LTS', 'ethanol', 2050, 0.10, '', 'GUA-T014',
    'ASSUMPTION (rule E part 4): the long-term document (GUA-04) gives no ethanol share dated after 2035; the two '
    'published NDC values of the lever (0.10 in 2026 and 0.10 in 2035, GUA-T014) are equal, so the level is held '
    'flat to 2050')

# ---------------------------------------------------------------- Honduras (HON-T024; NDC 3.0 p.27)
why_hon = 'the NDC 3.0 (HON-01 p.27) sets the biofuel share of transport as a measure for 2030'
hon_note = ('NDC 3.0 p.27: biofuels reach 5 percent of the final energy consumption of transport by 2030 and the '
            'share is kept to 2035; the NDC states no split by fuel, so the one share applies to ethanol in gasoline '
            'and to biodiesel in diesel')
for f in ('ethanol', 'biodiesel'):
    for s in ('BAU', 'NDC', 'LTS'):
        add('Honduras', s, f, 2018, 0.0, note=NO_HIST.format(fuel=f, why=why_hon, country='Honduras'))
    for s in ('NDC', 'LTS'):
        add('Honduras', s, f, 2024, 0.0, note='last history year: equal to BAU; straight line to 2030')
        add('Honduras', s, f, 2030, 0.05, 'HON-01', 'HON-T024', hon_note + ('' if s == 'NDC' else
                                                                             '; LTS equals NDC through 2035'))
        add('Honduras', s, f, 2035, 0.05, 'HON-01', 'HON-T024', 'NDC 3.0 p.27: the 2030 share is kept to 2035; '
            'held after' + ('' if s == 'NDC' else '; LTS equals NDC through 2035'))
    add('Honduras', 'LTS', f, 2050, 0.05, '', 'HON-T024',
        'ASSUMPTION (rule E part 4): no long-term document of a Honduran government body gives a biofuel share '
        'dated after 2035 (lts_search.csv); the two published NDC values (0.05 in 2030 and 0.05 in 2035, HON-T024) '
        'are equal, so the level is held flat to 2050')

# ---------------------------------------------------------------- Ecuador and Jamaica (former runner configuration)
for c, cname in (('Ecuador', 'Ecuador'), ('Jamaica', 'Jamaica')):
    a = ('ASSUMPTION: the blend path {path} is the one the B1 runner configuration (Config_MOMF_T1_AB.yaml) held '
         'for ' + cname + ' before this job, applied to the policy scenarios; it rests on the national blending '
         'programme as the model authors configured it, and no document in the job source register gives the '
         + cname + ' share by year; the runner scales no ' + cname + ' technology with it (the technology list of '
         'the rule is empty for ' + cname + '), so it reaches no model input')
    pe = 'of ethanol in gasoline (0 to 2023, 9.98 percent in 2024, 9.99 percent in 2025, 10 percent from 2026)'
    pb = 'of biodiesel in diesel (0 to 2025, 1 percent in 2026, rising to 5 percent in 2030)'
    for s in ('BAU', 'NDC', 'LTS'):
        for y, v in ((2018, 0.0), (2023, 0.0), (2024, 0.0998), (2025, 0.0999), (2026, 0.10)):
            add(c, s, 'ethanol', y, v, note=a.format(path=pe))
        for y, v in ((2018, 0.0), (2025, 0.0), (2026, 0.01), (2030, 0.05)):
            add(c, s, 'biodiesel', y, v, note=a.format(path=pb))

with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=F, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'rows ->', OUT)
