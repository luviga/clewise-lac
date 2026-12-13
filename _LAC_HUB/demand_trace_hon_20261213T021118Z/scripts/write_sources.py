"""Write sources.csv and manual_downloads.csv of the Honduras demand trace.

usage: python -I write_sources.py
"""
import csv
import os

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEN = "Secretaria de Estado en el Despacho de Energia (SEN), Direccion Nacional de Planeamiento y Politica Energetica Sectorial"

SOURCES = [
    ["HON-BEN2018", "Balance Energetico Nacional 2018", SEN, "national official", "2020",
     "https://sen.hn/wp-content/uploads/2020/05/BEN2018_v3.pdf", "ben/BEN2018_v3.pdf",
     "PDF p.74 (printed 61) Cuadro 2 Matriz del Balance Energetico Nacional, kBEP"],
    ["HON-BEN2019", "Balance Energetico Nacional 2019", SEN, "national official", "2021",
     "https://sen.hn/wp-content/uploads/2021/01/BEN-2019.pdf", "ben/BEN-2019.pdf",
     "PDF p.90 (printed 63) Cuadro 6 Matriz del Balance Energetico Nacional (a picture; read by eye); PDF p.57 losses 29.5 percent (2019) and 30.1 percent (2018)"],
    ["HON-BEN2020", "Balance Energetico Nacional 2020", SEN, "national official", "2021",
     "https://sen.hn/wp-content/uploads/2021/12/BEN2020.pdf", "ben/BEN2020.pdf",
     "PDF p.89-90 (printed 71-72) Cuadros 8 and 9 Balance energetico consolidado; PDF p.51 losses 38 percent"],
    ["HON-BEN2021", "Balance Energetico Nacional 2021", SEN, "national official", "2022",
     "https://sen.hn/wp-content/uploads/2022/09/Balance-Energetico-2021.pdf", "ben/Balance-Energetico-2021.pdf",
     "PDF p.121-122 Cuadro 7 Matriz de Balance Energetica de Honduras 2021; PDF p.76 losses 33.3 percent"],
    ["HON-BEN2022", "Balance Energetico Nacional 2022", SEN, "national official", "2023",
     "https://sen.hn/wp-content/uploads/2023/12/Balance-energetico-2022.pdf", "ben/Balance-energetico-2022.pdf",
     "PDF p.122-123 (printed 110-111) Cuadro 5 Matriz consolidada del Balance Energetico Nacional 2022; PDF p.71 losses 36 percent"],
    ["HON-BEN2023", "Balance Energetico Nacional 2023", SEN, "national official", "2025",
     "https://sen.hn/wp-content/uploads/2025/07/BEN2023-1.pdf", "ben/BEN2023-1.pdf",
     "PDF p.115-116 Cuadro 5 Matriz consolidada del Balance Energetico Nacional 2023; PDF p.72 losses about 38 percent"],
    ["HON-BEN2024", "Balance Energetico Nacional 2024", SEN, "national official", "2025",
     "https://sen.hn/wp-content/uploads/2025/10/BEN2024.pdf", "ben/BEN2024.pdf",
     "PDF p.141-142 (printed 130-131) Cuadro 7 Matriz del Balance Energetico Nacional 2024; PDF p.84 losses 36 percent"],
    ["HON-BEN2025", "Balance Energetico Nacional 2025", SEN, "national official", "2026",
     "https://sen.hn/wp-content/uploads/2026/12/BEN2025_final_V021126_ver2-1.pdf", "ben/BEN2025_final_V021126_ver2-1.pdf",
     "PDF p.51 and p.53 (printed 37 and 39) conversion 0.6196 kBEP/GWh citing OLADE 2017; PDF p.116-117 (printed 102-103) Cuadro 8 matrix 2025; PDF p.145 losses about 35 percent"],
    ["HON-ODS-PIEG2026-ANX", "Anexos del Plan Indicativo de Expansion de la Generacion 2026-2035",
     "Operador del Sistema (ODS), Centro Nacional de Despacho", "national official", "2026",
     "https://cnd.enee.hn/wp-content/uploads/2026/09/Anexos-PIEG-2026-2035.pdf", "HON_ODS_Anexos_PIEG_2026-2035.pdf",
     "PDF p.37 (Pagina 37 de 56) Tabla C-2 Proyeccion final de la demanda electrica y tasas de crecimiento 2024-2040; PDF p.33 section C.1.5 losses in transmission and distribution"],
    ["HON-ODS-PIEG2024", "Plan Indicativo de Expansion de la Generacion 2024-2033 (aprobado)",
     "Operador del Sistema (ODS), Centro Nacional de Despacho", "national official", "2024",
     "https://cnd.enee.hn/wp-content/uploads/2024/07/G01-PIEG-2024-2033-Aprobado.pdf", "G01-PIEG-2024-2033-Aprobado.pdf",
     "PDF p.50 Tabla 17 Proyeccion de demanda con tasas de crecimiento del escenario base ENEE (checked; does not match the model)"],
    ["HON-INE-PV2017-2021", "El Parque Vehicular de Honduras 2017-2021", "Instituto Nacional de Estadistica (INE)",
     "national official", "2025", "https://www.ine.gob.hn/wp-content/uploads/2025/05/Parque-Vehicular-2017-2021.pdf",
     "INE_Parque-Vehicular-2017-2021.pdf", "PDF p.5 Grafica 1 total fleet by year (1,899,232 in 2018); PDF p.7 Cuadro 1 fleet by type 2020 and 2021"],
    ["WB-GDP", "World Development Indicators: GDP growth (annual %), Honduras, NY.GDP.MKTP.KD.ZG", "World Bank",
     "international official", "2026",
     "https://api.worldbank.org/v2/country/HND/indicator/NY.GDP.MKTP.KD.ZG?format=json&date=2015:2025&per_page=50",
     "wb_NY.GDP.MKTP.KD.ZG_HND.json", "annual values 2015-2025 (last updated 2026-11-11)"],
    ["WB-POP", "World Development Indicators: Population growth (annual %), Honduras, SP.POP.GROW", "World Bank",
     "international official", "2026",
     "https://api.worldbank.org/v2/country/HND/indicator/SP.POP.GROW?format=json&date=2010:2025&per_page=50",
     "wb_SP.POP.GROW_HND.json", "annual values 2021-2025 (1.668, 1.677, 1.715, 1.685, 1.65)"],
    ["UN-WPP2022", "World Population Prospects 2022, demographic indicators (compact), medium variant",
     "United Nations, Department of Economic and Social Affairs, Population Division", "international official", "2022",
     "https://population.un.org/wpp/Download/Files/1_Indicators%20(Standard)/EXCEL_FILES/1_General/WPP2022_GEN_F01_DEMOGRAPHIC_INDICATORS_COMPACT_REV1.xlsx",
     "WPP2022_compact_wayback.xlsx", "sheets Estimates and Medium variant, Honduras (HND), total population 1 July and growth rate, 2018-2050"],
]

MANUAL = [
    ["https://www.sefin.gob.hn/wp-content/uploads/2026/06/Marco-MacroFiscal-de-Mediano-Plazo-MMFMP-2027-2030.pdf",
     "Marco MacroFiscal de Mediano Plazo 2027-2030 (Secretaria de Finanzas)",
     "official real GDP growth path 2026-2030 for the GDP coupling and the proposed GDP-driven rows; the server refused the connection from this machine"],
    ["https://portalunico.iaip.gob.hn/ver_archivo/MjM5MzA1MA==",
     "La Gaceta publishing the Marco Macroeconomico y Fiscal de Mediano Plazo 2026-2029",
     "same GDP path, earlier edition; HTTP 403 to scripts"],
    ["https://www.imf.org/external/datamapper/NGDP_RPCH@WEO/HND",
     "IMF World Economic Outlook, real GDP growth, Honduras",
     "international fallback for the GDP projection to 2030; the datamapper API answered Access Denied to scripts"],
    ["https://www.bch.hn/ (national accounts section; exact file not found)",
     "Banco Central de Honduras, national accounts, value added by economic activity at constant prices",
     "whether the constant 4.1, 3.4 and 3.0 percent rates are historical sector growth averages; no download link found by search"],
    ["https://www.enee.hn/",
     "ENEE or CREE statistics of transmission and distribution losses, 2018-2024",
     "the split of grid losses between transmission and distribution; the balances and the operator's plans print only the total or the method"],
]


def main():
    with open(os.path.join(JOB, "sources.csv"), "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["source_id", "title", "issuer", "national_or_international_official", "year", "url", "download_file", "pages_or_tables_used"])
        w.writerows(SOURCES)
    with open(os.path.join(JOB, "manual_downloads.csv"), "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["url", "title", "what_it_would_settle"])
        w.writerows(MANUAL)


if __name__ == "__main__":
    main()
