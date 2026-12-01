"""Step 1 tables that need no model result: sources.csv, third_readings.csv, lts_search.csv and
manual_downloads.csv of the LAC_SECTORS_HON job folder. Every value is written as read from the downloaded documents
(page numbers are PDF pages; the printed page number is given where it differs).
Usage: python -I step1_sources.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import hashlib

import hon_lib as HL

D = M.JOB / 'downloads'


def sha(p):
    return hashlib.sha256((D / p).read_bytes()).hexdigest()


SOURCES = [
    ['HON-01', 'Contribucion Nacionalmente Determinada de Honduras NDC 3.0 (in force)',
     'Secretaria de Recursos Naturales y Ambiente (SERNA)', 2026,
     'https://unfccc.int/sites/default/files/2026-01/HON%20NDC%203.0%202026%20Oficial.pdf', '2026-11-21',
     'downloads/HON_NDC3_2026.pdf', sha('HON_NDC3_2026.pdf'),
     'sector cuts against BAU in 2030 and 2035 (p.25); sector BAU by year, Tabla 2 (p.24); sector measures '
     '(p.27 to p.32, p.38); status of the long-term strategy (p.14, p.15)'],
    ['HON-05', 'Primer Informe Bienal de Transparencia de la Republica de Honduras (1990-2022) (BTR1)',
     'Secretaria de Recursos Naturales y Ambiente (SERNA)', 2024,
     'https://unfccc.int/sites/default/files/resource/DOC_UNIDO_BTR_HDR_1%2030.12.24.pdf', '2026-11-21',
     'downloads/HON_BTR1_2024.pdf', sha('HON_BTR1_2024.pdf'),
     'clinker fraction of cement 75 percent (PDF p.272, printed p.271), the base of the NDC clinker measure; '
     'inventory 2022 by sector, Tabla 2-20 (unit check)'],
]

# value_id, source, page, what, value, unit, reading 1, reading 2, reading 3, status, result
P1 = 'pdftotext -layout (Poppler)'
P2 = 'pdfplumber page text'
P3 = 'page image read by eye'
READINGS = [
    ['HON-T010', 'HON-01', 'p.25 (printed 24)', 'agriculture cut against BAU in 2030', 4534.3, 'kt CO2e',
     P1 + ': "mitigacion de 4,534.3 Gg CO2e"', P2 + ': same number', P3 + ': same number', '3 of 3', 'agree'],
    ['HON-T011', 'HON-01', 'p.25 (printed 24)', 'agriculture cut against BAU in 2035', 6801.5, 'kt CO2e',
     P1 + ': "mitigacion de 6,801.5 Gg"', P2 + ': same number', P3 + ': same number', '3 of 3', 'agree'],
    ['HON-T013', 'HON-01', 'p.25 (printed 24)', 'IPPU (PIUP) cut against BAU in 2035', 755.7, 'kt CO2e',
     P1 + ': "PIUP 1.2% ... mitigacion de 755.7 Gg"', P2 + ': same number', P3 + ': same number', '3 of 3',
     'agree; the heading of the 2035 column says "respecto al BAU en 2030", a misprint of the 2035 column'],
    ['HON-T015', 'HON-01', 'p.25 (printed 24)', 'waste (Residuos) cut against BAU in 2035', 755.7, 'kt CO2e',
     P1 + ': "Residuos 1.2% ... mitigacion de 755.7 Gg"', P2 + ': same number', P3 + ': same number', '3 of 3',
     'agree'],
    ['HON-T017', 'HON-01', 'p.25 (printed 24)', 'LULUCF (UTCUTS) cut against BAU in 2035', 755.7, 'kt CO2e',
     P1 + ': "UTCUTS 1.2% ... mitigacion de 755.7 Gg"', P2 + ': same number', P3 + ': same number', '3 of 3',
     'agree'],
    ['HON-T036', 'HON-01', 'p.29', 'livestock measure, cumulative cut to 2035', 2100, 'kt CO2e',
     P1 + ': "reduccion de 2100 Gg CO2e acumulados al 2035"', P2 + ': same words', P3 + ': same words', '3 of 3',
     'agree'],
    ['HON-S01', 'HON-01', 'p.28', 'clinker factor of cement, cut in 2030 against the BTR value', 0.074,
     'fraction (percentage points / 100)', P1 + ': "reduccion de 7.4 puntos porcentuales respecto a los valores '
     'reportados en el BTR"', P2 + ': same words', P3 + ': same words', '3 of 3', 'agree'],
    ['HON-S02', 'HON-01', 'p.28', 'clinker factor of cement, cut in 2035 against the BTR value', 0.085,
     'fraction (percentage points / 100)', P1 + ': "para 2035, una disminucion de 8.5 puntos porcentuales"',
     P2 + ': same words', P3 + ': same words', '3 of 3', 'agree'],
    ['HON-S03', 'HON-05', 'p.272 (printed 271)', 'clinker fraction of cement used by the inventory', 0.75, 'fraction',
     P1 + ': "proporcion de Clinker en el cemento (fraccion 75%)"', P2 + ': same words', P3 + ': same words',
     '3 of 3', 'agree'],
    ['HON-S04', 'HON-01', 'p.32', 'rate of use of recoverable solid waste (organic included) in 2030', 0.22, 'fraction',
     P1 + ': "tasa de aprovechamiento de residuos valorizables (incluidos los organicos) al 22% para el 2030"',
     P2 + ': same words', P3 + ': same words', '3 of 3', 'agree'],
    ['HON-S05', 'HON-01', 'p.32', 'rate of use of recoverable solid waste (organic included) in 2035', 0.30, 'fraction',
     P1 + ': "y al 30% para el 2035"', P2 + ': same words', P3 + ': same words', '3 of 3', 'agree'],
    ['HON-S06', 'HON-01', 'p.28', 'HFC consumption against the Kigali baseline of the country, 2029 and 2035',
     '0.90; 0.70', 'fraction of the Kigali baseline', P1 + ': "mantener el consumo de HFCs en un 90% para 2029 y en '
     'un 70% para 2035 respecto a la linea base del pais"', P2 + ': same words', P3 + ': same words', '3 of 3',
     'agree; the baseline quantity is not stated in the NDC'],
    ['HON-S07', 'HON-01', 'p.24 (printed 23), Tabla 2', 'BAU of the NDC by sector, 2030: agriculture, IPPU, waste, '
     'LULUCF net', '6924; 3062; 3173; 28062', 'kt CO2e', P1 + ': rows 2011 to 2035, 2030 row (20th) 6,924 / 3,062 '
     '/ 3,173 / 28,062; the row sum with energy 9,161 is 50,382, the printed national BAU 50,381.3',
     P2 + ': same numbers in the same order', P3 + ': same numbers', '3 of 3', 'agree'],
    ['HON-S08', 'HON-01', 'p.24 (printed 23), Tabla 2', 'BAU of the NDC by sector, 2035: agriculture, IPPU, waste, '
     'LULUCF net', '7169; 3550; 3501; 42432', 'kt CO2e', P1 + ': 2035 row (25th) 7,169 / 3,550 / 3,501 / 42,432; '
     'the row sum with energy 8,963 is 65,615, the printed national BAU 65,616.6', P2 + ': same numbers',
     P3 + ': same numbers', '3 of 3', 'agree'],
]

LTS = [
    ['Honduras', 'NDC 3.0 (states the status of the long-term strategy)', 'SERNA', 2026,
     'https://unfccc.int/sites/default/files/2026-01/HON%20NDC%203.0%202026%20Oficial.pdf', 'yes', 'no', 'p.14-15',
     'la LTS se encuentra en proceso de consolidacion',
     'not a long-term document; it states that the long-term strategy is not consolidated and that, after 2035, it '
     'only guides the scaling of measures; the NDC states no economy-wide 2050 figure (searched for 2050, 67 and '
     'neutralidad)', 'downloads/HON_NDC3_2026.pdf', sha('HON_NDC3_2026.pdf')],
    ['Honduras', 'Estrategia a Largo Plazo para el Desarrollo Resiliente y Bajo en Emisiones de Honduras 2025-2050 '
     '(catalogue record 921 of the SERNA climate library)', 'SERNA (DNCC), drafted by consultants of Climate Lead '
     'Group and EUROCLIMA', '2025 (catalogue date)',
     'https://biblioclima.serna.gob.hn/view_file/estrategia-a-largo-plazo-lts-para-el-desarrollo-resiliente-y-bajo-'
     'en-emisiones-de-honduras-2025-2050/', 'no (draft)', 'yes', 'PDF p.8 (executive summary) and p.113',
     'reduccion de emisiones de casi 67% en comparacion con el escenario tendencial',
     'not used: a lead, not a source; its authors are Climate Lead Group consultants, its foreword is an unfilled '
     'placeholder for a message of the government, and the NDC 3.0 of January 2026 says the strategy is still being '
     'consolidated and not submitted', 'downloads/lts/HON_LTS_2025-2050_biblioclima.pdf',
     sha('lts/HON_LTS_2025-2050_biblioclima.pdf')],
    ['Honduras', 'Estrategia Nacional de Movilidad Electrica de Honduras', 'Secretaria de Energia (SEN) with SERNA',
     2023, 'https://sen.hn/wp-content/uploads/2024/05/ENME_VERSION-OFICIAL_Estrategia-Nacional-de-Movilidad-Electrica-'
     'de-Honduras_2023.pdf', 'yes', 'yes (transport only)', 'PDF p.24', '',
     'not used here: transport only, no measure of agriculture, land use, industrial processes or waste', '', ''],
    ['Honduras', 'Prospectiva Energetica Nacional 2025-2050', 'Secretaria de Energia (SEN)', 2025,
     'https://sen.hn/wp-content/uploads/2025/12/Prospectiva-Energetica-Nacional-2025-2050-1.pdf', 'yes',
     'energy only', '', '', 'not used here: energy sector only, no sector target of these models', '', ''],
]


def main():
    HL.write_csv(M.JOB / 'sources.csv', ['id', 'title', 'publisher', 'year', 'url', 'retrieval_date', 'local_copy',
                                         'sha256', 'supports'], SOURCES)
    HL.write_csv(M.JOB / 'third_readings.csv', ['value_id', 'source_id', 'page', 'what', 'value', 'unit', 'reading_1',
                                                'reading_2', 'reading_3', 'status', 'result'], READINGS)
    HL.write_csv(M.JOB / 'lts_search.csv', ['country', 'title', 'publisher', 'year', 'url', 'government_body',
                                            'post2035_targets', 'page', 'quote', 'decision', 'local_copy', 'sha256'],
                 LTS)
    HL.write_csv(M.JOB / 'manual_downloads.csv', ['url', 'what', 'values_waiting'], [])
    print('written')


main()
