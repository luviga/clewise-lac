"""Before committing: restore every tracked file of the three Dominican sector model folders that the compile rewrote
without changing its content, so the diff holds only real changes.
  compiled tables (*.csv under A2_Output_Params and B1_Output_Params): restored when keyed content equals HEAD
  (row order and number format only);
  side files the runs rewrite (Blend_Shares_0.pickle, SelectedResults.csv, the A2 side files): restored always
  (SelectedResults.csv is the summary of whichever solve ran last).
Writes work/restored_files.csv.
Usage: python -I dr_finalize.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_lib as L  # noqa: E402
import csv
import subprocess
import tempfile
from pathlib import Path

ALWAYS = ('Blend_Shares_0.pickle', 'SelectedResults.csv', 'check_stable_scenarios.pickle',
          'check_stable_scenarios_freeze.pickle', 'dict_store_lines.pkl')
st = subprocess.run(['git', 'status', '--porcelain', '--', 'DominicanRepublic/RD_AFOLU', 'DominicanRepublic/RD_IPPU',
                     'DominicanRepublic/RD_WASTE'], cwd=M.ROOT, capture_output=True, text=True).stdout.splitlines()
done = []
for line in st:
    code, path = line[:2], line[3:]
    if ' -> ' in path or code.strip() != 'M':
        continue
    p = M.ROOT / path
    name = p.name
    restore = False
    if name in ALWAYS or '/A1_Outputs/' in path or '/A2_Extra_Inputs/' in path or name == 'A2_Structure_Lists.xlsx':
        restore, why = True, 'side file of the runs'
    elif name.endswith('.csv') and ('/A2_Output_Params/' in path or '/B1_Output_Params/' in path):
        head = subprocess.run(['git', 'show', f'HEAD:{path}'], cwd=M.ROOT, capture_output=True).stdout
        with tempfile.NamedTemporaryFile('wb', suffix='.csv', delete=False, dir=M.TMP) as fh:
            fh.write(head)
            tmp = Path(fh.name)
        a, b = L.keyed(tmp), L.keyed(p)
        tmp.unlink()
        if set(a) == set(b) and all(L.same(a[k], b[k]) for k in a):
            restore, why = True, 'same keyed content as HEAD (row order or number format only)'
    if restore:
        subprocess.run(['git', 'checkout', '--', path], cwd=M.ROOT, check=True)
        done.append([path, why])
with open(M.JOB / 'work' / 'restored_files.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['path', 'reason'])
    w.writerows(done)
print(len(done), 'files restored')
