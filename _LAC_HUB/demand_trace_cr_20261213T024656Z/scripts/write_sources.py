"""Write sources.csv and manual_downloads.csv of the Costa Rica demand trace.

usage: python -I write_sources.py
"""
import csv
import os

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SOURCES = [
    ["CR-BEN2022", "Balance Energetico Nacional de Costa Rica, Informe 2022",
     "Ministerio de Ambiente y Energia (MINAE), Viceministerio de Energia, Direccion Nacional de Energia", "national official", "2025",
     "https://www.minae.go.cr/energia/ben/Informe%20Balance%20de%20Energia%202022.pdf", "BEN_2022.pdf",
     "PDF p.39 electricity consumption by sector (GWh); PDF p.40-42 Tablas 3 to 7 hydrocarbons by sector (TJ); PDF p.43 biomass; "
     "PDF p.57 Matriz de datos del Balance Energia Nacional 2022 (TJ): rows 3, 29, 30, 32, 33-a to 33-d, 34, 35, 36"],
    ["CR-CENCE2021", "Informe Anual de la Operacion del Sistema Electrico Nacional 2021",
     "Instituto Costarricense de Electricidad (ICE), Centro Nacional de Control de Electricidad (CENCE)", "national official", "2022",
     "https://apps.grupoice.com/CenceWeb/documentos/3/3008/16/Informe%20%20Anual%20CENCE%202021.pdf", "cence/Informe__Anual_CENCE_2021.pdf",
     "PDF p.27 Intercambio Regional MWh, TOTAL Exportacion 1 641 154,91; PDF p.16 ICE exports 1 009 042 MWh"],
    ["CR-CENCE2022", "Informe Anual 2022, Sistema Electrico",
     "Instituto Costarricense de Electricidad (ICE), Division Operacion y Control del Sistema Electrico (DOCSE)", "national official", "2023",
     "https://apps.grupoice.com/CenceWeb/documentos/3/3008/19/Informe%20Anual%20DOCSE%202022.pdf", "cence/Informe_Anual_DOCSE_2022.pdf",
     "PDF p.28 Intercambio Regional MWh, TOTAL Exportacion 1 386 812,48; PDF p.16 ICE exports 773.986,699 MWh"],
    ["CR-CENCE2023", "Informe Anual 2023, Sistema Electrico",
     "Instituto Costarricense de Electricidad (ICE), Division Operacion y Control del Sistema Electrico (DOCSE)", "national official", "2024",
     "https://apps.grupoice.com/CenceWeb/documentos/3/3008/21/Informe%20Anual%202023.pdf", "cence/Informe_Anual_2023.pdf",
     "PDF p.26 Intercambio Regional MWh, TOTAL Exportacion 433,626.92; PDF p.18 ICE exports 10 7602,49 MWh (as printed)"],
    ["CR-CENCE2024", "Informe Anual 2024, Sistema Electrico",
     "Instituto Costarricense de Electricidad (ICE), Division Operacion y Control del Sistema Electrico (DOCSE)", "national official", "2025",
     "https://apps.grupoice.com/CenceWeb/documentos/3/3008/24/Informe%20Anual%202024.pdf", "cence/Informe_Anual_2024.pdf",
     "PDF p.24 Intercambio Regional MWh, TOTAL Exportacion 844.496,01; PDF p.16 ICE exports 132 447.98 MWh"],
    ["CR-ICE-PEG2024", "Plan de Expansion de la Generacion Electrica 2024-2040",
     "Instituto Costarricense de Electricidad (ICE), Direccion Planificacion y Sostenibilidad", "national official", "2025",
     "https://www.grupoice.com/wps/wcm/connect/20b300e4-c4df-4994-b1b1-372726fa4f3b/PLAN+DE+EXPANSION+DE+LA+GENERACION+ELECTRICA+2024-2040.pdf?MOD=AJPERES&CVID=pFal9fj",
     "ice/CR_ICE_PEG_2024-2040.pdf",
     "PDF p.76 (printed 59) long-term growth 2.3 percent in energy; PDF p.77 (printed 60) Tabla 6.2 sales, transmission and generation, GWh; "
     "PDF p.78 (printed 61) Tabla 6.3 annual growth, percent"],
    ["CR-ICE-PEG2022", "Plan de Expansion de la Generacion Electrica 2022-2040",
     "Instituto Costarricense de Electricidad (ICE)", "national official", "2023",
     "https://www.grupoice.com/wps/wcm/connect/741c8397-09f0-4109-a444-bed598cb7440/PEG+2022-2040+versi%C3%B3n+final.pdf?MOD=AJPERES&CVID=oLtHPgv",
     "ice/PEG_2022-2040.pdf", "PDF p.76 long-term growth 1.6 percent in energy (earlier edition, checked and not used)"],
    ["CR-BCCR-MA2019", "Memoria Anual 2019", "Banco Central de Costa Rica (BCCR)", "national official", "2020",
     "https://www.bccr.fi.cr/content/dam/bccr/bccr-espanol/publicaciones/memoria-anual/memoria-anual-2019.pdf", "gdp/memoria-anual-2019.pdf",
     "PDF p.35: real GDP (PIB en volumen) grew 2,1% in 2019"],
    ["CR-BCCR-MA2021", "Memoria Anual 2021", "Banco Central de Costa Rica (BCCR)", "national official", "2022",
     "https://www.bccr.fi.cr/content/dam/bccr/bccr-espanol/publicaciones/memoria-anual/memoria-anual-2021.pdf", "gdp/memoria-anual-2021.pdf",
     "PDF p.16: contraction of 4,1% in 2020"],
    ["CR-BCCR-MA2022", "Memoria Anual 2022", "Banco Central de Costa Rica (BCCR)", "national official", "2023",
     "https://www.bccr.fi.cr/content/dam/bccr/bccr-espanol/publicaciones/memoria-anual/memoria-anual-2022.pdf", "gdp/memoria-anual-2022.pdf",
     "PDF p.37: GDP grew 4,3% in 2022 (first estimate), below the 7,8% of 2021"],
    ["CR-BCCR-MA2023", "Memoria Anual 2023", "Banco Central de Costa Rica (BCCR)", "national official", "2024",
     "https://www.bccr.fi.cr/content/dam/bccr/bccr-espanol/publicaciones/memoria-anual/memoria-anual-2023.pdf", "gdp/memoria-anual-2023.pdf",
     "PDF p.21: GDP grew 5,1% in 2023, above the 4,6% of 2022"],
    ["CR-BCCR-MA2024", "Memoria Anual 2024", "Banco Central de Costa Rica (BCCR)", "national official", "2025",
     "https://www.bccr.fi.cr/content/dam/bccr/bccr-espanol/publicaciones/memoria-anual/memoria-anual-2024.pdf", "gdp/memoria-anual-2024.pdf",
     "PDF p.34: GDP grew 4,3% in 2024, below the 5,1% of 2023"],
    ["CR-BCCR-MA2025", "Memoria Anual 2025", "Banco Central de Costa Rica (BCCR)", "national official", "2026",
     "https://www.bccr.fi.cr/content/dam/bccr/bccr-espanol/publicaciones/memoria-anual/memoria-anual-2025.pdf", "gdp/memoria-anual-2025.pdf",
     "PDF p.17: GDP grew 4,6% in 2025, above 2024 (4,1%) and the average of the previous five years (3,7%); PDF p.34: GDP grew 4,6% in 2025"],
    ["CR-BCCR-IPM2026-10", "Comunicado de prensa CP-BCCR-026-2026: BCCR estima un crecimiento promedio cercano a 3,5% para el bienio 2027-2028 (Informe de Politica Monetaria, octubre 2026)",
     "Banco Central de Costa Rica (BCCR)", "national official", "2026",
     "https://www.bccr.fi.cr/content/dam/bccr/comunicacion-y-prensa/comunicados-de-prensa/cp-bccr-026-2026-ipm-octubre-2026.pdf",
     "gdp/cp-bccr-026-2026-ipm-octubre-2026.pdf", "p.1: GDP growth 3,2% in 2026, 3,3% in 2027 and 3,6% in 2028"],
]

MANUAL = [
    ["https://www.minae.go.cr/energia/ben/Informe%20Balance%20de%20Energia%202021.pdf", "Balance Energetico Nacional de Costa Rica, Informe 2021 (MINAE)",
     "the 2021 values of every E5 row (all rows hold 2021 values; the 2021 electricity sum does not match the operator's sales); the server answers 404 and sepse.go.cr and energia.minae.go.cr do not resolve"],
    ["https://www.minae.go.cr/energia/ben/", "Balance Energetico Nacional de Costa Rica, Informes 2023 and 2024 (MINAE)",
     "the observed 2023 and 2024 values that the model projects for every E5 row; the folder answers 403 and the 2023 and 2024 file names answer 404"],
    ["https://gee.bccr.fi.cr/indicadoreseconomicos/Cuadros/frmVerCatCuadro.aspx?idioma=1&CodCuadro=5782", "BCCR national accounts database, Producto Interno Bruto en volumen, annual variation",
     "the current revised real growth for 2019 to 2023 (the 2025 annual report's 2020-2024 average of 3.7 percent is above the 3.5 of the rates printed in earlier annual reports) and the unrounded rates to compare with the model's 4.551, 5.112 and 4.321; the host refuses connections from this machine on ports 443 and 80"],
    ["https://www.imf.org/external/datamapper/api/v1/NGDP_RPCH/CRI", "IMF World Economic Outlook, real GDP growth, Costa Rica (a lead on provenance, not a source)",
     "whether the model's GDP column from 2025 (3.443, 3.434, 3.536, 3.529, 3.509, then 3.5) is a WEO vintage; no central bank report read gives these values; HTTP 403 to scripts"],
    ["https://www.grupoice.com/", "ICE, Informe de Proyecciones de Demanda Electrica Nacional 2024-2040 (cited as note 34 of PEG 2024-2040)",
     "the unrounded medium growth rates; the model is 0.1 point above Table 6.3 in 2025, 2028, 2032, 2033 and 2034; no download address found"],
]


def w(path, header, rows):
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


w(os.path.join(JOB, "sources.csv"),
  ["source_id", "title", "issuer", "national_or_international_official", "year", "url", "download_file", "pages_or_tables_used"], SOURCES)
w(os.path.join(JOB, "manual_downloads.csv"), ["url", "title", "what_it_would_settle"], MANUAL)
print(len(SOURCES), "sources,", len(MANUAL), "manual downloads")
