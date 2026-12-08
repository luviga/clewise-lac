"""Step 5: how the power plants of the LAC_RUN_FIX FINAL solves use the room between their activity lower and upper
limits after history_end_year: per model, scenario and year, the output above the floors of the plants whose output
costs nothing (no VariableCost and no input fuel in the year) and of the other plants, as shares of the plant floors.
Usage: python -I headroom_used.py <before root> <out csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
_Msys.path.insert(0, str(M.ROOT))
import csv  # noqa: E402
import pickle  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402


def main(before, out):
    before = Path(before)
    last = int(LT.controller('history_end_year'))
    rows = []
    for m in S4.models(M.ROOT):
        if m.get('stage3') != 'yes':
            continue
        for sc in LT.scenarios():
            data = before / S4.data_path(M.ROOT, m, sc).relative_to(M.ROOT)
            pk = Path(str(data).replace('.txt', '_output.txt.extract.pkl'))
            if not pk.exists():
                continue
            df = S4.DataFile(data)
            res = pickle.load(open(pk, 'rb'))['res']
            act = defaultdict(float)
            for (r, t, y), v in res['TotalTechnologyAnnualActivity']:
                act[(t, int(y))] += v
            vc = defaultdict(float)
            for k, (_, _, v) in df.cells('VariableCost').items():
                vc[(k[1], int(k[3]))] = max(vc[(k[1], int(k[3]))], abs(v))
            ins = defaultdict(float)
            for k, (_, _, v) in df.cells('InputActivityRatio').items():
                ins[(k[1], int(k[4]))] = max(ins[(k[1], int(k[4]))], v)
            lo = {(k[1], int(k[2])): v for k, (_, _, v) in df.cells('TotalTechnologyAnnualActivityLowerLimit').items()}
            plants = [t for t in S4.technologies(df) if S4.is_power_plant(t)]
            for y in sorted({int(x) for x in df.years}):
                if y <= last:
                    continue
                fl = sum(lo.get((t, y), 0.0) for t in plants)
                fe = ne = 0.0
                for t in plants:
                    e = max(0.0, act.get((t, y), 0.0) - lo.get((t, y), 0.0))
                    if vc.get((t, y), 0.0) == 0 and ins.get((t, y), 0.0) == 0:
                        fe += e
                    else:
                        ne += e
                rows.append(dict(model=m['model'], scenario=sc, year=y, plant_floors_pj=round(fl, 4),
                                 free_above_floor_pj=round(fe, 4), other_above_floor_pj=round(ne, 4),
                                 free_share=round(fe / fl, 5) if fl else '', other_share=round(ne / fl, 5) if fl else ''))
    with open(out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    for m in sorted({r['model'] for r in rows}):
        rr = [r for r in rows if r['model'] == m and r['plant_floors_pj']]
        print(m, 'largest free share', max(r['free_share'] for r in rr), 'largest other share',
              max(r['other_share'] for r in rr))


if __name__ == '__main__':
    main(*_Msys.argv[1:3])
