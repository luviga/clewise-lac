"""Loader of the external tables that hold the values and names of the stage pipeline.

Every value and every name of a country, scenario, technology, fuel or emission that the stage pipeline
(A2 compilers, B1 runners, Stages 0 to 3) uses is read from the tables below, through this module:

  config/preparation/Config_country_codes.yaml   countries: name, code, model folder, scripts
  config/scenarios/scenario_catalogue.csv        scenarios: name, role, folder names
  config/scenarios/rules/stage_controller.csv    Stage 0 to 3 controller settings
  config/scenarios/technology_types.csv          technology groups, name tokens and prefixes
  config/scenarios/fuel_types.csv                fuel groups
  config/scenarios/emission_labels.csv           emission groups
  inputs/scenarios/scenario_values.csv           scenario targets (country, scenario, lever, year, value)
  config/compilation/Config_MOMF_T1_A.yaml       numbers of the A2 compilers (general and per country)
  config/execution/Config_MOMF_T1_AB.yaml        numbers of the B1 runners (general and per country)
  config/execution/paths.csv                     folders of the repository (areas, stage outputs, results)

Scripts in a model folder find this file by walking up from their own folder. Lookups that return a name or a
number are cached (the tables are read once per process); lookups that return a list or a dict return a new
object on every call.
Command line (used by the batch and shell files):
  python lac_tables.py solver-runs <S0|FINAL> [scenario ...]   one line per solver run: label|model|data|output
                                                (only the named scenarios when some are given)
"""
import copy
import csv
import os
import sys
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
_ALL = 'all'


def _path(*parts):
    return ROOT.joinpath(*parts)


@lru_cache(maxsize=None)
def _paths():
    with open(_path('config', 'execution', 'paths.csv'), encoding='utf-8', newline='') as fh:
        return {r['key']: r['path'] for r in csv.DictReader(fh)}


def folder_rel(key):
    """A folder of config/execution/paths.csv, relative to the repository root, with forward slashes."""
    return _paths()[key]


def folder(key):
    """A folder of config/execution/paths.csv as an absolute path."""
    return _path(*folder_rel(key).split('/'))


def area(*parts):
    """A path inside the area folder (the country folders): model paths of the tables are relative to it."""
    return folder('areas').joinpath(*parts)


def _num(text):
    """Value of a table cell, typed as the code held it: int for integer text, float for decimal text,
    a list for items separated by '|', otherwise the text."""
    s = text.strip()
    if '|' in s:
        return [_num(x) for x in s.split('|')]
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        return s


@lru_cache(maxsize=None)
def _csv(*parts):
    with open(_path(*parts), encoding='utf-8', newline='') as fh:
        return tuple(dict(r) for r in csv.DictReader(fh))


@lru_cache(maxsize=None)
def _yaml(*parts):
    with open(_path(*parts), encoding='utf-8') as fh:
        return yaml.safe_load(fh)


# ----------------------------------------------------------------------------- countries
def _countries():
    return _yaml('config', 'preparation', 'Config_country_codes.yaml')['country_data']


def countries():
    """Country names in table order."""
    return [c['name'] for c in _countries()]


def country(name):
    """The full record of one country."""
    for c in _countries():
        if c['name'] == name:
            return dict(c)
    raise KeyError(name)


def country_map(field):
    """{country name: value of field} in table order."""
    return {c['name']: c[field] for c in _countries()}


def country_table(*fields, **renamed):
    """{country name: {field: value, ...}} in table order; renamed=dict(key=field) gives a field under another key."""
    out = {}
    for c in _countries():
        rec = {f: c[f] for f in fields}
        rec.update({k: c[f] for k, f in renamed.items()})
        out[c['name']] = rec
    return out


def country_of(script_path):
    """Name of the country whose model folder holds script_path."""
    p = Path(script_path).resolve()
    for c in _countries():
        d = area(c['country_folder'], *c['model_dir'].split('/')).resolve()
        if p.parent == d:
            return c['name']
    raise KeyError(f'no country model folder holds {p}')


@lru_cache(maxsize=None)
def country_value(name, field):
    """One field of one country."""
    return country(name)[field]


def model_path(name):
    """Model folder of a country, relative to the area folder (paths table key areas), with forward slashes."""
    c = country(name)
    return c['country_folder'] + '/' + c['model_dir']


# ----------------------------------------------------------------------------- scenarios
def _scen_rows():
    return _csv('config', 'scenarios', 'scenario_catalogue.csv')


@lru_cache(maxsize=None)
def scenario(role):
    """Scenario name of a role (base, ndc, lts, or the role of an older name)."""
    for r in _scen_rows():
        if r['role'] == role:
            return r['scenario']
    raise KeyError(role)


def scenarios(group='in_use'):
    """Scenario names of a group, in catalogue order (group 'in_use': the three scenarios the pipeline runs)."""
    return [r['scenario'] for r in _scen_rows() if group in r['groups'].split('|')]


# ----------------------------------------------------------------------------- stage controller
def _ctl_rows():
    return _csv('config', 'scenarios', 'rules', 'stage_controller.csv')


@lru_cache(maxsize=None)
def _controller(name, stage, country):
    for r in _ctl_rows():
        if r['name'] == name and r['stage'] in (stage, _ALL) and r['country'] == country:
            v = _num(r['value'])
            return tuple(v) if isinstance(v, list) else v
    raise KeyError(f'{name} (stage {stage}, country {country})')


def controller(name, stage=_ALL, country=_ALL):
    """A Stage 0 to 3 controller setting (the row of the stage, or of all stages; of the country, or of all)."""
    v = _controller(name, stage, country)
    return list(v) if isinstance(v, tuple) else v


def controller_list(name, stage=_ALL, country=_ALL):
    """A controller setting that holds a list (items separated by '|'), always as a list."""
    v = controller(name, stage, country)
    return v if isinstance(v, list) else [v]


def controller_by_country(name, stage=_ALL):
    """{country: value} of a setting written once per country, in the order of the rows."""
    return {r['country']: _num(r['value']) for r in _ctl_rows()
            if r['name'] == name and r['stage'] in (stage, _ALL) and r['country'] != _ALL}


# ----------------------------------------------------------------------------- scenario values
def _value_rows():
    return _csv('inputs', 'scenarios', 'scenario_values.csv')


def scenario_values(lever, country=_ALL, scenario_role=None):
    """{scenario name: {year: value}} of one lever for one country ('all': the general rows).
    Only the rows written for that country; no fallback to the general rows."""
    out = {}
    roles = {r['scenario']: r['role'] for r in _scen_rows()}
    for r in _value_rows():
        if r['lever'] != lever or r['country'] != country:
            continue
        if scenario_role is not None and roles.get(r['scenario']) != scenario_role:
            continue
        out.setdefault(r['scenario'], {})[int(r['year'])] = _num(r['value'])
    return out


def fuel_lhv_mj_per_l(fuel):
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


def blend_volume_share(fuel, e):
    """Volume share of a biofuel whose energy share in the blended fuel is e (inverse of blend_energy_share)."""
    if e <= 0:
        return 0.0
    into = next(r['blended_into'] for r in _csv('inputs', 'scenarios', 'fuel_heating_values.csv') if r['fuel'] == fuel)
    hb, hf = fuel_lhv_mj_per_l(fuel), fuel_lhv_mj_per_l(into)
    return e * hf / (e * hf + (1.0 - e) * hb)


def _line(pts, y):
    """Value of year y on the straight lines between the points {year: value}: the first value before the first
    year, the last value after the last year."""
    ks = sorted(pts)
    if y <= ks[0]:
        return pts[ks[0]]
    if y >= ks[-1]:
        return pts[ks[-1]]
    lo = max(k for k in ks if k <= y)
    hi = min(k for k in ks if k >= y)
    return pts[lo] if hi == lo else pts[lo] + (pts[hi] - pts[lo]) * (y - lo) / (hi - lo)


def _blend_rows(country, scenario_name, fuel):
    """(rows of the scenario or, without any, of the base scenario; their basis) of blend_shares.csv."""
    rows = [r for r in _csv('inputs', 'scenarios', 'blend_shares.csv') if r['country'] == country and r['fuel'] == fuel]
    own = [r for r in rows if r['scenario'] == scenario_name]
    sel = own or [r for r in rows if r['scenario'] == scenario('base')]
    bases = {r.get('basis', 'energy') or 'energy' for r in sel}
    if len(bases) > 1:
        raise ValueError(f'blend_shares.csv: {country} {fuel} {scenario_name} mixes bases {sorted(bases)}')
    return sel, (bases.pop() if bases else 'energy'), bool(own)


def blend_shares(country, scenario_name, fuel, years, as_published=False):
    """Yearly biofuel blend share (fraction of the energy) of one fuel ('ethanol' in gasoline, 'biodiesel' in diesel)
    from inputs/scenarios/blend_shares.csv: the published shares are linear between the years of the table, the
    first value before its first year and the last value after its last year; a series whose basis is volume is then
    converted each year to the energy share (blend_energy_share); basis energy passes unchanged. as_published=True
    returns the table's own shares (no conversion). A scenario without rows takes the rows of the base scenario; a
    country and fuel without rows give 0 in every year.
    Start year (decision D1 of 6 December 2026, scenario_start_year of the stage controller): a scenario other than
    the base takes the base share in every year up to scenario_start_year, except a year its own table holds with a
    source id (a published value dated there); after that year its line starts from its value of scenario_start_year
    and runs through its own rows of the later years."""
    sel, basis, own = _blend_rows(country, scenario_name, fuel)
    if not sel:
        return [0.0 for _ in years]
    conv = basis == 'volume'
    pts = {int(r['year']): float(r['share']) for r in sel}
    if own and scenario_name != scenario('base'):
        s = int(controller('scenario_start_year'))
        dated = {int(r['year']): float(r['share']) for r in sel if int(r['year']) <= s and (r.get('source_id') or '').strip()}
        bsel, bbasis, _ = _blend_rows(country, scenario('base'), fuel)

        def base_in_basis(y):
            if not bsel:
                return 0.0
            v = _line({int(r['year']): float(r['share']) for r in bsel}, y)
            if bbasis == basis:
                return v
            e = blend_energy_share(fuel, v) if bbasis == 'volume' else v
            return blend_volume_share(fuel, e) if basis == 'volume' else e
        later = {y: v for y, v in pts.items() if y > s}
        anchor = dated.get(s, base_in_basis(s))
        line = dict(later)
        line[s] = anchor
        raw = [dated[int(y)] if int(y) in dated else (base_in_basis(int(y)) if int(y) <= s else _line(line, int(y)))
               for y in years]
    else:
        raw = [_line(pts, int(y)) for y in years]
    return [blend_energy_share(fuel, v) for v in raw] if (conv and not as_published) else raw


def biofuel_prices_gj(fuel, years):
    """Import-parity price of a biofuel in US$ per GJ (million US$ per PJ) by year, from
    inputs/scenarios/biofuel_prices.csv: price per hectolitre / (0.1 x lower heating value in MJ per litre, from
    inputs/scenarios/fuel_heating_values.csv); the last year's price holds after it and the first year's before it."""
    lhv = fuel_lhv_mj_per_l(fuel)
    rows = {int(r['year']): float(r['price_printed']) / (0.1 * lhv)
            for r in _csv('inputs', 'scenarios', 'biofuel_prices.csv') if r['fuel'] == fuel}
    ks = sorted(rows)
    return [rows[min(max(int(y), ks[0]), ks[-1])] for y in years]


def _blend_by_year(country, scenario_name, fuel, par):
    ys = sorted({int(y) for y in par['y']})
    return dict(zip(ys, blend_shares(country, scenario_name, fuel, ys)))


def apply_blend_rules(country, scenario_name, stable, digits):
    """Blend rules of the B1 runners, from inputs/scenarios/blend_shares.csv (shares) and biofuel_prices.csv (prices),
    on the parameter dictionaries of one scenario (lists r, t, f, e, m, y, value). Nothing changes in a year whose
    share is 0, so a scenario with no blend is left as compiled.
      blend_mixer   (technology_types.csv, value fuel|fossil input|bio input): InputActivityRatio of the fossil
                    input = 1 - b and of the biofuel input = b per unit of blended fuel;
      gasoline_blend, diesel_blend (with emission_labels.csv): emission factors x (1 - b), the fossil share of
                    the blended fuel (ethanol share for gasoline, biodiesel share for diesel);
      blend_supply  (value fuel): VariableCost of the supply technology = (1 - b) x its cost + b x the biofuel
                    import-parity price.
    Returns {fuel: {year: share}} of the fuels the scenario blends."""
    used = {}
    mixers = tech_map('blend_mixer', country)
    for tech, spec in mixers.items():
        fuel, fossil, bio = spec[0], spec[1], spec[2]
        par = stable['InputActivityRatio']
        sh = _blend_by_year(country, scenario_name, fuel, par)
        for i, t in enumerate(par['t']):
            if t != tech:
                continue
            b = sh[int(par['y'][i])]
            if par['f'][i] == fossil:
                par['value'][i] = round(1.0 - b, digits)
            elif par['f'][i] == bio:
                par['value'][i] = round(b, digits)
        used[fuel] = sh
    for group, fuel in (('gasoline_blend', 'ethanol'), ('diesel_blend', 'biodiesel')):
        emap = emission_map(group, country)
        if not emap:
            continue
        par = stable['EmissionActivityRatio']
        sh = _blend_by_year(country, scenario_name, fuel, par)
        if not any(v > 0 for v in sh.values()):
            continue
        for i, t in enumerate(par['t']):
            if t in emap and par['e'][i] in emap[t]:
                b = sh[int(par['y'][i])]
                if b > 0:
                    par['value'][i] = round(float(par['value'][i]) * (1.0 - b), digits)
        used[fuel] = sh
    supply = tech_map('blend_supply', country)
    if supply:
        par = stable['VariableCost']
        for tech, fuel in supply.items():
            sh = _blend_by_year(country, scenario_name, fuel, par)
            if not any(v > 0 for v in sh.values()):
                continue
            ys = sorted(sh)
            price = dict(zip(ys, biofuel_prices_gj(fuel, ys)))
            for i, t in enumerate(par['t']):
                if t == tech:
                    y = int(par['y'][i])
                    b = sh[y]
                    if b > 0:
                        par['value'][i] = round((1.0 - b) * float(par['value'][i]) + b * price[y], digits)
            used[fuel] = sh
    return used


# ----------------------------------------------------------------------------- start year (decision D1)
def start_year_exceptions(model=None):
    """Rows of config/scenarios/rules/start_year_exceptions.csv (of one model when given): keys that a scenario other
    than the base keeps different from the base up to scenario_start_year, because a published document dates the
    value there."""
    rows = _csv('config', 'scenarios', 'rules', 'start_year_exceptions.csv')
    return [dict(r) for r in rows if model is None or r['model'] == model]


def is_start_year_exception(rows, scenario_name, parameter, year, technology='', fuel='', emission=''):
    """True when a row of start_year_exceptions (rows) holds the key: same scenario and parameter, the year within
    its first and last year, and each of its technology, fuel and emission empty or equal."""
    y = int(float(year))
    for r in rows:
        if r['scenario'] != scenario_name or r['parameter'] != parameter:
            continue
        if not int(r['first_year']) <= y <= int(r['last_year']):
            continue
        if all(not r[c] or r[c] == v for c, v in (('technology', technology), ('fuel', fuel), ('emission', emission))):
            return True
    return False


def model_of_folder(folder):
    """Model name of config/gates/models.csv whose path is the given folder (absolute, or relative to the root)."""
    p = Path(folder).resolve()
    for r in _csv('config', 'gates', 'models.csv'):
        if area(*r['path'].split('/')).resolve() == p:
            return r['model']
    for r in _csv('config', 'gates', 'models.csv'):  # a copy of the model folders under another root
        if p.as_posix().endswith('/' + r['path'].strip('/')):
            return r['model']
    raise KeyError(f'models.csv: no model at {p}')


def policy_start_year(year, scenario_name):
    """Year from which a measure of a scenario other than the base may move away from the base: the later of the
    configured year and scenario_start_year (decision D1); the base scenario keeps the configured year, and a cell
    that holds no number is returned as it is."""
    try:
        y = int(float(year))
    except (TypeError, ValueError):
        return year
    if scenario_name == scenario('base'):
        return y
    return max(y, int(controller('scenario_start_year')))


def _copy_years(stable, src, dst, y_lo, y_hi, defaults, keep):
    """In stable[dst], every value of a year y_lo < y <= y_hi takes the value of stable[src] for the same parameter and
    indices (keep(par, row dict, i) True: the value stays). A row src lacks takes the default the data file declares;
    a src row dst lacks is appended for every year of the src row (src value inside the years, the default outside),
    as the printer writes rows by position. Returns the values changed."""
    n = 0
    for par, d in stable[dst].items():
        b = stable[src].get(par)
        if b is None or 'y' not in d or 'value' not in d:
            continue
        keys = [k for k in d if k not in ('y', 'value')]
        if keys != [k for k in b if k not in ('y', 'value')]:
            continue
        dflt = float(defaults.get(par, 0.0))
        dflt = int(dflt) if dflt >= 0 else dflt  # the default the data file declares (the runners write its integer part)

        def ident(dd, i):
            return tuple(dd[k][i] for k in keys)
        bmap, brows = {}, {}
        for i in range(len(b['value'])):
            bmap[(ident(b, i), int(float(b['y'][i])))] = b['value'][i]
            brows.setdefault(ident(b, i), []).append(i)
        seen = set()
        for i in range(len(d['value'])):
            k = ident(d, i)
            seen.add(k)
            y = int(float(d['y'][i]))
            if not y_lo < y <= y_hi or keep(par, d, i):
                continue
            want = bmap.get((k, y), dflt)
            try:
                same = abs(float(d['value'][i]) - float(want)) <= 1e-12
            except (TypeError, ValueError):
                same = d['value'][i] == want
            if not same:
                d['value'][i] = want
                n += 1
        for k, idx in brows.items():
            if k in seen:
                continue
            if not any(y_lo < int(float(b['y'][i])) <= y_hi and abs(float(b['value'][i]) - float(dflt)) > 1e-12
                       for i in idx):
                continue
            for i in idx:
                for c in keys:
                    d[c].append(b[c][i])
                y = int(float(b['y'][i]))
                d['y'].append(b['y'][i])
                d['value'].append(b['value'][i] if y_lo < y <= y_hi else dflt)
                n += int(y_lo < y <= y_hi)
    return n


def apply_start_year_rule(stable, model, defaults):
    """Start-year rule of the B1 runners (decision D1 of 6 December 2026): in every scenario other than the base, every
    value of a year up to scenario_start_year takes the value of the base scenario for the same parameter and indices,
    except the keys of start_year_exceptions; and the LTS scenario takes the NDC value in every year after
    scenario_start_year up to lts_equals_ndc_until (rule of 30 November 2026, kept by the lines that now start at the
    start year). stable: {scenario: {parameter: {index letter: [..], 'y': [..], 'value': [..]}}} as the runners hold
    it; defaults: {parameter: default of the runner's default table}. A row the source lacks takes, in those years,
    the default the data file declares (the runners write the integer part of a default that is not negative); a
    source row the scenario lacks is appended for every year of the row (source value in those years, the default
    outside), as the printer writes rows by position. Parameters without a year are left as they are.
    Returns {scenario: values changed}."""
    s = int(controller('scenario_start_year'))
    base, ndc, lts = scenario('base'), scenario('ndc'), scenario('lts')
    until = int(float(controller('lts_equals_ndc_until', '1')))
    exc = start_year_exceptions(model)
    out = {}
    if base not in stable:
        return out
    for sc in stable:
        if sc == base:
            continue

        def keep(par, d, i, sc=sc):
            return is_start_year_exception(exc, sc, par, d['y'][i], d['t'][i] if 't' in d else '',
                                           d['f'][i] if 'f' in d else '', d['e'][i] if 'e' in d else '')
        out[sc] = _copy_years(stable, base, sc, -10 ** 9, s, defaults, keep)
    if lts in stable and ndc in stable:
        out[lts + ' from ' + ndc] = _copy_years(stable, ndc, lts, s, until, defaults, lambda par, d, i: False)
    return out


def scenario_value_overrides(lever):
    """{country: {scenario name: {year: value}}} of the countries that have their own rows of a lever."""
    names = []
    for r in _value_rows():
        if r['lever'] == lever and r['country'] != _ALL and r['country'] not in names:
            names.append(r['country'])
    return {c: scenario_values(lever, c) for c in names}


# ----------------------------------------------------------------------------- technologies, fuels, emissions
@lru_cache(maxsize=None)
def _group_cached(table, group, country):
    rows = _csv('config', 'scenarios', table)
    key = {'technology_types.csv': 'technology', 'fuel_types.csv': 'fuel', 'emission_labels.csv': 'emission'}[table]
    out = tuple(r[key] for r in rows if r['group'] == group and r['country'] in (country, _ALL))
    if not out:
        raise KeyError(f'{table}: group {group} for {country}')
    return out


def _group(table, group, country):
    return list(_group_cached(table, group, country))


def techs(group, country=_ALL):
    """Technology names, name tokens or name prefixes of a group, in table order."""
    return _group('technology_types.csv', group, country)


@lru_cache(maxsize=None)
def tech(group, country=_ALL):
    """The single technology name, token or prefix of a group."""
    v = techs(group, country)
    if len(v) != 1:
        raise KeyError(f'technology group {group} holds {len(v)} names')
    return v[0]


def fuels(group, country=_ALL):
    return _group('fuel_types.csv', group, country)


@lru_cache(maxsize=None)
def fuel(group, country=_ALL):
    v = fuels(group, country)
    if len(v) != 1:
        raise KeyError(f'fuel group {group} holds {len(v)} names')
    return v[0]


def emissions(group, country=_ALL):
    return _group('emission_labels.csv', group, country)


@lru_cache(maxsize=None)
def emission(group, country=_ALL):
    v = emissions(group, country)
    if len(v) != 1:
        raise KeyError(f'emission group {group} holds {len(v)} names')
    return v[0]


def tech_map(group, country=_ALL, value_field='value'):
    """{technology: value} of a group whose rows carry a value (number or text)."""
    rows = _csv('config', 'scenarios', 'technology_types.csv')
    return {r['technology']: _num(r[value_field]) for r in rows
            if r['group'] == group and r['country'] in (country, _ALL)}


def emission_map(group, country=_ALL):
    """{technology: [emission, ...]} of a group of the emission label table."""
    out = {}
    for r in _csv('config', 'scenarios', 'emission_labels.csv'):
        if r['group'] == group and r['country'] in (country, _ALL):
            out.setdefault(r['technology'], []).append(r['emission'])
    return out


# ----------------------------------------------------------------------------- stage numbers (A2, B1)
_STAGE_FILES = {'compilation': ('config', 'compilation', 'Config_MOMF_T1_A.yaml'),
                'execution': ('config', 'execution', 'Config_MOMF_T1_AB.yaml')}


def stage_values(stage, country):
    """Numbers of the A2 ('compilation') or B1 ('execution') scripts: the general section, updated by the
    country's section."""
    d = _yaml(*_STAGE_FILES[stage])
    out = copy.deepcopy(d.get('general') or {})
    out.update(copy.deepcopy((d.get('countries') or {}).get(country) or {}))
    return out


# ----------------------------------------------------------------------------- solver runs
def solver_runs(tag, only=None):
    """(label, model file, data file, output file) of every solver run of a stage (S0 or FINAL), relative to the
    repository root with the operating system's separator, for the countries and scenarios of the tables whose
    data file exists (only the scenarios of only, when given: BAU FINAL is solved before the NDC and LTS FINAL files
    take its builds, LAC_RUN_FIX2)."""
    runs = []
    for c in countries():
        mdir = Path(*folder_rel('areas').split('/'), *model_path(c).split('/'))
        model = mdir / country(c)['osemosys_file']
        for s in scenarios():
            if only and s not in only:
                continue
            name = f'{s}_{tag}_0'
            data = mdir / 'Executables' / name / f'{name}.txt'
            if not _path(data).exists() or not _path(model).exists():
                continue
            out = mdir / 'Executables' / name / f'{name}_output.txt'
            runs.append((f'{c} {s}_{tag}', str(model), str(data), str(out)))
    return runs


def _main(argv):
    if len(argv) >= 3 and argv[1] == 'solver-runs':
        for r in solver_runs(argv[2], argv[3:]):
            print('|'.join(r))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(_main(sys.argv))
