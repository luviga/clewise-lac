"""Step 1: published values of Guatemala for the sector models: sources.csv, third_readings.csv, sector_targets.csv and
endbe_reference.csv (the derived cumulative reference emissions of the long-term strategy).
Model units: GUA_IPPU (CO2e_IPPU), GUA_WASTE (CO2e_WASTE) and GUA_AFOLU (co2e) solve in Mt CO2e: the IPPU emission
factors are labelled MtCO2e per Mt of product in A2_Extra_Inputs/A-Xtra_Emissions.xlsx (sheet GHGs, column D), the
waste factors MtCO2e per Mt of waste, and the solved 2022 values equal the 2022 inventory of NDC 3.0 in Mt (IPPU 2.714
against 2,739.6 kt, p.43; AFOLU 38.06 against 6,578.4 + 31,473.7 kt, p.41 and p.21). kt to Mt: factor 0.001 (SI-01).
Cumulative reference of the long-term strategy (rule 1d): the yearly reference of each sector is a straight line
between the years the document prints (2015, 2030, 2050; waste 2015 and 2050), summed over 2019 to 2050, the period
of its cumulative figures; the percentage cut is the cumulative figure over that sum.
Usage: python -I gua_step1_targets.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

KT_MT = 0.001
SOURCES = [
    ['GUA-01', 'Contribucion Nacionalmente Determinada de Guatemala (NDC 3.0)', 'Ministerio de Ambiente y Recursos Naturales (MARN), Gobierno de Guatemala', '2026',
     'https://unfccc.int/sites/default/files/2026-11/NDC%203.0.pdf', '2026-11-21', 'downloads/GUA_NDC3_2026.pdf',
     '9ec87e34bdfc171f9e6f8e7036b323dc04cd4f373d639ad088d22332790ace42',
     'NDC in force: IPPU cut 894.4 kt CO2e in 2035 (p.26, p.27 Cuadro 1); UTCUTS cut 15,895 kt and 49 percent in 2035 (p.26, p.27, p.33, p.94); sector BAU and mitigation in 2035 (p.29 Cuadro 2); measures ET-1 (p.33 Cuadro 3, p.94) and PIUP-1 (p.44 Cuadro 22, matrix 12.2.5); 2022 inventory by sector (p.21, p.41, p.43)'],
    ['GUA-04', 'Estrategia Nacional de Desarrollo con Bajas Emisiones de Gases de Efecto Invernadero (ENDBE)', 'MARN, Ministerio de Economia (MINECO) and SEGEPLAN, Gobierno de Guatemala', '2018',
     'https://faolex.fao.org/docs/pdf/gua201260.pdf', '2026-11-21', 'downloads/GUA_ENDBE_faolex.pdf',
     'd7355ea744d003532959d85feca1b964c664803bac9b3125b5f06ad8935e03f7',
     'long-term strategy (submitted to the UNFCCC as LTS1): cumulative cuts 2019-2050 of industry (p.35), agriculture (p.41), forest and land use (p.46), waste (p.50); sector reference emissions 2015, 2030, 2050 (p.34, p.41, p.45, p.50); economy-wide 59 percent in 2050 (p.58)'],
    ['GUA-21', 'Estrategia Nacional de Desarrollo con Bajas Emisiones de Gases de Efecto Invernadero (UNFCCC copy, LTS1)', 'MARN, MINECO and SEGEPLAN, Gobierno de Guatemala', '2018',
     'https://unfccc.int/sites/default/files/resource/LTS1_Guatemala.pdf', '2026-11-21', 'downloads/GUA-21_ENDBE_LTS1_unfccc.pdf',
     'c39d92025090496dc4e4f020fd7aac700c87fcbde348390c527b1e0e35090e71',
     'second copy of GUA-04 for the readings of the waste reference (p.51)'],
    ['OZ-01', 'Data in tables: consumption of Annex F (HFCs) by party, Guatemala, 2020-2024 with baseline', 'Ozone Secretariat, United Nations Environment Programme', '2026 (live table)',
     'https://ozone.unep.org/countries/data-table?report_type=0&output_type=odp-CO2e-tonnes&party[]=93&party_grouping=individual&group[]=10&period_start=2020&period_end=2024&baseline=1&group_by=group',
     '2026-11-30', 'downloads/GUA_ozone_HFC_baseline.html',
     '63f1a643a75b1041cef6825a1f425f628f27ba3dd6be09e5ababa1dc1435080b',
     'Kigali HFC baseline of Guatemala 1,217,998 t CO2e and HFC consumption 2020 to 2022 (959,866; 885,589; 1,332,660 t CO2e), for the check of measure PIUP-1'],
    ['SI-01', 'The International System of Units (SI Brochure), 9th edition', 'Bureau International des Poids et Mesures (BIPM)', '2019',
     'https://www.bipm.org/documents/20126/41483022/SI-Brochure-9-EN.pdf', '2026-11-30', 'downloads/BIPM_SI_Brochure_9_EN.pdf',
     '5442eea2c680caf77a9d96879205a97f57c7c270b98a0bd0126c18fefe47e02c',
     'unit conversion kt to Mt CO2e: prefixes kilo 10^3 and mega 10^6 (Table 7, PDF page 29)'],
]
READINGS = [
    ['GUA-T064', 'GUA-04', 'p.41 (printed 40)', 'cumulative cut of the seven agriculture and livestock options 2019-2050', 753000, 'kt CO2e',
     'hub reading 1 (#13): 753 millones de toneladas', 'hub reading 2 (#13): 753 millones de toneladas',
     'page image of the downloaded copy, rendered at 100 dpi: "753 millones de toneladas de CO2e en el periodo 2019-2050"', '3 of 3', 'agree; loads'],
    ['GUA-T065', 'GUA-04', 'p.46 (printed 45)', 'cumulative cut of the five forest and land use options 2019-2050', 1236000, 'kt CO2e',
     'hub reading 1 (#13): 1,236 millones de toneladas', 'hub reading 2 (#13): 1,236 millones de toneladas',
     'page image of the downloaded copy, rendered at 100 dpi: "1,236 millones de toneladas de CO2e en el periodo 2019-2050"', '3 of 3', 'agree; loads'],
    ['GUA-R066', 'GUA-04', 'p.50 (printed 49); GUA-21 p.51', 'waste reference emissions in 2050: twice the 2015 value of 2 Mt', 4000, 'kt CO2e',
     'page image of the FAOLEX copy p.50: "para el ano 2015 el sector emitio 2 millones de toneladas ... para el ano 2050 este monto se duplicara"',
     'page image of the UNFCCC copy (GUA-21) p.51: same words', 'figure 24 of both copies: top of the stacked area near 4.6 Mt in 2050 (a chart, read as a check; the printed text gives the doubling)',
     '3 of 3 (text twice, chart once)', 'text value 4,000 kt used; the chart reads higher (about 4,600 kt), recorded'],
    ['GUA-M01', 'GUA-01', 'p.33 Cuadro 3; p.27 Cuadro 1; p.94 matrix', 'gross deforestation in 2035: 0.62 percent per year, 20,833 ha', 20833, 'ha per year',
     'pdftotext -layout p.33 Cuadro 3 ET-1 (b): "a 0.62 % anual (20,833 hectareas)"', 'PyMuPDF page text p.33: same words and number',
     'pdftotext -layout p.27 Cuadro 1 and p.94 matrix ET-1: same number', '3 of 3', 'agree; loads (rule 1a)'],
    ['GUA-M02', 'GUA-01', 'p.33 Cuadro 3; p.27 Cuadro 1; p.94 matrix', 'forest gain in 2035: 22,994 ha per year', 22994, 'ha per year',
     'pdftotext -layout p.33 Cuadro 3 ET-1 (c): "ganancia forestal de 22,994 hectareas anuales"', 'PyMuPDF page text p.33: same words and number',
     'pdftotext -layout p.27 Cuadro 1 and p.94 matrix ET-1: same number', '3 of 3', 'agree; check only (no matching lever, sector_targets.csv)'],
    ['GUA-M03', 'GUA-01', 'p.33 Cuadro 3; p.94 matrix', 'net deforestation zero in 2035, net gain 2,161 ha', 2161, 'ha per year',
     'pdftotext -layout p.33 Cuadro 3 ET-1 (a): "deforestacion neta cero (0 %), con una ganancia neta de 2,161 hectareas"', 'PyMuPDF page text p.33: same words and number',
     'pdftotext -layout p.94 matrix ET-1: same', '3 of 3', 'agree; condition, check only'],
    ['GUA-M04', 'GUA-01', 'p.44 Cuadro 22; matrix 12.2.5 PIUP-1', 'HFC consumption frozen from 2024, minus 10 percent from 2029 and minus 30 percent from 2035 against the Kigali baseline', 0.7, 'fraction of the Kigali baseline in 2035',
     'pdftotext -layout Cuadro 22: "Se congela el consumo de HFC a partir de 2024 y se reduce en 10 % a partir de 2029 y en 30 % a partir de 2035, respecto a la linea base establecida en la Enmienda de Kigali"',
     'pdftotext -layout matrix PIUP-1: same words; base period 2020-2022', 'p.26 text and p.27 Cuadro 1: same steps (10 % and 30 % in 2029 and 2035)', '3 of 3', 'agree; check only (the model lever is HFC emissions, the measure is consumption)'],
]


def ref_cum(points, y0=2019, y1=2050):
    """Sum over y0..y1 of the straight line through the printed (year, value) points."""
    pts = sorted(points)
    tot = 0.0
    for y in range(y0, y1 + 1):
        for (a, va), (b, vb) in zip(pts, pts[1:]):
            if a <= y <= b:
                tot += va + (vb - va) * (y - a) / (b - a)
                break
    return tot


REF = {  # sector: (points in kt, value ids, cumulative cut kt, cut id)
    'Industry': ([(2015, 4700), (2030, 9500), (2050, 16700)], 'GUA-P057;GUA-P058;GUA-P059', 103000, 'GUA-T063'),
    'Agriculture': ([(2015, 10000), (2030, 12000), (2050, 15000)], 'GUA-P060;GUA-P061;GUA-P062', 753000, 'GUA-T064'),
    'LULUCF': ([(2015, 71000), (2030, 98000), (2050, 146000)], 'GUA-P063;GUA-P064;GUA-P065', 1236000, 'GUA-T065'),
    'Waste': ([(2015, 2000), (2050, 4000)], 'GUA-P066;GUA-R066', 186000, 'GUA-T066'),
}


def main():
    ref_rows, pct = [], {}
    for sec, (pts, ids, cut, cid) in REF.items():
        c = ref_cum(pts)
        pct[sec] = cut / c
        ref_rows.append([sec, ';'.join(f'{y}:{v}' for y, v in pts), ids, round(c, 1), cut, cid, round(cut / c, 6),
                         'straight line between the printed years, summed over 2019-2050; percentage = cumulative cut / cumulative reference'])
    afolu_c = ref_cum(REF['Agriculture'][0]) + ref_cum(REF['LULUCF'][0])
    pct['AFOLU'] = (753000 + 1236000) / afolu_c
    ref_rows.append(['AFOLU (agriculture + LULUCF)', '', 'GUA-P060 to GUA-P065', round(afolu_c, 1), 1989000, 'GUA-T064+GUA-T065',
                     round(pct['AFOLU'], 6), 'sum of the two sectors, as GUA_AFOLU has one co2e label for both'])
    T = []
    def t(vid, sec, scen, year, q, val, unit, src, page, status, model, label, lever, use, note=''):
        mu = val * KT_MT if unit == 'kt CO2e' else val
        T.append([vid, sec, scen, year, q, val, unit, round(mu, 6) if unit == 'kt CO2e' else val,
                  'Mt CO2e' if unit == 'kt CO2e' else unit, KT_MT if unit == 'kt CO2e' else '', 'SI-01' if unit == 'kt CO2e' else '',
                  src, page, status, model, label, lever, use, note])
    t('GUA-T026', 'IPPU', 'NDC', 2035, 'cut against BAU', 894.4, 'kt CO2e', 'GUA-01', 'p.26;p.27', '3 of 3', 'GUA_IPPU', 'CO2e_IPPU', '',
      'matched (rule 1b): model NDC cut against model BAU in 2035', 'same 2022 inventory as the model (model 2.714 Mt, NDC 2,739.6 kt), so the cut is matched as printed')
    t('GUA-T031', 'LULUCF', 'NDC', 2035, 'cut against BAU', 15895.0, 'kt CO2e', 'GUA-01', 'p.26;p.27;p.29', '3 of 3', 'GUA_AFOLU', 'co2e', '',
      'matched (rule 1b) with agriculture 0 (Cuadro 2, p.29): model NDC cut of co2e against model BAU in 2035 equal to 15,895 kt',
      'GUA_AFOLU has one co2e label for agriculture and land use; same 2022 inventory (model 38.06 Mt, NDC 6,578.4 + 31,473.7 kt)')
    t('GUA-T030', 'LULUCF', 'NDC', 2035, 'percent cut against BAU', 0.49, 'fraction', 'GUA-01', 'p.33;p.94', '3 of 3', 'GUA_AFOLU', 'co2e', '',
      'not matched separately: agrees with GUA-T031 on the page (15,895 / 32,198.1 = 0.494)')
    t('GUA-P032', 'Agriculture', 'NDC', 2035, 'projected emissions', 7762.1, 'kt CO2e', 'GUA-01', 'p.29', '2 of 3', 'GUA_AFOLU', 'co2e', '',
      'reported only (a projection is never a target); Cuadro 2 gives agriculture a cut of 0.0; rule 1e')
    t('GUA-P036', 'Waste', 'NDC', 2035, 'projected emissions', 2868.5, 'kt CO2e', 'GUA-01', 'p.29', '2 of 3', 'GUA_WASTE', 'CO2e_WASTE', '',
      'reported only beside the model BAU; Cuadro 2 gives waste a cut of 0.0; rule 1e (the model NDC measures stay)')
    t('GUA-P030', 'IPPU', 'NDC', 2035, 'projected emissions (mitigation)', 3509.9, 'kt CO2e', 'GUA-01', 'p.29', '3 of 3', 'GUA_IPPU', 'CO2e_IPPU', '',
      'reported only (NDC BAU 4,404.3 kt and mitigation 3,509.9 kt in 2035)')
    t('GUA-P034', 'LULUCF', 'NDC', 2035, 'projected emissions (mitigation)', 16303.1, 'kt CO2e', 'GUA-01', 'p.29', '3 of 3', 'GUA_AFOLU', 'co2e', '',
      'reported only (NDC BAU 32,198.1 kt and mitigation 16,303.1 kt in 2035)')
    t('GUA-M01', 'LULUCF', 'NDC', 2035, 'measure: gross deforestation', 20833, 'ha per year', 'GUA-01', 'p.27;p.33;p.94', '3 of 3', 'GUA_AFOLU', 'co2e',
      'Deforestacion activity (Mha per year; TotalTechnologyAnnualActivityLowerLimit and UpperLimit)',
      'loaded (rule 1a, rule E): 0.020833 Mha in 2035, straight line from the 2024 value, held after', '20,833 ha = 0.020833 Mha (SI-01)')
    t('GUA-M02', 'LULUCF', 'NDC', 2035, 'measure: forest gain', 22994, 'ha per year', 'GUA-01', 'p.27;p.33;p.94', '3 of 3', 'GUA_AFOLU', 'co2e',
      'none matching: Restauracion of the model holds 21,139 to 34,061 ha per year in BAU 2025 to 2035, above the NDC mitigation value the NDC presents as an increase over its BAU',
      'check only: model NDC Restauracion in 2035 at or above 22,994 ha', 'measure with no matching model quantity')
    t('GUA-M03', 'LULUCF', 'NDC', 2035, 'condition: net deforestation zero', 2161, 'ha per year', 'GUA-01', 'p.33;p.94', '3 of 3', 'GUA_AFOLU', 'co2e', '',
      'check only: model NDC Restauracion minus Deforestacion in 2035 at or above 0')
    t('GUA-M04', 'IPPU', 'NDC', 2035, 'measure: HFC consumption at most 70 percent of the Kigali baseline (90 percent from 2029, frozen from 2024)', 0.7, 'fraction', 'GUA-01;OZ-01', 'p.44', '3 of 3', 'GUA_IPPU', 'CO2e_IPPU',
      'none matching: the model HFC quantity equals inventory emissions (0.527 Mt CO2e in 2022, NDC p.43: 527.2 kt), not consumption (1.333 Mt CO2e in 2022, OZ-01)',
      'check only: model NDC HFC use in CO2e at or below 0.9 and 0.7 of the baseline 1.218 Mt in 2029 and 2035', 'measure with no matching model quantity')
    for sec, model, label in (('Industry', 'GUA_IPPU', 'CO2e_IPPU'), ('Waste', 'GUA_WASTE', 'CO2e_WASTE')):
        pts, ids, cut, cid = REF[sec]
        t(cid, sec, 'LTS', 2050, 'cumulative cut 2019-2050', cut, 'kt CO2e', 'GUA-04', {'Industry': 'p.35', 'Waste': 'p.50'}[sec], '3 of 3', model, label, '',
          f'matched (rules 1d, 3, 4c) as {pct[sec]:.4f} of the model cumulative BAU 2019-2050 (cumulative cut over cumulative reference, endbe_reference.csv)',
          'the strategy starts from the 2015 inventory, not the model inventory' + ('; its industry sector includes fuel use and electricity and no HFC (p.34)' if sec == 'Industry' else ''))
    for cid, sec, page in (('GUA-T064', 'Agriculture', 'p.41'), ('GUA-T065', 'LULUCF', 'p.46')):
        cut = REF[sec][2]
        t(cid, sec, 'LTS', 2050, 'cumulative cut 2019-2050', cut, 'kt CO2e', 'GUA-04', page, '2 of 3 + third reading: 3 of 3', 'GUA_AFOLU', 'co2e', '',
          f'matched together with the other AFOLU figure as {pct["AFOLU"]:.4f} of the model cumulative BAU 2019-2050 (rules 1d, 3, 4c)', 'GUA_AFOLU has one co2e label for both sectors')
    t('GUA-T056', 'Economy-wide', 'LTS', 2050, 'percent cut against reference', 0.59, 'fraction', 'GUA-04', 'p.58', '3 of 3', '', '', '', 'reported only')
    w = lambda name, head, rows: csv.writer(open(M.JOB / name, 'w', newline='', encoding='utf-8'), lineterminator='\n').writerows([head] + rows)  # noqa: E731
    w('sources.csv', ['id', 'title', 'publisher', 'year', 'url', 'retrieval_date', 'local_copy', 'sha256', 'supports'], SOURCES)
    w('third_readings.csv', ['value_id', 'source_id', 'page', 'what', 'value', 'unit', 'reading_1', 'reading_2', 'reading_3', 'status', 'result'], READINGS)
    w('endbe_reference.csv', ['sector', 'printed_points_kt', 'value_ids', 'cumulative_reference_2019_2050_kt', 'cumulative_cut_kt', 'cut_value_id', 'percentage_cut', 'formula'], ref_rows)
    w('sector_targets.csv', ['value_id', 'sector', 'scenario', 'year', 'quantity', 'value', 'unit', 'value_model_unit', 'model_unit', 'conversion_factor',
                             'conversion_source', 'source_id', 'page', 'reading_status', 'model', 'emission_label', 'lever', 'use', 'note'], T)
    for r in ref_rows:
        print(r[:7])


main()
