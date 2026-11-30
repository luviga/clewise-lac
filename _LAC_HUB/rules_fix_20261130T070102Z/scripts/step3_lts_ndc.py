"""Step 3 (D1): LTS equals NDC through 2035 in the Tech_Adoption and Mode_Shift rows of the five models whose LTS
differs from NDC before 2036, then a straight line from the NDC 2035 value to the model's own LTS 2050 value.

Tech_Adoption, for every LTS row of a class with an NDC row (Linear rows), when the yearly class shares of the two
scenarios differ in a year up to 2035 or the rows differ in their restriction or start columns:
  - the start and type columns (Logistic, Linear, R2021, R2050, L, C, M, y_ini), Restriction_Type and v_2030 take the
    NDC cells;
  - v_2035 takes the NDC class share of 2035 exactly as the NDC rule computes it (ta_dump.py of the unchanged
    runner), so the LTS path through 2035 is the NDC path;
  - v_2050 takes the model's own LTS share of 2050 (ta_dump.py), or the published long-term value of step 4
    (D2, --published file: model, class, value);
  - v_2040, where the model has the column, takes the straight line between them: v_2035 + (v_2050 - v_2035) x 5 / 15.
  Models without a v_2035 column get one (every row 'interp', the value the runner used before for that year).
Mode_Shift: an LTS logistic row whose L or C differs from NDC takes the NDC cells (the logistic rule has no
straight-line form after 2035; see GAPS).
Every edit goes through wb_edit.Book (Excel lock, ao_safe_save, value_register.csv); lts_ndc_cells.csv lists each cell.
Usage: py -I step3_lts_ndc.py <dump folder> [--published <csv>] [--dry-run] [model ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import sys
from pathlib import Path

from wb_edit import Book

args = [a for a in sys.argv[1:]]
dry = '--dry-run' in args
pub_f = args[args.index('--published') + 1] if '--published' in args else None
rest = [a for a in args if not a.startswith('--') and a != pub_f]
dump_dir = Path(rest[0])
only = rest[1:]
MODELS = {'CR_ENERGY': ('CostaRica/CR_ENERGY/t1_confection', False),
          'RD_ENERGY': ('DominicanRepublic/RD_ENERGY', True),
          'GUA_ENERGY': ('Guatemala/GUA_ENERGY', True),
          'HON_ENERGY': ('Honduras/HON_ENERGY', True),
          'JAM_TRANSPORT': ('Jamaica/JAM_TRANSPORT', True)}
UNTIL, LAST = 2035, 2050
STEP = '3 LTS equals NDC through 2035 (D1)'
UNIT = 'share of the class output, compiled to activity and capacity limits'
COPY = ['Logistic', 'Linear', 'R2021', 'R2050', 'L', 'C', 'M', 'y_ini', 'Restriction_Type', 'v_2030']
OUT = M.JOB / 'lts_ndc_cells.csv'
published = {}
if pub_f:
    for r in csv.DictReader(open(pub_f, encoding='utf-8')):
        published[(r['model'], r['class'])] = r
cells = []


def load_dump(name):
    d = {}
    for ln in open(dump_dir / f'{name}.jsonl', encoding='utf-8'):
        r = json.loads(ln)
        d[(r['scenario'], r['set'])] = dict(zip(r['years'], r['shift']))
    return d


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-12 * max(1.0, abs(a), abs(b))
    return str(a).strip() == str(b).strip()


def reg(sentence, derivation, src='', page=''):
    return dict(unit=UNIT, step=STEP, source_id=src, page=page, derivation=derivation, assumption_sentence=sentence)


for name, (path, add35) in MODELS.items():
    if only and name not in only:
        continue
    dump = load_dump(name)
    bk = Book(path, 'B1_Scenario_Config.xlsx')
    ws = bk.wb['Tech_Adoption']
    h = bk._hdr(ws)
    if 'v_2035' not in h:
        if not add35:
            raise SystemExit(f'{name}: no v_2035 column')
        bk.add_column('Tech_Adoption', 'v_2035', 'interp',
                      reg('', 'milestone column of 2035 read by the runner from adoption_milestone_years and '
                              'adoption_milestone_column of the configuration; interp: the year is interpolated as '
                              'before the column existed'))
        h = bk._hdr(ws)
    rows = {}
    for r in range(2, ws.max_row + 1):
        sc, ts = ws.cell(r, h['Scenario']).value, ws.cell(r, h['Tech_Set']).value
        if sc in ('NDC', 'LTS') and ts and (sc, str(ts)) not in rows:
            rows[(sc, str(ts))] = r
    n_rows = 0
    for (sc, ts), rl in sorted(rows.items(), key=lambda x: x[1]):
        if sc != 'LTS' or ('NDC', ts) not in rows:
            continue
        rn = rows[('NDC', ts)]
        if str(ws.cell(rn, h['Linear']).value).strip() != 'YES':
            continue
        sn, sl = dump.get(('NDC', ts)), dump.get(('LTS', ts))
        if sn is None or sl is None:
            print(f'{name} {ts}: no dumped path ({"NDC" if sn is None else "LTS"}); left as it is', flush=True)
            continue
        path_differs = any(abs(sn[y] - sl[y]) > 1e-12 for y in sn if y <= UNTIL and y in sl)
        cols_differ = any(not same(ws.cell(rl, h[c]).value, ws.cell(rn, h[c]).value) for c in COPY if c in h)
        pub = published.get((name, ts))
        if not path_differs and not cols_differ and pub is None:
            continue
        n_rows += 1
        v35 = sn[UNTIL]
        v50 = float(pub['value']) if pub else sl[LAST]
        target = {c: ws.cell(rn, h[c]).value for c in COPY if c in h}
        target['v_2035'] = v35
        target['v_2050'] = v50
        if 'v_2040' in h:
            target['v_2040'] = v35 + (v50 - v35) * (2040 - UNTIL) / (LAST - UNTIL)
        if pub:
            if pub.get('restriction'):
                target['Restriction_Type'] = pub['restriction']
            sent = pub['assumption_sentence']
            der = pub['derivation']
            src, page = pub['source_id'], pub['page']
        else:
            sent = ''
            der = (f'LTS equals NDC through 2035: start, restriction and 2030 cells from the NDC row, 2035 the NDC '
                   f'class share of 2035 ({v35:.6g}); after 2035 a straight line to the LTS share of 2050 the row '
                   f'gave before ({v50:.6g})')
            src = page = ''
        for c, v in target.items():
            before = ws.cell(rl, h[c]).value
            if same(before, v) and type(before) is type(v):
                continue
            bk.set('Tech_Adoption', {'Scenario': 'LTS', 'Tech_Set': ts}, c, before, v, reg(sent, der, src, page))
            cells.append(dict(model=name, sheet='Tech_Adoption', row=rl, column=c, tech=ts, before=before, after=v))
    # Mode_Shift: logistic rows of LTS take the NDC cells
    if 'Mode_Shift' in bk.wb.sheetnames:
        ms = bk.wb['Mode_Shift']
        hm = bk._hdr(ms)
        mrows = {}
        for r in range(2, ms.max_row + 1):
            sc, ts = ms.cell(r, hm['Scenario']).value, ms.cell(r, hm['Tech_Set']).value
            if sc in ('NDC', 'LTS') and ts and (sc, str(ts)) not in mrows:
                mrows[(sc, str(ts))] = r
        for (sc, ts), rl in sorted(mrows.items(), key=lambda x: x[1]):
            if sc != 'LTS' or ('NDC', ts) not in mrows:
                continue
            rn = mrows[('NDC', ts)]
            for c in [c for c in hm if c not in ('Scenario',)]:
                a, b = ms.cell(rl, hm[c]).value, ms.cell(rn, hm[c]).value
                if same(a, b):
                    continue
                bk.set('Mode_Shift', {'Scenario': 'LTS', 'Tech_Set': ts}, c, a, b,
                       reg('', 'LTS equals NDC through 2035: the logistic mode shift row of LTS takes the NDC '
                               'parameters (the logistic rule has no straight-line form after 2035)'))
                cells.append(dict(model=name, sheet='Mode_Shift', row=rl, column=c, tech=ts, before=a, after=b))
    print(f'{name}: {n_rows} Tech_Adoption rows changed; {len(bk.log)} cells', flush=True)
    bk.save(dry)
if not dry:
    new = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['model', 'sheet', 'row', 'column', 'tech', 'before', 'after'],
                           lineterminator='\n')
        if new:
            w.writeheader()
        w.writerows(cells)
