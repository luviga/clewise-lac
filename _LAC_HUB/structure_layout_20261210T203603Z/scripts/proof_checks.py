"""Step 7 gates read after the proof run, from the proof clone. Writes into this job folder:
  gate_counts.csv        every check, class and model count at b1 (against LAC_RUN_FIX3), final, final --stage4 and
                         results (against #32)
  stage_outputs_check.csv every file of results/stages of the proof clone against the committed file of the branch
                         (bytes; a workbook cell by cell; a text file without the date lines the job removed)
  sector_runs_check.csv  the 51 sector solves against the sector reference (status, objective within
                         two_solver_objective_rel_tol)
  proof_status.csv       git status of the proof clone after the run, one row per path
and prints the seconds per step of the run (read from the workspace; reported in REPORT, never tracked)
Usage: python -I proof_checks.py <proof clone> <#32 job folder> <LAC_RUN_FIX3 job folder>"""
import csv
import json
import subprocess
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
P, R32, R3 = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
HUB = R32.parent


def write(name, rows):
    with open(JOB / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, list(rows[0]) if rows else ['none'], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


def summary(p):
    d = {}
    if Path(p).exists():
        for r in csv.DictReader(open(p, encoding='utf-8')):
            k = (r['check'], r['class'], r['model'])
            d[k] = d.get(k, 0) + int(r['count'])
    return d


# gate counts
rows = []
for point, now, ref in (('b1', 'b1', R3 / 'gates_b1'), ('final', 'final', R32 / 'gates_final_stage3'),
                        ('final --stage4', 'final_stage4', R32 / 'gates_final_stage4'),
                        ('results', 'results', R32 / 'gates_results')):
    a, b = summary(P / 'results' / 'checks' / now / 'gate_summary.csv'), summary(ref / 'gate_summary.csv')
    for k in sorted(set(a) | set(b)):
        rows.append(dict(point=point, check=k[0], cls=k[1], model=k[2], reference=b.get(k, 0), now=a.get(k, 0),
                         change=a.get(k, 0) - b.get(k, 0)))
write('gate_counts.csv', rows)

# stage outputs against the committed files
import io  # noqa: E402
import openpyxl  # noqa: E402
out = []
files = subprocess.run(['git', 'ls-files', 'results/stages'], cwd=P, capture_output=True, text=True).stdout.split()
for rel in files:
    f = P / rel
    old = subprocess.run(['git', 'show', f'HEAD:{rel}'], cwd=P, capture_output=True).stdout
    if not f.exists():
        out.append(dict(file=rel, result='missing after the run', detail=''))
        continue
    new = f.read_bytes()
    if new == old:
        out.append(dict(file=rel, result='equal bytes', detail=''))
        continue
    if rel.endswith('.xlsx'):
        wa = openpyxl.load_workbook(io.BytesIO(old), read_only=True, data_only=True)
        wb = openpyxl.load_workbook(io.BytesIO(new), read_only=True, data_only=True)
        diff = []
        if wa.sheetnames != wb.sheetnames:
            diff.append(f'sheets {wa.sheetnames} against {wb.sheetnames}')
        for sh in wa.sheetnames:
            if sh not in wb.sheetnames:
                continue
            ra = [r for r in wa[sh].iter_rows(values_only=True)]
            rb = [r for r in wb[sh].iter_rows(values_only=True)]
            if ra != rb:
                gen = [r for r in ra if r and r[0] == 'Generated']
                ra2 = [r for r in ra if not (r and r[0] == 'Generated')]
                if sh == 'README' and gen and ra2 == rb:
                    diff.append('README: only the Generated row removed')
                else:
                    n = sum(1 for x, y in zip(ra, rb) if x != y) + abs(len(ra) - len(rb))
                    diff.append(f'{sh}: {n} rows differ')
        res = 'equal cells' if not diff or all('only the Generated row' in d for d in diff) else 'cells differ'
        out.append(dict(file=rel, result=res, detail='; '.join(diff) or 'document metadata only'))
        continue
    ta = old.decode('utf-8', 'replace').splitlines()
    tb = new.decode('utf-8', 'replace').splitlines()
    ta2 = [x for x in ta if not x.startswith('Generated: ')]
    if ta2 == tb:
        out.append(dict(file=rel, result='equal without the date line', detail=''))
    elif ta == tb:
        out.append(dict(file=rel, result='equal text, line ends differ', detail=''))
    else:
        n = sum(1 for x, y in zip(ta, tb) if x != y) + abs(len(ta) - len(tb))
        out.append(dict(file=rel, result='differs', detail=f'{n} lines'))
write('stage_outputs_check.csv', out)

# sector solves against the sector reference
ref = {}
for f in (HUB / 'rules_fix2_20261130T212454Z' / 'solve_status.csv', HUB / 'sectors_cr_fix_20261130T212450Z' / 'solve_status.csv',
          HUB / 'sectors_hon_fix_20261130T212507Z' / 'solve_status.csv', HUB / 'sectors_gua_fix_20261130T212506Z' / 'solve_status.csv'):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        ref[(r['model'], r['scenario'])] = r
tol = float(next(r['value'] for r in csv.DictReader(open(P / 'config' / 'execution' / 'solver.csv', encoding='utf-8'))
                 if r['key'] == 'two_solver_objective_rel_tol'))
runs = {(r['model'], r['scenario']): r for r in csv.DictReader(open(P / 'results' / 'results_runs.csv', encoding='utf-8'))
        if r['case'] == ''}
sr = []
for k, r in sorted(ref.items()):
    if k[0] == 'GUA_AFOLU':
        continue
    n = runs.get(k)
    if n is None:
        sr.append(dict(model=k[0], scenario=k[1], reference_status=r['status'], reference_objective=r['objective'],
                       status='', objective='', relative_difference='', result='not in results_runs.csv'))
        continue
    d = abs(float(n['objective']) - float(r['objective'])) / abs(float(r['objective']))
    sr.append(dict(model=k[0], scenario=k[1], reference_status=r['status'], reference_objective=r['objective'],
                   status=n['status'], objective=n['objective'], relative_difference=d,
                   result='equal' if n['status'] == 'OPTIMAL' and d <= tol else 'differs'))
write('sector_runs_check.csv', sr)

# git status of the proof clone
st = subprocess.run(['git', 'status', '--short', '--untracked-files=all'], cwd=P, capture_output=True, text=True).stdout
write('proof_status.csv', [dict(status=ln[:2].strip(), path=ln[3:]) for ln in st.splitlines()])

# seconds per step
secs = []
for ln in (P / 'workspace' / 'proof' / 'steps.jsonl').read_text(encoding='utf-8').splitlines():
    d = json.loads(ln)
    if d.get('done') or d.get('stopped'):
        secs.append(dict(step=d['step'], seconds=d['seconds'], result='done' if d.get('done') else d['stopped'][:200]))
for r in secs:
    print('step', r['step'], r['seconds'], r['result'])
