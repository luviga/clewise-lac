"""Step 7.1: published_totals_comparison.csv, one row per published total of the three wave 1 sector_targets.csv tables
(figures and levels in kt CO2e, not measures) and year, beside the same quantity in the solved sector models (NDC and
LTS) and the document's own reference or baseline value (work/doc_references.csv, read from the documents). A cut
against BAU is compared with the model BAU minus the scenario; a level with the scenario itself. Totals no sector model
of this job holds (economy-wide, energy and cement) carry no model value. Published totals are compared only; they
drive no input. Also the Ecuador waste figure of decision D4 of the original brief (no longer a target) with its
derivation, and the Jamaica waste reference projection.
Usage: python -I comparison_table.py <emissions.csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

HUB = M.ROOT / '_LAC_HUB'
em = defaultdict(float)
for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')):
    em[(r['model'], r['scenario'], r['emission'], int(r['year']))] += float(r['value'])
labels_of = defaultdict(set)
for (m, s, e, y) in em:
    labels_of[m].add(e)
# model emission units: kt for ECU_AGR and ECU_USCUSS, Mt for the others (wave 1 jobs, sector_targets.csv)
KT_MODELS = {'ECU_AGR', 'ECU_USCUSS'}
DOC = {'DR-01': 'Dominican Republic NDC 3.0 (2025)', 'ECU-03': 'Ecuador PLANMICC 2024-2070',
       'JAM-01': 'Jamaica NDC 3.0 (2025)', 'JAM-02': 'Jamaica LT-LEDS 2050'}
refs = {}
for r in csv.DictReader(open(M.JOB / 'work' / 'doc_references.csv', encoding='utf-8')):
    for vid in r['value_id'].split('|'):
        refs[vid] = r


def model_value(model, labels, scen, year):
    if not model or model not in labels_of:
        return None
    labs = labels if labels else sorted(e for e in labels_of[model] if e.upper().startswith('CO2E'))
    vals = [em.get((model, scen, e, year)) for e in labs]
    if any(v is None for v in vals):
        return None
    k = 1.0 if model in KT_MODELS else 1000.0
    return sum(vals) * k


rows = []


def add(country, vid, doc, page, scen, year, printed, value_kt, quantity, model, labels, label_text, basis_extra=''):
    ref = refs.get(vid, {})
    out = dict(country=country, value_id=vid, document=DOC.get(doc, doc), page=page, scenario=scen, year=year,
               quantity_as_printed=printed, document_reference=ref.get('reference_value', 'not printed'),
               reference_unit=ref.get('reference_unit', ''), reference_page=ref.get('page', ''),
               model=model or '', model_labels=label_text)
    for s in ('NDC', 'LTS'):
        mv = None
        if model and year:
            sv = model_value(model, labels, s, year)
            if quantity == 'cut against BAU':
                bv = model_value(model, labels, 'BAU', year)
                mv = None if sv is None or bv is None else bv - sv
            else:
                mv = sv
        out[f'model_{s}_kt'] = '' if mv is None else round(mv, 2)
        if mv is not None and value_kt not in (None, ''):
            d = mv - value_kt
            out[f'difference_{s}_kt'] = round(d, 2)
            out[f'difference_{s}_percent'] = round(100 * d / abs(value_kt), 2) if value_kt else ''
        else:
            out[f'difference_{s}_kt'] = out[f'difference_{s}_percent'] = ''
    out['basis'] = (ref.get('basis_sentence', '') + (' ' + basis_extra if basis_extra else '')).strip()
    rows.append(out)


# Dominican Republic
DR_LABEL = {'RD_AFOLU': ['CO2e_AFOLU'], 'RD_IPPU': ['CO2e_IPPU'], 'RD_WASTE': ['CO2e_WASTE']}
for r in csv.DictReader(open(HUB / 'sectors_dr_20261129T231051Z' / 'sector_targets.csv', encoding='utf-8')):
    if r['kind'] not in ('figure', 'derived figure'):
        continue
    m = r['model']
    add('Dominican Republic', r['value_id'], r['source_id'], r['page'], r['scenario'], int(r['year']),
        f"{r['value']} {r['unit']} ({r['quantity']})", float(r['value_kt_CO2e']), 'cut against BAU', m,
        DR_LABEL.get(m), '|'.join(DR_LABEL.get(m, [])) + ' (model BAU minus scenario)',
        'The model compares one label for the whole sector model, so a part of a sector (one PAM) is set beside the '
        'whole sector cut.' if r['value_id'] in ('DR-T038', 'DR-SF-AGR', 'DR-T040', 'DR-T042') else '')
# Ecuador
for r in csv.DictReader(open(HUB / 'sectors_ecu_20261129T231046Z' / 'sector_targets.csv', encoding='utf-8')):
    if r['quantity'] != 'level' or r['unit'] != 'kt CO2e':
        continue
    m, lab = r['model'], r['emission_label']
    if m == 'ECU_IPPU':
        labels, lt = ['CO2e_CEM', 'CO2e_IPPU'], 'CO2e_CEM+CO2e_IPPU'
    elif m == 'ECU_USCUSS':
        labels, lt = ['CO2e_CUT'], 'CO2e_CUT (net)'
    elif m == 'ECU_WASTE':
        labels, lt = ['CO2e_WASTE'], 'CO2e_WASTE'
    else:
        labels, lt = None, 'sum of the CO2e labels of the model'
    partial = r['sector'] not in ('Agriculture', 'LULUCF', 'IPPU', 'Waste')
    add('Ecuador', r['value_id'], r['source_id'], r['page'], r['scenario'], int(r['year']),
        f"{r['value']} {r['unit']}", float(r['value']), 'level', None if partial else m, labels,
        lt if not partial else 'part of a sector (no model label of its own)')
# the Ecuador waste figure of D4 of the original brief (no longer a target)
add('Ecuador', 'ECU-D4 (derived)', 'ECU-03', 'p.142; p.143', 'LTS', 2050,
    '6948 kt CO2e = model BAU 2050 14,533 kt x W_cc 2,785 / W_trend 5,825.7 Gg', 6948.0, 'level', 'ECU_WASTE',
    ['CO2e_WASTE'], 'CO2e_WASTE',
    'Derived figure, not printed: W_cc 2,785 Gg (Figura 36) over W_trend 5,825.7 Gg read from the plotted trend line '
    'of Figura 35, applied to the model BAU of 2050; since 30 November 2026 it is compared only.')
# Jamaica
for r in csv.DictReader(open(HUB / 'sectors_jam_20261129T231102Z' / 'sector_targets.csv', encoding='utf-8')):
    unit = r['unit']
    if r['value_kt_CO2e'] in ('', None) and unit != 'fraction':
        continue
    if r['value_id'].startswith('JAM-T0') and unit == 'fraction' and int(r['value_id'][5:]) > 16:
        continue
    if r['sector'] in ('forestry', 'agriculture', 'water', 'industry energy', 'IPPU cement fuel') or \
            r['quantity'] in ('measure', 'measure with sequestration figure'):
        continue
    year = int(r['year']) if r['year'] else None
    model = 'JAM_WASTE' if r['value_id'] == 'JAM-LTS-p89' else None
    vkt = float(r['value_kt_CO2e']) if r['value_kt_CO2e'] else None
    add('Jamaica', r['value_id'], r['source_id'], r['page'], r['scenario'], year,
        f"{r['value']} {unit} ({r['quantity']}, {r['sector']})", vkt, 'level', model,
        ['CO2e_WASTE'] if model else None, 'CO2e_WASTE' if model else 'no sector model of this job holds it')
F = ['country', 'value_id', 'document', 'page', 'scenario', 'year', 'quantity_as_printed', 'document_reference',
     'reference_unit', 'reference_page', 'model', 'model_labels', 'model_NDC_kt', 'model_LTS_kt', 'difference_NDC_kt',
     'difference_NDC_percent', 'difference_LTS_kt', 'difference_LTS_percent', 'basis']
with open(M.JOB / 'published_totals_comparison.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=F, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'rows')
for r in rows:
    if r['model_NDC_kt'] != '' or r['model_LTS_kt'] != '':
        print(' ', r['value_id'], r['year'], r['quantity_as_printed'][:30], 'NDC', r['model_NDC_kt'], 'LTS',
              r['model_LTS_kt'], r['difference_LTS_percent'])
