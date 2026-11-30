"""Paths of this machine for the scripts of the LAC_SECTORS_GUA job. The repository root and the job folder follow
from this file's place; the Python interpreter of the pipeline, the solver, the temporary folder and the shared Excel
lock folder come from `gates/machine.json` beside the copied check scripts, which stays out of git (listed in
.git/info/exclude). Without it, the names on PATH and a folder inside the job are used."""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOB = HERE.parent
ROOT = JOB.parents[1]
STAMP = JOB.name.split('_')[-1]
_cfg = {}
_f = HERE / 'gates' / 'machine.json'
if _f.exists():
    _cfg = json.loads(_f.read_text(encoding='utf-8'))
ANACONDA = _cfg.get('anaconda', 'python')
GLPSOL = _cfg.get('glpsol', 'glpsol')
TMP = Path(_cfg['job_tmp']) if 'job_tmp' in _cfg else JOB / '_tmp'
EXCEL_LOCK = Path(_cfg['excel_lock']) if 'excel_lock' in _cfg else TMP / 'excel_lock'
COUNTRY = 'Guatemala'
B1_MODELS = {'GUA_IPPU': ('Guatemala/GUA_IPPU', 'A2_Compiler_IPPU.py', 'B1_Base_Scenarios_Adj_Parallel_IPPU.py'),
             'GUA_WASTE': ('Guatemala/GUA_WASTE', 'A2_Compiler_Waste.py', 'B1_Base_Scenarios_Adj_Parallel_Waste.py')}
AFOLU = 'Guatemala/GUA_AFOLU'


def free_gb(path=None):
    return shutil.disk_usage(str(Path(path or ROOT).anchor)).free / 1e9
