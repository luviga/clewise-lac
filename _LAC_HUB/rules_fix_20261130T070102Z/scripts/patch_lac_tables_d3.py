"""Step 2.2 (D3): the blend rule of lac_tables.py converts a blend share published by volume to the energy share
e = v x Hb / (v x Hb + (1 - v) x Hf) at compile time, with the lower heating values of
inputs/scenarios/fuel_heating_values.csv (printed value in Btu per US gallon x joules per Btu / litres per US gallon);
rows with basis energy pass unchanged. The table keeps the published value. The biofuel price rule reads the heating
value from the same table. Each replacement must match once. Usage: py -I patch_lac_tables_d3.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

F = M.ROOT / 'lac_tables.py'
t = F.read_text(encoding='utf-8')


def rep(old, new):
    global t
    if t.count(old) != 1:
        raise SystemExit(f'expected one match: {old[:80]!r}')
    t = t.replace(old, new)


rep('''def blend_shares(country, scenario_name, fuel, years):
    """Yearly biofuel blend share (fraction) of one fuel ('ethanol' in gasoline, 'biodiesel' in diesel) from
    inputs/scenarios/blend_shares.csv: linear between the years of the table, the first value before its first year
    and the last value after its last year. A scenario without rows takes the rows of the base scenario; a country
    and fuel without rows give 0 in every year."""
    rows = [r for r in _csv('inputs', 'scenarios', 'blend_shares.csv') if r['country'] == country and r['fuel'] == fuel]
    pts = {int(r['year']): float(r['share']) for r in rows if r['scenario'] == scenario_name}
    if not pts:
        pts = {int(r['year']): float(r['share']) for r in rows if r['scenario'] == scenario('base')}
    if not pts:
        return [0.0 for _ in years]
''', '''def fuel_lhv_mj_per_l(fuel):
    """Lower heating value of a fuel in MJ per litre from inputs/scenarios/fuel_heating_values.csv: printed value
    (Btu per US gallon) x joule_per_btu / litre_per_us_gallon / 10**6 (joules in a megajoule)."""
    for r in _csv('inputs', 'scenarios', 'fuel_heating_values.csv'):
        if r['fuel'] == fuel:
            return float(r['printed_value']) * float(r['joule_per_btu']) / float(r['litre_per_us_gallon']) / 1e6
    raise KeyError(f'fuel_heating_values.csv: no row for {fuel}')


def blend_energy_share(fuel, v):
    """Energy share of a biofuel blended at volume share v into the fuel of its blended_into column:
    e = v x Hb / (v x Hb + (1 - v) x Hf), lower heating values in MJ per litre (D3 of 30 November 2026)."""
    if v <= 0:
        return 0.0
    into = next(r['blended_into'] for r in _csv('inputs', 'scenarios', 'fuel_heating_values.csv') if r['fuel'] == fuel)
    hb, hf = fuel_lhv_mj_per_l(fuel), fuel_lhv_mj_per_l(into)
    return v * hb / (v * hb + (1.0 - v) * hf)


def blend_shares(country, scenario_name, fuel, years, as_published=False):
    """Yearly biofuel blend share (fraction of the energy) of one fuel ('ethanol' in gasoline, 'biodiesel' in diesel)
    from inputs/scenarios/blend_shares.csv: the published shares are linear between the years of the table, the
    first value before its first year and the last value after its last year; a series whose basis is volume is then
    converted each year to the energy share (blend_energy_share); basis energy passes unchanged. as_published=True
    returns the table's own shares (no conversion). A scenario without rows takes the rows of the base scenario; a
    country and fuel without rows give 0 in every year."""
    rows = [r for r in _csv('inputs', 'scenarios', 'blend_shares.csv') if r['country'] == country and r['fuel'] == fuel]
    pts = {int(r['year']): float(r['share']) for r in rows if r['scenario'] == scenario_name}
    sel = scenario_name
    if not pts:
        sel = scenario('base')
        pts = {int(r['year']): float(r['share']) for r in rows if r['scenario'] == sel}
    if not pts:
        return [0.0 for _ in years]
    bases = {r.get('basis', 'energy') or 'energy' for r in rows if r['scenario'] == sel}
    if len(bases) != 1:
        raise ValueError(f'blend_shares.csv: {country} {fuel} {sel} mixes bases {sorted(bases)}')
    conv = (not as_published) and bases == {'volume'}
''')
rep('''            out.append(pts[lo] if hi == lo else pts[lo] + (pts[hi] - pts[lo]) * (y - lo) / (hi - lo))
    return out
''', '''            out.append(pts[lo] if hi == lo else pts[lo] + (pts[hi] - pts[lo]) * (y - lo) / (hi - lo))
    return [blend_energy_share(fuel, v) for v in out] if conv else out
''')
rep('''    inputs/scenarios/biofuel_prices.csv: price per hectolitre / (0.1 x lower heating value in MJ per litre); the last
    year's price holds after it and the first year's before it."""
    rows = {int(r['year']): float(r['price_printed']) / (0.1 * float(r['lhv_mj_per_l']))
            for r in _csv('inputs', 'scenarios', 'biofuel_prices.csv') if r['fuel'] == fuel}''',
    '''    inputs/scenarios/biofuel_prices.csv: price per hectolitre / (0.1 x lower heating value in MJ per litre, from
    inputs/scenarios/fuel_heating_values.csv); the last year's price holds after it and the first year's before it."""
    lhv = fuel_lhv_mj_per_l(fuel)
    rows = {int(r['year']): float(r['price_printed']) / (0.1 * lhv)
            for r in _csv('inputs', 'scenarios', 'biofuel_prices.csv') if r['fuel'] == fuel}''')
F.write_bytes(t.encode('utf-8'))
print('patched', F.name)
