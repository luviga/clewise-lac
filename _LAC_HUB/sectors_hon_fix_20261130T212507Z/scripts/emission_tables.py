"""Solved CO2e of every label of the three Honduras sector models, BAU, NDC and LTS, at the pull request head and now.
Labels as n2_check.py reads them (HON_AFOLU CO2e_LULUCF split into its land part and the rice term AG_RIC).
Usage: python -I emission_tables.py --head <emissions.csv ...> --now <emissions.csv ...>
Writes emissions_fix.csv (model, part, label, scenario, year, value, unit; every year, now) and
work/emissions_report.csv (model, label, scenario, year, head, now; years 2030, 2035, 2040, 2050)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys

import hon_lib as L
import n2_check as N

UNIT = {'HON_AFOLU': 'Mt CO2e', 'HON_IPPU': 'kt CO2e', 'HON_WASTE': 'kt CO2e'}
a = sys.argv[1:]
head = N.labels(N.read(a[a.index('--head') + 1:a.index('--now')]))
now = N.labels(N.read(a[a.index('--now') + 1:]))
L.write_csv(M.JOB / 'emissions_fix.csv', ['model', 'part', 'label', 'scenario', 'year', 'value', 'unit'],
            [[m, N.part_of(m, e), e, s, y, round(v, 6), UNIT[m]] for (m, s, e, y), v in sorted(now.items())])
rows = []
for (m, s, e, y) in sorted(set(head) | set(now)):
    if y in (2030, 2035, 2040, 2050):
        h, n = head.get((m, s, e, y)), now.get((m, s, e, y))
        rows.append([m, e, s, y, None if h is None else round(h, 6), None if n is None else round(n, 6)])
L.write_csv(M.JOB / 'work' / 'emissions_report.csv', ['model', 'label', 'scenario', 'year', 'head', 'now'], rows)
print(len(now), 'label-years now;', len(rows), 'report rows')
