"""Step 0.2: list the baseline data files of the reviewed Stage 4 clone with their SHA-256, read only.

Models: rows of config/gates/models.csv of kind energy or transport. Scenarios: catalogue group in_use (the base
scenarios), group stage4 (OPT, LTSOPT) and the cases of config/scenarios/stage4_cases.csv on the base scenarios
and OPT. File of a folder F: Executables/F/F.txt. Kinds: compiled (<s>_0), final (stage3_folder of a base
scenario, models with stage3 yes), stage4 (stage3_folder of a stage4 row, and <s>_<case>_FINAL_0).
A file that is absent is written with present=no.

Usage: py -I baseline_files.py <baseline root> <output csv>
"""
import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def rows(*p):
    return list(csv.DictReader(open(ROOT.joinpath(*p), encoding='utf-8')))


def expected():
    models = [r for r in rows('config', 'gates', 'models.csv') if r['kind'] in ('energy', 'transport')]
    seen = set()
    models = [m for m in models if not (m['model'] in seen or seen.add(m['model']))]
    cat = rows('config', 'scenarios', 'scenario_catalogue.csv')
    base = [r for r in cat if 'in_use' in r['groups'].split('|')]
    st4 = [r for r in cat if 'stage4' in r['groups'].split('|')]
    cases = []
    for r in rows('config', 'scenarios', 'stage4_cases.csv'):
        if r['case'] not in cases:
            cases.append(r['case'])
    case_scen = [r['scenario'] for r in base] + [r['scenario'] for r in st4 if r['role'] == 'opt']
    out = []
    for m in models:
        for r in base:
            out.append((m['model'], m['path'], r['scenario'], '', 'compiled', f"{r['scenario']}_0"))
        if m['stage3'] == 'yes':
            for r in base:
                out.append((m['model'], m['path'], r['scenario'], '', 'final', r['stage3_folder']))
        for r in st4:
            out.append((m['model'], m['path'], r['scenario'], '', 'stage4', r['stage3_folder']))
        for c in cases:
            for s in case_scen:
                out.append((m['model'], m['path'], s, c, 'stage4_case', f'{s}_{c}_FINAL_0'))
    return out


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    base = Path(sys.argv[1])
    with open(sys.argv[2], 'w', newline='\n', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'scenario', 'case', 'kind', 'file', 'present', 'bytes', 'sha256'])
        n = {}
        for model, path, s, c, kind, folder in expected():
            rel = f'{path}/Executables/{folder}/{folder}.txt'
            p = base / rel
            ok = p.exists()
            w.writerow([model, s, c, kind, rel, 'yes' if ok else 'no', p.stat().st_size if ok else '',
                        sha(p) if ok else ''])
            n[(kind, ok)] = n.get((kind, ok), 0) + 1
    for k in sorted(n):
        print(k, n[k])


if __name__ == '__main__':
    main()
