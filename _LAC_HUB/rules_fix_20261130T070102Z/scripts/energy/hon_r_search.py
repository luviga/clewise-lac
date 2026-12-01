"""Step 9.1: Honduras LTS cap with r from scenario_values.csv (0.47). P2 of the check suite on the LTS FINAL file; if
P2 flags the cap, r is lowered in steps of 0.01 on copies of the file (cap rewritten through scenario_rules.set_rows,
as the Stage 3 build does) until P2 passes. Writes work/hon_r_search.csv (r, P2 rows, first finding).
Usage: py -I hon_r_search.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import shutil
import subprocess
import sys

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
import scenario_rules as SR  # noqa: E402

ROOT = M.ROOT
path = LT.model_path('Honduras')
src = ROOT / path / 'Executables' / 'LTS_FINAL_0' / 'LTS_FINAL_0.txt'
res = {}
for r in csv.DictReader(open(ROOT / '_LAC_HUB/align_20261124T021708Z/results_summary.csv', encoding='utf-8')):
    res[(r['country'], r['scenario'], int(r['year']))] = r
e_ndc = float(res[('Honduras', 'NDC', 2035)]['emissions_kt_CO2e_sources']) / 1000
e_bau = float(res[('Honduras', 'BAU', 2050)]['emissions_kt_CO2e_sources']) / 1000
r0 = float(LT.scenario_values('energy_emission_reduction_vs_bau', 'Honduras')['LTS'][2050])
out = []
from pathlib import Path  # noqa: E402
tmp = Path(M.TMP) / 'hon_r'
r = r0
while r > 0:
    rr = round(r, 2)
    caps = {'CO2e_sources': {y: round(e_ndc + (e_bau * (1 - rr) - e_ndc) * (y - 2035) / 15, 6) for y in range(2036, 2051)}}
    d = tmp / path / 'Executables' / 'LTS_FINAL_0'
    d.mkdir(parents=True, exist_ok=True)
    content = src.read_text(encoding='utf-8', errors='replace').replace('\r\n', '\n')
    content, n = SR.set_rows(content, 'AnnualEmissionLimit', caps, SR.years_of(content), SR.region_of(content))
    (d / 'LTS_FINAL_0.txt').write_text(content, encoding='utf-8')
    o = tmp / f'g_{rr}'
    subprocess.run([sys.executable, '-I', str(ROOT / 'gates'), '--point', 'final', '--models', 'HON_ENERGY',
                    '--scenarios', 'LTS', '--data-dir', str(tmp), '--b1-data-dir', str(ROOT), '--out', str(o),
                    '--jobs', '1'], cwd=ROOT, capture_output=True)
    rows = [x for x in csv.DictReader(open(o / 'gate_results.csv', encoding='utf-8')) if x['check'] == 'P2']
    out.append(dict(r=rr, cap_2050_mt=caps['CO2e_sources'][2050], p2_rows=len(rows),
                    first=(rows[0]['year'] + ' ' + rows[0]['values']) if rows else ''))
    print(out[-1], flush=True)
    if not rows:
        break
    r = rr - 0.01
with open(M.JOB / 'work' / 'hon_r_search.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(out)
