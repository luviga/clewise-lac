"""Step 12.7: register rows for the values this job wrote into tables (not workbooks): inputs/scenarios/blend_shares.csv,
biofuel_prices.csv, the new rows and the changed rows of scenario_values.csv, config/scenarios/rules/build_rate_limits.csv,
the stage_controller.csv rows of decision (b) and the numbers of config/execution/Config_MOMF_T1_AB.yaml. Rows already in
value_register.csv for a table are replaced (the script can run again). Usage: py -I register_tables.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

from wb_edit import REGISTER, RFIELDS

R = M.ROOT
TABLES = ('inputs/scenarios/blend_shares.csv', 'inputs/scenarios/biofuel_prices.csv', 'inputs/scenarios/scenario_values.csv',
          'config/scenarios/rules/build_rate_limits.csv', 'config/scenarios/rules/stage_controller.csv',
          'config/execution/Config_MOMF_T1_AB.yaml')
rows = [r for r in csv.DictReader(open(REGISTER, encoding='utf-8')) if r['file'] not in TABLES]


def reg(**kw):
    d = {k: '' for k in RFIELDS}
    d.update(kw)
    rows.append(d)


for r in csv.DictReader(open(R / TABLES[0], encoding='utf-8')):
    a = r['note'] if r['note'].startswith('ASSUMPTION') else ''
    reg(model=r['country'], file=TABLES[0], sheet='', tech=f"{r['scenario']}|{r['fuel']}", parameter='blend share',
        year=r['year'], before='', after=r['share'], unit='fraction', source_id=r['source_id'], page='',
        derivation=(r['value_id'] + ': ' if r['value_id'] else '') + ('' if a else r['note']), assumption_sentence=a,
        step='3 blends')
for r in csv.DictReader(open(R / TABLES[1], encoding='utf-8')):
    reg(model='all', file=TABLES[1], sheet='', tech=r['fuel'], parameter='price_printed', year=r['year'], before='',
        after=r['price_printed'], unit=r['unit_printed'], source_id=r['source_id'],
        page='CPC_EX_35492 WP' if r['fuel'] == 'ethanol' else 'CPC_35491 WP',
        derivation='world price; US$ per GJ = price / (0.1 x ' + r['lhv_mj_per_l'] + ' MJ per litre, ' + r['lhv_source_id'] + ')',
        assumption_sentence='ASSUMPTION: the world price stands for the import-parity price, with no freight added; no source in the register states a freight cost of biofuels to Central America',
        step='3 blends')
old = {}
import subprocess  # noqa: E402
head = subprocess.run(['git', 'show', 'HEAD:inputs/scenarios/scenario_values.csv'], cwd=R, capture_output=True,
                      text=True, encoding='utf-8').stdout.splitlines()
for r in csv.DictReader(head):
    old[(r['country'], r['scenario'], r['lever'], r['year'])] = r
for r in csv.DictReader(open(R / TABLES[2], encoding='utf-8')):
    k = (r['country'], r['scenario'], r['lever'], r['year'])
    o = old.get(k)
    if o is not None and o['value'] == r['value'] and o['note'] == r['note']:
        continue
    a = r['note'] if r['note'].startswith('ASSUMPTION') else ''
    reg(model=r['country'], file=TABLES[2], sheet='', tech=f"{r['scenario']}|{r['lever_kind']}", parameter=r['lever'],
        year=r['year'], before=o['value'] if o else '', after=r['value'], unit=r['unit'], source_id=r['source_id'],
        derivation=(r['value_id'] + ': ' if r['value_id'] else '') + ('' if a else r['note']), assumption_sentence=a,
        step='9.1 emission cap' if r['lever'] == 'energy_emission_reduction_vs_bau' else
        ('4 storage and distributed capacity' if 'capacity' in r['lever'] and r['lever'] != 'new_renewable_capacity' else
         '2.6 rule E part 6 note'))
for r in csv.DictReader(open(R / TABLES[3], encoding='utf-8')):
    reg(model=r['country'], file=TABLES[3], sheet='', tech=r['technologies'], parameter='largest_addition_mw',
        year=r['year_of_addition'], before='', after=r['largest_addition_mw'], unit='MW', source_id=r['source_id'],
        derivation=f"{r['technology_group']}: largest single-year addition over {r['years_examined']} ({r['note']})",
        step='9.2 build rate limits')
for r in csv.DictReader(open(R / TABLES[4], encoding='utf-8')):
    if r['name'] == 'locked_upper_after_release':
        reg(model=r['country'], file=TABLES[4], sheet='', tech='', parameter=r['name'], year='', before='',
            after=r['value'], unit=r['unit'], assumption_sentence=r['description'], step='decision b')
for country, key, before, after, why in (
        ('Honduras', 'milestone_years', '[2030, 2040, 2050]', '[2030, 2035, 2040, 2050]', 'a 2035 milestone column for the 2035 published values'),
        ('Honduras', 'milestone_column', '', "v_{year}", 'column name of a milestone year'),
        ('Ecuador', 'emission_factor_rounding_digits', '', '12', 'digits of the SmartGrid emission factors (4 digits erased CH4 and N2O factors)'),
        ('DominicanRepublic', 'discount_rate', '0.12', '0.081', 'output-table discount rate equal to the data-file rate (MEPyD 2022)'),
        ('Jamaica', 'discount_rate', '0.10262', '0.09482', 'output-table discount rate equal to the data-file rate (mean of the five)'),
        ('Ecuador, Guatemala, Honduras, Jamaica', 'biodiesel_blend_* and ethanol_blend_*', 'blend points', '(removed)', 'blend shares moved to inputs/scenarios/blend_shares.csv')):
    reg(model=country, file=TABLES[5], sheet='', tech='', parameter=key, year='', before=before, after=after,
        derivation=why, step='7' if 'discount' in key or 'digits' in key else ('2.1' if 'milestone' in key else '3'))
with open(REGISTER, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=RFIELDS, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'register rows')
