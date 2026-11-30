"""Step 2.1 and 2.3 (D3): blend_shares.csv gets a basis column (volume or energy, from each row's source text);
biofuel_prices.csv loses its heating value columns (the rule reads fuel_heating_values.csv); the Ecuador rows cite
the decrees that set the blend (source_id ECU-D675 and ECU-D1303). Line endings are kept.
Basis: Costa Rica CR-T020 and CR-T021 (NDC 3.0 p.41, "by volume"), Guatemala GUA-T014 (NDC 3.0 p.46, E10) and the
Ecuador and Jamaica rows are volume shares; Honduras HON-T024 (NDC 3.0 p.27, share of transport final energy) is an
energy share. A country and fuel carry one basis in every row (their BAU rows too).
Usage: py -I step2_blend_tables.py [--dry-run]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import io
import sys

DRY = '--dry-run' in sys.argv
BASIS = {'CostaRica': 'volume', 'Guatemala': 'volume', 'Honduras': 'energy', 'Ecuador': 'volume', 'Jamaica': 'volume'}
SRC = {('Ecuador', 'ethanol'): 'ECU-D675', ('Ecuador', 'biodiesel'): 'ECU-D1303'}


def rw(rel, fn):
    p = M.ROOT / rel
    raw = p.read_bytes().decode('utf-8')
    crlf = '\r\n' in raw
    rows = list(csv.reader(io.StringIO(raw, newline='')))
    rows = fn(rows)
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\r\n' if crlf else '\n').writerows(rows)
    if not DRY:
        p.write_bytes(buf.getvalue().encode('utf-8'))
    return rows


def blends(rows):
    h = rows[0]
    if 'basis' in h:
        raise SystemExit('blend_shares.csv has a basis column already')
    i_share = h.index('share')
    out = [h[:i_share + 1] + ['basis'] + h[i_share + 1:]]
    ix = {c: j for j, c in enumerate(h)}
    n = 0
    for r in rows[1:]:
        c, f = r[ix['country']], r[ix['fuel']]
        if (c, f) in SRC and not r[ix['source_id']]:
            r[ix['source_id']] = SRC[(c, f)]
            n += 1
        out.append(r[:i_share + 1] + [BASIS[c]] + r[i_share + 1:])
    print('blend_shares.csv: basis column added;', n, 'Ecuador rows cite their decree')
    return out


def prices(rows):
    h = rows[0]
    drop = [h.index('lhv_mj_per_l'), h.index('lhv_source_id')]
    ix = {c: j for j, c in enumerate(h)}
    out = []
    for k, r in enumerate(rows):
        if k:
            r[ix['note']] = (r[ix['note']]
                             .replace('AFDC fuel properties p.1: biodiesel (B100) lower heating value 119550 Btu per US '
                                      'gallon = 33.32 MJ per litre; ',
                                      'lower heating value of the fuel heating value table (AFDC fuel properties p.1, '
                                      'biodiesel B100 119,550 Btu per US gallon); ')
                             .replace('AFDC fuel properties p.1: ethanol (E100) lower heating value 76330 Btu per US '
                                      'gallon = 21.27 MJ per litre; ',
                                      'lower heating value of the fuel heating value table (AFDC fuel properties p.1, '
                                      'ethanol E100 76,330 Btu per US gallon); '))
        out.append([v for j, v in enumerate(r) if j not in drop])
    print('biofuel_prices.csv: heating value columns removed (read from fuel_heating_values.csv)')
    return out


rw('inputs/scenarios/blend_shares.csv', blends)
rw('inputs/scenarios/biofuel_prices.csv', prices)
