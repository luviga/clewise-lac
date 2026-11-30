"""Every compiled input key (B1_Output_Params, Scenario column dropped) that differs between BAU and a policy
scenario in the Jamaica sector models. Writes <out.csv>: model, scenario, parameter, key (index columns joined by
|), year, BAU value, policy value. Prints a summary per model, scenario, parameter, technology and year group.
Usage: python -I scen_diff_jam.py <root> <out.csv> [folder]"""
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jamlib as J  # noqa: E402

root, out = Path(sys.argv[1]), Path(sys.argv[2])
folder = sys.argv[3] if len(sys.argv) > 3 else 'B1_Output_Params'
rows = []
summ = defaultdict(lambda: [0, set()])
for m in J.MODELS:
    base = J.read_scenario(root, m, 'BAU', folder)
    for s in ('NDC', 'LTS'):
        pol = J.read_scenario(root, m, s, folder)
        if not pol:
            continue
        for p in sorted(set(base) | set(pol)):
            b, cols = base.get(p, ({}, []))
            q, cols2 = pol.get(p, ({}, []))
            cols = cols or cols2
            for k in sorted(set(b) | set(q)):
                bv, qv = b.get(k, '<none>'), q.get(k, '<none>')
                if J.same(bv, qv):
                    continue
                y = J.year_of(k, cols)
                rows.append([m, s, p, '|'.join(k), y, bv, qv])
                tech = k[cols.index('TECHNOLOGY')] if 'TECHNOLOGY' in cols else (k[cols.index('FUEL')] if 'FUEL' in cols else '')
                grp = 'history' if (y is not None and y <= J.HIST_END) else 'projection'
                e = summ[(m, s, p, tech, grp)]
                e[0] += 1
                if y is not None:
                    e[1].add(y)
J.write_csv(out, ['model', 'scenario', 'parameter', 'key', 'year', 'BAU', 'policy'], rows)
for k, (n, ys) in sorted(summ.items()):
    print(*k, n, f'{min(ys)}-{max(ys)}' if ys else '', sep=',')
print(len(rows), 'differing keys ->', out)
