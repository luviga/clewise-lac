"""Step 4.1: inputs/history/normal_hydrology_records.csv and normal_hydrology_sources.csv from the sourcing tables of
the job (tmp folder sourcing/<Country>_records.csv and _sources.csv, written by the research agents with every value
as printed). Each value is parsed from its printed text (thousands and decimal marks of the source) and converted to
GWh (generation) or MW (capacity); the printed text and unit stay in their own columns. Groups are renamed to the
groups of the records table (group map below, one place). The Ember yearly data (archived download) is added as a
cross-check column where Ember has the same item. A check table lists, per country and year, the sum of the groups
against the printed total.

Usage: python -I build_records.py <sourcing dir> <ember csv> <check out csv>
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv  # noqa: E402
import re  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

COUNTRIES = ['CostaRica', 'DominicanRepublic', 'Ecuador', 'Guatemala', 'Honduras', 'Jamaica']
GROUP = {'hydro': 'hydro', 'geothermal': 'geothermal', 'wind': 'wind', 'solar': 'solar', 'bioenergy': 'bioenergy',
         'coal': 'coal and petcoke', 'natural_gas': 'natural gas', 'oil_products': 'oil products',
         'imports': 'imports', 'exports': 'exports', 'other': 'other', 'total_generation': 'total_generation',
         'hydro_capacity_mw': 'hydro_capacity', 'fossil_thermal': 'fossil thermal'}
# a country whose 'other' rows hold a group of their own (the agent's locator says so): Ecuador prints fossil thermal
# generation by plant technology only
OTHER_IS = {'Ecuador': 'fossil thermal'}
EMBER_NAME = {'CostaRica': 'Costa Rica', 'DominicanRepublic': 'Dominican Republic', 'Ecuador': 'Ecuador',
              'Guatemala': 'Guatemala', 'Honduras': 'Honduras', 'Jamaica': 'Jamaica'}
EMBER_VAR = {'hydro': ('Hydro', 'Generation (TWh)', 1000.0), 'wind': ('Wind', 'Generation (TWh)', 1000.0),
             'solar': ('Solar', 'Generation (TWh)', 1000.0), 'bioenergy': ('Bioenergy', 'Generation (TWh)', 1000.0),
             'coal and petcoke': ('Coal', 'Generation (TWh)', 1000.0), 'natural gas': ('Gas', 'Generation (TWh)', 1000.0),
             'oil products': ('Other fossil', 'Generation (TWh)', 1000.0),
             'total_generation': ('Total generation', 'Generation (TWh)', 1000.0),
             'hydro_capacity': ('Hydro', 'Capacity (GW)', 1000.0)}


def number(text):
    """The value of a printed number: spaces are thousands marks; with both '.' and ',' the last one is the decimal
    mark; a mark that occurs more than once is a thousands mark; a single ',' before exactly three digits is a
    thousands mark, any other single ',' a decimal mark; a single '.' is a
    decimal mark unless it is followed by exactly three digits and the text has a space (then thousands)."""
    s = str(text).strip().replace(' ', ' ')
    s = re.sub(r'(?<=\d) (?=\d)', '', s).replace(' ', '')
    if s in ('', '-', '--'):
        return 0.0
    if '.' in s and ',' in s:
        dec = '.' if s.rfind('.') > s.rfind(',') else ','
        th = ',' if dec == '.' else '.'
        s = s.replace(th, '').replace(dec, '.')
    elif s.count(',') > 1:
        s = s.replace(',', '')
    elif s.count('.') > 1:
        s = s.replace('.', '')
    elif ',' in s and re.fullmatch(r'-?\d{1,3},\d{3}', s):
        s = s.replace(',', '')  # one ',' before exactly three digits: a thousands mark (English print)
    elif ',' in s:
        s = s.replace(',', '.')
    return float(s)


def to_unit(v, unit, group):
    u = unit.strip().lower()
    if group == 'hydro_capacity':
        return v * {'mw': 1.0, 'kw': 0.001, 'gw': 1000.0}[u], 'MW'
    return v * {'gwh': 1.0, 'mwh': 0.001, 'twh': 1000.0, 'kwh': 1e-6}[u], 'GWh'


def main(src, ember, check_out):
    src = Path(src)
    em = defaultdict(dict)
    if ember and Path(ember).exists():
        for r in csv.DictReader(open(ember, encoding='utf-8')):
            if r.get('Area') not in EMBER_NAME.values():
                continue
            for g, (source, col, f) in EMBER_VAR.items():
                if r.get('Electricity source') == source and r.get(col) not in ('', None):
                    em[(r['Area'], g)][int(r['Year'])] = float(r[col]) * f
    recs, srcs, chk = [], [], []
    for c in COUNTRIES:
        f = src / f'{c}_records.csv'
        if not f.exists():
            print('no records for', c)
            continue
        for r in csv.DictReader(open(f, encoding='utf-8')):
            g = GROUP[r['group'].strip()]
            if c in OTHER_IS and g == 'other':
                g = OTHER_IS[c]
            v, u = to_unit(number(r['value']), r['unit'], g)
            e = em.get((EMBER_NAME[c], g), {}).get(int(r['year']))
            recs.append(dict(country=c, year=int(r['year']), group=g, value=round(v, 6), unit=u,
                             source_id=r['source_id'], locator=r['locator'], value_as_printed=r['value'],
                             unit_as_printed=r['unit'], ember_value=round(e, 3) if e is not None else ''))
        fs = src / f'{c}_sources.csv'
        if fs.exists():
            for r in csv.DictReader(open(fs, encoding='utf-8')):
                srcs.append({k: r.get(k, '') for k in ('source_id', 'title', 'publisher', 'year', 'url',
                                                        'retrieval_date', 'sha256')})
    # sum of the groups against the printed total
    by = defaultdict(dict)
    for r in recs:
        by[(r['country'], r['year'])][r['group']] = r['value']
    for (c, y), d in sorted(by.items()):
        if 'total_generation' not in d:
            continue
        parts = sum(v for g, v in d.items() if g not in ('total_generation', 'hydro_capacity', 'imports', 'exports'))
        chk.append(dict(country=c, year=y, sum_of_groups_gwh=round(parts, 3), printed_total_gwh=d['total_generation'],
                        difference_gwh=round(parts - d['total_generation'], 3)))
    hist = M.ROOT / 'inputs' / 'history'
    hist.mkdir(parents=True, exist_ok=True)
    recs.sort(key=lambda r: (r['country'], r['group'], r['year']))
    with open(hist / 'normal_hydrology_records.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, list(recs[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(recs)
    seen, uniq = set(), []
    for r in srcs:
        if r['source_id'] not in seen:
            seen.add(r['source_id'])
            uniq.append(r)
    with open(hist / 'normal_hydrology_sources.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, ['source_id', 'title', 'publisher', 'year', 'url', 'retrieval_date', 'sha256'],
                           lineterminator='\n')
        w.writeheader()
        w.writerows(uniq)
    with open(check_out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, ['country', 'year', 'sum_of_groups_gwh', 'printed_total_gwh', 'difference_gwh'],
                           lineterminator='\n')
        w.writeheader()
        w.writerows(chk)
    print(len(recs), 'records,', len(uniq), 'sources;', sum(1 for x in chk if abs(x['difference_gwh']) > 1), 'years '
          'whose groups differ from the printed total by more than 1 GWh')


if __name__ == '__main__':
    main(*_Msys.argv[1:4])
