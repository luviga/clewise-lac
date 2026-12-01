"""Step 6.3: Jamaica TRXTRAIELE (electric rail) takes E4ELE_HEA, which nothing produced: its producer T4ELE_HEA
(Distribute Electric for Heavy Freight, E3ELE to E4ELE_HEA) carried input and output ratios of 0 in the base-year
activity ratio workbook. The model's own naming makes the chain clear (T4 distribution technologies pass
distribution electricity 1 to 1 to the transport fuel of their class), so both ratios take 1. TRXTRAIELE keeps its
maximum capacity of 0, so the rail stays unused. Usage: py -I step6_jam_rail.py [--dry-run]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from wb_edit import Book

dry = '--dry-run' in sys.argv
b = Book('Jamaica/JAM_ENERGY', 'A1_Outputs/A-O_AR_Model_Base_Year.xlsx')
for col, par in (('Value.Fuel.I', 'InputActivityRatio'), ('Value.Fuel.O', 'OutputActivityRatio')):
    b.set('Distribution Transport', {'Tech': 'T4ELE_HEA'}, col, 0, 1,
          dict(year='', parameter=par, unit='PJ per PJ', step='6.3 Jamaica TRXTRAIELE input',
               derivation='T4ELE_HEA (Distribute Electric for Heavy Freight) passes E3ELE to E4ELE_HEA 1 to 1, as the '
                          'other T4 distribution technologies; the 0 left E4ELE_HEA without a producer (S2)'))
b.save(dry)
