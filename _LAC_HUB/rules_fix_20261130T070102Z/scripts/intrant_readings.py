"""Step 4.1 (D2): each 2050 electric share of the INTRANT plan (GEN-104) read three times: pdftotext on PDF page 27,
PyMuPDF on PDF page 27, and pdftotext on Tabla 10 (PDF page 100). A reading is the text around the percentage, as
printed. Writes third_readings.csv rows (value_id, ..., reading_1..3) for the four values.
Usage: python -I intrant_readings.py <pdf> <pdftotext.exe> <out.csv>"""
import csv
import re
import subprocess
import sys

import fitz

pdf, pdftotext, out = sys.argv[1], sys.argv[2], sys.argv[3]


def ptt(page):
    r = subprocess.run([pdftotext, '-layout', '-f', str(page), '-l', str(page), pdf, '-'], capture_output=True)
    return re.sub(r'\s+', ' ', r.stdout.decode('utf-8', 'replace'))


def mu(page):
    return re.sub(r'\s+', ' ', fitz.open(pdf)[page - 1].get_text())


p27a, p27b, p100 = ptt(27), mu(27), ptt(100)
VALUES = [('DOM-LTS-PENME-PRIV-2050', 'electric share of the private car fleet', 0.70, r'privado\s+representan\s+el\s+70%',
           r'70%\s+de\s+autom.viles\s+el.ctricos'),
          ('DOM-LTS-PENME-MOTO-2050', 'electric share of the private motorcycle fleet', 0.35,
           r'representan\s+el\s+35%', r'35%\s+de\s+motocicletas\s+el.ctricas'),
          ('DOM-LTS-PENME-BUS-2050', 'electric share of the public transport bus fleet', 1.00,
           r'100%\s+de\s+la\s+flota\s+nacional', r'100%\s+de\s+autobuses\s+el.ctricos'),
          ('DOM-LTS-PENME-LCV-2050', 'electric share of the light freight fleet of private companies', 0.50,
           r'representan\s+el\s+50%', r'50%\s+de\s+veh.culos\s+el.ctricos\s+de\s+carga')]


def find(text, pat):
    m = re.search(pat, text)
    if not m:
        return 'not read'
    return text[max(0, m.start() - 40):m.end() + 30].strip()


with open(out, 'a', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    for vid, lever, v, p27, ptab in VALUES:
        w.writerow([vid, 'DominicanRepublic', lever, 2050, v, 'GEN-104', 'PDF p.27; Tabla 10 PDF p.100',
                    'pdftotext p.27: ' + find(p27a, p27), 'PyMuPDF p.27: ' + find(p27b, p27),
                    'pdftotext Tabla 10 p.100: ' + find(p100, ptab), 'downloads/lts/DOM_INTRANT_PENME_2020.pdf'])
print('written', len(VALUES))
