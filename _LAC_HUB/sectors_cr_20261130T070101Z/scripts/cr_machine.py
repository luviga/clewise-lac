"""Paths of this machine for the scripts of this job. The repository root and the job folder follow from this file's
place; the Python interpreter of the pipeline, the solver and the temporary folder come from `machine.json` beside
this file, which stays out of git (listed in .git/info/exclude).

machine.json keys used: anaconda, glpsol, and optionally job_tmp (temporary folder of this job), base_snapshot (copy of the model folders before this job) and excel_lock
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
MODELS = {'CR_AFOLU': ('CostaRica/CR_AFOLU/t1_confection', 'A2_Compiler.py', 'B1_Base_Scenarios_Adj_Parallel.py',
                       'B2_Results_Creator_f0.py', 'CO2E_'),
          'CR_IPPU': ('CostaRica/CR_IPPU', 'A2_Compiler_IPPU.py', 'B1_Base_Scenarios_Adj_Parallel_IPPU.py',
                      'B2_Results_Creator_f0_IPPU.py', 'CO2e_IPPU'),
          'CR_WASTE': ('CostaRica/CR_WASTE', 'A2_Compiler_Waste.py', 'B1_Base_Scenarios_Adj_Parallel_Waste.py',
                       'B2_Results_Creator_f0_Waste.py', 'CO2e_WASTE')}
HIST_END = 2024


def free_gb(path):
    return shutil.disk_usage(str(Path(path).anchor)).free / 1e9
BASE = Path(_cfg['base_snapshot']) if 'base_snapshot' in _cfg else JOB / '_base'
# kt CO2e per model emission unit (SI prefixes): CR_IPPU and CR_WASTE emit in t CO2e, CR_AFOLU in Mt CO2e
KT_PER_UNIT = {'CR_AFOLU': 1000.0, 'CR_IPPU': 0.001, 'CR_WASTE': 0.001}
# CO2E_ category labels of CR_AFOLU (it has no single CO2e label): agriculture (IPCC 3.A to 3.C) and land (forest,
# land use change, harvested wood, removals of farm practices)
AFOLU_AGRI = ('CO2E_FERTI_DIR_AFOLU', 'CO2E_FERTI_IND_AFOLU', 'CO2E_GESTION_AFOLU', 'CO2E_FERMEN_AFOLU', 'CO2E_QUEMA_AFOLU',
              'CO2E_RICE_AFOLU', 'CO2E_ENCALADO_AFOLU')
AFOLU_LAND = ('CO2E_USO_SUELO_AFOLU', 'CO2E_FORESTALES', 'CO2E_ACCIONES')
