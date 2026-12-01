"""Step 3: the exact yearly class shares the Tech_Adoption rule of a B1 runner computes (adoption_shift of the Linear
block), per scenario and class, so that an LTS milestone can be set to the NDC value of its year exactly.

A copy of the runner is written next to it (<runner>_ta_dump.py, untracked, removed after the run) with one line
added after the assignment `adoption_shift = interpolated_values` of the Tech_Adoption block: when the environment
variable TA_DUMP names a file, the scenario, the class, the years and the shares are appended to <TA_DUMP>_<pid>.
The copy runs from the model folder with the glpsol wrapper in check mode first on PATH (nothing is solved); the
compiled files it writes are the ones the unchanged runner writes.
Usage: py -I ta_dump.py <model path> <runner file name> <out.jsonl>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import glob
import os
import re
import subprocess
import sys
from pathlib import Path

model, runner, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
d = M.ROOT / model
src = (d / runner).read_bytes().decode('utf-8')
crlf = '\r\n' in src
t = src.replace('\r\n', '\n')
lines = t.split('\n')
idx = [i for i, ln in enumerate(lines) if re.match(r'^ *adoption_shift = interpolated_values\s*$', ln)]
if len(idx) != 2:
    raise SystemExit(f'{runner}: expected two adoption_shift assignments, found {len(idx)}')
i = idx[1]
ind = re.match(r'^( *)', lines[i]).group(1)
lines.insert(i + 1, ind + "import json as _tdj, os as _tdo; _tdf = _tdo.environ.get('TA_DUMP'); _tdf and open(_tdf + '_' + "
                       "str(_tdo.getpid()), 'a').write(_tdj.dumps({'scenario': str(scenario_list[s]), 'set': str(this_set), "
                       "'years': [int(_x) for _x in time_range_vector], 'shift': [float(_x) for _x in adoption_shift]}) + '\\n')")
copy = d / (Path(runner).stem + '_ta_dump.py')
body = '\n'.join(lines)
copy.write_bytes((body.replace('\n', '\r\n') if crlf else body).encode('utf-8'))
wrap = M.JOB / 'scripts' / 'glpsol_wrap'
wrap.mkdir(exist_ok=True)
(wrap / 'glpsol.bat').write_text('@echo off\r\n"' + M.ANACONDA + '" -I "' + str(M.JOB / 'scripts' / 'glpsol_wrap.py')
                                 + '" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
env = dict(os.environ, PATH=str(wrap) + os.pathsep + os.environ['PATH'], GLPSOL_CHECK='1',
           GLPSOL_CHECK_LOG=str(M.JOB / 'check_log_ta_dump.jsonl'), TA_DUMP=str(out), PYTHONIOENCODING='utf-8')
if M.TMP:
    env['TMP'] = env['TEMP'] = M.TMP
for f in glob.glob(str(out) + '_*'):
    os.remove(f)
(d / 'Executables').mkdir(exist_ok=True)
log = out.with_suffix('.log')
with open(log, 'w', encoding='utf-8', newline='\n') as fh:
    r = subprocess.run([M.ANACONDA, copy.name], cwd=d, stdout=fh, stderr=subprocess.STDOUT, env=env, timeout=7200)
copy.unlink()
n = 0
with open(out, 'w', encoding='utf-8', newline='\n') as fo:
    for f in sorted(glob.glob(str(out) + '_*')):
        for ln in open(f, encoding='utf-8'):
            fo.write(ln)
            n += 1
        os.remove(f)
print(model, 'runner exit', r.returncode, n, 'class paths dumped ->', out)
