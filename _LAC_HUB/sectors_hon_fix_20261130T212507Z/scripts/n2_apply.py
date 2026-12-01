"""Step 3 of the fix (rule N2), applied to one model or one part of HON_AFOLU where the solved LTS emits more than
the NDC after 2035 (n2_check.py).

--mode values (step 3.3): every LTS input value of a year after 2035 that lies closer to the BAU value of that year
  than the NDC value does takes the NDC value of that year (|LTS - BAU| < |NDC - BAU|, beyond the 4-decimal
  rounding of the runners). Where such a value belongs to a group of rows that must balance, the whole group takes
  the NDC values of that year. Groups (work/n2_groups.csv of this folder, one row per model, group and key pattern):
  a demand and the activity limits of the technologies that supply it, shares that sum to a whole, a ratio and the
  limit computed from it.
--mode equal (step 3.4): every LTS key of the model or part after 2035 takes the NDC value.
Cost rows are never touched (rule 6). Parts of HON_AFOLU as hon_scale.group_of defines them (agriculture, land).
Writes the LTS rows of the scenario workbook and appends to lts_ndc_cells.csv of this folder (model, part, mode,
workbook, sheet, cell, parameter, key, year, BAU value, NDC value, LTS before, LTS after, reason); stops before saving
if a moved value has no workbook row.
Usage: python -I n2_apply.py <model> <part|all> --mode values|equal [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import fnmatch
import sys

import openpyxl

import hon_lib as L
import hon_scale as SC
import hon_xl

m, part = sys.argv[1], sys.argv[2]
mode = sys.argv[sys.argv.index('--mode') + 1]
DRY = '--dry' in sys.argv
SET_COL = {'t': 'TECHNOLOGY', 'f': 'FUEL', 'e': 'EMISSION'}
TOL = 5e-5   # half a step of the runners' 4-decimal rounding
d = L.mdir(M.ROOT, m)
bau = L.read_folder(d / 'B1_Output_Params' / 'BAU')
ndc = L.read_folder(d / 'B1_Output_Params' / 'NDC')
lts = L.read_folder(d / 'B1_Output_Params' / 'LTS')
UNTIL = 2035


def in_part(k):
    if k[0] in SC.COSTS:
        return False
    if m != 'HON_AFOLU' or part == 'all':
        return True
    return SC.group_of(m, k) == part


def groups():
    """[(group name, [(parameter, key pattern)])] of this model from work/n2_groups.csv."""
    f = M.JOB / 'work' / 'n2_groups.csv'
    out = {}
    if f.exists():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            if r['model'] == m:
                out.setdefault(r['group'], []).append((r['parameter'], r['key_pattern']))
    return out


def group_of_key(k, gs):
    for g, pats in gs.items():
        for p, pat in pats:
            if k[0] == p and fnmatch.fnmatchcase(L.key_text(k), pat):
                return g
    return None


new, why = {}, {}
keys = [k for k in lts if (L.year_of(k) or 0) > UNTIL and in_part(k) and isinstance(lts[k], float)
        and isinstance(ndc.get(k), float)]
if mode == 'equal':
    for k in keys:
        if not L.same(lts[k], ndc[k]):
            new[k], why[k] = ndc[k], 'step 3.4: LTS equal to NDC after 2035 in this model or part'
else:
    gs = groups()
    hit_groups = set()
    for k in keys:
        b = bau.get(k)
        if not isinstance(b, float):
            continue
        if abs(lts[k] - b) < abs(ndc[k] - b) - TOL:
            new[k], why[k] = ndc[k], 'step 3.3: LTS closer to BAU than NDC'
            g = group_of_key(k, gs)
            if g:
                hit_groups.add((g, L.year_of(k)))
    for k in keys:
        g = group_of_key(k, gs)
        if g and (g, L.year_of(k)) in hit_groups and k not in new and not L.same(lts[k], ndc[k]):
            new[k], why[k] = ndc[k], f'step 3.3: group {g} takes the NDC values of the year'
todo = {k: v for k, v in new.items() if not L.same(round(v, 4), lts.get(k))}


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def ident(ws, h, r):
    g = lambda n: ws.cell(r, h[n]).value if n in h else None  # noqa: E731
    out = []
    if 'Tech_Set' in h:
        out.append(('TECHNOLOGY', str(g('Tech_Set'))))
        if g('Emission_Set'):
            out.append(('EMISSION', str(g('Emission_Set'))))
    else:
        si = str(g('Set_Index')).strip()
        if si not in SET_COL:
            return g('Parameter'), None
        out.append((SET_COL[si], str(g('Set'))))
        if 'Set2' in h and g('Set2'):
            out.append((SET_COL[str(g('Set_Index2')).strip()], str(g('Set2'))))
    return g('Parameter'), out


f = d / 'B1_Scenario_Config.xlsx'
wb = openpyxl.load_workbook(f)
wv = openpyxl.load_workbook(f, data_only=True)
by_par = {}
for k, v in todo.items():
    by_par.setdefault(k[0], []).append((k, v))
cells, used = [], set()
for ws in wb.worksheets:
    h = headers(ws)
    if 'Scenario' not in h or 'Parameter' not in h or 'Method' not in h:
        continue
    ycols = {v: c for v, c in h.items() if isinstance(v, int)}
    hit_rows = []
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, h['Scenario']).value != 'LTS' or 'Multiplier' in str(ws.cell(r, h['Method']).value or ''):
            continue
        p, idn = ident(ws, h, r)
        if idn is None or p not in by_par:
            continue
        hits = [(k, v) for k, v in by_par[p] if all(dict(k[1]).get(c) == x for c, x in idn)]
        if hits:
            hit_rows.append((r, p, hits))
    if not hit_rows:
        continue
    for r, p, hits in hit_rows:   # no formula after 2035 in a written LTS row follows other cells
        for y, c in ycols.items():
            cell = ws.cell(r, c)
            if y > UNTIL and isinstance(cell.value, str) and cell.value.startswith('='):
                cell.value = wv[ws.title].cell(r, c).value
    for r, p, hits in hit_rows:
        for k, v in hits:
            y = L.year_of(k)
            if y not in ycols:
                continue
            c = ws.cell(r, ycols[y])
            val = round(v, 4)
            cells.append([m, part, mode, 'B1_Scenario_Config.xlsx', ws.title, c.coordinate, p, L.key_text(k), y,
                          bau.get(k), ndc.get(k), lts.get(k), val, why.get(k, '')])
            c.value = val
            used.add(k)
missing = [k for k in todo if k not in used]
print(m, part, mode, 'values moved', len(todo), 'cells written', len(cells), 'without a workbook row', len(missing))
for k in missing[:15]:
    print('  no row:', k[0], L.key_text(k), L.year_of(k), todo[k], lts.get(k))
for k in list(todo)[:15]:
    print('  ', k[0], L.key_text(k), L.year_of(k), 'BAU', bau.get(k), 'NDC', ndc.get(k), 'LTS', lts.get(k), why[k])
if missing:
    sys.exit(1)
if not DRY:
    hon_xl.save(wb, f)
    p = M.JOB / 'lts_ndc_cells.csv'
    old = [r for r in csv.reader(open(p, encoding='utf-8'))][1:] if p.exists() else []
    L.write_csv(p, ['model', 'part', 'mode', 'workbook', 'sheet', 'cell', 'parameter', 'key', 'year', 'bau_value',
                    'ndc_value', 'lts_before', 'lts_after', 'reason'], old + cells)
