"""Step 6.1: from solved sector emissions (emissions.csv of sector_solve2.py), every CO2e label and year after
lts_equals_ndc_until where LTS exceeds NDC by more than rel_tol (config/gates/thresholds.csv) of the absolute NDC value.
Usage: python -I lts_ndc_emis.py <emissions.csv> [<out.csv>]
Prints the counts by model and writes the rows (model, label, year, NDC, LTS, excess)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import config as GC  # noqa: E402

UNTIL = int(float(LT.controller('lts_equals_ndc_until', '1')))
TOL = GC.thresholds(M.ROOT)['rel_tol']
NDC, LTS = LT.scenario('ndc'), LT.scenario('lts')


def check(path):
    em = defaultdict(float)
    for r in csv.DictReader(open(path, encoding='utf-8')):
        if r['emission'].upper().startswith('CO2E'):
            em[(r['model'], r['scenario'], r['emission'], int(r['year']))] += float(r['value'])
    out = []
    keys = {(m, e, y) for (m, s, e, y) in em if y > UNTIL}
    for m, e, y in sorted(keys):
        n, l_ = em.get((m, NDC, e, y)), em.get((m, LTS, e, y))
        if n is None or l_ is None:
            continue
        if l_ > n + TOL * abs(n):
            out.append(dict(model=m, label=e, year=y, NDC=n, LTS=l_, excess=l_ - n))
    return out


if __name__ == '__main__':
    rows = check(sys.argv[1])
    print(len(rows), 'label-years with LTS above NDC after', UNTIL, dict(Counter(r['model'] for r in rows)))
    for (m, e), n in sorted(Counter((r['model'], r['label']) for r in rows).items()):
        mx = max((r for r in rows if r['model'] == m and r['label'] == e), key=lambda r: r['excess'])
        print(f'  {m} {e}: {n} years, largest {mx["excess"]:.6g} in {mx["year"]} (NDC {mx["NDC"]:.6g})')
    if len(sys.argv) > 2:
        with open(sys.argv[2], 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=['model', 'label', 'year', 'NDC', 'LTS', 'excess'], lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
