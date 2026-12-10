"""Step 2.5: capacity_factor_floor.csv, the cells rule K changes (normal_hydrology.fossil_capacity_factor_floor on the
B1_Output_Params folder of the base scenario and the Stage 0 output of the clone): country, model, plant, year, time
slice, value before, value after. Plants of each country: the plants of the base scenario in the Stage 2 controller
(the set Stage 3 passes). A second table lists every plant under the rule with its condition values (cf_floor_plants.csv).
Usage: python -I cf_floor_table.py <out.csv> <plants.csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

sys.path.insert(0, str(M.ROOT))
import pandas as pd  # noqa: E402
import lac_tables as LT  # noqa: E402
import normal_hydrology as NH  # noqa: E402

out, plants_out = sys.argv[1], sys.argv[2]
root = M.ROOT
base = LT.scenario('base')
anchor = int(LT.controller('anchor_year'))
years = [int(y) for y in LT.controller_list('plateau_years', '1')]
lo = pd.read_excel(root / '_STAGE2_OUTPUT' / 'CONTROLLER_NEW_SCENARIOS.xlsx', sheet_name='CURRENT_LOWER')
mdir = LT.country_table('model_dir')
rows, prow = [], []
for c in sorted(mdir):
    techs = sorted(set(lo[(lo.Country == c) & (lo.Scenario == base)].Tech))
    if not techs:
        continue
    b1 = root / c / mdir[c]['model_dir'] / 'B1_Output_Params' / base
    s0 = root / '_STAGE0_OUTPUT'
    kf = NH.fossil_capacity_factor_floor(c, b1, techs, s0)
    fos = NH.fossil_plants(c, techs)
    cells = NH.capacity_factor_cells(b1, fos)
    a = NH.anchor_activity(c, b1, techs, s0)
    a_tot = sum(a.values())
    eg = s0 / c / f'EMPIRICAL_GEN__{c}__{base}_S0.csv'
    gen = {int(float(r['Year'])): float(r['Empirical_Gen_PJ']) for r in csv.DictReader(open(eg, encoding='utf-8'))}         if eg.exists() else {}
    out_file = b1.parent.parent / 'Executables' / f'{base}_S0_0' / f'{base}_S0_0_output.txt'
    cap = NH.solved_capacity(out_file, techs, anchor)
    pot = NH.output_potential(b1, fos, years, cap if cap else None, anchor)
    for t in sorted(fos):
        s24 = a.get(t, 0.0) / a_tot if a_tot else 0.0
        under = any(k[0] == t for k in kf)
        n = sum(1 for k, v in kf.items() if k[0] == t and abs(v - cells[k]) > 1e-12)
        for y in years:
            prow.append(dict(country=c, model=mdir[c]['model_dir'], plant=t, year=y,
                             anchor_output_pj=round(a.get(t, 0.0), 4), anchor_share=round(s24, 6),
                             generation_pj=round(gen.get(y, 0.0), 4), share_x_generation_pj=round(s24 * gen.get(y, 0.0), 4),
                             potential_before_pj=round(pot.get((t, y), 0.0), 4), under_rule='yes' if under else 'no',
                             cells_changed=n))
    for (t, sl, y), v in sorted(kf.items()):
        b = cells[(t, sl, y)]
        if abs(v - b) > 1e-12:
            rows.append(dict(country=c, model=mdir[c]['model_dir'], plant=t, year=y, time_slice=sl, value_before=b,
                             value_after=v))
    print(c, 'plants under the rule', sorted({k[0] for k in kf}), 'cells changed',
          sum(1 for r in rows if r['country'] == c), flush=True)
for path, rr, f in ((out, rows, ['country', 'model', 'plant', 'year', 'time_slice', 'value_before', 'value_after']),
                    (plants_out, prow, list(prow[0]) if prow else [])):
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, f, lineterminator='\n')
        w.writeheader()
        w.writerows(rr)
print(len(rows), 'cells')
