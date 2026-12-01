"""Step 4, rule 6 (the same cost in every scenario), for one Costa Rica sector model, from its compiled tables.

For CapitalCost, VariableCost and FixedCost, every key where a policy scenario (NDC, LTS) differs from BAU:
  case A, BAU 0 and policy non-zero: BAU takes the policy value. The policy row of B1_Scenario_Config.xlsx that
          writes it (Scenario NDC, same parameter and technology) is copied as a BAU row (a BAU row of the same
          parameter and technology, if one exists, takes the policy row's cells instead).
  case B, both non-zero and different: the BAU value is kept in both. The NDC and LTS rows that write the policy
          value are removed, so the policy scenarios read the BAU value of the compiled base tables.
Rows are matched on the columns Scenario, Parameter and Set or Tech_Set. Formula references are remapped when
rows move (a formula only refers to rows of its own scenario). Writes through ao_safe_save under the Excel lock.
Appends one row per cell to cost_cells.csv (model, workbook, sheet, cell, technology, parameter, year, BAU before,
policy value, BAU after, case).
Usage: python -I cr_costs.py <model> [--dry]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_lib as L  # noqa: E402
import cr_wb  # noqa: E402
import copy
import csv
import re
import sys
from openpyxl.utils import get_column_letter

name = sys.argv[1]
dry = '--dry' in sys.argv
mdir = M.ROOT / M.MODELS[name][0]
wbpath = mdir / 'B1_Scenario_Config.xlsx'
COSTS = ('CapitalCost', 'VariableCost', 'FixedCost')
REF = re.compile(r"(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\d(])")

# compiled differences
cases = {}                      # (param, tech) -> {year: (bau, pol, case)}
for par in COSTS:
    fb = mdir / 'B1_Output_Params' / 'BAU' / f'{par}.csv'
    fn_ = mdir / 'B1_Output_Params' / 'NDC' / f'{par}.csv'
    if not fb.exists() or not fn_.exists():
        continue
    kb, kn = L.keyed(fb), L.keyed(fn_)
    for k in set(kb) | set(kn):
        b, p = L.num(kb.get(k)) or 0.0, L.num(kn.get(k)) or 0.0
        if L.same(b, p):
            continue
        case = 'A' if b == 0 and p != 0 else ('B' if b != 0 and p != 0 else 'C')
        cases.setdefault((par, L.kget(k, 'TECHNOLOGY')), {})[L.year_of(k)] = (b, p, case)
print({k: sorted({c for _, _, c in v.values()}) for k, v in cases.items()})


def remap(formula, mapping):
    return REF.sub(lambda m: f'{m.group(1)}{m.group(2)}{m.group(3)}{mapping[int(m.group(4))]}', formula)


log = []


def fn(wb):
    for ws in wb.worksheets:
        h = [c.value for c in ws[1]]
        if 'Scenario' not in h or 'Parameter' not in h or ws.title.endswith('_old'):  # IPPU_old: a sheet no runner reads
            continue
        si, pi = h.index('Scenario'), h.index('Parameter')
        ti = h.index('Set') if 'Set' in h else (h.index('Tech_Set') if 'Tech_Set' in h else None)
        if ti is None:
            continue
        ycol = {int(v): i for i, v in enumerate(h) if isinstance(v, (int, float)) or (isinstance(v, str) and v.isdigit())}
        rows = [r for r in range(2, ws.max_row + 1) if ws.cell(r, si + 1).value is not None]
        drop, add = set(), []
        for r in rows:
            sc, par, tech = (ws.cell(r, si + 1).value, ws.cell(r, pi + 1).value, ws.cell(r, ti + 1).value)
            if sc != 'NDC' or (par, tech) not in cases:
                continue
            cs = {c for _, _, c in cases[(par, tech)].values()}
            if cs == {'A'}:
                brow = [q for q in rows if ws.cell(q, si + 1).value == 'BAU' and ws.cell(q, pi + 1).value == par
                        and ws.cell(q, ti + 1).value == tech]
                add.append((r, brow[0] if brow else None))
            elif cs <= {'B'}:
                lts = [q for q in rows if ws.cell(q, si + 1).value == 'LTS' and ws.cell(q, pi + 1).value == par
                       and ws.cell(q, ti + 1).value == tech]
                drop |= {r, *lts}
            else:
                raise SystemExit(f'mixed cases for {par} {tech}: {cs}')
            for y, (b, p, c) in sorted(cases[(par, tech)].items()):
                col = ycol.get(y)
                log.append([name, wbpath.name, ws.title, f'{get_column_letter(col + 1)}{r}' if col is not None else '',
                            tech, par, y, b, p, p if c == 'A' else b, c])
        if not drop and not add:
            continue
        maxc = ws.max_column
        snap = {r: [(ws.cell(r, c).value, copy.copy(ws.cell(r, c)._style)) for c in range(1, maxc + 1)] for r in rows}
        for r, brow in add:
            if brow is not None:
                for c in range(1, maxc + 1):
                    if c - 1 in ycol.values():
                        ws.cell(brow, c).value = ws.cell(r, c).value
        keep = [r for r in rows if r not in drop]
        mapping = {r: i + 2 for i, r in enumerate(keep)}
        new_add = [(r, len(keep) + 2 + i) for i, (r, brow) in enumerate([a for a in add if a[1] is None])]
        for r in range(2, ws.max_row + 1):
            for c in range(1, maxc + 1):
                ws.cell(r, c).value = None
        for r in keep:
            for c, (v, st) in enumerate(snap[r], start=1):
                if isinstance(v, str) and v.startswith('='):
                    v = remap(v, mapping)
                ws.cell(mapping[r], c).value = v
                ws.cell(mapping[r], c)._style = st
        for r, tr in new_add:
            for c, (v, st) in enumerate(snap[r], start=1):
                if isinstance(v, str) and v.startswith('='):
                    raise SystemExit(f'formula in cost row {ws.title}!{r}')
                ws.cell(tr, c).value = v
                ws.cell(tr, c)._style = st
            ws.cell(tr, si + 1).value = 'BAU'
        print(ws.title, 'rows removed', len(drop), 'BAU rows added', len(new_add),
              'BAU rows updated', len([a for a in add if a[1] is not None]))


if dry:
    from openpyxl import load_workbook
    fn(load_workbook(wbpath))
else:
    cr_wb.edit_values(wbpath, fn)
out = M.JOB / 'cost_cells.csv'
new = not out.exists()
with open(out, 'a', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    if new:
        w.writerow(['model', 'workbook', 'sheet', 'cell', 'technology', 'parameter', 'year', 'BAU_before',
                    'policy_value', 'BAU_after', 'case'])
    if not dry:
        w.writerows(log)
print(len(log), 'cells')
