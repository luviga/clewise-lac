"""For the Discussion: growth_2025_vs_record.csv, per energy model and plant group (and total), the 2024 to 2025 change
of the operator record (inputs/history/normal_hydrology_records.csv, GWh; record groups that cover several plant
groups are compared with the sum of those groups) beside the change of BAU plant generation of this run
(results_summary.csv, PJ), both as a ratio 2025 / 2024. Usage: python -I growth_vs_record.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

sys.path.insert(0, str(M.ROOT))
import normal_hydrology as NHY  # noqa: E402

MODEL_OF = {'CostaRica': 'CR_ENERGY', 'DominicanRepublic': 'RD_ENERGY', 'Ecuador': 'ECU_Energy',
            'Guatemala': 'GUA_ENERGY', 'Honduras': 'HON_ENERGY', 'Jamaica': 'JAM_ENERGY'}
rec = NHY.records()
gm = NHY.group_map()
summ = {(r['model'], int(r['year'])): r for r in csv.DictReader(open(M.JOB / 'results_summary.csv', encoding='utf-8'))
        if r['scenario'] == 'BAU' and not r['case']}
rows = []
for c, mo in MODEL_OF.items():
    m24, m25 = summ.get((mo, 2024)), summ.get((mo, 2025))
    if not m24 or not m25:
        continue
    for g, ys in sorted(rec[c].items()):
        if g in ('hydro_capacity', 'imports', 'exports', 'other') or 2024 not in ys or 2025 not in ys:
            continue
        pgs = NHY.plant_groups_of(c, g, gm) if g != 'total_generation' else None
        if pgs is None:
            a = sum(float(v or 0) for k, v in m24.items() if k.startswith('gen_pj_'))
            b = sum(float(v or 0) for k, v in m25.items() if k.startswith('gen_pj_'))
        else:
            a = sum(float(m24.get(f'gen_pj_{p}') or 0) for p in pgs)
            b = sum(float(m25.get(f'gen_pj_{p}') or 0) for p in pgs)
        rows.append(dict(country=c, model=mo, record_group=g, record_2024_gwh=ys[2024], record_2025_gwh=ys[2025],
                         record_ratio=round(ys[2025] / ys[2024], 4) if ys[2024] else '',
                         model_2024_pj=round(a, 4), model_2025_pj=round(b, 4),
                         model_ratio=round(b / a, 4) if a else '',
                         record_2025_pj=round(ys[2025] * 0.0036, 4)))
with open(M.JOB / 'growth_2025_vs_record.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('growth_2025_vs_record.csv', len(rows))
