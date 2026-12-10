"""Trial of Stages 1 and 2 (stage_runner.py 1 and 2, logs in stage_logs/<tag>), then a copy of the Stage 2 controller
to <tmp>/trial/<tag>.xlsx. Used to count, per option of step 3, the controller cells it changes.
Usage: python -I trial_s12.py <tag>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import os
import shutil
import subprocess
import sys
from pathlib import Path

tag = sys.argv[1]
env = dict(os.environ)
env['LAC_RUN'] = tag
for st in ('1', '2'):
    r = subprocess.run([sys.executable, '-I', str(M.JOB / 'scripts' / 'stage_runner.py'), st], env=env,
                       stdin=subprocess.DEVNULL)
    if r.returncode:
        sys.exit(r.returncode)
d = Path(M.TMP) / 'trial'
d.mkdir(parents=True, exist_ok=True)
shutil.copy2(M.ROOT / '_STAGE2_OUTPUT' / 'CONTROLLER_NEW_SCENARIOS.xlsx', d / f'{tag}.xlsx')
print('controller saved', d / f'{tag}.xlsx')
