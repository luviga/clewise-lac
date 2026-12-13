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
    ["HON-BCH-BE2025", "Boletin Estadistico Edicion Especial 2025", "Banco Central de Honduras (BCH), Departamento de Gestion de Informacion Economica",
     "national official", "2026",
     "https://www.bch.hn/estadisticos/GIE/LIBBoletin%20Estadistico%20Edicion%20Especial/Boletin%20Estad%C3%ADstico%20Edici%C3%B3n%20Especial%202025.pdf",
     "BCH_Boletin_Estadistico_Edicion_Especial_2025.pdf",
     "PDF p.130 (printed 115) Cuadro 105 Producto Interno Bruto enfoque de la produccion y del gasto, a precios constantes, 2019-2025 (a picture; read by eye): GDP 2.6, -9.0, 12.6, 4.1, 3.6, 3.6, 3.8 percent and value added by activity"],
    ["HON-BCH-PM2026", "Programa Monetario 2026-2027", "Banco Central de Honduras (BCH)", "national official", "2026",
     "https://www.bch.hn/estadisticos/AM/LIBPROGRAMA%20MONETARIO/PROGRAMA%20MONETARIO%202026-2027.pdf",
     "BCH_Programa_Monetario_2026-2027.pdf",
     "PDF p.7 Proyeccion de Principales Variables Macroeconomicas 2026-2027: PIB real 3.8 observed 2025, 3.0 to 4.0 in 2026 and 2027; PDF p.22 growth of 3.8 percent in 2025 close to potential"],
    ["HON-INE-PROY2013-2050", "XVII Censo de Poblacion y VI de Vivienda 2013, Tomo 9: Honduras, Proyecciones de Poblacion 2013-2050",
     "Instituto Nacional de Estadistica (INE)", "national official", "2025",
     "https://ine.gob.hn/wp-content/uploads/2025/02/Tomo-9-Proyecciones-poblacion-2013-2050.pdf",
     "INE_Tomo-9-Proyecciones-poblacion-2013-2050.pdf",
     "total population at 1 July: annual tables 2013-2030 on PDF p.26 to p.94 (one year every four pages), five-year tables 2035-2050 on PDF p.252, 256, 260, 264"],
    ["UN-WPP2022", "World Population Prospects 2022, demographic indicators (compact)",
     "United Nations, Department of Economic and Social Affairs, Population Division", "international official (origin check only, never a comparison value)", "2022",
     "https://population.un.org/wpp/Download/Files/1_Indicators%20(Standard)/EXCEL_FILES/1_General/WPP2022_GEN_F01_DEMOGRAPHIC_INDICATORS_COMPACT_REV1.xlsx",
     "WPP2022_compact_wayback.xlsx", "sheets Estimates and Medium variant, Honduras (HND), total population 1 July 2018-2022: shows where the model's side-sheet population comes from"],
]

MANUAL = [
    ["https://www.sefin.gob.hn/wp-content/uploads/2026/06/Marco-MacroFiscal-de-Mediano-Plazo-MMFMP-2027-2030.pdf",
     "Marco MacroFiscal de Mediano Plazo 2027-2030 (Secretaria de Finanzas)",
     "official real GDP growth path 2026-2030 for the GDP coupling and the proposed GDP-driven rows (the central bank prints only 2026 and 2027, as a range); the server refused the connection again on 2026-12-13"],
    ["https://portalunico.iaip.gob.hn/ver_archivo/MjM5MzA1MA==",
     "La Gaceta publishing the Marco Macroeconomico y Fiscal de Mediano Plazo 2026-2029",
     "same GDP path, earlier edition; HTTP 403 to scripts"],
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
