"""Step 3 of the fix (rule N2): the LTS never emits more than the NDC after 2035. Reads solved emissions (model,
scenario, emission, year, value; hon_solve.py) and lists every CO2e label and year after lts_equals_ndc_until (stage
controller table, config/scenarios/rules/stage_controller.csv) where LTS exceeds NDC by more than
rel_tol x |NDC| + abs_tol (config/gates/thresholds.csv, the tolerances of the suite's bound checks).
Labels: every solved emission whose name starts with CO2e and has no technology part. HON_AFOLU has two parts
(original job, GAPS item 5): CO2e_LULUCF is read without its rice term (land part, label 'CO2e_LULUCF without AG_RIC'),
and the rice term (label 'CO2e_LULUCF@AG_RIC') is read with the agricultural CO2e category labels.
Usage: python -I n2_check.py <emissions.csv> [<emissions.csv> ...] --out <check.csv>
Writes model, part, label, year, NDC, LTS, excess, exceeds (yes/no)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

import hon_lib as L

AGRI = {'CO2e_LULUCF_FERMEN', 'CO2e_LULUCF_GESTI', 'CO2e_LULUCF_GESTI_N2O', 'CO2e_LULUCF_DIREC', 'CO2e_LULUCF_INDIR',
        'CO2e_LULUCF_DOLO', 'CO2e_LULUCF_PIEDRA', 'CO2e_LULUCF_UREA', 'CO2e_LULUCF_ACCIONES', 'CO2e_LULUCF@AG_RIC'}
RICE = 'CO2e_LULUCF@AG_RIC'
LAND = 'CO2e_LULUCF without AG_RIC'


def thresholds():
    t = {r['key']: r['value'] for r in csv.DictReader(open(M.ROOT / 'config' / 'gates' / 'thresholds.csv',
                                                            encoding='utf-8'))}
    return float(t['rel_tol']), float(t['abs_tol'])


def lts_until():
    for r in csv.DictReader(open(M.ROOT / 'config' / 'scenarios' / 'rules' / 'stage_controller.csv', encoding='utf-8')):
        if r['name'].strip() == 'lts_equals_ndc_until' and r['country'].strip() in ('all', 'HON'):
            return int(float(r['value']))
    raise SystemExit('lts_equals_ndc_until not found in the stage controller table')


def part_of(model, label):
    if model != 'HON_AFOLU':
        return model.split('_')[1].lower()
    if label in AGRI:
        return 'agriculture'
    if label == LAND:
        return 'land'
    return 'energy and transport'


def labels(rows):
    """{(model, scenario, label, year): value} of the CO2e labels, HON_AFOLU land label without its rice term."""
    out = {}
    for m, s, e, y, v in rows:
        if not e.startswith('CO2e') or ('@' in e and e != RICE):
            continue
        out[(m, s, e, y)] = out.get((m, s, e, y), 0.0) + v
    for (m, s, e, y), v in list(out.items()):
        if m == 'HON_AFOLU' and e == 'CO2e_LULUCF':
            out[(m, s, LAND, y)] = v - out.get((m, s, RICE, y), 0.0)
            del out[(m, s, e, y)]
    return out


def read(files):
    rows = []
    for f in files:
        for r in csv.DictReader(open(f, encoding='utf-8')):
            rows.append((r['model'], r['scenario'], r['emission'], int(r['year']), float(r['value'])))
    return rows


def check(files):
    rel, ab = thresholds()
    y0 = lts_until()
    em = labels(read(files))
    out = []
    for (m, s, e, y), n in sorted(em.items()):
        if s != 'NDC' or y <= y0:
            continue
        lt = em.get((m, 'LTS', e, y))
        if lt is None:
            continue
        ex = lt - n
        out.append([m, part_of(m, e), e, y, n, lt, ex, 'yes' if ex > rel * abs(n) + ab else 'no'])
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    o = a[a.index('--out') + 1]
    files = [x for i, x in enumerate(a) if x != '--out' and (i == 0 or a[i - 1] != '--out')]
    rows = check(files)
    L.write_csv(o, ['model', 'part', 'label', 'year', 'ndc', 'lts', 'excess', 'exceeds'], rows)
    bad = [r for r in rows if r[-1] == 'yes']
    print('label-years after', lts_until(), len(rows), 'exceeding', len(bad))
    seen = {}
    for r in bad:
        seen.setdefault((r[0], r[1], r[2]), []).append(r[3])
    for k, ys in seen.items():
        print('  ', k, ys)
