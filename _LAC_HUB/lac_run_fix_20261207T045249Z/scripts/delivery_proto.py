"""Prototype of the step 3 rule on LAC_RUN files: the plant generation that the controller mix needs.

delivery factor e(f) of an electricity fuel f: 1 for a fuel no transmission or distribution technology takes; for a
fuel a transmission or distribution technology (group transmission_distribution_token) takes, its output per unit of
input times the delivery factor of its output fuel. A plant delivers e(f) per unit of activity (output ratio 1).
Non-plant supply: technologies that are not power plants, produce a fuel that plants produce and take no fuel that
plants or the network carry (imports).

  W(y)   = sum over plants of e x production in the Stage 0 solve + e x non-plant production in the Stage 0 solve
  mu     = e x non-plant production / W in the anchor year (history)
  G'(y)  = (1 - mu) x W(y) / sum over plants of share x e
compared with the Stage 0 generation EG(y) and the generation the FINAL solve needed (production minus unused).
Usage: python -I delivery_proto.py <country> <model dir>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import pickle
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402
from stage3_results import parse_glpk_output  # noqa: E402

c, mdir = sys.argv[1], sys.argv[2]
root = M.ROOT
pre = tuple(LT.techs('power_plant_prefix'))
td = tuple(x.upper() for x in LT.techs('transmission_distribution_token'))
anchor = int(LT.controller('anchor_year'))
df = S4.DataFile(Path(M.TMP) / 'before' / mdir / 'Executables/BAU_FINAL_0/BAU_FINAL_0.txt')
oar, iar = defaultdict(dict), defaultdict(dict)
for k, (_, _, v) in df.cells('OutputActivityRatio').items():
    oar[(k[1], int(k[4]))][k[2]] = v
for k, (_, _, v) in df.cells('InputActivityRatio').items():
    iar[(k[1], int(k[4]))][k[2]] = v
techs = {t for (t, y) in oar}
plants = {t for t in techs if t.upper().startswith(pre)}
tdt = {t for t in techs if any(x in t.upper() for x in td)}


def efac(f, y, seen=()):
    for t in sorted(tdt):
        ins = iar.get((t, y), {})
        if f in ins and ins[f] > 0 and f not in seen:
            outs = oar.get((t, y), {})
            if not outs:
                continue
            g, o = max(outs.items(), key=lambda kv: kv[1])
            return o / ins[f] * efac(g, y, seen + (f,))
    return 1.0


s0 = parse_glpk_output(root / mdir / 'Executables/BAU_S0_0/BAU_S0_0_output.txt', ['ProductionByTechnologyAnnual'])
prod = defaultdict(float)
for (r, t, f, y), v in s0['ProductionByTechnologyAnnual']:
    prod[(t, f, int(y))] += v
pfuels = {f for (t, y), outs in oar.items() if t in plants for f in outs}
net = set(pfuels)
for (t, y), outs in oar.items():
    if t in tdt:
        net |= set(outs)
nonplant = {t for (t, y), outs in oar.items() if t not in plants and t not in tdt and set(outs) & pfuels
            and not (set(iar.get((t, y), {})) & net)}
print('non-plant supply', sorted(nonplant))
lo = pd.read_excel(root / '_STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx', 'CURRENT_LOWER')
lo = lo[(lo.Country == c) & (lo.Scenario == 'BAU')].set_index('Tech')
eg = pd.read_csv(root / f'_STAGE0_OUTPUT/{c}/EMPIRICAL_GEN__{c}__BAU_S0.csv').set_index('Year')['Empirical_Gen_PJ']
ex = pickle.load(open(root / mdir / 'Executables/BAU_FINAL_0/BAU_FINAL_0_output.txt.extract.pkl', 'rb'))['res']
fp, fu = defaultdict(float), defaultdict(float)
fgen = defaultdict(float)
for (r, t, f, y), v in ex['ProductionByTechnologyAnnual']:
    fp[(f, int(y))] += v
    if t in plants:
        fgen[int(y)] += v
for (r, t, f, y), v in ex['UseByTechnologyAnnual']:
    fu[(f, int(y))] += v
dem = defaultdict(float)
for k, (_, _, v) in df.cells('SpecifiedAnnualDemand').items():
    dem[(k[1], int(k[2]))] += v


def W(y):
    w = sum(efac(f, y) * v for (t, f, yy), v in prod.items() if yy == y and t in plants)
    m = sum(efac(f, y) * v for (t, f, yy), v in prod.items() if yy == y and t in nonplant)
    return w, m


wa, ma = W(anchor)
mu = ma / (wa + ma)
print(f'anchor {anchor}: plants delivered {wa:.3f}, non-plant delivered {ma:.3f}, mu {mu:.4f}')
for y in [2024, 2025, 2026, 2030, 2035, 2040, 2045, 2050]:
    w, m = W(y)
    shares = {t: lo.loc[t, y] / eg[y] for t in lo.index if eg[y] > 0}
    den = sum(sh * efac(next(iter(oar.get((t, y), {'x': 1}))), y) for t, sh in shares.items())
    g2 = (1 - mu) * (w + m) / den if den else 0
    need = fgen[y] - sum(max(0.0, fp[(f, y)] - fu[(f, y)] - dem[(f, y)]) for f in pfuels)
    print(f'{y}: EG {eg[y]:.3f}  G\' {g2:.3f}  FINAL need {need:.3f}  (S0 plants {w:.2f} non-plant {m:.2f})')
