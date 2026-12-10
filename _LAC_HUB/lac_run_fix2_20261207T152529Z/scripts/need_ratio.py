"""Diagnostic of step 3: in solved runs, the plant generation that was needed (plant production minus the unused
production of the fuels power plants produce) against the final electricity use (demand plus use of the electricity
fuels by technologies that produce no electricity fuel). Electricity fuels: the fuels power plants produce and every
fuel produced by a technology that takes an electricity fuel and is not a power plant (transmission, distribution).
Usage: python -I need_ratio.py <extract.pkl> <data file> [<extract.pkl> <data file> ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import pickle
import sys
from collections import defaultdict

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

pre = tuple(LT.techs('power_plant_prefix'))


def elec_fuels(res):
    prod_by = defaultdict(set)
    use_by = defaultdict(set)
    for (r, t, f, y), v in res['ProductionByTechnologyAnnual']:
        prod_by[t].add(f)
    for (r, t, f, y), v in res['UseByTechnologyAnnual']:
        use_by[t].add(f)
    ef = {f for t, fs in prod_by.items() if t.upper().startswith(pre) for f in fs}
    while True:
        new = {f for t, fs in prod_by.items() if not t.upper().startswith(pre) and use_by[t] & ef for f in fs} - ef
        if not new:
            return ef, prod_by
        ef |= new


def table(pk, data, years):
    ex = pickle.load(open(pk, 'rb'))
    res = ex['res']
    ef, prod_by = elec_fuels(res)
    chain = {t for t, fs in prod_by.items() if fs & ef}
    df = S4.DataFile(data)
    dem, demf = defaultdict(float), defaultdict(float)
    for k, (_, _, v) in df.cells('SpecifiedAnnualDemand').items():
        if k[1] in ef:
            dem[int(k[2])] += v
            demf[(k[1], int(k[2]))] += v
    fin, gen, prod, use = defaultdict(float), defaultdict(float), defaultdict(float), defaultdict(float)
    for (r, t, f, y), v in res['UseByTechnologyAnnual']:
        if f in ef:
            use[(f, int(y))] += v
            if t not in chain:
                fin[int(y)] += v
    for (r, t, f, y), v in res['ProductionByTechnologyAnnual']:
        prod[(f, int(y))] += v
        if t.upper().startswith(pre):
            gen[int(y)] += v
    out = []
    for y in years:
        excess = sum(max(0.0, prod[(f, y)] - use[(f, y)] - demf[(f, y)]) for f in ef)
        r_ = fin[y] + dem[y]
        out.append((y, round(gen[y], 3), round(excess, 3), round(r_, 3), round((gen[y] - excess) / r_, 4) if r_ else None))
    return sorted(ef), out


if __name__ == '__main__':
    a = sys.argv[1:]
    for i in range(0, len(a), 2):
        ef, rows = table(a[i], a[i + 1], [2023, 2024, 2025, 2026, 2030, 2040, 2050])
        print(a[i].split('Executables')[0], ef)
        for r in rows:
            print('   year %s gen %s excess %s final %s need/final %s' % r)
