"""For each JAM_ENERGY row, express the projection as an index on 2023 and find rows sharing one index path.

Prints the groups, the index at the knot years, the segment growth rates and whether the path is linear between
knots 2023, 2030, 2035, 2040, 2045, 2050.
"""
from pathlib import Path
import pandas as pd
import numpy as np

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
d = pd.read_csv(ROOT / "areas/Jamaica/JAM_ENERGY/B1_Output_Params/BAU/SpecifiedAnnualDemand.csv")
w = d.pivot_table(index="FUEL", columns="YEAR", values="Value")
years = list(range(2023, 2056))
groups = {}
for f, r in w.iterrows():
    if r[2023] == 0 or (r[years] == 0).all():
        continue
    idx = tuple(np.round((r[years] / r[2023]).values, 3))
    groups.setdefault(idx, []).append(f)
KN = [2023, 2030, 2035, 2040, 2045, 2050, 2055]
for idx, fuels in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    s = pd.Series(idx, index=years)
    # linear between knots?
    lin = True
    for a, b in zip(KN[:-1], KN[1:]):
        seg = s.loc[a:b].values
        if not np.allclose(np.diff(seg), np.diff(seg).mean(), atol=0.0011):
            lin = False
    seg_rates = ["%d-%d %.2f%%" % (a, b, 100 * ((s[b] / s[a]) ** (1 / (b - a)) - 1)) for a, b in zip(KN[:-1], KN[1:])]
    print(len(fuels), fuels[:12])
    print("   index 2030 %.4f 2035 %.4f 2040 %.4f 2045 %.4f 2050 %.4f 2055 %.4f | linear between knots: %s" % (s[2030], s[2035], s[2040], s[2045], s[2050], s[2055], lin))
    print("   ", "; ".join(seg_rates))
