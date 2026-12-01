"""Step 6, LTS after 2035, written into the LTS rows of the scenario workbook (years 2036 to 2050).

Rule 4b (HON_IPPU, HON_WASTE: no long-term scenario of their own): for every compiled key whose NDC value differs from
BAU in 2030 or 2035 (cost rows excluded, rule 6), the NDC minus BAU difference d continues on the straight line of
its 2030 to 2035 change:  LTS(y) = BAU(y) + d(2035) + (y - 2035) x (d(2035) - d(2030)) / 5,  bounded as the
scaling is (no negative activity, demand or ratio; no emission factor changing sign). A key whose NDC differs from BAU
only after 2035 keeps its NDC value. Mass balances are rebuilt from their parents:
  HON_IPPU   RAW_MAT_CEM input = 1 - clinker input; the cap of traditional clinker = clinker factor (4 decimals) x
             cement production, rounded up to 4 decimals.
  HON_WASTE  NO_CONTR_OD = BLEND_NO_DCOLL - LANDFILL when a bound stops one of them.
Rule 4a (HON_AFOLU, its own National Decarbonization Plan scenario NDP): for every key whose NDP value of 2050
differs from the NDC value of 2050 in the agriculture and land parts (cost rows excluded), LTS runs on a straight line from the NDC value of 2035 to
the NDP value of 2050; other keys keep the NDC value. NDP values are read from the baseline compile
(B1_Output_Params/NDP of the baseline snapshot; the history rule does not touch years after 2024).
Fix of 30 November 2026 (rule N1, no factor): the rules above run on the compiled NDC of the model's own measures
(no factor and no factor ramp). Every LTS key after 2035 that the rules move, or that the original job's LTS line
moved (keys of the original lts_cells.csv), takes its rule value or, where no rule moves it, the NDC value; a key is
written where that value differs from the compiled LTS value now.
Writes lts_cells.csv rows of this folder (model, workbook, sheet, cell, parameter, key, year, BAU value, NDC value,
LTS value before, new value, rule) and stops before saving if a moved value has no workbook row.
Usage: python -I step6_lts_fix.py <model> [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import math
import sys
from pathlib import Path

import openpyxl

import hon_lib as L
import hon_scale as SC
import hon_xl

m = sys.argv[1]
DRY = '--dry' in sys.argv
SET_COL = {'t': 'TECHNOLOGY', 'f': 'FUEL', 'e': 'EMISSION'}
d = L.mdir(M.ROOT, m)
bau = L.read_folder(d / 'B1_Output_Params' / 'BAU')
ndc = L.read_folder(d / 'B1_Output_Params' / 'NDC')
lts = L.read_folder(d / 'B1_Output_Params' / 'LTS')
OLD_LTS = M.JOB.parent / 'sectors_hon_20261130T070115Z' / 'lts_cells.csv'
YEARS = range(2036, 2051)


def kyear(k, y):
    return (k[0], tuple((c, str(y) if c == 'YEAR' else v) for c, v in k[1]))


def bounded(p, b, n, v):
    if p in SC.NONNEG and v < 0:
        return 0.0
    if p in SC.SHARES:
        return min(max(v, 0.0), 1.0)
    if p == 'EmissionActivityRatio' and n * b >= 0 and v * (n if n != 0 else b) < 0:
        return 0.0
    return v


new, rule = {}, {}
if m in ('HON_IPPU', 'HON_WASTE'):
    for k, n35 in ndc.items():
        if L.year_of(k) != 2035 or k[0] in SC.COSTS or not isinstance(n35, float):
            continue
        k30 = kyear(k, 2030)
        b35, b30, n30 = bau.get(k), bau.get(k30), ndc.get(k30)
        if not all(isinstance(x, float) for x in (b35, b30, n30)):
            continue
        if SC.nolim(b35) or SC.nolim(n35):
            continue
        d35, d30 = n35 - b35, n30 - b30
        if L.same(n35, b35) and L.same(n30, b30):
            continue
        for y in YEARS:
            ky = kyear(k, y)
            b = bau.get(ky)
            if not isinstance(b, float):
                continue
            v = bounded(k[0], b, ndc.get(ky, b), b + d35 + (y - 2035) * (d35 - d30) / 5.0)
            new[ky], rule[ky] = v, 'rule 4b: NDC minus BAU continues at its 2030 to 2035 pace'
    if m == 'HON_IPPU':
        for y in YEARS:
            kc = ('InputActivityRatio', (('REGION', 'HON'), ('TECHNOLOGY', 'PROD_CEM'), ('FUEL', 'CLK_PROD'),
                                         ('MODE_OF_OPERATION', '1'), ('YEAR', str(y))))
            kr = ('InputActivityRatio', (('REGION', 'HON'), ('TECHNOLOGY', 'PROD_CEM'), ('FUEL', 'RAW_MAT_CEM'),
                                         ('MODE_OF_OPERATION', '1'), ('YEAR', str(y))))
            kcap = ('TotalTechnologyAnnualActivityUpperLimit', (('REGION', 'HON'), ('TECHNOLOGY', 'PROD_CLK_TRAD'),
                                                                ('YEAR', str(y))))
            kcem = ('TotalTechnologyAnnualActivityUpperLimit', (('REGION', 'HON'), ('TECHNOLOGY', 'PROD_CEM'),
                                                                ('YEAR', str(y))))
            assert kc in new and kc in ndc, ('clinker key', y)
            new[kr], rule[kr] = 1 - round(new[kc], 4), 'mass balance: 1 minus the clinker input'
            new[kcap] = math.ceil(round(new[kc], 4) * ndc[kcem] * 1e4) / 1e4
            rule[kcap] = 'clinker factor (4 decimals) x cement production, rounded up'
    if m == 'HON_WASTE':
        LL = 'TotalTechnologyAnnualActivityLowerLimit'
        for y in YEARS:
            kk = {t: (LL, (('REGION', 'HON'), ('TECHNOLOGY', t), ('YEAR', str(y))))
                  for t in ('LANDFILL', 'NO_CONTR_OD', 'BLEND_NO_DCOLL')}
            if all(x in new for x in kk.values()):
                tot = new[kk['BLEND_NO_DCOLL']]
                lf = min(new[kk['LANDFILL']], tot)
                if not L.same(lf + new[kk['NO_CONTR_OD']], tot, rel=1e-6):
                    new[kk['LANDFILL']], new[kk['NO_CONTR_OD']] = lf, tot - lf
                    rule[kk['NO_CONTR_OD']] = 'mass balance: collected mixed waste minus LANDFILL'
else:
    ndp = L.read_folder(L.mdir(Path(M._cfg['base']), m) / 'B1_Output_Params' / 'NDP')
    for k, p50 in ndp.items():
        if L.year_of(k) != 2050 or k[0] in SC.COSTS or not isinstance(p50, float):
            continue
        if SC.group_of(m, k) not in ('agriculture', 'land'):
            continue   # energy and transport rows (curves and milestones, no yearly cells) keep the NDC values
        n50 = ndc.get(k)
        if isinstance(n50, float) and L.same(n50, p50):
            continue
        n35 = ndc.get(kyear(k, 2035))
        if not isinstance(n35, float):
            continue
        for y in YEARS:
            ky = kyear(k, y)
            new[ky] = n35 + (p50 - n35) * (y - 2035) / 15.0
            rule[ky] = 'rule 4a: straight line from the NDC value of 2035 to the NDP value of 2050'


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


# keys the original job's LTS line moved and no rule moves now take the NDC value
by_text = {(k[0], L.key_text(k), L.year_of(k)): k for k in ndc}
for r in csv.DictReader(open(OLD_LTS, encoding='utf-8')):
    if r['model'] != m:
        continue
    k = by_text.get((r['parameter'], r['key'], int(r['year'])))
    if k is not None and k not in new:
        new[k], rule[k] = ndc[k], 'NDC value: no LTS rule moves this key now'
todo = {k: v for k, v in new.items() if not L.same(round(v, 4), lts.get(k))}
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
    for r in range(2, ws.max_row + 1):   # no formula after 2035 in an LTS row follows other cells
        if ws.cell(r, h['Scenario']).value != 'LTS':
            continue
        for y, c in ycols.items():
            cell = ws.cell(r, c)
            if y > 2035 and isinstance(cell.value, str) and cell.value.startswith('='):
                cell.value = wv[ws.title].cell(r, c).value
    for r, p, hits in hit_rows:
        for k, v in hits:
            y = L.year_of(k)
            if y not in ycols:
                continue
            c = ws.cell(r, ycols[y])
            val = round(v, 4)
            cells.append([m, 'B1_Scenario_Config.xlsx', ws.title, c.coordinate, p, L.key_text(k), y, bau.get(k),
                          ndc.get(k), lts.get(k), val, rule.get(k, '')])
            c.value = val
            used.add(k)
missing = [k for k in todo if k not in used]
print(m, 'values moved', len(todo), 'cells written', len(cells), 'without a workbook row', len(missing))
for k in missing[:15]:
    print('  no row:', k[0], L.key_text(k), L.year_of(k), todo[k], ndc.get(k))
if missing and '--allow-missing' not in sys.argv:
    sys.exit(1)
if not DRY:
    hon_xl.save(wb, f)
    p = M.JOB / 'lts_cells.csv'
    old = [r for r in csv.reader(open(p, encoding='utf-8'))][1:] if p.exists() else []
    L.write_csv(p, ['model', 'workbook', 'sheet', 'cell', 'parameter', 'key', 'year', 'bau_value', 'ndc_value',
                    'lts_value_before', 'new_value', 'rule'], [r for r in old if r[0] != m] + cells)
