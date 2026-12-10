"""Paths of this machine for the job scripts. The repository root and the job folder follow from this file's
place; the Python interpreter of the pipeline and the solver come from `machine.json` beside this file, which
stays out of git (listed in .git/info/exclude). Without it, the names on PATH are used.

machine.json example: {"anaconda": "<path of the Anaconda python.exe>", "glpsol": "<path of glpsol.exe>",
                       "sources_archive": "<folder of the archived sources>", "scout_hub": "<_LAC_HUB of the scout clone>"}
"""
import json
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
ROOT_S = ROOT.as_posix()
JOB_S = JOB.as_posix()
DRIVE = ROOT.anchor
_cfg = {}
_f = Path(__file__).with_name('machine.json')
if _f.exists():
    _cfg = json.loads(_f.read_text(encoding='utf-8'))
ANACONDA = _cfg.get('anaconda', 'python')
GLPSOL = _cfg.get('glpsol', 'glpsol')
TMP = _cfg.get('tmp')
ARCHIVE = Path(_cfg['sources_archive']) if 'sources_archive' in _cfg else None
SCOUT = Path(_cfg['scout_hub']) if 'scout_hub' in _cfg else None
CPLEX = _cfg.get('cplex', 'cplex')
# LAC_RUN: every step puts the folders of glpsol and CPLEX first on PATH, so solve.py finds both by name
import os as _os  # noqa: E402
SOLVER_DIRS = [str(Path(p).parent) for p in (GLPSOL, CPLEX) if Path(p).parent != Path('.')]


def solver_env(env=None):
    """A copy of the environment with the glpsol and CPLEX folders first on PATH."""
    e = dict(env if env is not None else _os.environ)
    e['PATH'] = _os.pathsep.join(SOLVER_DIRS + [e.get('PATH', '')])
    return e
