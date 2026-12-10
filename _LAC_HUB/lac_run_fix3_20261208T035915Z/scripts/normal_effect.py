"""Step 4.6: normal_hydrology_effect.csv: per energy model, BAU renewable share of plant generation in 2024, 2025, 2026,
2030 and 2050, and hydro, fossil (coal and petcoke, natural gas, oil products) and other plant generation (PJ), before
(LAC_RUN_FIX results summary) and after (this run), with the difference.
Usage: python -I normal_effect.py <before results_summary.csv> <after results_summary.csv> <out csv>"""
import csv
import sys

YEARS = [2024, 2025, 2026, 2030, 2050]
FOSSIL = ('gen_pj_coal and petcoke', 'gen_pj_natural gas', 'gen_pj_oil products')


def read(p):
    out = {}
    for r in csv.DictReader(open(p, encoding='utf-8')):
        if r['scenario'] == 'BAU' and not r.get('case'):
            out[(r['model'], int(r['year']))] = r
    return out


def items(r):
    f = lambda k: float(r.get(k) or 0.0)  # noqa: E731
    gen = sum(f(k) for k in r if k.startswith('gen_pj_'))
    hyd = f('gen_pj_hydro')
    fos = sum(f(k) for k in FOSSIL)
    return {'renewable_share': f('renewable_share'), 'hydro_pj': hyd, 'fossil_pj': fos, 'other_pj': gen - hyd - fos,
            'plant_generation_pj': gen}


def main(before, after, out):
    b, a = read(before), read(after)
    rows = []
    for mo in sorted({k[0] for k in a}):
        for y in YEARS:
            if (mo, y) not in a:
                continue
            ia = items(a[(mo, y)])
            ib = items(b[(mo, y)]) if (mo, y) in b else {}
            for k, v in ia.items():
                vb = ib.get(k)
                rows.append(dict(model=mo, scenario='BAU', year=y, item=k,
                                 before_lac_run_fix=round(vb, 4) if vb is not None else '', after=round(v, 4),
                                 difference=round(v - vb, 4) if vb is not None else ''))
    with open(out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(out, len(rows))


if __name__ == '__main__':
    main(*sys.argv[1:4])
