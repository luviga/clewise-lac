"""Run the #20 check suite (gates/) on the Dominican sector models with the scenario list of each model read from its
own B1_Scenario_Config.xlsx (sheet Scenarios, activated rows), as config/gates/models.csv describes its own column
("scenarios from B1_Scenario_Config.xlsx sheet Scenarios"). config/gates/models.csv still lists the old names
(BAU|NDCcond|NDCincond) for these models and is outside this job's write scope; nothing in gates/ changes.
Usage: py -I dr_gates.py <out dir> [suite arguments, for example --point b1 --models RD_AFOLU RD_IPPU RD_WASTE]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from gates import config as C  # noqa: E402
from gates import run as R  # noqa: E402


def activated(xlsx):
    """Activated scenario names of sheet Scenarios."""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    rows = list(wb['Scenarios'].iter_rows(values_only=True))
    h = rows[0]
    return [r[h.index('Name')] for r in rows[1:] if r[h.index('Name')] and str(r[h.index('Activated')]).upper() == 'YES']


_orig = C.models


def models(root):
    out = []
    for m in _orig(root):
        if m['model'] in ('RD_AFOLU', 'RD_IPPU', 'RD_WASTE'):
            m = dict(m)
            m['scenarios'] = '|'.join(activated(Path(root) / m['path'] / 'B1_Scenario_Config.xlsx'))
        out.append(m)
    return out


C.models = models
R.C.models = models
out = sys.argv[1]
sys.exit(R.main(['--out', out, '--jobs', '1'] + sys.argv[2:]))
