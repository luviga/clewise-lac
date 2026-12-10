"""Step 3: the FINAL keys an option of the Ecuador fix changes, counted from two Stage 2 controllers (trial runs of
Stages 1 and 2 with and without the option): per model and Stage 3 scenario, the power plant activity lower limits of
the years after anchor_year whose rounded value differs, with the rules Stage 3 applies (the scenarios other than the
base take the base values through scenario_start_year; LTS takes the NDC values through lts_equals_ndc_until), and as
many upper limits (Stage 3 writes the upper limit from the lower limit). A year limit (--until Y) counts only years up
to Y. The Stage 4 files inherit these keys from the FINAL files.
Usage: python -I option_counts.py <without.xlsx> <with.xlsx> [--until Y]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from collections import defaultdict

sys.path.insert(0, str(M.ROOT))
import pandas as pd  # noqa: E402
import lac_tables as LT  # noqa: E402

a_path, b_path = sys.argv[1], sys.argv[2]
until = int(sys.argv[sys.argv.index('--until') + 1]) if '--until' in sys.argv else 9999
anchor = int(LT.controller('anchor_year'))
start = int(LT.controller('scenario_start_year'))
lts_until = int(LT.controller('lts_equals_ndc_until', '1'))
base, ndc, lts = LT.scenario('base'), LT.scenario('ndc'), LT.scenario('lts')
mdir = LT.country_table('model_dir')


def eff(path):
    d = pd.read_excel(path, sheet_name='CURRENT_LOWER')
    ys = [c for c in d.columns if isinstance(c, (int, float)) and anchor < int(c) <= until]
    v = {}
    for _, r in d.iterrows():
        for y in ys:
            v[(r.Country, r.Scenario, r.Tech, int(y))] = round(float(r[y]), 4)
    out = {}
    for (c, s, t, y), x in v.items():
        src = s
        if s != base and y <= start:
            src = base
        elif s == lts and y <= lts_until:
            src = ndc
        out[(c, s, t, y)] = v.get((c, src, t, y), x)
    return out


a, b = eff(a_path), eff(b_path)
n = defaultdict(int)
for k in set(a) | set(b):
    if a.get(k) != b.get(k):
        n[k[0]] += 2  # the lower limit and the upper limit Stage 3 writes from it
for c in sorted(mdir):
    print(c, mdir[c]['model_dir'].split('/')[0], n.get(c, 0))
print('total', sum(n.values()))
