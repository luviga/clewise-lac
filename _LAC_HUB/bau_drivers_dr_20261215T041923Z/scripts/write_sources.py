"""sources.csv and manual_downloads.csv. Pages are collected from the two value tables and the bottom-up table."""
import csv, collections
N, I = 'national official', 'international official'
D = 'https://dgii.gov.do/estadisticas/parqueVehicular/1Informes%20Parque%20Vehicular/ParqueVehicular{}.pdf'
T = 'https://mem.gob.do/wp-content/uploads/documentos-transicion/'
U = 'https://unstats.un.org/unsd/energystats/pubs/balance/{}/bcf.pdf'
S = [[f'DR-DGII-{y}', f'Boletín Estadístico Parque Vehicular {y}', 'Dirección General de Impuestos Internos (DGII)', N, y + 1, D.format(y), f'DGII_PV{y}.pdf'] for y in range(2018, 2026)]
S += [
 ['DR-BNEU-T5', 'Encuesta Nacional a Sectores de Consumo Final de Energía 2018, Tomo V, Consumo de Energía del Sector Transporte', 'Ministerio de Energía y Minas', N, 2020, T + 'TOMO%20V.%20Sector%20Transporte.pdf', 'BNEU_T5_transporte.pdf'],
 ['DR-BNEU-T2', 'Encuesta Nacional a Sectores de Consumo Final de Energía 2018, Tomo II, Sector Residencial', 'Ministerio de Energía y Minas', N, 2020, T + 'TOMO%20II.%20Sector%20Residencial.pdf', 'BNEU_T2_residencial.pdf'],
 ['DR-BNEU-T1', 'Encuesta Nacional a Sectores de Consumo Final de Energía 2018, Tomo I, Balance Nacional de Energía Útil 2018', 'Ministerio de Energía y Minas', N, 2020, T + 'TOMO%20I.%20BNEU%202018.pdf', 'BNEU_T1.pdf'],
 ['DR-INTRANT-PENME', 'Plan Estratégico Nacional de Movilidad Eléctrica', 'Instituto Nacional de Tránsito y Transporte Terrestre (INTRANT), with the Inter-American Development Bank', N, 2020, T + '11.%20Plan%20Estrategico%20Nacional%20de%20Movilidad%20Electrica%20%202020.pdf', 'INTRANT_PEN_electrica_2020.pdf'],
 ['DR-PMUS', 'Plan de Movilidad Urbana Sostenible del Gran Santo Domingo', 'INTRANT, prepared by SYSTRA under MobiliseYourCity', N, 2019, 'https://www.mobiliseyourcity.net/sites/default/files/2020-01/PMUS%20Gran%20Santo%20Domingo.pdf', 'PMUS_GSD.pdf'],
 ['DR-MEM-GFEI', 'Establecimiento de línea base para la economía de combustible de los vehículos ligeros 2005-2015', 'Ministerio de Energía y Minas', N, 2017, 'https://mem.gob.do/wp-content/uploads/2020/08/1.-Informe-Linea-Base_Rep.-Dom_NOV-2017.pdf', 'MEM_linea_base_2017.pdf'],
 ['DR-PRES-MARBETE', 'DGII recauda 2,986.7 millones por renovación del marbete 2025-2026', 'Presidencia de la República Dominicana, for the DGII', N, 2026, 'https://presidencia.gob.do/noticias/dgii-recauda-29867-millones-por-renovacion-del-marbete-2025-2026', 'PRES_marbete_2025_26.html'],
 ['DR-CCAC-SLCP', 'Evaluación de la mitigación de los contaminantes climáticos de vida corta en la República Dominicana: Recomendaciones para la mejora de la NDC', 'Climate and Clean Air Coalition, with the Stockholm Environment Institute', I, 2020, 'https://www.ccacoalition.org/sites/default/files/resources//SLCPs%20Report%20DR%20ESP%20-%20Para%20impresi%C3%B3n_0.pdf', 'SLCP_DR.pdf'],
 ['DR-BCRD-PIB', 'Producto Interno Bruto por sectores de origen, trimestral 2018-2026, referencia 2018', 'Banco Central de la República Dominicana', N, 2026, 'https://cdn.bancentral.gov.do/documents/estadisticas/sector-real/documents/pib_origen_2018.xlsx', 'pib_origen_2018.xlsx'],
 ['DR-BCRD-PERCAPITA', 'Producto Interno Bruto per cápita 1991-2025, referencia 2018', 'Banco Central de la República Dominicana', N, 2026, 'https://cdn.bancentral.gov.do/documents/estadisticas/sector-real/documents/pib_dolares_2018.xls', 'BCRD_pib_dolares_2018.xls'],
 ['DR-BCRD-ENGIH2018', 'Encuesta Nacional de Gastos e Ingresos de los Hogares 2018', 'Banco Central de la República Dominicana', N, 2020, 'https://cdn.bancentral.gov.do/documents/estadisticas/encuesta-de-gastos-e-ingresos/documents/ENGIH_2018.pdf', 'BCRD_ENGIH2018.pdf'],
 ['DR-MHE-PANORAMA-AGO2026', 'Panorama Macroeconómico 2026-2030, revised 25 August 2026', 'Ministerio de Hacienda y Economía', N, 2026, 'https://www.hacienda.gob.do/wp-content/uploads/2026/08/Panorama-Macroeconomico-2026-2030-agosto-2026.pdf', 'HAC_panorama_ago2026.pdf'],
 ['DR-MHE-MFMP2026', 'Marco Fiscal de Mediano Plazo 2026-2030 (April 2026)', 'Ministerio de Hacienda y Economía', N, 2026, 'https://www.hacienda.gob.do/wp-content/uploads/2026/06/MFMP-2026-2030-Abril-2026-vf.pdf', 'MFMP-2026-2030.pdf'],
 ['DR-MHE-ONE2026', 'Proyecciones de la ONE: República Dominicana entra en nueva etapa de transición demográfica', 'Ministerio de Hacienda y Economía, for the Oficina Nacional de Estadística', N, 2026, 'https://www.hacienda.gob.do/proyecciones-de-la-one-republica-dominicana-entra-en-nueva-etapa-de-transicion-demografica-con-mayor-esperanza-de-vida-y-fecundidad-moderada/', 'HAC_ONE_proyecciones2026.html'],
 ['DR-CNE-PEN2022', 'Plan Energético Nacional 2022-2036', 'Comisión Nacional de Energía', N, 2022, 'https://www.cne.gob.do/wp-content/uploads/2022/08/Plan-Energetico-Nacional-WEB-2022.pdf', 'PEN2022.pdf'],
 ['DR-CNE-SIEN-MET', 'Metodología, Sistema de Información Energética Nacional', 'Comisión Nacional de Energía', N, 2026, 'https://sien.cne.gob.do/WebForms/Utilidades/contenido.aspx?archivo=contenido3.1.html', 'CNE_sien_metodologia.html'],
 ['DR-MEM-PEN2038', 'Demanda eléctrica del país se duplicaría hacia 2038, proyecta la CNE', 'Ministerio de Energía y Minas', N, 2026, 'https://mem.gob.do/demanda-electrica-del-pais-se-duplicaria-hacia-2038-proyecta-la-cne/', 'MEM_demanda2038.html'],
 ['DR-ENDESA2013', 'Encuesta Demográfica y de Salud 2013 (FR292)', 'Centro de Estudios Sociales y Demográficos (CESDEM) and ICF International', N, 2014, 'https://dhsprogram.com/pubs/pdf/FR292/FR292.pdf', 'ENDESA2013_FR292.pdf'],
 ['DR-MICS2014', 'ENHOGAR-MICS 2014, Informe final', 'Oficina Nacional de Estadística and UNICEF', N, 2016, 'https://mics.ipums.org/mics/resources/enum_materials_pdf/report_do2014a_esp.pdf', 'MICS2014_ENHOGAR.pdf'],
 ['DR-MICS2019', 'ENHOGAR-MICS 2019, Informe general', 'Oficina Nacional de Estadística and UNICEF', N, 2021, 'https://www.unicef.org/dominicanrepublic/media/6926/file/Informe%20general%20ENHOGAR%20MICS%202019%20-%20Sin%20Apendices%20-%20Publicacion.pdf', 'MICS2019_ENHOGAR.pdf'],
 ['UN-WPP2024', 'World Population Prospects 2024, total population by sex', 'United Nations, Population Division', I, 2024, 'https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_TotalPopulationBySex.csv.gz', 'UN_WPP2024.csv.gz']]
S += [[f'UNSD-EB{y}', f'{y} Energy Balances (countries B to F)', 'United Nations Statistics Division', I, y + 2, U.format(y), f'UNSD_EB{y}.pdf'] for y in range(2019, 2024)]
pages = collections.defaultdict(list)
for f in ('transport_legs.csv', 'parameters.csv', 'transport_bottom_up.csv'):
    for q in csv.DictReader(open(f, encoding='utf-8')):
        ids = (q.get('source_id') or q.get('balance_source_id') or '').split(';'); pg = q.get('page_or_table') or ''
        ps = pg.split('; ') if len(ids) > 1 else [pg]
        for k, i in enumerate(ids):
            v = ps[min(k, len(ps) - 1)]
            if i and v and not i.startswith('UN-WPP') and v not in pages[i]: pages[i].append(v)
pages['UN-WPP2024'] = ['Location Dominican Republic, Variant Medium, 2018 to 2050, column PopTotal']
pages['DR-CNE-SIEN-MET'] = ['sections Gasoil (Diesel) and Gasolinas, rows Transporte (how the road rows of the balance are estimated)']
pages['DR-BNEU-T1'] = ['PDF p.23 section 1.c (yearly update of firewood by the share of homes with wood as main fuel); PDF p.8 Cuadro 2.a']
with open('sources.csv', 'w', newline='', encoding='utf-8') as h:
    c = csv.writer(h, lineterminator='\n'); c.writerow(['source_id', 'title', 'issuer', 'class_of_source', 'year', 'url', 'download_file_name', 'pages_or_tables_used'])
    for s in S: c.writerow(s + ['; '.join(pages[s[0]])])
O = 'https://www.one.gob.do/media/'
Q = [
 ['https://sien.cne.gob.do/WebForms/Reportes/ReporteOD.aspx?subsectorId=0&or=720&ss=2&v=1', 'Series de oferta y demanda (CNE, sieDO), export to Excel, TJ, 2018 to the last year', 'Road transport fuel by fuel 2018-2022 in the current edition of the national balance, its conversion factor per tep and its residential firewood by year. FIRST PRIORITY: the 2018 diesel of the current edition may differ a lot from the edition printed in 2020.'],
 ['https://sien.cne.gob.do/WebForms/Reportes/ReporteDato6.aspx?escenarioid=1&subsectorid=1&areaid=1&oc=32&or=558&ss=2&v=1', 'Hidrocarburos, Consumo por sectores (CNE, sieDO), export to Excel', 'Road fuel by fuel for 2023 and 2024'],
 [O + 'ybad2t0o/informe-viviendas-y-hogar-xcnpv-digital.pdf', 'X Censo 2022, Volumen II, Características de la vivienda y del hogar (ONE); use the version with the corrected Cuadro 16 (notice of September 2024)', 'Households in 2022, persons per household, households by main cooking fuel, urban and rural'],
 [O + 'gzdkwnnn/encuestanacionaldehogaresdeprop%C3%B3sitosm%C3%BAltiplesiinformegeneral2018.pdf', 'ENHOGAR 2018, Informe general (ONE)', 'Share of households with wood as main fuel in the base year, urban and rural'],
 [O + 'lu3gwjm0/informe-general-enhogar-2021.pdf', 'ENHOGAR 2021, Informe general (ONE)', 'Same, 2021'],
 [O + 'my1fqfov/informe-general-enhogar-2022.pdf', 'ENHOGAR 2022, Informe general (ONE)', 'Same, 2022'],
 [O + '41sfi2xf/informe-general-enhogar-2024.pdf', 'ENHOGAR 2024, Informe general (ONE)', 'Same, 2024, the latest wave'],
 ['https://www.one.gob.do/datos-y-estadisticas/temas/estadisticas-demograficas/estimaciones-y-proyecciones-demograficas/', 'Estimaciones y proyecciones nacionales de población 1950-2100, revision 2026 (ONE), yearly table', 'Population of every year 2026 to 2050 in place of the two printed end points; household projection if published'],
 ['https://publications.iadb.org/publications/spanish/document/Transporte-automotor-de-carga-en-Belice-Centroam%C3%A9rica-y-Rep%C3%BAblica-Dominicana-An%C3%A1lisis-de-desempe%C3%B1o-y-recomendaciones-de-pol%C3%ADtica.pdf', 'Transporte automotor de carga en Belice, Centroamérica y República Dominicana (IDB-TN-511)', 'Load per truck and km a year of trucks'],
 ['https://mepyd.gob.do/download/4152/informe-de-ejecucion-inversion-publica/372854/precios-sociales-republica-dominicana-2022.pdf', 'Precios sociales, República Dominicana 2022 (MEPyD)', 'Occupancy by vehicle type used for the value of travel time, if printed'],
 ['https://intrant.gob.do/movilidad/index.php/aipmus/proyecto-5-1/item/download/315_9f51da4bde20cde1dabc8b03e92d93cc', 'Estudio de transporte de carga del Gran Santo Domingo (INTRANT)', 'Load per truck'],
 ['https://www.intrant.gob.do/movilidad/index.php/estudios/volumenes-de-trafico/item/download/40_27c2519b1a9c2cf83e51a1a3748c2031', 'Volúmenes de tráfico (INTRANT)', 'Occupancy and load counts, if printed'],
 ['https://dgii.gov.do/noticias/Paginas/DGII-culmina-exito-campa%C3%B1a-marbetes-2024-2025.aspx', 'DGII culmina con éxito campaña de marbetes 2024-2025', 'Vehicles due to renew and renewed, a count of vehicles in circulation'],
 ['https://sustainabledevelopment.un.org/content/documents/Dominican.pdf', 'Sustainable urban transport study, Santo Domingo (UN, 2010)', 'Occupancy from its survey appendix'],
 ['https://unfccc.int/sites/default/files/resource/Dominican%20Republic-%20BUR1.pdf', 'First Biennial Update Report, Dominican Republic', 'km and fuel per km used in the national inventory, if printed']]
with open('manual_downloads.csv', 'w', newline='', encoding='utf-8') as h:
    c = csv.writer(h, lineterminator='\n'); c.writerow(['url', 'title', 'what_it_would_settle']); c.writerows(Q)
print(len(S), 'sources', len(Q), 'manual')
