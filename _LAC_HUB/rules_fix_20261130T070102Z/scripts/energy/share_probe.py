"""Probe: renewable share implied by the FINAL activity limits (sum of the lower limits of the renewable power plants
over the sum of the lower limits of all power plants, and the same with the upper limits capped at 1.05 x lower)
against the published shares of inputs/scenarios/scenario_values.csv. Usage: py -I share_probe.py <data root>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import gmpl  # noqa: E402

root = Path(sys.argv[1])
pp = tuple(LT.techs('power_plant_prefix'))
ren_tok = tuple(LT.techs('renewable_token')) + tuple(LT.techs('solar_wind_token')) + tuple(LT.techs('hydro_token'))
cat = {r['scenario']: r['stage3_folder'] for r in csv.DictReader(open(M.ROOT / 'config/scenarios/scenario_catalogue.csv'))}
pub = {}
for r in csv.DictReader(open(M.ROOT / 'inputs/scenarios/scenario_values.csv', encoding='utf-8')):
    if r['lever'] == 'renewable_share':
        pub.setdefault((r['country'], r['scenario']), {})[int(r['year'])] = float(r['value'])
for (c, sc), pts in sorted(pub.items()):
    path = LT.model_path(c)
    f = root / path / 'Executables' / cat[sc] / f'{cat[sc]}.txt'
    dims = gmpl.model_dims(str(M.ROOT / path / 'OSeMOSYS_Model.txt'))
    d = gmpl.read_data(str(f), dims)
    lo = d.params['TotalTechnologyAnnualActivityLowerLimit']
    dl = lo.dims if hasattr(lo, 'dims') else d.dims['TotalTechnologyAnnualActivityLowerLimit']
    vals = {}
    for k, v in lo.values.items():
        kk = dict(zip(d.dims['TotalTechnologyAnnualActivityLowerLimit'], k))
        t, y = kk['TECHNOLOGY'], int(kk['YEAR'])
        if t.upper().startswith(pp):
            vals.setdefault(y, {})[t] = v
    for y in sorted(set(list(pts) + [max(pts)])):
        if y not in vals:
            continue
        tot = sum(vals[y].values())
        ren = sum(v for t, v in vals[y].items() if any(k in t.upper() for k in ren_tok))
        target = pts.get(y)
        print(c, sc, y, 'published', target, 'implied by lower limits', round(ren / tot, 4) if tot else None)
