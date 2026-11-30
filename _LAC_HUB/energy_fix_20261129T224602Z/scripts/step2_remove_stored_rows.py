"""Steps 2 and 5: remove the Electrical rows 'History 2018-2024 equal to BAU (decision D2); own values from 2025' of
Costa Rica (36), Guatemala (54) and Honduras (20). They hold the activity lower limits and maximum capacities of
road transport technologies of an earlier compile for every year 2018-2050, so they override what the runners
derive from Tech_Adoption (Costa Rica and Honduras: the compiled electric shares were 0.3 where rule E writes 0.2)
and from the vehicle distance (Guatemala heavy freight), and they are values stored from an earlier run, which the
standard does not allow. History identity is written by the scenario_rules.py history rule on the data files that
Stage 0 and Stage 3 solve (years up to 2024 take the BAU value). Usage: py -I step2_remove_stored_rows.py [--dry-run]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from wb_edit import Book

dry = '--dry-run' in sys.argv
TXT = 'History 2018-2024 equal to BAU'
for model in ('CostaRica/CR_ENERGY/t1_confection', 'Guatemala/GUA_ENERGY', 'Honduras/HON_ENERGY'):
    b = Book(model, 'B1_Scenario_Config.xlsx')
    n = b.delete_rows('Electrical', lambda d: TXT in str(d.get('Description Parameter-Set', '')),
                      dict(unit='', step='2 and 5: stored rows removed',
                           derivation='row of an earlier compile (decision D2 of LAC_ALIGN) removed: it overrode the '
                                      'Tech_Adoption and distance rules in every year; history identity comes from the '
                                      'scenario_rules.py history rule'))
    print(model, n, 'rows removed')
    b.save(dry)
