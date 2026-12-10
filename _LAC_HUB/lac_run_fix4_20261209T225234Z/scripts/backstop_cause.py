"""Step 1.1: what the backstop supplies and which limits make it needed.

For every FINAL and Stage 4 data file with a solved output in the 'before' copy (LAC_RUN_FIX), reads the solved
production of every technology whose VariableCost, FixedCost or CapitalCost is at or above the backstop cost; for the
files where it runs, runs the P propagation of the suite (gates.layers.propagate) on the data file with the backstop
held at 0 and lists, per year: the fuel the backstop gives, the solved backstop amount, the least requirement of that
fuel (demand plus the least use of its users after propagation), the most supply without the backstop, and the users
whose least activity (activity lower limits, pushed along the chain) makes up the requirement.

Also gives, from the Stage 0 solve of the scenario the file starts from, the plant need of the year under the rule
of LAC_RUN_FIX (tracked STAGE0_DENOMINATORS.xlsx of that run) and under the rule of this job
(stage0_collect_outputs.delivery as changed in step 1), the non-plant supply share of the anchor year and the most
non-plant supply its limits allow.

Usage: python -I backstop_cause.py <before root> <out csv>   (every solved folder of the before copy is scanned)
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
_Msys.path.insert(0, str(M.ROOT))
import csv  # noqa: E402
import pickle  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from gates import gmpl, config as C  # noqa: E402
from gates.view import View  # noqa: E402
from gates.layers import propagate  # noqa: E402
import stage0_collect_outputs as S0  # noqa: E402

MODELS = {'CostaRica': 'CostaRica/CR_ENERGY/t1_confection', 'DominicanRepublic': 'DominicanRepublic/RD_ENERGY',
          'Ecuador': 'Ecuador/ECU_Energy', 'Guatemala': 'Guatemala/GUA_ENERGY', 'Honduras': 'Honduras/HON_ENERGY',
          'Jamaica': 'Jamaica/JAM_ENERGY'}


def backstops(v, cost_hi):
    out = set()
    for p in ('VariableCost', 'FixedCost', 'CapitalCost'):
        for k, x in v.explicit(p).items():
            if x is not None and x >= cost_hi:
                out.add(k[0])
    return out


def main(before, out):
    before = Path(before)
    thr = C.thresholds(M.ROOT)
    cost_hi = float(thr['backstop_cost_at_or_above'])
    den = pd.read_excel(M.ROOT / '_STAGE0_OUTPUT' / 'STAGE0_DENOMINATORS.xlsx', sheet_name='ALL')
    old_need = {(r.Country, str(r.Scenario).replace('_S0', ''), int(r.Year)): r.Plant_Need_Delivered_PJ
                for r in den.itertuples()}
    rows, scanned = [], 0
    new_need = {}
    for country, mp in MODELS.items():
        ex = before / mp / 'Executables'
        dims = gmpl.model_dims(str(M.ROOT / mp / 'OSeMOSYS_Model.txt'))
        for d0 in sorted(ex.glob('*_FINAL_0')):
            folder = d0.name
            pkl = d0 / f'{folder}_output.txt.extract.pkl'
            data = d0 / f'{folder}.txt'
            if not pkl.exists():
                continue
            scanned += 1
            res = pickle.load(open(pkl, 'rb'))['res']
            prod = defaultdict(float)
            d = None
            for (r, t, f, y), x in res['ProductionByTechnologyAnnual']:
                if 'BACKSTOP' in t.upper() or x > 0:
                    prod[(t, f, int(y))] += x
            d = gmpl.read_data(str(data), dims)
            v = View(d, d.sets['REGION'][0], thr)
            bs = backstops(v, cost_hi)
            used = {k: x for k, x in prod.items() if k[0] in bs and x > 1e-9}
            if not used:
                continue
            act0 = v.own_activity_bounds()
            for t in bs:
                for y in v.years:
                    act0[(t, y)] = (0.0, 0.0)
            base = folder.split('_')[0]
            if base == 'LTSOPT':
                base = 'LTS'
            if (country, base) not in new_need:
                s0 = M.ROOT / mp / 'Executables' / f'{base}_S0_0'
                dy, _ = S0.delivery(s0 / f'{base}_S0_0_output.txt', s0 / f'{base}_S0_0.txt')
                new_need[(country, base)] = {r['Year']: r for r in dy}
            for (t, f, y), x in sorted(used.items()):
                lo, hi, R, S, pr, use = propagate(v, str(y), act0)
                users = sorted(((lo[u] * r, u) for u, r in use.get(f, [])), reverse=True)
                producers = sorted(((hi[u] * r, u) for u, r in pr.get(f, []) if u not in bs), reverse=True)
                nn = new_need[(country, base)].get(y, {})
                rows.append(dict(
                    model=mp.split('/')[1], scenario_folder=folder, technology=t, fuel=f, year=y,
                    solved_backstop_pj=round(x, 6), least_requirement_pj=round(R.get(f, 0.0), 6),
                    most_supply_without_backstop_pj=round(S.get(f, 0.0), 6),
                    gap_pj=round(R.get(f, 0.0) - S.get(f, 0.0), 6),
                    largest_least_uses='|'.join(f'{u}:{a:.4f}' for a, u in users[:8] if a > 0),
                    largest_most_supply='|'.join(f'{u}:{a:.4f}' for a, u in producers[:6]),
                    stage0_scenario=f'{base}_S0', stage0_delivered_pj=round(nn.get('Delivered_PJ', 0.0), 6),
                    nonplant_share_anchor=round(nn.get('NonPlant_Share_Anchor', 0.0), 6),
                    nonplant_most_pj=round(nn['NonPlant_Most_PJ'], 6) if nn.get('NonPlant_Most_PJ') != '' else '',
                    plant_need_rule_before_pj=round(old_need.get((country, base, y), float('nan')), 6),
                    plant_need_rule_after_pj=round(nn.get('Plant_Need_Delivered_PJ', 0.0), 6),
                    cause=('the plant need rule (stage0_collect_outputs.delivery, LAC_RUN_FIX step 3) held the '
                           'non-plant supply at its anchor-year share of delivered electricity, above what its '
                           'activity limits allow in this year; the plants, sized from that need with the upper '
                           'factor of the controller, cannot meet the least use of the electric end uses')))
                print(folder, y, rows[-1]['gap_pj'], flush=True)
    with open(out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0]) if rows else ['model'], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print('scanned', scanned, 'solved folders;', len(rows), 'rows')


if __name__ == '__main__':
    main(_Msys.argv[1], _Msys.argv[2])
