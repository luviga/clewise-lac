"""Step 4: published storage and distributed solar capacity under rule E, as minimum capacity equal to maximum
capacity on a straight line from the last history year to the published year, held after (Electrical rows of the
NDC and LTS scenarios of B1_Scenario_Config.xlsx). History years keep the BAU values (maximum as in BAU, minimum 0).

  Honduras STOELE (Secondary - Battery Storage, E1ELE to E2ELE): HON-T093, 215 MW of new stand-alone battery storage
      in 2026-2035 (PIEG 2026-2035, plan cited by the NDC): 0 in 2024, 0.215 GW in 2035.
  Jamaica STOELE (Secondary - Storage, E1ELE to E2ELE): JAM-T120, 493 MW of battery storage by 2041 (IRP 2022, plan
      cited by the NDC): from the 0.04 GW the BAU history builds (2022 and 2024) to 0.493 GW in 2041; the BAU minimum
      investments after 2024 (0.0625 GW a year 2030-2037, 0.5 GW) would exceed the target, so the policy rows set them to 0.
  Costa Rica PP_SPV_DG (solar distributed, to E3_ELE): CR-T042 and CR-T043, 250 MW in 2030 and 300 MW in 2035 of
      installed distributed renewable capacity (NDC 3.0 p.50): 0 in 2024, 0.25 GW in 2030, 0.30 GW in 2035; NDC
      held after; LTS continues the NDC pace (rule E part 4) to 0.45 GW in 2050.
LTS equals NDC for storage in every year (one published value each: rule E part 4 holds it flat after its year, and
part 6 keeps LTS at or above NDC). Usage: py -I step4_storage.py [--dry-run]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from wb_edit import Book

dry = '--dry-run' in sys.argv
STEP = '4 storage and distributed solar'


def path(points, years):
    """Straight lines between (year, value) points, the last value held after the last point."""
    pts = sorted(points)
    out = []
    for y in years:
        if y >= pts[-1][0]:
            out.append(pts[-1][1])
            continue
        for (y0, v0), (y1, v1) in zip(pts, pts[1:]):
            if y0 <= y <= y1:
                out.append(v0 + (v1 - v0) * (y - y0) / (y1 - y0))
                break
    return [round(v, 6) for v in out]


def fmt(vals):
    return ' ; '.join(f'{v:g}' for v in vals)


def rows(book, sc, tech, years, hist_max, hist_min, target_vals, reg, max_built_in, min_built_in, desc, extra=()):
    hist = [y for y in years if y <= 2024]
    fut = [y for y in years if y > 2024]
    mx = list(hist_max) + target_vals
    mn = list(hist_min) + target_vals
    for par, vals, built in (('TotalAnnualMaxCapacity', mx, max_built_in), ('TotalAnnualMinCapacity', mn, min_built_in)):
        method = ('Overwrite' if built == 'YES' else 'Write') + ' ; Interpolate ; Fix_Last'
        values = {'Scenario': sc, 'Parameter': par, 'Tech_Set': tech, 'Description Parameter-Set': desc,
                  'Built-in Parameter-Set': built, 'Linear': 'NO', 'Exact_Years': fmt(years), 'Exact_Values': fmt(vals),
                  'y_ini': years[-1], 'Milestone_Years': years[-1], 'Milestone_Value': vals[-1], 'Unit': 'GW',
                  'Security_Multiplier': 1, 'Method': method}
        regs = [dict(reg, year=y, parameter=par, after=v) for y, v in zip(years, vals) if y in fut]
        book.add_row('Electrical', values, regs)
    for par, vals in extra:
        values = {'Scenario': sc, 'Parameter': par, 'Tech_Set': tech, 'Description Parameter-Set': desc,
                  'Built-in Parameter-Set': 'YES', 'Linear': 'NO', 'Exact_Years': fmt(years), 'Exact_Values': fmt(vals),
                  'y_ini': years[-1], 'Milestone_Years': years[-1], 'Milestone_Value': vals[-1], 'Unit': 'GW',
                  'Security_Multiplier': 1, 'Method': 'Overwrite ; Interpolate ; Fix_Last'}
        book.add_row('Electrical', values, [dict(reg, year=y, parameter=par, after=v,
                                                 derivation='BAU minimum investment of the storage removed after 2024: '
                                                 'with it the capacity would exceed the published target')
                                            for y, v in zip(years, vals) if y > 2024])
    _ = fut


# ------------------------------------------------------------------ Honduras
yh = list(range(2018, 2051))
b = Book('Honduras/HON_ENERGY', 'B1_Scenario_Config.xlsx')
tv = path([(2024, 0.0), (2035, 0.215)], [y for y in yh if y > 2024])
for sc in ('NDC', 'LTS'):
    reg = dict(unit='GW', source_id='HON-08', page='p.12 p.89 p.93', step=STEP,
               derivation='HON-T093: 215 MW of new stand-alone battery storage in 2026-2035 (PIEG 2026-2035, plan cited '
                          'by the NDC p.26), exact in 2035 (minimum = maximum capacity), straight line from 0 in 2024, '
                          'held after' + ('' if sc == 'NDC' else '; LTS equals NDC'))
    rows(b, sc, 'STOELE', yh, [0.0] * 7, [0.0] * 7, tv, reg, 'YES', 'NO',
         'LAC_ENERGY_FIX step 4: published storage capacity HON-T093 (rule E)')
b.save(dry)

# ------------------------------------------------------------------ Jamaica
yj = list(range(2021, 2056))
b = Book('Jamaica/JAM_ENERGY', 'B1_Scenario_Config.xlsx')
tv = path([(2024, 0.04), (2041, 0.493)], [y for y in yj if y > 2024])
mininv = [0.0, 0.02, 0.0, 0.02] + [0.0] * (len(yj) - 4)
for sc in ('NDC', 'LTS'):
    reg = dict(unit='GW', source_id='JAM-07', page='p.15 p.62', step=STEP,
               derivation='JAM-T120: 493 MW of 2-hour battery storage by 2041 (IRP 2022, plan cited by the NDC p.5), '
                          'exact in 2041 (minimum = maximum capacity), straight line from the 0.04 GW built in history '
                          '(BAU minimum investments of 2022 and 2024), held after' + ('' if sc == 'NDC' else
                                                                                   '; LTS equals NDC'))
    rows(b, sc, 'STOELE', yj, [9999.0] * 4, [0.0] * 4, tv, reg, 'YES', 'NO',
         'LAC_ENERGY_FIX step 4: published storage capacity JAM-T120 (rule E)',
         extra=(('TotalAnnualMinCapacityInvestment', mininv),))
b.save(dry)

# ------------------------------------------------------------------ Costa Rica distributed solar
yc = list(range(2021, 2051))
b = Book('CostaRica/CR_ENERGY/t1_confection', 'B1_Scenario_Config.xlsx')
for sc in ('NDC', 'LTS'):
    pts = [(2024, 0.0), (2030, 0.25), (2035, 0.30)] + ([(2050, 0.45)] if sc == 'LTS' else [])
    tv = path(pts, [y for y in yc if y > 2024])
    reg = dict(unit='GW', source_id='CR-01', page='p.50', step=STEP,
               derivation='CR-T042 and CR-T043: 250 MW (2030) and 300 MW (2035) of installed distributed renewable '
                          'capacity (NDC 3.0 p.50) on the distributed solar technology PP_SPV_DG, exact in their years, '
                          'straight line from 0 in 2024' + (', held after' if sc == 'NDC' else
                                                             '; after 2035 rule E part 4 to 0.45 GW in 2050'),
               assumption_sentence='' if sc == 'NDC' else
               'ASSUMPTION (rule E part 4): the National Decarbonization Plan gives no distributed capacity dated after '
               '2035; LTS continues the NDC pace between CR-T042 (250 MW in 2030) and CR-T043 (300 MW in 2035), 10 MW '
               'a year, to 450 MW in 2050')
    rows(b, sc, 'PP_SPV_DG', yc, [0.0, 0.07, 0.08, 0.09], [0.0] * 4, tv, reg, 'YES', 'NO',
         'LAC_ENERGY_FIX step 4: published distributed renewable capacity CR-T042 and CR-T043 (rule E)')
b.save(dry)
