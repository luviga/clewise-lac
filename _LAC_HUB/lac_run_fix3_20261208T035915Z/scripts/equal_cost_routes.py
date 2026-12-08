"""Step 7 (report only): equal-cost choices that move emissions.

1. RD_ENERGY: which technologies explain the difference of energy emissions (label CO2e_sources and the others) between
   the GLPK and the CPLEX solve of the same BAU FINAL file at equal objective (LAC_RUN two_solver_compare.csv): the
   production difference of each technology times its emission factor per unit of activity (output ratio 1 checked),
   summed by label and compared with the AnnualEmissions difference. Writes rd_two_solver_explained.csv.
2. Every energy model: every pair of technologies that produce the same fuel with the same VariableCost (every mode
   and year), CapitalCost and FixedCost (every year) but different EmissionActivityRatio, with their costs, factors
   and limits, from the BAU FINAL file as LAC_RUN left it (job tmp folder `before`). Writes equal_cost_routes.csv.

Usage: python -I equal_cost_routes.py <before folder> <LAC_RUN job folder> <out folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import stage4_apply as S4  # noqa: E402

before, lac_run, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
root = M.ROOT


def read_csv(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def write(p, rows):
    with open(p, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(p.name, len(rows))


def tech_tables(df):
    def by_tech(p, nidx):
        out = defaultdict(dict)
        for k, (_, _, v) in df.cells(p).items():
            out[k[1]][k[2:]] = v
        return out
    return dict(var=by_tech('VariableCost', 4), cap=by_tech('CapitalCost', 3), fix=by_tech('FixedCost', 3),
                ear=by_tech('EmissionActivityRatio', 5), oar=by_tech('OutputActivityRatio', 5),
                up=by_tech('TotalTechnologyAnnualActivityUpperLimit', 3), lo=by_tech('TotalTechnologyAnnualActivityLowerLimit', 3),
                mx=by_tech('TotalAnnualMaxCapacity', 3))


# ---------------------------------------------------------------- 1. RD two solvers
rd = S4.DataFile(before / 'DominicanRepublic/RD_ENERGY/Executables/BAU_FINAL_0/BAU_FINAL_0.txt')
T = tech_tables(rd)
cmp_rows = read_csv(lac_run / 'two_solver_compare.csv')
dprod = defaultdict(float)
dem = {}
for r in cmp_rows:
    k = r['key'].split(',')
    if r['variable'] == 'ProductionByTechnologyAnnual':
        g, c = float(r['glpk']), float(r['cplex'])
        if max(g, c) >= 1e10:  # a free source at the solver's bound (no cost, no use): not an emission route
            continue
        dprod[(k[1], k[3])] += c - g
    elif r['variable'] == 'AnnualEmissions':
        dem[(k[1], k[2])] = float(r['difference'])
rows = []
expl = defaultdict(float)
for (t, y), d in sorted(dprod.items()):
    if abs(d) < 1e-6:
        continue
    for (e, mode, yy), f in T['ear'].get(t, {}).items():
        if yy != y or f == 0:
            continue
        o = max([v for (ff, mm, y2), v in T['oar'].get(t, {}).items() if y2 == y and mm == mode] or [1.0])
        contrib = d / o * f
        expl[(e, y)] += contrib
        rows.append(dict(year=y, technology=t, production_difference_pj=round(d, 6), emission=e, factor=f,
                         emission_difference=round(contrib, 6)))
summ = []
for (e, y), v in sorted(dem.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    summ.append(dict(year=y, technology='(sum of the rows of the label)', production_difference_pj='', emission=e,
                     factor='', emission_difference=round(expl.get((e, y), 0.0), 6),
                     annual_emissions_difference=round(v, 6)))
for r in rows:
    r['annual_emissions_difference'] = ''
write(out / 'rd_two_solver_explained.csv', rows + summ)

# ---------------------------------------------------------------- 2. equal-cost pairs
models = [m for m in S4.models(root) if m['kind'] == 'energy']
res = []
for m in models:
    f = before / m['path'] / 'Executables' / 'BAU_FINAL_0' / 'BAU_FINAL_0.txt'
    df = S4.DataFile(f)
    T = tech_tables(df)
    prod = defaultdict(set)
    for t, d in T['oar'].items():
        for (fu, mode, y), v in d.items():
            if v > 0:
                prod[fu].add(t)
    for fu, techs in sorted(prod.items()):
        for a, b in combinations(sorted(techs), 2):
            if any(T[k].get(a, {}) != T[k].get(b, {}) for k in ('var', 'cap', 'fix')):
                continue
            ea, eb = T['ear'].get(a, {}), T['ear'].get(b, {})
            if ea == eb:
                continue

            def summ_f(d):
                labs = defaultdict(set)
                for (e, mode, y), v in d.items():
                    labs[e].add(round(v, 6))
                return '; '.join(f"{e} {min(v):g}" + (f" to {max(v):g}" if len(v) > 1 else '') for e, v in sorted(labs.items())) or 'none'

            def summ_c(d):
                vals = sorted({round(v, 4) for v in d.values()})
                return 'none' if not vals else (f"{vals[0]:g}" if len(vals) == 1 else f"{vals[0]:g} to {vals[-1]:g}")

            def summ_l(t):
                parts = []
                for k, lab in (('up', 'activity upper'), ('lo', 'activity lower'), ('mx', 'max capacity')):
                    d = T[k].get(t, {})
                    if d:
                        vals = sorted(d.values())
                        parts.append(f"{lab} {vals[0]:g} to {vals[-1]:g}")
                return '; '.join(parts) or 'no limit row'
            res.append(dict(model=m['model'], fuel=fu, technology_a=a, technology_b=b,
                            variable_cost=summ_c(T['var'].get(a, {})), capital_cost=summ_c(T['cap'].get(a, {})),
                            fixed_cost=summ_c(T['fix'].get(a, {})), emission_factors_a=summ_f(ea),
                            emission_factors_b=summ_f(eb), limits_a=summ_l(a), limits_b=summ_l(b)))
write(out / 'equal_cost_routes.csv', res)
