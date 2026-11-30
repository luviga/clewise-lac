"""One compile round of the job: compile_check.py energy (six energy models, A2 and B1 in check mode),
compile_check.py other JAM_TRANSPORT, then stage3_build.py (scenario_rules.py, stage3_apply.py, caps, translation of
the 18 FINAL files). Each round writes its logs under stage_logs/compile and stage_logs/stage3 and the CSV files
compile_energy.csv, compile_other_JAM_TRANSPORT.csv and compile_final.csv in the job folder (overwritten).
Usage: py -I compile_round.py [energy country ...] [--skip-final] [--skip-jt]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import subprocess
import sys
import time

S = M.JOB / 'scripts'
models = [a for a in sys.argv[1:] if not a.startswith('--')]
t0 = time.time()
r = subprocess.run([sys.executable, '-I', str(S / 'compile_check.py'), 'energy'] + models, cwd=M.ROOT)
print('compile energy exit', r.returncode, round(time.time() - t0), 's', flush=True)
if '--skip-jt' not in sys.argv:
    r = subprocess.run([sys.executable, '-I', str(S / 'compile_check.py'), 'other', 'JAM_TRANSPORT'], cwd=M.ROOT)
    print('compile JAM_TRANSPORT exit', r.returncode, round(time.time() - t0), 's', flush=True)
if '--skip-final' not in sys.argv:
    r = subprocess.run([sys.executable, '-I', str(S / 'stage3_build.py')], cwd=M.ROOT)
    print('stage3_build exit', r.returncode, round(time.time() - t0), 's', flush=True)
