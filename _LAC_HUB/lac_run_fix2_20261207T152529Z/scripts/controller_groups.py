"""Controller shares by plant group (sheet TARGET_SHARES of a Stage 2 controller workbook) for one scenario and some
years; with --git, the committed version of the workbook is read too. Prints a table: country, group, year, shares.
Usage: python -I controller_groups.py <scenario> <year,...> [--git]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
_Msys.path.insert(0, str(M.ROOT))
import io  # noqa: E402
import subprocess  # noqa: E402
from collections import defaultdict  # noqa: E402

import pandas as pd  # noqa: E402

import normal_hydrology as NHY  # noqa: E402

REL = '_STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx'


def groups(xl, scen, years):
    df = pd.read_excel(xl, sheet_name='TARGET_SHARES')
    out = defaultdict(float)
    for _, r in df.iterrows():
        if str(r.get('Scenario')) != scen:
            continue
        c = r['Country']
        g = NHY.plant_group(c)(str(r['Tech'])) or 'other'
        for y in years:
            v = r.get(y, r.get(str(y)))
            if v == v and v is not None:
                out[(c, g, y)] += float(v)
    return out


def main():
    scen = _Msys.argv[1]
    years = [int(y) for y in _Msys.argv[2].split(',')]
    new = groups(M.ROOT / REL, scen, years)
    old = {}
    if '--git' in _Msys.argv:
        b = subprocess.run(['git', 'show', f'HEAD:{REL}'], cwd=M.ROOT, capture_output=True).stdout
        old = groups(io.BytesIO(b), scen, years)
    for c in sorted({k[0] for k in new}):
        print(c)
        for g in sorted({k[1] for k in new if k[0] == c}):
            print(f'  {g:18s}', '  '.join(f'{y}:{new.get((c, g, y), 0):.3f}' + (f'/{old.get((c, g, y), 0):.3f}' if old else '')
                                           for y in years))


if __name__ == '__main__':
    main()
