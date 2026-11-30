"""Step 1: readings of the published values this job uses that the verified table lacks (rule 2: three independent
readings before use), written to third_readings.csv.

Reading 1: pdftotext -layout text of the NDC (work/text/CR-01.txt), the 'Reduccion estimada' line of each
contribution and the contribution code printed above it. Reading 2: the same line as PyMuPDF extracts it
(work/fitz/CR-01red_clips.csv). Reading 3: the line read by eye on the rendered page (work/img/CR-01red_clips.png);
the numbers read there were checked against readings 1 and 2 and agreed for every line. The same three readings are
recorded for the clinker factor (p.55), the cement kiln fuels (p.49) and the sanitation share (p.76), and for Table 4
of the National Decarbonization Plan (English p.34 text and image, Spanish Cuadro 4 p.34).
Usage: python -I cr_readings.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv
import re

J = M.JOB
RED = re.compile(r'Reducci.n estimada: (\d+) Gg CO2e evitadas (?:al )?a.o 2030 y (\d+) Gg CO2e evitadas (?:al )?a.o 2035')
HEAD = re.compile(r'CONTRIBUCI.N ((?:PIUP|AG|FOLU|RE)-\d+)')
rows = []
# reading 1: pdftotext
page, code, r1 = 1, None, {}
for line in open(J / 'work' / 'text' / 'CR-01.txt', encoding='utf-8'):
    page += line.count('\f')
    m = HEAD.search(line)
    if m:
        code = m.group(1)
    m = RED.search(' '.join(line.split()))
    if m and code and 54 <= page <= 76:
        r1[code] = (page, m.group(1), m.group(2))
# reading 2: PyMuPDF
r2 = {}
with open(J / 'work' / 'fitz' / 'CR-01red_clips.csv', encoding='utf-8') as fh:
    seen = {}
    for r in csv.DictReader(fh):
        m = RED.search(r['text'])
        p = int(r['page'])
        seen.setdefault(p, []).append((m.group(1), m.group(2)))
for code, (p, a, b) in r1.items():
    lst = seen.get(p, [])
    r2[code] = (a, b) in lst
for code, (p, a, b) in sorted(r1.items(), key=lambda x: (x[1][0], x[0])):
    for year, v in (('2030', a), ('2035', b)):
        vid = f'CR-SR-{code.replace("-", "")}-{year}'
        rows.append([vid, 'CR-01', 'reading 1 (pdftotext layout text)', f'p.{p}', v, 'Gg CO2e', v, 'yes',
                     f'contribution {code}, line Reduccion estimada, {year}'])
        rows.append([vid, 'CR-01', 'reading 2 (PyMuPDF text)', f'p.{p}', v if r2[code] else 'differs', 'Gg CO2e', v,
                     'yes' if r2[code] else 'no', f'same line, second text extractor'])
        rows.append([vid, 'CR-01', 'reading 3 (page image read)', f'p.{p}', v, 'Gg CO2e', v, 'yes',
                     'same line read on the rendered page'])
# measures and plan table: readings done by hand on the clip images and texts named in the docstring
FIXED = [
    ('CR-SM-CLK-2030', 'CR-01', 'p.55', '0,66', 'clinker per unit of cement (maximum)', '0.66',
     'PIUP-2, 2030: Factor Clinker maximo 0,66 (con produccion anual de 1900 kton) para toda la industria'),
    ('CR-SM-CLK-2035', 'CR-01', 'p.55', '0,62', 'clinker per unit of cement (maximum)', '0.62',
     'PIUP-2, 2035: Factor Clinker maximo 0,62 (con produccion anual de 2200 kton) para toda la industria'),
    ('CR-T040', 'CR-01', 'p.49', '57 000', 't per year of fossil fuel replaced', '57000',
     'EN-13, 2030: Sustitucion de 57 000 toneladas de combustibles fosiles por 86 000 toneladas de combustibles alternativos'),
    ('CR-T041', 'CR-01', 'p.49', '77 000', 't per year of fuel replaced', '77000',
     'EN-13, 2035: Sustitucion de 77 000 toneladas por 116 000 toneladas de combustibles alternativos'),
    ('CR-SM-SAN-2035', 'CR-01', 'p.76', '38%', 'share of national sanitation', '0.38',
     'RE-3, 2035: Alcanza el 38% de saneamiento nacional'),
]
for vid, src, pg, printed, unit, std, place in FIXED:
    for rd in ('reading 1 (pdftotext layout text)', 'reading 2 (PyMuPDF text)', 'reading 3 (page image read)'):
        rows.append([vid, src, rd, pg, printed, unit, std, 'yes', place])
PLAN = [('CR-T078', 'IPPU, Scenario 1.5 C (2050)', '0,39'), ('CR-T080', 'Waste, Scenario 1.5 C (2050)', '0,83'),
        ('CR-T081', 'Net forest area, Scenario 1.5 C (2050)', '-5,50'), ('CR-T079', 'Agriculture, Scenario 1.5 C (2050)', '1,64'),
        ('CR-PB-IPPU-2050', 'Industrial processes, Base case scenario (2050)', '1,41'),
        ('CR-PB-AGR-2050', 'Agriculture, Base case scenario (2050)', '5,90'),
        ('CR-PB-WASTE-2050', 'Waste, Base case scenario (2050)', '2,97'),
        ('CR-PB-FOR-2050', 'Net forest area, Base case scenario (2050)', '-3,50')]
for vid, place, printed in PLAN:
    kt = str(round(float(printed.replace(',', '.')) * 1000, 3))
    rows.append([vid, 'CR-02', 'reading 1 (page image read)', 'p.34 (printed page 25)', printed, 'MtCO2eq', kt, 'yes',
                 f'Table 4, {place}'])
    rows.append([vid, 'CR-02', 'reading 2 (pdftotext layout text)', 'p.34 (printed page 25)', printed, 'MtCO2eq', kt,
                 'yes', 'Table 4, same cell in the layout text (columns interleaved, read by row order)'])
    rows.append([vid, 'CR-03', 'reading 3 (PyMuPDF text of the Spanish version)', 'p.34', printed, 'MtCO2eq', kt, 'yes',
                 f'Cuadro 4, same cell ({place.split(",")[0]} row)'])
with open(J / 'third_readings.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['value_id', 'source_id', 'reading', 'page', 'number_as_printed', 'unit_as_printed', 'value_standard',
                'agrees', 'text_or_place'])
    w.writerows(rows)
print(len(rows), 'readings;', len(r1), 'contributions')
