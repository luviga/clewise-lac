"""Step 8.1: compile-only comparison of the job's compiled inputs (A2_Output_Params and B1_Output_Params of the four
Ecuador sector models) with the baseline compile, file by file and key by key (Scenario column dropped).
Each new scenario is compared with the baseline folder it comes from:
  ECU_IPPU, ECU_WASTE  BAU <- BAU, NDC <- NDCcond, LTS <- NDCcond
  ECU_USCUSS           BAU <- BAU, NDC <- NDCCON, LTS <- NDCCON
  ECU_AGR              BAU <- BAU, NDC <- NDC, LTS <- LTS
A difference is explained when it is one of:
  history  a year up to the history end year of NDC or LTS whose new value equals the new BAU value (step 2);
  repair   ECU_AGR EmissionsPenalty (EXT_REGAIR 1 to 0, step 3); a policy row of a history year the base scenario lacks,
           dropped by the compiler (steps 2 and 3);
  cost     a cost cell of cost_cells.csv (step 4), in BAU, NDC or LTS;
  measure  an LTS value after 2035 of a cell of measure_cells.csv (step 6, rule 1a);
  scaled   an LTS value after 2035 written by the scaling (scaling_keys.csv, step 6, rule 1b);
  rule 4   an LTS value of 2025 to 2035 equal to the NDC value (ECU_AGR, lts_ndc_cells.csv, step 6).
Writes compile_diff.csv and compile_diff_unexplained.csv in the job folder (work/ when models are named).
Usage: python -I ecu_compile_diff.py <baseline root> [model ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from pathlib import Path

import ecu_lib as L

BASE = Path(sys.argv[1])
ONLY = sys.argv[2:]
SOURCE = {'ECU_IPPU': {'BAU': 'BAU', 'NDC': 'NDCcond', 'LTS': 'NDCcond'},
          'ECU_WASTE': {'BAU': 'BAU', 'NDC': 'NDCcond', 'LTS': 'NDCcond'},
          'ECU_USCUSS': {'BAU': 'BAU', 'NDC': 'NDCCON', 'LTS': 'NDCCON'},
          'ECU_AGR': {'BAU': 'BAU', 'NDC': 'NDC', 'LTS': 'LTS'}}
NDC_END = 2035


def read_cells(name):
    f = M.JOB / name
    return list(csv.DictReader(open(f, encoding='utf-8'))) if f.exists() else []


costs = {(r['model'], r['parameter'], r['technology'], int(r['year'])) for r in read_cells('cost_cells.csv')}
measures = {(r['model'], r['parameter'], r['set'], int(r['year'])) for r in read_cells('measure_cells.csv')}
scaled = {(r['model'], r['parameter'], r['key'], int(r['year'])) for r in read_cells('scaling_keys.csv')}


def explain(m, scen, key, old, new, bau_new, ndc_new):
    p = key[0]
    d = dict(key[1])
    y = L.year_of(key)
    t = d.get('TECHNOLOGY') or d.get('FUEL') or ''
    if scen in ('NDC', 'LTS') and y is not None and y <= L.HISTORY_END:
        if new is None and bau_new is None:
            return 'repair: policy row of a history year that BAU lacks, dropped by the compiler'
        if new is not None and bau_new is not None and L.same(new, bau_new):
            return 'history: value equals BAU (step 2)'
        if bau_new is None and new is not None and not isinstance(new, list) and new == 0:
            return 'history: declared default 0, what BAU holds without the row (step 2)'
    if m == 'ECU_AGR' and p == 'EmissionsPenalty':
        return 'repair: EXT_REGAIR penalty 1 to 0 (step 3)'
    if p in ('CapitalCost', 'FixedCost', 'VariableCost') and y is not None and (m, p, t, y) in costs:
        return 'cost: rule 6 (step 4)'
    if scen == 'LTS' and y is not None and L.HISTORY_END < y <= NDC_END and new is not None \
            and ndc_new.get(key) is not None and L.same(new, ndc_new.get(key)):
        return 'rule 4: LTS equals NDC through 2035 (step 6)'
    if scen == 'LTS' and y is not None and y > NDC_END:
        if (m, p, L.key_text(key), y) in scaled:
            return 'scaled: LTS scaling (step 6, rule 1b)'
        for s in (d.get('FUEL'), d.get('TECHNOLOGY')):
            if (m, p, s, y) in measures:
                return 'measure: PLANMICC measure loaded (step 6, rule 1a)'
    return ''


rows, unexplained = [], []
for m in L.MODELS:
    if ONLY and m not in ONLY:
        continue
    for kind in ('A2_Output_Params', 'B1_Output_Params'):
        bau_new = L.read_folder(M.ROOT / 'Ecuador' / m / kind / 'BAU')
        ndc_new = L.read_folder(M.ROOT / 'Ecuador' / m / kind / 'NDC')
        for scen, src in SOURCE[m].items():
            old = L.read_folder(BASE / 'Ecuador' / m / kind / src)
            new = bau_new if scen == 'BAU' else L.read_folder(M.ROOT / 'Ecuador' / m / kind / scen)
            for key, a, b in L.diff(old, new):
                why = explain(m, scen, key, a, b, bau_new.get(key), ndc_new)
                row = [m, kind, scen, src, key[0], L.key_text(key), L.year_of(key), a, b, why]
                rows.append(row)
                if not why:
                    unexplained.append(row)
        print(m, kind, 'differences', sum(1 for r in rows if r[0] == m and r[1] == kind),
              'unexplained', sum(1 for r in unexplained if r[0] == m and r[1] == kind), flush=True)
HEAD = ['model', 'folder', 'scenario', 'baseline_folder', 'parameter', 'key', 'year', 'baseline_value', 'new_value',
        'explanation']
suffix = '' if not ONLY else '_' + '_'.join(ONLY)
outdir = M.JOB if not ONLY else M.JOB / 'work'
for name, data in (('compile_diff', rows), ('compile_diff_unexplained', unexplained)):
    with open(outdir / f'{name}{suffix}.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(HEAD)
        w.writerows(data)
print(len(rows), 'differences,', len(unexplained), 'unexplained')
