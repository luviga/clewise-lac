"""Step 3 and 4, corrections after the suite run on compile round 2:
  - RD_ENERGY LTS TRMOTELE (INTRANT, 0.35 in 2050): the straight line from the NDC 2035 share (0.20) puts LTS below
    the NDC path (0.30 from 2040) in 2036 to 2044, and LTS is never below NDC (R10); the 2040 knot takes the higher of
    the two (0.30), so LTS follows the NDC path to 2040 and the line from 0.30 to 0.35 after it;
  - GUA_ENERGY LTS TRAUTFlex_Fuel: with the NDC restriction (Min) the class has no capacity for the LTS share after 2035
    (the capacity of flex-fuel cars comes only from a maximum written by the row); the row keeps its own restriction
    Min/Max, which through 2035 writes the NDC share 0 as maximum, the same 0 the compiled NDC holds.
Usage: py -I step3_fix2.py [--dry-run]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys

from wb_edit import Book

dry = '--dry-run' in sys.argv
U = 'share of the class output, compiled to activity and capacity limits'
b = Book('DominicanRepublic/RD_ENERGY', 'B1_Scenario_Config.xlsx')
b.set('Tech_Adoption', {'Scenario': 'LTS', 'Tech_Set': 'TRMOTELE'}, 'v_2040', 0.25, 0.3,
      dict(unit=U, step='4 INTRANT in Dominican LTS (D2)', source_id='GEN-104', page='PDF p.27; p.100',
           derivation='2040 knot at the NDC share of 2040 (0.30), above the line from 0.20 (2035) to 0.35 (2050), so '
                      'LTS is never below NDC'))
b.save(dry)
g = Book('Guatemala/GUA_ENERGY', 'B1_Scenario_Config.xlsx')
g.set('Tech_Adoption', {'Scenario': 'LTS', 'Tech_Set': 'TRAUTFlex_Fuel'}, 'Restriction_Type', 'Min', 'Min/Max',
      dict(unit=U, step='3 LTS equals NDC through 2035 (D1)',
           derivation='the row keeps its own restriction Min/Max: the capacity of the class comes from the maximum it '
                      'writes; through 2035 the maximum is the NDC share 0, as in NDC'))
g.save(dry)
