"""Step 3, Costa Rica corrections after compile round 1. The Costa Rica runner stops ("Decreasing MaxCap Unresolved")
when a Min/Max class has a share that falls over time, because a maximum capacity may not decrease. So:
  - TRNSUVDSL and TRNTAXDSL keep the LTS restriction Min: with the NDC restriction (Min/Max) their LTS path, which
    falls after 2035 to the row's own 2050 value, cannot be compiled; their 2035 value stays the NDC share;
  - the 2050 shares scaled to fill the sedan and SUV groups (TRNSEDDSL, TRNSEDLPG, TRNSUVLPG, all Min/Max) go back to
    the rows' own values (their LTS rows equalled NDC before), as the scaled shares fall after 2035;
  - three Mode_Shift formulas of the LTS rail row point again at the LTS row (the copy pointed them at the NDC row;
    the values are the same).
Usage: py -I step3_cr_fix.py [--dry-run]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys

from wb_edit import Book

dry = '--dry-run' in sys.argv
STEP = '3 LTS equals NDC through 2035 (D1)'
bk = Book('CostaRica/CR_ENERGY/t1_confection', 'B1_Scenario_Config.xlsx')
R = dict(step=STEP, unit='share of the class output, compiled to activity and capacity limits')
fixes = [
    ('TRNSUVDSL', 'Restriction_Type', 'Min/Max', 'Min', 'LTS keeps its own restriction Min: a Min/Max row cannot carry its falling path after 2035 in the runner'),
    ('TRNSUVDSL', 'v_2050', 0.035714, 0.07, 'LTS 2050 share of the row (0.07)'),
    ('TRNTAXDSL', 'Restriction_Type', 'Min/Max', 'Min', 'LTS keeps its own restriction Min: a Min/Max row cannot carry its falling path after 2035 in the runner'),
    ('TRNSEDLPG', 'v_2035', 0.019373962865691926, 'interp', 'row as before: LTS equals NDC in every year'),
    ('TRNSEDLPG', 'v_2050', 0.016667, 0.02, 'row as before: LTS equals NDC in every year'),
    ('TRNSEDDSL', 'v_2035', 0.03562835639528047, 'interp', 'row as before: LTS equals NDC in every year'),
    ('TRNSEDDSL', 'v_2050', 0.033333, 0.04, 'row as before: LTS equals NDC in every year'),
    ('TRNSUVLPG', 'v_2050', 0.014286, 0.028, 'row as before: LTS equals NDC in every year'),
]
for ts, col, before, after, why in fixes:
    bk.set('Tech_Adoption', {'Scenario': 'LTS', 'Tech_Set': ts}, col, before, after, dict(R, derivation=why))
for col, before, after in (('v_2032', '=+O8', '=+O11'), ('v_2033', '=+P8', '=+P11'), ('v_2034', '=+Q8', '=+Q11')):
    bk.set('Mode_Shift', {'Scenario': 'LTS', 'Tech_Set': 'TRNPASRAI'}, col, before, after,
           dict(step=STEP, derivation='formula of the LTS rail mode-shift row points at its own row again'))
bk.save(dry)
