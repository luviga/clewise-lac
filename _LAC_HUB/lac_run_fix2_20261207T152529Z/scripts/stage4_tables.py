"""Steps 4.2 and 4.4 tables, from the OPT and LTSOPT files and the tables stage4_apply.py wrote (--classes-out,
--limits-out):
  release_factors.csv    year and release factor f (stage4_apply.release_factor), with the key counts by class and year
                         group per model and scenario in release_key_counts.csv (year groups: up to the start year,
                         release years, after the release)
  opt_build_limits.csv   per model, scenario, plant and year after the start year: the two terms of rule 7 (group limit
                         shared by the plants on the menu; largest solved base build after the start year), the value
                         written in the file; and per group and year a row with the sum over its plants against the
                         group limit
Usage: python -I stage4_tables.py <opt classes csv> <ltsopt classes csv> <opt limits csv> <ltsopt limits csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import stage4_apply as S4  # noqa: E402

s, n = S4.start_year(), S4.release_years()


def read(p):
    return list(csv.DictReader(open(p, encoding='utf-8')))


def write(name, rows):
    with open(JOB / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


years = range(s - 2, s + n + 3)
write('release_factors.csv', [dict(year=y, release_factor=round(S4.release_factor(y), 6)) for y in years])


def group_of(y):
    if not y:
        return 'model period'
    y = int(y)
    return 'up to the start year' if y <= s else ('release years' if y < s + n else 'after the release')


cnt = defaultdict(int)
for name, f in (('OPT', sys.argv[1]), ('LTSOPT', sys.argv[2])):
    for r in read(f):
        changed = abs(float(r['opt_value']) - float(r['value'])) > 1e-12
        cnt[(r['model'], name, r['cls'], group_of(r['year']), 'changed' if changed else 'as base')] += 1
write('release_key_counts.csv', [dict(model=k[0], scenario=k[1], key_class=k[2], year_group=k[3], keys_status=k[4],
                                      keys=v) for k, v in sorted(cnt.items())])

rows = []
cat = S4.catalogue(ROOT)
for name, f in ((cat['opt']['scenario'], sys.argv[3]), (cat['lts_optimal']['scenario'], sys.argv[4])):
    lim = read(f)
    by_model = defaultdict(list)
    for r in lim:
        by_model[r['model']].append(r)
    for m in S4.models(ROOT):
        if m['model'] not in by_model:
            continue
        df = S4.DataFile(S4.out_path(ROOT, m, name))
        cells = df.cells('TotalAnnualMaxCapacityInvestment')
        groups = defaultdict(list)
        for r in by_model[m['model']]:
            groups[(r['group'], float(r['group_limit_gw']))].append(r)
        for (g, gl), members in sorted(groups.items()):
            for y in df.years:
                if int(y) <= s:
                    continue
                tot = 0.0
                for r in members:
                    v = cells.get((df.region, r['technology'], y), (None, None, df.default('TotalAnnualMaxCapacityInvestment')))[2]
                    tot += v
                    rows.append(dict(model=m['model'], scenario=name, group=g, technology=r['technology'], year=y,
                                     group_limit_gw=gl, plants_on_menu=r['plants_on_menu'],
                                     share_term_gw=round(float(r['share_term_gw']), 6),
                                     base_term_gw=r['base_term_gw'], value_written_gw=v, group_sum_gw='',
                                     group_sum_over_limit=''))
                rows.append(dict(model=m['model'], scenario=name, group=g, technology='(group sum)', year=y,
                                 group_limit_gw=gl, plants_on_menu=members[0]['plants_on_menu'], share_term_gw='',
                                 base_term_gw='', value_written_gw='', group_sum_gw=round(tot, 6),
                                 group_sum_over_limit=round(tot / gl, 4) if gl else ''))
write('opt_build_limits.csv', rows)
