"""Step 4.2: Costa Rica battery storage technology STOELE added through the data, as the battery technology of the
Ecuador, Honduras and Jamaica models (Secondary - Battery Storage: takes generation electricity E1_ELE and gives
transmission electricity E2_ELE), and CR-T044 (15 MW of storage in 2035, NDC 3.0 p.50) loaded under rule E.

  activity ratios  input E1_ELE 1 / 0.85 = 1.1765 per unit of output (round-trip efficiency 85 percent, NREL ATB
                   2024 utility-scale battery storage), output E2_ELE 1
  capacity factor  2 / 24 = 0.0833 (a 2-hour battery delivers its power 2 hours a day; ATB 2024 gives 8.3 percent for
                   the 2-hour battery); availability 1; capacity to activity unit 31.536 PJ per GW and year
  life             15 years (ATB 2024)
  capital cost     ATB 2024 2-hour battery, Moderate, Market, 20-year recovery: overnight capital cost by year
                   2022-2050 (US$ of 2022 per kW = million US$ per GW); 2021 takes the 2022 value
  fixed cost       ATB 2024 2-hour battery fixed O and M by year (US$ per kW-year = million US$ per GW-year)
  NDC and LTS      minimum capacity = maximum capacity on a straight line from 0 in 2024 to 0.015 GW in 2035, held
                   after (one published value; LTS equals NDC)
Workbooks: A1_Outputs/A-O_AR_Model_Base_Year.xlsx (Secondary), A1_Outputs/A-O_AR_Projections.xlsx (Secondary),
A1_Outputs/A-O_Parametrization.xlsx (Secondary Techs, Fixed Horizon Parameters), B1_Model_Structure.xlsx (sets),
B1_Scenario_Config.xlsx (Electrical). The A-O workbooks are staged after the save (the compile driver restores
A1_Outputs from the index). Usage: py -I step4_cr_storage.py [--dry-run]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import subprocess
import sys

import pandas as pd

from wb_edit import Book

dry = '--dry-run' in sys.argv
MODEL = 'CostaRica/CR_ENERGY/t1_confection'
STEP = '4 storage (Costa Rica battery technology)'
T, NAME = 'STOELE', 'Secondary - Battery Storage'
YEARS = list(range(2021, 2051))
RTE = 0.85
IAR = round(1 / RTE, 4)
CF = round(2 / 24, 4)
atb = pd.read_parquet(M.JOB / 'downloads' / 'storage' / 'ATBe_2024_v4.0.0.parquet')
s = atb[(atb.technology == 'Utility-Scale Battery Storage') & (atb.techdetail == '2Hr Battery Storage') &
        (atb.scenario == 'Moderate') & (atb.core_metric_case == 'Market') & (atb.crpyears.astype(str) == '20')]
occ = {int(r.core_metric_variable): float(r.value) for r in s[s.core_metric_parameter == 'OCC'].itertuples()}
fom = {int(r.core_metric_variable): float(r.value) for r in s[s.core_metric_parameter == 'Fixed O&M'].itertuples()}
cap = [round(occ.get(y, occ[2022]), 4) for y in YEARS]
fix = [round(fom.get(y, fom[2022]), 4) for y in YEARS]
SRC = dict(source_id='ATB2024_DATA', page='ATBe.parquet: Utility-Scale Battery Storage, 2Hr, Moderate, Market, CRP 20',
           step=STEP)


def reg(param, year, after, deriv, **kw):
    return dict(SRC, parameter=param, year=year, after=after, unit=kw.get('unit', ''), derivation=deriv)


touched = []
# base-year activity ratios
b = Book(MODEL, 'A1_Outputs/A-O_AR_Model_Base_Year.xlsx')
b.add_row('Secondary', {'Fuel.I': 'E1_ELE', 'Fuel.I.Name': 'Secondary - Electricity from Generation',
                        'Value.Fuel.I': IAR, 'Tech': T, 'Tech.Name': NAME, 'Fuel.O': 'E2_ELE',
                        'Fuel.O.Name': 'Secondary - Electricity from Transmission', 'Value.Fuel.O': 1},
          [reg('InputActivityRatio', '', IAR, f'1 / round-trip efficiency {RTE} (ATB 2024 page: 85 percent)'),
           reg('OutputActivityRatio', '', 1, 'output per unit of activity')])
b.save(dry)
touched.append('A1_Outputs/A-O_AR_Model_Base_Year.xlsx')
# projected activity ratios
b = Book(MODEL, 'A1_Outputs/A-O_AR_Projections.xlsx')
for fuel, fname, direction, v in (('E1_ELE', 'Secondary - Electricity from Generation', 'Input', IAR),
                                  ('E2_ELE', 'Secondary - Electricity from Transmission', 'Output', 1)):
    row = {'Tech': T, 'Tech.Name': NAME, 'Fuel': fuel, 'Fuel.Name': fname, 'Direction': direction,
           'Projection.Mode': 'User defined', 'Projection.Parameter': 0}
    row.update({str(y): v for y in YEARS})
    b.add_row('Secondary', row, [reg('InputActivityRatio' if direction == 'Input' else 'OutputActivityRatio', '', v,
                                     'flat over 2021-2050')])
b.save(dry)
touched.append('A1_Outputs/A-O_AR_Projections.xlsx')
# parameters
b = Book(MODEL, 'A1_Outputs/A-O_Parametrization.xlsx')
ws = b.wb['Secondary Techs']
last_id = max(int(c.value) for c in ws['A'][1:] if isinstance(c.value, (int, float)))
rows = [('CapitalCost', 'User defined', cap, 'million US$ per GW (US$ of 2022 per kW), ATB 2024 overnight capital cost'),
        ('FixedCost', 'User defined', fix, 'million US$ per GW and year, ATB 2024 fixed O and M'),
        ('VariableCost', 'EMPTY', None, ''), ('ResidualCapacity', 'Flat', [0], 'no battery in history'),
        ('TotalAnnualMaxCapacity', 'EMPTY', None, ''), ('TotalTechnologyAnnualActivityUpperLimit', 'EMPTY', None, ''),
        ('TotalTechnologyAnnualActivityLowerLimit', 'EMPTY', None, ''),
        ('TotalAnnualMinCapacityInvestment', 'EMPTY', None, ''),
        ('CapacityFactor', 'User defined', [CF] * len(YEARS), '2 hours a day at full power (2-hour battery; ATB 8.3 percent)'),
        ('AvailabilityFactor', 'Flat', [1], '')]
for i, (par, mode, vals, deriv) in enumerate(rows, start=1):
    row = {'Tech.ID': last_id + 1, 'Tech': T, 'Tech.Name': NAME, 'Parameter.ID': i, 'Parameter': par,
           'Projection.Mode': mode, 'Projection.Parameter': 0}
    if vals:
        row.update({str(y): v for y, v in zip(YEARS, vals)})
    regs = [] if not vals else [reg(par, y, v, deriv) for y, v in zip(YEARS, vals)]
    b.add_row('Secondary Techs', row, regs)
fh = b.wb['Fixed Horizon Parameters']
lr = fh.max_row
while fh.cell(row=lr, column=3).value in (None, ''):
    lr -= 1
first = f'=B{lr - 1}+1' if str(fh.cell(row=lr, column=2).value).startswith('=B') else (fh.cell(row=lr, column=2).value or 0) + 1
b.add_row('Fixed Horizon Parameters', {'Tech.Type': 'Secondary', 'Tech.ID': first, 'Tech': T, 'Tech.Name': NAME,
                                       'Parameter.ID': 1, 'Parameter': 'CapacityToActivityUnit', 'Value': 31.536},
          [reg('CapacityToActivityUnit', '', 31.536, 'PJ per GW and year (8,760 hours x 3.6 TJ per MWh)')])
b.add_row('Fixed Horizon Parameters', {'Tech.Type': 'Secondary', 'Tech.ID': f'=B{lr + 1}', 'Tech': T, 'Tech.Name': NAME,
                                       'Parameter.ID': 2, 'Parameter': 'OperationalLife', 'Value': 15},
          [reg('OperationalLife', '', 15, 'ATB 2024 utility-scale battery storage: 15-year life',
               page='ATB 2024 utility-scale battery storage page, O and M section')])
b.save(dry)
touched.append('A1_Outputs/A-O_Parametrization.xlsx')
# technology set
b = Book(MODEL, 'B1_Model_Structure.xlsx')
st = b.wb['sets']
r = 4
while st.cell(row=r, column=3).value not in (None, ''):
    if st.cell(row=r, column=3).value == T:
        raise SystemExit('STOELE is in the set already')
    r += 1
st.cell(row=r, column=3, value=T)
b._reg('sets', 'TECHNOLOGY', '', '', T, dict(step=STEP, derivation='new technology in the TECHNOLOGY set'))
b.save(dry)
# NDC and LTS: rule E capacity rows
b = Book(MODEL, 'B1_Scenario_Config.xlsx')
line = [0.0] * 4 + [round(0.015 * min(1.0, (y - 2024) / 11), 6) for y in YEARS[4:]]
hist_max = ['9999'] * 4
for sc in ('NDC', 'LTS'):
    for par, vals in (('TotalAnnualMaxCapacity', [9999.0] * 4 + line[4:]), ('TotalAnnualMinCapacity', line)):
        values = {'Scenario': sc, 'Parameter': par, 'Tech_Set': T,
                  'Description Parameter-Set': 'LAC_ENERGY_FIX step 4: published storage capacity CR-T044 (rule E)',
                  'Built-in Parameter-Set': 'NO', 'Linear': 'NO', 'Exact_Years': ' ; '.join(map(str, YEARS)),
                  'Exact_Values': ' ; '.join(f'{v:g}' for v in vals), 'y_ini': 2050, 'Milestone_Years': 2050,
                  'Milestone_Value': vals[-1], 'Unit': 'GW', 'Security_Multiplier': 1,
                  'Method': 'Write ; Interpolate ; Fix_Last'}
        b.add_row('Electrical', values, [dict(year=y, parameter=par, after=v, unit='GW', source_id='CR-01', page='p.50',
                                              step=STEP, derivation='CR-T044: 15 MW of storage integrated with distributed '
                                              'energy resources in 2035, exact in 2035 (minimum = maximum capacity), '
                                              'straight line from 0 in 2024, held after' + ('' if sc == 'NDC' else
                                                                                         '; LTS equals NDC'))
                                         for y, v in zip(YEARS, vals) if y > 2024])
b.save(dry)
if not dry:
    subprocess.run(['git', 'add', '--'] + [f'{MODEL}/{p}' for p in touched], cwd=M.ROOT, check=True)
    print('staged', touched)
