"""Paths of this machine for the scripts of this job. The repository root and the job folder follow from this file's
place; the Python interpreter of the pipeline, the solver and the temporary folder come from `machine.json` beside
this file, which stays out of git (listed in .git/info/exclude).

machine.json keys used: anaconda, glpsol, and optionally job_tmp (temporary folder of this job) and excel_lock
(the lock folder shared with the parallel jobs)."""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOB = HERE.parent
ROOT = JOB.parents[1]
STAMP = JOB.name.split('_')[-1]
_cfg = {}
_f = HERE / 'machine.json'
if _f.exists():
    _cfg = json.loads(_f.read_text(encoding='utf-8'))
ANACONDA = _cfg.get('anaconda', 'python')
GLPSOL = _cfg.get('glpsol', 'glpsol')
TMP = Path(_cfg['job_tmp']) if 'job_tmp' in _cfg else JOB / '_tmp'
EXCEL_LOCK = Path(_cfg['excel_lock']) if 'excel_lock' in _cfg else TMP / 'excel_lock'
MODELS = {'RD_AFOLU': ('DominicanRepublic/RD_AFOLU', 'A2_Compiler.py', 'B1_Base_Scenarios_Adj_Parallel.py',
                       'B2_Results_Creator_f0.py', 'CO2e_AFOLU'),
          'RD_IPPU': ('DominicanRepublic/RD_IPPU', 'A2_Compiler_IPPU.py', 'B1_Base_Scenarios_Adj_Parallel_IPPU.py',
                      'B2_Results_Creator_f0_IPPU.py', 'CO2e_IPPU'),
          'RD_WASTE': ('DominicanRepublic/RD_WASTE', 'A2_Compiler_Waste.py', 'B1_Base_Scenarios_Adj_Parallel_Waste.py',
                       'B2_Results_Creator_f0_Waste.py', 'CO2e_WASTE')}


def free_gb(path):
    return shutil.disk_usage(str(Path(path).anchor)).free / 1e9
