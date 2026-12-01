"""Tables of REPORT_LAC_RULES_FIX2: writes work/report_tables.md and sector_emissions_head_now.csv.
  1. maximum capacity of the eight classes (step 1) in 2030, 2035 and 2040, head and now, NDC and LTS (FINAL files);
  2. step 2: keys that left the Dominican and Honduran LTS FINAL files (compile_diff.csv, step 2) by parameter, and the
     controller limits that replace the released ones for three example plants of each country (2040 and 2050);
  3. sector factors at the head and now; solved emissions of every CO2e label of the nine sector models in BAU, NDC
     and LTS for 2030, 2035, 2040 and 2050, head and now;
  4. step 6 by model.
Usage: python -I report_tables2.py <head root> <final root>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402

head, fin = Path(sys.argv[1]), Path(sys.argv[2])
out = []
finals = GC.final_folder(M.ROOT)
models = {m['model']: m for m in GC.models(M.ROOT)}
CLASSES = [('CR_ENERGY', 'TRNSUVDSL'), ('CR_ENERGY', 'TRNTAXDSL')] + \
          [('RD_ENERGY', t) for t in ('TRAUTELE', 'TRSUVELE', 'TRMOTELE', 'TRBPUELE', 'TRMBSELE', 'TRYLFELE')]
data = {}


def d(root, mname, scen):
    k = (root, mname, scen)
    if k not in data:
        m = models[mname]
        f = finals[scen]
        dims = gmpl.model_dims(str(M.ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
        data[k] = gmpl.read_data(str(root / m['path'] / 'Executables' / f / f'{f}.txt'), dims)
    return data[k]


def fmt(v):
    if v is None:
        return ''
    return 'none' if v >= 9999 else f'{v:.4f}'


out.append('### Step 1: maximum capacity of the eight classes (FINAL files, GW)\n')
out.append('| Model | Class | NDC 2030 / 2035 / 2040 (head = now) | LTS head 2030 / 2035 / 2040 | LTS now 2030 / 2035 / 2040 |')
out.append('|---|---|---|---|---|')
for mname, t in CLASSES:
    cells = {}
    for tag, root in (('head', head), ('now', fin)):
        for sc in ('NDC', 'LTS'):
            dd = d(root, mname, sc)
            p = dd.params['TotalAnnualMaxCapacity']
            reg = dd.sets['REGION'][0]
            cells[(tag, sc)] = ' / '.join(fmt(p.get((reg, t, str(y)), p.default)) for y in (2030, 2035, 2040))
    same = cells[('head', 'NDC')] == cells[('now', 'NDC')]
    out.append(f"| {mname} | {t} | {cells[('now', 'NDC')]}{'' if same else ' (head ' + cells[('head', 'NDC')] + ')'} | "
               f"{cells[('head', 'LTS')]} | {cells[('now', 'LTS')]} |")
out.append('\n"none" is the runner\'s no-limit value or the declared default (no maximum).\n')

out.append('### Step 2: keys that left the LTS FINAL files of the released scenarios\n')
cnt = Counter()
for r in csv.DictReader(open(M.JOB / 'compile_diff.csv', encoding='utf-8')):
    if r['step'] == 'step 2':
        cnt[(r['model'], r['parameter'])] += 1
out.append('| Model | Parameter | Keys changed |')
out.append('|---|---|---|')
for (m, p), n in sorted(cnt.items()):
    out.append(f'| {m} | {p} | {n} |')
rc = list(csv.DictReader(open(M.JOB / 'released_plants_check.csv', encoding='utf-8')))
out.append('\nExample plants (PJ; head = released LTS with the cap, now = controller limits):\n')
out.append('| Country | Plant | Year | Lower head | Lower now (controller) | Upper head | Upper now |')
out.append('|---|---|---|---|---|---|---|')
for c in ('DominicanRepublic', 'Honduras'):
    techs = []
    for r in rc:
        if r['country'] == c and r['year'] == '2050' and r['technology'] not in techs and \
                abs(float(r['lower_head']) - float(r['lower_file'])) > 1e-6:
            techs.append(r['technology'])
    for t in techs[:3]:
        for r in rc:
            if r['country'] == c and r['technology'] == t and r['year'] in ('2040', '2050'):
                uh = float(r['upper_head'])
                out.append(f"| {c} | {t} | {r['year']} | {float(r['lower_head']):.4f} | {float(r['lower_file']):.4f} | "
                           f"{'none' if uh >= 99999 else f'{uh:.4f}'} | {float(r['upper_file']):.4f} |")


def emis(f):
    e = defaultdict(float)
    for r in csv.DictReader(open(f, encoding='utf-8')):
        if r['emission'].upper().startswith('CO2E'):
            e[(r['model'], r['scenario'], r['emission'], int(r['year']))] += float(r['value'])
    return e


eh, en = emis(head / 'solves' / 'emissions.csv'), emis(fin / 'emissions.csv')
YEARS = (2030, 2035, 2040, 2050)
rows = []
for (m, s, lab, y) in sorted(set(eh) | set(en)):
    if y in YEARS:
        rows.append((m, lab, s, y, eh.get((m, s, lab, y)), en.get((m, s, lab, y))))
with open(M.JOB / 'sector_emissions_head_now.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'label', 'scenario', 'year', 'head', 'now'])
    w.writerows(rows)
UNIT = {'ECU_AGR': 'kt', 'ECU_USCUSS': 'kt'}
out.append('\n### Solved CO2e emissions by label, head and now (head / now)\n')
out.append('| Model | Label | Scenario | 2030 | 2035 | 2040 | 2050 | Unit |')
out.append('|---|---|---|---|---|---|---|---|')
grp = defaultdict(dict)
for m, lab, s, y, a, b in rows:
    grp[(m, lab, s)][y] = (a, b)
ORDER = ['RD_AFOLU', 'RD_IPPU', 'RD_WASTE', 'ECU_AGR', 'ECU_IPPU', 'ECU_USCUSS', 'ECU_WASTE', 'JAM_AFOLU', 'JAM_WASTE']
for (m, lab, s) in sorted(grp, key=lambda k: (ORDER.index(k[0]), k[1], ['BAU', 'NDC', 'LTS'].index(k[2]))):
    vals = grp[(m, lab, s)]
    if all((vals.get(y, (0, 0))[0] or 0) == 0 and (vals.get(y, (0, 0))[1] or 0) == 0 for y in YEARS):
        continue

    def c(y):
        a, b = vals.get(y, (None, None))
        f = (lambda v: '' if v is None else f'{v:.4g}')
        return f(a) if a is not None and b is not None and abs(a - b) <= 1e-9 * max(1, abs(a)) else f'{f(a)} / {f(b)}'
    out.append(f"| {m} | {lab} | {s} | {c(2030)} | {c(2035)} | {c(2040)} | {c(2050)} | {UNIT.get(m, 'Mt')} CO2e |")
out.append('\nA single number means head and now are equal. Labels that are 0 in every year shown are left out.\n')
(M.JOB / 'work' / 'report_tables.md').write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
print(len(out), 'lines;', len(rows), 'emission rows')
