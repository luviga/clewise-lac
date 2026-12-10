"""The Python package of the repository: pipeline/ (the stage scripts, scenario rules, normal hydrology, renewable
targets and the solve), results/ (the result table writers), gates/ (the check suite) and workbooks/ (the safe save
and cost repair of the A-O workbooks). The modules of pipeline/, results/ and workbooks/ import each other by their
plain names, as they did at the repository root; importing this package puts the root and those folders on the
import path."""
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE / 'workbooks', _HERE / 'results', _HERE / 'pipeline', _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
