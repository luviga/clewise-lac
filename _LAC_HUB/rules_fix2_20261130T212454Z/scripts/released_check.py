"""Step 2.3: in the LTS FINAL files of the Dominican Republic and Honduras (no scenario carries a cap since 30 November),
every power plant technology of the Stage 2 controller has, in every year from cap_start_year to the last year, its
lower limit from the controller and its upper limit as Stage 3 writes it for a scenario that is not released
(lower x LOWER_TO_UPPER_FACTOR, 0 for a zero lower limit); no AnnualEmissionLimit below the no-limit value and no
build limit of build_rate_limits.csv remain. Reads the controller with stage3_apply's own functions.
Usage: python -I released_check.py <data root> <out.csv> [<head data root>]
Writes one row per technology and year (country, technology, year, lower controller, lower file, upper expected, upper
file, ok) and prints the counts; with a head root, adds the head values of the same keys."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import os
import sys
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
os.chdir(M.ROOT)
import lac_tables as LT  # noqa: E402
import stage3_apply as SA  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402

root, out = Path(sys.argv[1]), Path(sys.argv[2])
head = Path(sys.argv[3]) if len(sys.argv) > 3 else None
thr = GC.thresholds(M.ROOT)
nolim = thr['no_limit_at_or_above']
start = int(LT.controller('cap_start_year', '3'))
lts = LT.scenario('lts')
folder = GC.final_folder(M.ROOT)[lts]
xlsx = M.ROOT / '_STAGE2_OUTPUT' / 'CONTROLLER_NEW_SCENARIOS.xlsx'
lower_df, upper_df, _ = SA.load_controller(str(xlsx))
tol = float(LT.controller('change_tolerance'))
rows, problems = [], []
for country in ('DominicanRepublic', 'Honduras'):
    path = LT.model_path(country)
    dims = gmpl.model_dims(str(M.ROOT / path / 'OSeMOSYS_Model.txt'))
    d = gmpl.read_data(str(root / path / 'Executables' / folder / f'{folder}.txt'), dims)
    dh = gmpl.read_data(str(head / path / 'Executables' / folder / f'{folder}.txt'), dims) if head else None
    region = d.sets.get('REGION', [''])[0]
    lo_p, up_p = d.params['TotalTechnologyAnnualActivityLowerLimit'], d.params['TotalTechnologyAnnualActivityUpperLimit']
    ctrl = SA.controller_slice(lower_df, country, lts)
    years = [int(y) for y in d.sets['YEAR'] if int(y) >= start]
    for tech, vals in sorted(ctrl.items()):
        if not SA.is_pp_tech(tech):
            continue
        for y in years:
            if y not in vals:
                problems.append((country, tech, y, 'no controller value'))
                continue
            lc = vals[y]
            ue = lc * SA.LOWER_TO_UPPER_FACTOR if lc > tol else 0.0
            k = (region, tech, str(y))
            lf, uf = lo_p.get(k, 0.0), up_p.get(k, up_p.default)
            ok = abs(lf - lc) <= 1e-3 * max(1.0, abs(lc)) and abs((uf or 0) - ue) <= 1e-3 * max(1.0, abs(ue))
            r = dict(country=country, technology=tech, year=y, lower_controller=lc, lower_file=lf,
                     upper_expected=round(ue, 6), upper_file=uf, ok='yes' if ok else 'no')
            if dh is not None:
                r['lower_head'] = dh.params['TotalTechnologyAnnualActivityLowerLimit'].get(k, 0.0)
                r['upper_head'] = dh.params['TotalTechnologyAnnualActivityUpperLimit'].get(
                    k, dh.params['TotalTechnologyAnnualActivityUpperLimit'].default)
            rows.append(r)
    ael = d.params.get('AnnualEmissionLimit')
    n_ael = sum(1 for v in (ael.values.values() if ael else []) if v < nolim)
    if n_ael or (ael and ael.default is not None and ael.default < nolim):
        problems.append((country, 'AnnualEmissionLimit', '', f'{n_ael} values below the no-limit value'))
    inv = d.params.get('TotalAnnualMaxCapacityInvestment')
    for tech in SA.build_rate_limits(country) if hasattr(SA, 'build_rate_limits') else {}:
        for y in years:
            v = inv.get((region, tech, str(y)), inv.default) if inv else None
            if v is not None and v < nolim:
                problems.append((country, tech, y, f'build limit {v} remains'))
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'technology-years;', sum(1 for r in rows if r['ok'] == 'no'), 'not as the controller;',
      len(problems), 'problems')
for p in problems[:30]:
    print('  ', p)
