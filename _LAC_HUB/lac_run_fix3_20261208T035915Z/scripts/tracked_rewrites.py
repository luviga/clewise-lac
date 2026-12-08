"""Tracked files the compile or a solve rewrote: each modified tracked CSV under a model folder is compared by key
with its committed version (keyed_compare.compare_files); other files are listed by name. Writes
compile_tracked_rewrites.csv; with --restore, restores the listed files from the index afterwards (named paths only).
Usage: python -I tracked_rewrites.py [--restore]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

from keyed_compare import compare_files

ROOT, JOB = M.ROOT, M.JOB
KEEP = ('_LAC_HUB/', 'config/', 'gates/', 'tests/', 'solve.py', 'stage4_run.py', 'results_tables.py', 'test_',
        'PIPELINE_WORKFLOW.md', 'stage0_run_all.bat', 'stage3_run_all.bat',
        # LAC_RUN_FIX3: the files this job edits and the stage outputs it writes
        'normal_hydrology.py', 'stage1_', 'stage2_', 'stage3_test.py', 'inputs/', '_STAGE')
st = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT, capture_output=True,
                    text=True).stdout.splitlines()
paths = [ln[3:] for ln in st if ln[:2].strip() == 'M']
paths = [p for p in paths if not p.startswith(KEEP)]
rows = []
with tempfile.TemporaryDirectory() as td:
    for p in paths:
        rec = dict(file=p, kind='csv' if p.endswith('.csv') else 'other', keyed_equal='', detail='')
        if p.endswith('.csv') and 'SelectedResults' not in p:
            old = Path(td) / 'head.csv'
            old.write_bytes(subprocess.run(['git', 'show', f'HEAD:{p}'], cwd=ROOT, capture_output=True).stdout)
            try:
                n = len(compare_files(str(old), str(ROOT / p))[0])
                rec['keyed_equal'] = 'yes' if not n else 'no'
                rec['detail'] = str(n)
            except Exception as exc:  # report and go on
                rec['detail'] = f'not compared: {exc}'[:200]
        else:
            rec['detail'] = 'model post-solve table written by glpsol, read by no step' if 'SelectedResults' in p else ''
        rows.append(rec)
        print(rec, flush=True)
out = JOB / 'compile_tracked_rewrites.csv'
old_rows = list(csv.DictReader(open(out, encoding='utf-8'))) if out.exists() else []
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['file', 'kind', 'keyed_equal', 'detail'], lineterminator='\n')
    w.writeheader()
    w.writerows(old_rows + rows)
if '--restore' in sys.argv and paths:
    subprocess.run(['git', 'checkout', '--'] + paths, cwd=ROOT, check=True)
    print('restored', len(paths))
