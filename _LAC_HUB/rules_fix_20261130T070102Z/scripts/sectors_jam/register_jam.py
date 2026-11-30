"""Step 7: scenario difference register of the job (rule 7). Carries every row of the LAC_ALIGN register unchanged and
adds one row per policy measure of the Jamaica sector models: each group of compiled keys (B1_Output_Params, Scenario
column dropped) where NDC or LTS differs from BAU, grouped by model, scenario, parameter, technology, fuel, emission
and the measure that explains it. Writes scenario_difference_register.csv in the job folder.
Usage: python -I register_jam.py"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jamlib as J  # noqa: E402

ALIGN = J.ROOT / '_LAC_HUB' / 'align_20261124T021708Z' / 'scenario_difference_register.csv'
NDC_END = 2035
LIVESTOCK = ('T5CARBOVGAN', 'T5CARPOLGAN', 'T5CARPORGAN', 'T5LECGAN', 'T5OTRCARGAN')


def measure(model, scen, par, tech, fuel, y):
    """(measure text, rule or value id) of one differing key."""
    late = scen == 'LTS' and y is not None and y > NDC_END
    if model == 'JAM_WASTE':
        return ('existing LTS waste treatment and collection limits after 2035 (composting, sanitary landfill, '
                'separate collection, wastewater treatment)', 'ASSUMPTION JAM_WASTE-LTS-1')
    if fuel == 'E5BOSDEN' or tech == 'LU_DEN':
        return ('closed broadleaf forest from 7.7 to 10 percent of land by 2035 (dense forest demand and its activity band)',
                'JAM-T036')
    if fuel == 'E5BOSMAN' or tech == 'LU_MAN':
        if late:
            return ('additional 4,000 ha of mangrove cover by 2050 (mangrove demand and its activity band)', 'JAM-T096')
        return ('restore 2,200 ha of mangroves by 2030 and 1,000 ha of forested wetlands by 2035 (mangrove demand and '
                'its activity band)', 'JAM-T039;JAM-T040')
    if tech == 'LU_FOR':
        return ('total forest activity band, the sum of the class bands (follows the forest measures)',
                'JAM-T036;JAM-T039;JAM-T040' + (';JAM-T096;JAM-T097' if late else '') + ';ASSUMPTION JAM_AFOLU-NDC-1')
    if fuel == 'E5BOSSEC' or tech == 'LU_SEC':
        if late:
            return ('additional afforestation of 150 ha per year after 2035 on top of the NDC secondary forest',
                    'JAM-T097;ASSUMPTION JAM_AFOLU-NDC-1')
        return ('existing NDC secondary forest increase', 'ASSUMPTION JAM_AFOLU-NDC-1')
    if fuel == 'E5BOSDRY' or tech == 'LU_DRY':
        return ('existing NDC dry forest increase', 'ASSUMPTION JAM_AFOLU-NDC-1')
    if fuel in ('E5COBSET', 'E5COBOTL') or tech in ('LU_SET', 'LU_OTL'):
        return ('existing NDC settlement and other land demand and activity bands', 'ASSUMPTION JAM_AFOLU-NDC-2')
    if par == 'EmissionActivityRatio':
        if tech == 'LU_CROP':
            return ('agroforestry on 10 percent of cropland with 27 ktCO2e annual sequestration by 2050', 'JAM-T100')
        if tech == 'LU_PAS':
            return ('existing pasture sequestration factor' + (' (LTS path after 2035)' if late else ''),
                    'ASSUMPTION JAM_AFOLU-' + ('LTS-1' if late else 'NDC-3'))
        if tech in LIVESTOCK:
            return ('existing livestock emission factor reduction' + (' (LTS path after 2035)' if late else ''),
                    'ASSUMPTION JAM_AFOLU-' + ('LTS-1' if late else 'NDC-4'))
        return ('existing crop emission factor reduction' + (' (LTS path after 2035)' if late else ''),
                'ASSUMPTION JAM_AFOLU-' + ('LTS-1' if late else 'NDC-4'))
    return ('unclassified difference', 'UNEXPLAINED')


hdr = None
rows = []
with open(ALIGN, encoding='utf-8', newline='') as fh:
    r = csv.reader(fh)
    hdr = next(r)
    rows = [x for x in r]
new = defaultdict(lambda: {'years': [], 'ex': None})
for m in J.MODELS:
    base = J.read_scenario(J.ROOT, m, 'BAU')
    for s in ('NDC', 'LTS'):
        pol = J.read_scenario(J.ROOT, m, s)
        for p in sorted(set(base) | set(pol)):
            b, cols = base.get(p, ({}, []))
            q, c2 = pol.get(p, ({}, []))
            cols = cols or c2
            for k in set(b) | set(q):
                if J.same(b.get(k, '0'), q.get(k, '0')):
                    continue
                g = lambda c: k[cols.index(c)] if c in cols else ''  # noqa: E731
                y = J.year_of(k, cols)
                meas, vid = measure(m, s, p, g('TECHNOLOGY'), g('FUEL'), y)
                key = (J.MODELS[m], p, s, g('TECHNOLOGY'), g('FUEL'), g('EMISSION'), meas, vid)
                e = new[key]
                e['years'].append(y if y is not None else 0)
                if e['ex'] is None or (y or 0) < e['ex'][0]:
                    e['ex'] = (y or 0, b.get(k, ''), q.get(k, ''))
out = list(rows)
unexplained = 0
for (mp, p, s, t, f, e, meas, vid), v in sorted(new.items()):
    ys = sorted(v['years'])
    grp = 'history' if ys[-1] and ys[-1] <= J.HIST_END else ('projection' if ys[0] > J.HIST_END else 'mixed')
    unexplained += vid == 'UNEXPLAINED'
    out.append([mp, p, s, t, f, e, grp, len(ys), ys[0], ys[-1], v['ex'][0], v['ex'][1], v['ex'][2], meas,
                f'LAC_SECTORS_JAM {vid}'][:len(hdr)])
J.write_csv(J.JOB / 'scenario_difference_register.csv', hdr, out)
print(len(rows), 'rows carried,', len(out) - len(rows), 'rows added,', unexplained, 'unexplained')
