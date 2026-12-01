"""Step 7.3: the three registers of _LAC_HUB/rules_fix_20261130T070102Z regenerated so they describe the final state.

value_register.csv: the rows of the register at the head, less the rows of scaled values (the cells of RD_IPPU and
  RD_WASTE that #28 wrote through the scaling scripts, and the rows of the tables sector_scaling_dr.csv and
  sector_scaling_ecu.csv, which are deleted); plus one row per workbook cell of the nine sector models that differs
  between main and the working workbook (before = main, after = now), with the step behind it (the exact Dominican
  measures of #28, the return of every factor to 1, the step 5.5 balance fix, step 6). Rows whose before and after
  are equal within the 4-decimal rounding of the runners are left out.
scenario_difference_register.csv: the rows at the head, plus one row per group of inputs (model, parameter, scenario,
  technology, fuel, emission, history or policy years) that differs between BAU and a policy scenario in the final
  compiled files (the _0 files of the sector models and JAM_TRANSPORT, the _0 and FINAL files of the energy models)
  and holds a key this job changed (compile_diff.csv) or that no register covers yet, with the measure behind it.
published_values_loaded.csv: unchanged rows (no row of a cap or of a scaled value is in it); written again as is.
No cap row is in any of them. Usage: python -I registers2.py <final data root> <main ref>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import io
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402
from gates.standard import load_difference_register  # noqa: E402

data, ref = Path(sys.argv[1]), sys.argv[2]
RF = M.ROOT / '_LAC_HUB' / 'rules_fix_20261130T070102Z'
S = M.JOB / 'scripts'
thr = GC.thresholds(M.ROOT)
nolim = thr['no_limit_at_or_above']
last = int(float(LT.controller('history_end_year')))
SECTORS = {'RD_AFOLU': 'DominicanRepublic/RD_AFOLU', 'RD_IPPU': 'DominicanRepublic/RD_IPPU',
           'RD_WASTE': 'DominicanRepublic/RD_WASTE', 'ECU_AGR': 'Ecuador/ECU_AGR', 'ECU_IPPU': 'Ecuador/ECU_IPPU',
           'ECU_USCUSS': 'Ecuador/ECU_USCUSS', 'ECU_WASTE': 'Ecuador/ECU_WASTE', 'JAM_AFOLU': 'Jamaica/JAM_AFOLU',
           'JAM_WASTE': 'Jamaica/JAM_WASTE'}
SRC = {'Dominican': 'DR-01', 'Ecuador': 'ECU-03', 'Jamaica': 'JAM-01'}


def head_rows(name):
    blob = subprocess.run(['git', 'show', f'HEAD:_LAC_HUB/rules_fix_20261130T070102Z/{name}'], cwd=M.ROOT,
                          capture_output=True).stdout.decode('utf-8')
    rd = csv.DictReader(io.StringIO(blob))
    return rd.fieldnames, list(rd)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------------------------------- value register
fields, rows = head_rows('value_register.csv')
keep = [r for r in rows if r['model'] not in (SECTORS['RD_IPPU'], SECTORS['RD_WASTE'])
        and not (r['model'] == 'inputs' and 'sector_scaling' in r['file'])]
why = {}
for f, col in ((M.JOB / 'unscaled_cells.csv', 'rule'), (M.JOB / 'lts_ndc_sector_cells.csv', 'rule')):
    if f.exists():
        step = '6 LTS not above NDC after 2035 (rule N2)' if 'lts_ndc' in f.name else '5 every factor back to 1 (rule N1)'
        for r in csv.DictReader(open(f, encoding='utf-8')):
            why[(r['model'], r['sheet'], r['cell'])] = (step, r[col])
new = []
for m, path in SECTORS.items():
    tmpd = M.GATES_TMP / 'reg2'
    tmpd.mkdir(exist_ok=True)
    blob = subprocess.run(['git', 'show', f'{ref}:{path}/B1_Scenario_Config.xlsx'], cwd=M.ROOT,
                          capture_output=True).stdout
    (tmpd / f'{m}_main.xlsx').write_bytes(blob)
    for tag, src in (('main', tmpd / f'{m}_main.xlsx'), ('now', M.ROOT / path / 'B1_Scenario_Config.xlsx')):
        subprocess.run([sys.executable, '-I', str(S / 'wb_snapshot.py'), 'snapshot', str(src), str(tmpd / f'{m}_{tag}.csv')],
                       check=True, capture_output=True)
    subprocess.run([sys.executable, '-I', str(S / 'wb_snapshot.py'), 'diff', str(tmpd / f'{m}_main.csv'),
                    str(tmpd / f'{m}_now.csv'), str(tmpd / f'{m}_diff.csv'), m], check=True, capture_output=True)
    src_id = next(v for k, v in SRC.items() if path.startswith(k))
    for r in csv.DictReader(open(tmpd / f'{m}_diff.csv', encoding='utf-8')):
        b, a = num(r['before']), num(r['after'])
        if a is None or (b is not None and round(a, 4) == round(b, 4)):
            continue
        step, rule = why.get((m, r['sheet'], r['cell']), ('5 Dominican sector measures (D7)',
                                                         'exact measures of DR-SM-01 and DR-SM-02 (rd_measures.py)'))
        tech = '|'.join(x for x in (r['scenario'], r['set'].strip(), r['set2'].strip()) if x)
        new.append(dict(model=path, file='B1_Scenario_Config.xlsx', sheet=r['sheet'], tech=tech,
                        parameter=r['parameter'], year=r['year'], before=r['before'], after=r['after'], unit='',
                        source_id=src_id if 'D7' in step else '', page='',
                        derivation=f'{rule} (cell {r["cell"]}; LAC_RULES_FIX2)', assumption_sentence='',
                        range_low='', range_high='', step=step))
with open(RF / 'value_register.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
    w.writeheader()
    w.writerows(keep + new)
print('value_register:', len(rows), 'at the head,', len(rows) - len(keep), 'removed,', len(new), 'added')

# ------------------------------------------------------------------------- scenario difference register
fields, srows = head_rows('scenario_difference_register.csv')
reg, _ = load_difference_register(M.ROOT, thr)
changed = defaultdict(set)
for r in csv.DictReader(open(M.JOB / 'compile_diff.csv', encoding='utf-8')):
    changed[(r['model'], r['file'], r['parameter'])].add(r['key'])
STEP_TEXT = {
    'step 1': 'LTS Tech_Adoption rows compiled with the restriction type of the NDC row of the same class through 2035 '
              'and their own type after it (rule N4)',
    'step 2': 'power plant limits of the controller after 2035 in every scenario; no energy emission cap (rule N3)',
    'step 5': "the model's own measures with no factor (rule N1); LTS after 2035 on the NDC pace of 2030 to 2035, "
              'balance-linked rows equal to NDC where the separate lines no longer balance',
    'step 6': 'LTS values after 2035 that lay closer to BAU than NDC take the NDC value (rule N2)'}
steps = {}
for r in csv.DictReader(open(M.JOB / 'compile_diff.csv', encoding='utf-8')):
    steps[(r['model'], r['file'], r['parameter'], r['key'])] = r['step']
models = {m['model']: m for m in GC.models(M.ROOT)}
finals = GC.final_folder(M.ROOT)
base = LT.scenario('base')
add = []
for name, m in models.items():
    if name not in list(SECTORS) + ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY',
                                    'JAM_TRANSPORT']:
        continue
    dims = gmpl.model_dims(str(M.ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    folders = [lambda s: f'{s}_0'] + ([lambda s: finals.get(s)] if m['stage3'] == 'yes' else [])
    for fold in folders:
        fb = fold(base)
        db = gmpl.read_data(str(data / m['path'] / 'Executables' / fb / f'{fb}.txt'), dims)
        for sc in m['scenarios'].split('|'):
            if sc == base:
                continue
            fs = fold(sc)
            ds = gmpl.read_data(str(data / m['path'] / 'Executables' / fs / f'{fs}.txt'), dims)
            for par, sets in dims.items():
                pb, ps = db.params.get(par), ds.params.get(par)
                if pb is None and ps is None:
                    continue
                yi = sets.index('YEAR') if 'YEAR' in sets else None
                grp = defaultdict(list)
                for k in set(pb.values if pb else {}) | set(ps.values if ps else {}):
                    a = pb.get(k, 0.0) if pb else 0.0
                    b = ps.get(k, 0.0) if ps else 0.0
                    if a >= nolim and b >= nolim:
                        continue
                    if abs(a - b) > thr['rel_tol'] * max(abs(a), abs(b)) + thr['abs_tol']:
                        y = int(k[yi]) if yi is not None else None
                        gk = (k[:yi] + k[yi + 1:] if yi is not None else k, 'history' if y and y <= last else 'policy')
                        grp[gk].append((y, a, b, k))
                for (gk, yg), items in grp.items():
                    items.sort(key=lambda i: i[0] or 0)
                    k0 = items[0][3]
                    named = dict(zip(sets, k0))
                    t, f, e = named.get('TECHNOLOGY', ''), named.get('FUEL', ''), named.get('EMISSION', '')
                    spans = reg.get((m['path'], par, sc, t, f, e), [])
                    covered = all(any(lo <= (i[0] or 0) <= hi or not i[0] for lo, hi in spans) for i in items)
                    keys = changed.get((name, fs, par), set())
                    touched = [i for i in items if '|'.join(i[3]) in keys]
                    if covered and not touched:
                        continue
                    st = sorted({steps.get((name, fs, par, '|'.join(i[3])), '') for i in touched} - {''})
                    measure = '; '.join(STEP_TEXT[s] for s in st) if st else \
                        "the model's own measure of this scenario (no factor), covered here since 30 November 2026"
                    ex = items[-1]
                    add.append(dict(model=m['path'], parameter=par, scenario=sc, technology=t, fuel=f, emission=e,
                                    year_group=yg, cells=len(items), first_year=items[0][0] or '',
                                    last_year=items[-1][0] or '', example_year=ex[0] or '', bau_value=round(ex[1], 6),
                                    policy_value=round(ex[2], 6), policy_measure=measure,
                                    source='LAC_RULES_FIX2 rules of 30 November 2026'))
uniq = {}
for r in add:
    uniq[(r['model'], r['parameter'], r['scenario'], r['technology'], r['fuel'], r['emission'], r['year_group'])] = r
with open(RF / 'scenario_difference_register.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
    w.writeheader()
    w.writerows(srows + list(uniq.values()))
print('scenario_difference_register:', len(srows), 'at the head,', len(uniq), 'added')

# ------------------------------------------------------------------------------------- published values
fields, prow = head_rows('published_values_loaded.csv')
bad = [r for r in prow if 'emission_reduction' in str(r) or 'sector_scaling' in str(r)]
with open(RF / 'published_values_loaded.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
    w.writeheader()
    w.writerows([r for r in prow if r not in bad])
print('published_values_loaded:', len(prow), 'rows,', len(bad), 'cap or scaling rows removed')
