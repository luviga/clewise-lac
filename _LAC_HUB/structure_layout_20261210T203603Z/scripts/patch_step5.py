"""Step 5 items: X13 a FAIL; the rule K sentence; the margin equal_rel_margin; normal_shares and its rows removed.
Usage: python -I patch_step5.py"""
import csv
import io
from pathlib import Path

R = Path(__file__).resolve().parents[3]


def patch(rel, reps):
    p = R / rel
    s = p.read_bytes().decode('utf-8')
    for r in reps:
        a, b = r[0], r[1]
        n = r[2] if len(r) > 2 else 1
        if s.count(a) != n:
            raise SystemExit(f'{rel}: {s.count(a)} matches of {a[:80]!r}')
        s = s.replace(a, b)
    p.write_bytes(s.encode('utf-8'))
    print('patched', rel, len(reps))


# 5.1 X13 becomes FAIL (checks table and code)
if 'X13,X,WARN,' in (R / 'config/gates/checks.csv').read_text(encoding='utf-8'):
  patch('config/gates/checks.csv', [
    ('X13,X,WARN,', 'X13,X,FAIL,'),
    ('ratio of activity plus join_capacity_use_tolerance; a WARN while its rows outside the known cases are read"',
     'ratio of activity plus join_capacity_use_tolerance"'),
])
src = (R / 'clewise/gates/results.py').read_text(encoding='utf-8')
i0 = src.index('def capacity_bought_without_use(')
body = src[i0:]
assert body.count('"X13", WARN') == 1 and body.count('"""X13 (WARN)') == 1
body = body.replace('"X13", WARN', '"X13", FAIL').replace('"""X13 (WARN)', '"""X13 (FAIL)')
src = src[:i0] + body
if 'FAIL, WARN = ' not in src.split('def ')[0]:
    raise SystemExit('results.py has no FAIL constant at the top')
(R / 'clewise/gates/results.py').write_bytes(src.encode('utf-8'))
print('patched clewise/gates/results.py X13')

# 5.2 rule K sentence and 5.3 margin row (stage controller)
p = R / 'config/scenarios/rules/stage_controller.csv'
raw = p.read_bytes().decode('utf-8')
rows = list(csv.DictReader(io.StringIO(raw)))
fields = list(rows[0])
K = ("ASSUMPTION: a fossil power plant whose 2024 output is above what its 2024 capacity in service gives at its 2025 "
     "or 2026 capacity factor keeps, in every year from 2025 and every time slice, a capacity factor of at least its "
     "2024 value, the last history year; a later factor above the 2024 value stays. The rule lets an existing plant "
     "give its 2024 output again without new capacity beside it. The Costa Rica fuel oil and diesel plants run at "
     "0.46 and 0.22 in 2024, when the national operator records 1,331 GWh of oil-fired generation, 2 percent below "
     "the 1,359 GWh of the model's oil plants (source CR-DOCSE-2024).")
n = 0
for r in rows:
    if r['name'] == 'fossil_capacity_factor_floor':
        r['description'] = K
        n += 1
assert n == 1
assert not any(r['name'] == 'equal_rel_margin' for r in rows)
rows.append(dict(stage='all', name='equal_rel_margin', country='all', value='1e-9', unit='share',
                 used_by='normal_hydrology.py; stage4_apply.py',
                 description="ASSUMPTION: two values computed from the same inputs count as equal when they differ by "
                             "at most one part in a billion; the solver prints six significant digits, so this margin "
                             "only absorbs floating-point rounding."))
eol = '\r\n' if '\r\n' in raw else '\n'
out = io.StringIO()
w = csv.DictWriter(out, fields, lineterminator=eol)
w.writeheader()
w.writerows(rows)
p.write_bytes(out.getvalue().encode('utf-8'))
print('patched stage_controller.csv')

# 5.3 the two margins read the row; 5.5 normal_shares and the normal share rows go
nh = 'clewise/pipeline/normal_hydrology.py'
s = (R / nh).read_text(encoding='utf-8')
a = s.index('def normal_shares(')
b = s.index('def is_hydro(')
s = s[:a] + s[b:]
a = s.index('        groups = [g for g in rec if _is_plant_record(c, g, gm)]')
b = s.index('    return rows\n', a)
s = s[:a] + s[b:]
(R / nh).write_bytes(s.encode('utf-8'))
patch(nh, [
    ('        if a > 0 and b is not None and b <= a * fac * (1 + 1e-9):',
     '        if a > 0 and b is not None and b <= a * fac * (1 + equal_margin()):'),
    ('        if a <= 0 or not any(a > potential.get((t, y), 0.0) * (1 + 1e-9) for y in years):',
     '        if a <= 0 or not any(a > potential.get((t, y), 0.0) * (1 + equal_margin()) for y in years):'),
    ('COMPLETE_TOL = 0.01  # a year enters the shares when its groups make up the printed total within this share of it\n', ''),
    ('def _is_plant_record(country, g, gm):\n'
     '    return g != HYDRO and (g not in NOT_PLANT or g in gm.get(country, {}) or g in gm.get("all", {}))\n\n\n', ''),
    ('def plant_groups_of(', 'def equal_margin():\n'
     '    """equal_rel_margin of the stage controller: two values computed from the same inputs are equal within this\n'
     '    share of the value."""\n'
     '    return float(LT.controller("equal_rel_margin"))\n\n\n'
     'def plant_groups_of('),
    ('    """{country: {\'cf\': normal hydro capacity factor, \'shares\': {group: share}, \'lowest\': (cf, year)}}."""',
     '    """{country: {\'cf\': normal hydro capacity factor, \'lowest\': (cf, year)}}."""'),
    ('        d = out.setdefault(r["country"], {"cf": None, "shares": {}, "lowest": None})',
     '        d = out.setdefault(r["country"], {"cf": None, "lowest": None})'),
    ('        elif r["item"] == "normal_share":\n            d["shares"][r["group"]] = float(r["value"])\n', ''),
    ('    return {c: d for c, d in out.items() if d["cf"] is not None and d["shares"]}',
     '    return {c: d for c, d in out.items() if d["cf"] is not None}'),
    ('Earlier rules (LAC_RUN_FIX2), kept in the code and in the normal shares rows of normal_hydrology.csv but used by\n'
     'nothing since rule A:\n', 'An earlier rule (LAC_RUN_FIX2), kept in the code:\n'),
])
s = (R / nh).read_text(encoding='utf-8')
a = s.index('  normal_shares     the shares of every power plant')
b = s.index('Plant groups come from config/scenarios/technology_types.csv')
s = s[:a] + s[b:]
(R / nh).write_bytes(s.encode('utf-8'))

# tests: the normal_shares test goes, the build test keeps its capacity factor checks
t4 = 'tests/test_stage4.py'
s = (R / t4).read_text(encoding='utf-8')
a = s.index('def test_normal_hydrology_shares_of_a_year():')
b = s.index('RULE_A_ANCHOR = ')
s = s[:a] + s[b:]
(R / t4).write_bytes(s.encode('utf-8'))
patch(t4, [
    ('    assert abs(rows[("normal_share", "coal and petcoke")]["value"] - (0.75 + 0.5) / 2) < 1e-9, rows\n'
     '    assert ("normal_share", "imports") not in rows\n', ''),
    ('def test_normal_hydrology_capacity_factor_shares_and_lowest_year():',
     'def test_normal_hydrology_capacity_factor_and_lowest_year():'),
    ('    the window, the normal share of a group its mean share of the non-hydro plant generation (imports left out), and\n'
     '    the lowest factor of the whole record is given with its year."""',
     '    the window, and the lowest factor of the whole record is given with its year."""'),
])
for k in ('test_normal_hydrology_capacity_factor_shares_and_lowest_year', 'test_normal_hydrology_shares_of_a_year'):
    if k in (R / t4).read_text(encoding='utf-8'):
        print('still named in test list:', k)

# the normal share rows of the history table
p = R / 'inputs/history/normal_hydrology.csv'
raw = p.read_bytes().decode('utf-8')
eol = '\r\n' if '\r\n' in raw else '\n'
lines = raw.split(eol)
keep = [ln for ln in lines if ',normal_share,' not in ln]
print('normal share rows removed:', len(lines) - len(keep))
p.write_bytes(eol.join(keep).encode('utf-8'))
