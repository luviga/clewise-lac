"""before_values.csv / after_values.csv: per model and base scenario (BAU, NDC, LTS, OPT, LTSOPT), energy emissions,
renewable share and discounted cost for every year 2018 to 2030 and for 2035, 2041 and 2050, from a results_summary.csv
and its results_runs.csv (a run that is not OPTIMAL gets one row per year with its status and no values).

Usage: python -I values_table.py <results_summary.csv> <results_runs.csv> <out.csv>
"""
import csv
import sys

SCEN = ['BAU', 'NDC', 'LTS', 'OPT', 'LTSOPT']
YEARS = list(range(2018, 2031)) + [2035, 2041, 2050]
FIELDS = ['model', 'scenario', 'year', 'status', 'energy_emissions_kt', 'renewable_share', 'total_discounted_cost_musd']


def main(summary, runs, out):
    rows = list(csv.DictReader(open(summary, encoding='utf-8', newline='')))
    status = {}
    for r in csv.DictReader(open(runs, encoding='utf-8', newline='')):
        if not r.get('case'):
            status[(r['model'], r['scenario'])] = r['status']
    by = {(r['model'], r['scenario'], int(r['year'])): r for r in rows if not r.get('case')}
    models = []
    for r in rows:
        if r['model'] not in models:
            models.append(r['model'])
    for (m, s) in status:
        if m not in models:
            models.append(m)
    res = []
    for m in models:
        for s in SCEN:
            st = status.get((m, s))
            if st is None:
                continue
            for y in YEARS:
                r = by.get((m, s, y))
                res.append(dict(model=m, scenario=s, year=y, status=st,
                                energy_emissions_kt=r['energy_emissions_kt'] if r else '',
                                renewable_share=r['renewable_share'] if r else '',
                                total_discounted_cost_musd=r['total_discounted_cost_musd'] if r else ''))
    with open(out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator='\n')
        w.writeheader()
        w.writerows(res)
    print(out, len(res), 'rows')


if __name__ == '__main__':
    main(*sys.argv[1:4])
