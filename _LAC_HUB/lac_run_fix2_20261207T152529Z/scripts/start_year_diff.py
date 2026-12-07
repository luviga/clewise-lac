"""Step 2.1 (and the step 8 / R14 cross-check): every key of a year at or before scenario_start_year whose value in an
NDC or LTS data file differs from the BAU file of the same kind (compiled <scenario>_0 and <scenario>_FINAL_0), for the
energy-chain models of config/gates/models.csv. The origin of each group of keys is looked up in the scenario
difference registers of every dated job folder (union, as suite R5 reads them); a power plant key of a Stage 3 limit
parameter in a FINAL file is a controller rule; anything else is listed as not traced.

Usage: python -I start_year_diff.py --root <repo> --out <csv> [--data-root <folder holding the model folders>]
       [--kinds compiled final]
Writes one row per group (model, scenario, kind, parameter, key without year) with the years, the first year's values
and the origin; prints counts.
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import machine as M  # noqa: E402

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402


def read_csv(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def models(root):
    return [m for m in read_csv(root / 'config' / 'gates' / 'models.csv') if m['kind'] in ('energy', 'transport')]


def registers(root):
    out = defaultdict(list)
    for f in sorted((root / '_LAC_HUB').glob('*/scenario_difference_register.csv')):
        for r in read_csv(f):
            k = (r['model'], r['parameter'], r['scenario'], r.get('technology', '').strip(), r.get('fuel', '').strip(),
                 r.get('emission', '').strip())
            fy = int(r['first_year']) if r.get('first_year') else 0
            ly = int(r['last_year']) if r.get('last_year') else 9999
            out[k].append((fy, ly, r.get('source', ''), r.get('policy_measure', ''), f.parent.name))
    return out


class Reader:
    """Values with defaults as suite R4 reads them (file default, else the declared default of no_limit_values)."""

    def __init__(self, root, model):
        self.defaults, self.declared = {}, defaultdict(set)
        for r in read_csv(root / 'config' / 'gates' / 'no_limit_values.csv'):
            if r['model'] not in (model, 'all'):
                continue
            try:
                v = float(r['value'])
            except ValueError:
                continue
            self.declared[r['parameter']].add(v)
            if r.get('is_default', '').strip().lower() == 'yes' and (r['model'] == model or r['parameter'] not in self.defaults):
                self.defaults[r['parameter']] = v
        thr = GC.thresholds(root)
        self.rel, self.abs = float(thr['b1_compare_tol']), float(thr['abs_tol'])
        self.limits = set(str(thr['limit_parameters']).split('|'))

    def get(self, p, name, k):
        v = p.values.get(k) if p is not None else None
        if v is not None:
            return v
        if p is not None and p.default is not None:
            return p.default
        return self.defaults.get(name, 0.0)

    def near(self, a, b):
        return abs(a - b) <= self.rel * max(abs(a), abs(b)) + self.abs

    def equal(self, name, a, b):
        if self.near(a, b):
            return True
        return name in self.limits and any(self.near(a, d) for d in self.declared[name]) and \
            any(self.near(b, d) for d in self.declared[name])


def key_parts(sets, key):
    d = dict(zip(sets, key))
    return d.get('TECHNOLOGY', ''), d.get('FUEL', ''), d.get('EMISSION', ''), \
        '|'.join(f'{s}={v}' for s, v in d.items() if s not in ('REGION', 'TECHNOLOGY', 'FUEL', 'EMISSION', 'YEAR'))


def file_of(dr, m, sc, kind):
    ex = dr / m['path'] / 'Executables'
    f = f'{sc}_0' if kind == 'compiled' else f'{sc}_FINAL_0'
    return ex / f / f'{f}.txt'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=str(M.ROOT))
    ap.add_argument('--data-root', default='')
    ap.add_argument('--out', required=True)
    ap.add_argument('--kinds', nargs='*', default=['compiled', 'final'])
    ap.add_argument('--first-year', type=int, default=0, help='only years at or after this (0: every year)')
    a = ap.parse_args()
    root = Path(a.root)
    dr = Path(a.data_root) if a.data_root else root
    s = int(LT.controller('scenario_start_year'))
    last = int(LT.controller('history_end_year'))
    base, pol = LT.scenario('base'), [LT.scenario('ndc'), LT.scenario('lts')]
    reg = registers(root)
    thr = GC.thresholds(root)
    patched = set(str(thr['stage3_patched_parameters']).split('|'))
    pp = tuple(LT.techs('power_plant_prefix'))
    rows = []
    for m in models(root):
        dims = gmpl.model_dims(str(root / m['path'] / 'OSeMOSYS_Model.txt'))
        rd = Reader(root, m['model'])
        for kind in a.kinds:
            fb = file_of(dr, m, base, kind)
            if not fb.exists():
                continue
            db = gmpl.read_data(str(fb), dims)
            for sc in pol:
                fp = file_of(dr, m, sc, kind)
                if not fp.exists():
                    continue
                dp = gmpl.read_data(str(fp), dims)
                for name, sets in dims.items():
                    if 'YEAR' not in sets:
                        continue
                    yi = sets.index('YEAR')
                    pb, ps = db.params.get(name), dp.params.get(name)
                    if pb is None and ps is None:
                        continue
                    grp = defaultdict(list)
                    for k in set(pb.values if pb else {}) | set(ps.values if ps else {}):
                        y = int(k[yi])
                        if y > s or y < a.first_year:
                            continue
                        x, z = rd.get(pb, name, k), rd.get(ps, name, k)
                        if not rd.equal(name, x, z):
                            grp[k[:yi] + k[yi + 1:]].append((y, x, z))
                    for k, items in sorted(grp.items()):
                        items.sort()
                        full = k[:yi] + (items[0][0],) + k[yi:]
                        t, f, e, other = key_parts(sets, full)
                        years = [i[0] for i in items]
                        src = []
                        for fy, ly, so, me, job in reg.get((m['path'], name, sc, t, f, e), []):
                            if any(fy <= y <= ly for y in years):
                                src.append(f'{job}: {so}' + (f' ({me})' if me else ''))
                        if not src and kind == 'final' and name in patched and t.upper().startswith(pp):
                            src.append('Stage 3 controller rule (stage3_apply.py: plant limits from the Stage 2 '
                                       'controller sheets of the scenario from first_patch_year)')
                        rows.append(dict(model=m['model'], scenario=sc, kind=kind, parameter=name, technology=t, fuel=f,
                                         emission=e, other_index=other, years='|'.join(map(str, years)),
                                         first_year=years[0], last_year=years[-1], n_keys=len(items),
                                         in_history=any(y <= last for y in years),
                                         bau_value=f'{items[0][1]:.10g}', scenario_value=f'{items[0][2]:.10g}',
                                         origin=' ; '.join(sorted(set(src))) or 'not traced'))
                print(m['model'], kind, 'groups so far', len(rows), flush=True)
    out = Path(a.out)
    with open(out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0]) if rows else ['model'], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print('rows', len(rows), 'keys', sum(r['n_keys'] for r in rows))


if __name__ == '__main__':
    main()
