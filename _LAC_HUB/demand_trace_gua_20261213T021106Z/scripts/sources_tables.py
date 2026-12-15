"""Writes sources.csv, manual_downloads.csv, gdp_basis.csv and conversion_check.csv of the Guatemala demand trace."""
import sys
from pathlib import Path

import pandas as pd

JOB = Path(__file__).resolve().parents[1]


def write(rows, name):
    pd.DataFrame(rows).to_csv(JOB / name, index=False, lineterminator="\n")


MEM = "Ministerio de Energia y Minas (MEM), Guatemala"
AMM = "Administrador del Mercado Mayorista (AMM), Guatemala"
SOURCES = [
    ("BE2010", "Informe Balance Energetico 2010", MEM, "national official", "2011",
     "https://www.mem.gob.gt/wp-content/uploads/2012/06/INFORME_BALANCE_ENERGETICO.pdf", "INFORME_BALANCE_ENERGETICO_2010.pdf",
     "PDF p.8, conversion factor table: 1 MWh de electricidad = 0.6196 BEP"),
    ("BE2018", "Balance Energetico 2018", MEM, "national official", "2019",
     "https://mem.gob.gt/wp-content/uploads/2020/10/BALANCE-ENERGETICO-2018.pdf", "BALANCE-ENERGETICO-2018.pdf",
     "PDF p.6 (printed 5) Tabla 1 primary sources; PDF p.7 (printed 6) Tabla 2 secondary sources, kBEP"),
    ("BE2021", "Balance Energetico 2021", MEM, "national official", "2022",
     "https://mem.gob.gt/wp-content/uploads/2022/07/Balance-Energetico-2021-1.pdf", "BALANCE-ENERGETICO-2021.pdf",
     "PDF p.9 (printed 8) Tabla 1; PDF p.12 (printed 11) Tabla 2, kBEP"),
    ("BE2023", "Balance Energetico 2023", MEM, "national official", "2024",
     "https://mem.gob.gt/wp-content/uploads/2024/08/BALANCE-ENERGETICO-2023.pdf", "BALANCE-ENERGETICO-2023.pdf",
     "PDF p.9 Tabla 1; PDF p.12 Tabla 3, kBEP"),
    ("BE2024", "Balance Energetico 2024", MEM, "national official", "2025",
     "https://mem.gob.gt/wp-content/uploads/2025/07/BALANCE-ENERGETICO-2024.pdf", "BALANCE-ENERGETICO-2024.pdf",
     "PDF p.9 Tabla 1; PDF p.12 Tabla 3, kBEP"),
]
for y, f, url, pg in [
    (2018, "AMM_INFEST20180101_01.pdf", "https://www.amm.org.gt/pdfs2/informes/2018/INFEST20180101_01.pdf", "PDF p.2, summary text: losses 396.93 GWh, 2.97% of total production; production 13,348.12 GWh"),
    (2019, "AMM_INFEST20190101_01.pdf", "https://www.amm.org.gt/pdfs2/informes/2019/INFEST20190101_01.pdf", "PDF p.2, summary text: losses 415.89 GWh, 3.11% of total production"),
    (2020, "AMM_INFEST20200101_01.pdf", "https://www.amm.org.gt/pdfs2/informes/2020/INFEST20200101_01.pdf", "PDF p.2, summary text: losses 377.47 GWh, 3.09% of total production"),
    (2021, "AMM_INFEST20210101_01_FINAL_PDF_.pdf", "https://www.amm.org.gt/pdfs2/informes/2021/INFEST20210101_01(FINAL_PDF).pdf", "PDF p.2, summary text: losses 434.37 GWh, 3.30% of total production; production 13,172.54 GWh"),
    (2022, "AMM_INFEST20220101_01_FINAL_PDF_.pdf", "https://www.amm.org.gt/pdfs2/informes/2022/INFEST20220101_01(FINAL_PDF).pdf", "PDF p.6, consumption by participant: Perdidas 477.6 GWh, 3.5%"),
    (2023, "AMM_INFEST20230101_01_FINAL_PDF_.pdf", "https://www.amm.org.gt/pdfs2/informes/2023/INFEST20230101_01(FINAL_PDF).pdf", "PDF p.6, consumption by participant: Perdidas 467.2 GWh, 3.3%"),
    (2024, "AMM_INFEST20240101_01_FINAL_PDF_.pdf", "https://www.amm.org.gt/pdfs2/informes/2024/INFEST20240101_01(FINAL_PDF).pdf", "PDF p.6, consumption by participant: Perdidas 457.6 GWh, 3.1%"),
    (2025, "AMM_INFEST20250101_01_FINAL_PDF_.pdf", "https://www.amm.org.gt/pdfs2/informes/2025/INFEST20250101_01(FINAL_PDF).pdf", "PDF p.6, consumption by participant: Perdidas 458.08 GWh, 2.91%"),
]:
    SOURCES.append((f"AMM{y}", f"Informe Estadistico {y}", AMM, "national official", str(y + 1), url, f, pg))
SOURCES += [
    ("CNEE2022", "Compendio Estadistico 2022", "Comision Nacional de Energia Electrica (CNEE), Guatemala", "national official", "2023",
     "https://www.cnee.gob.gt/xhtml/informacion/Docs/Compendio_Estadistico_2022.pdf", "Compendio_Estadistico_2022.pdf",
     "PDF p.18, Datos Generales 2018 to 2022: energia importada total 826 (2018), energia exportada total 2,500 (2018) GWh"),
    ("CNEE2024", "Compendio Estadistico 2024", "Comision Nacional de Energia Electrica (CNEE), Guatemala", "national official", "2024",
     "https://www.cnee.gob.gt/xhtml/informacion/Docs/Compendio_Estadistico_2024.pdf", "Compendio_Estadistico_2024.pdf",
     "PDF p.12, Tabla 2 Datos Generales 2019 to 2023: energia importada total 1,141 (2021), 1,900 (2023); energia exportada total 1,116 (2021), 1,053 (2023); Perdidas en el SIN 408.8 to 455.5 GWh"),
    ("PEG2022", "Plan de Expansion Indicativo del Sistema de Generacion 2022-2052", MEM + "; hosted by CNEE", "national official", "2022",
     "https://www.cnee.gob.gt/PlanesExpansion/2022-2052/Plan_de_Expansion_Indicativo_del_Sistema_de_Generacion_%202022%20%E2%80%93%202052.pdf",
     "PEG_2022_2052_CNEE.pdf", "PDF p.41 (2021 real GDP growth 7.5 %); PDF p.114 Grafica 54 (medium energy demand growth 2.85%, low 1.63%)"),
    ("PEG2024", "Plan de Expansion Indicativo del Sistema de Generacion 2024-2054", MEM + "; hosted by CNEE", "national official", "2024",
     "https://www.cnee.gob.gt/PlanesExpansion/2024-2054/PEG%202024-2054.pdf", "GUA_PEG_2024-2054.pdf",
     "PDF p.82 Tabla 6: average energy growth 3.47% historic since 2018, 3.02% medium, 4.38% high"),
    ("PEGT2020", "Plan de Expansion del Sistema de Generacion y Transporte 2020-2034", MEM + ", UPEM; hosted by CNEE", "national official", "2020",
     "https://www.cnee.gob.gt/PlanesExpansion/Docs/PlanExpansionSistemaGeneracionTransporte2020-2034.pdf", "PEGT_2020_2034.pdf",
     "PDF p.29 (printed 28): GDP projection, high growth case 3.8%, low 3.0% (constant 2001 prices, from Banguat)"),
    ("BANGUAT", "Producto Interno Bruto, ano de referencia 2013, anos 2013-2026 (cuadro 1.1)", "Banco de Guatemala (Banguat)", "national official", "2026",
     "https://banguat.gob.gt/sites/default/files/banguat/cuentasnac/PIB2013/resumidos/1.1_PIB_Tasa_de_Variacion_AR2013.xlsx",
     "banguat_1.1_PIB_Tasa_de_Variacion_AR2013.xlsx", "single sheet: real GDP (chained volume, reference 2013) and variation percent 2014 to 2025, projection 2026"),
    ("BANGUATPC", "PIB per capita, anos 2013-2025 (cuadro 5)", "Banco de Guatemala (Banguat), population from the Instituto Nacional de Estadistica (INE)", "national official", "2026",
     "https://banguat.gob.gt/sites/default/files/banguat/cuentasnac/PIB2013/resumidos/5._PIB_per_capita.xlsx",
     "banguat_5_PIB_per_capita.xlsx", "single sheet (PDF version one page): 2015 population 15,567.4 thousand, GDP per capita 30,578.1 quetzales and 3,994.2 US dollars"),
]
MANUAL = [
    ("https://mem.gob.gt/que-hacemos/area-energetica/estadisticas/balance-energetico/", "MEM Balance Energetico 2019",
     "history of every balance-derived row in 2019, including the E5INDCOK jump (+134 percent in the model) and its split between industry and own use"),
    ("https://mem.gob.gt/que-hacemos/area-energetica/estadisticas/balance-energetico/", "MEM Balance Energetico 2020",
     "history of every balance-derived row in 2020"),
    ("https://mem.gob.gt/que-hacemos/area-energetica/estadisticas/balance-energetico/", "MEM Balance Energetico 2022",
     "history of every balance-derived row in 2022, the E5INDCOK jump (+69 percent in the model), and the 2022 gasoline value behind the 6.88 percent rate"),
    ("https://portal.sat.gob.gt/portal/parque-vehicular/", "SAT Parque vehicular (vehicle registry statistics) 2018 to 2024",
     "fleet counts behind the 2018 transport demands and the passenger share rows (automobiles 1,211,173; motorcycles 1,326,789; private buses 14,140; minibuses 80,300; public buses 16,400; heavy trucks 172,885; light trucks 619,135 in the workbook)"),
]


def main():
    write([dict(zip(["source_id", "title", "issuer", "official_type", "year", "url", "download_file", "pages_or_tables_used"], s)) for s in SOURCES], "sources.csv")
    write([{"url": u, "title": t, "what_it_would_settle": w, "why_manual": "the site answers scripts and the in-app browser with a block page (HTTP 403)"} for u, t, w in MANUAL], "manual_downloads.csv")

    gdp = [
        ("_GDP_Ref.xlsx GDP 2018 to 2020 (level)", "68,004; 70,634; 69,561 (millions, constant 2015 US$)", "output only: B1 divides externality costs by it (Externalities_GDP column); no demand uses it",
         "method recoverable", "Banguat's 2015 GDP in US dollars (population 15,567.4 thousand times 3,994.2 dollars per person: 62,179 million) carried forward by Banguat's real GDP volume gives 68,053; 70,787; 69,524, within 0.25 percent; the table's -1.52 percent for 2020 is an earlier estimate of Banguat's -1.79 percent", "BANGUATPC;BANGUAT"),
        ("_GDP_Ref.xlsx GDP growth 2021 to 2023", "3.5 percent a year", "output only", "unexplained",
         "Banguat gives 8.04, 4.15 and 3.52 percent", "BANGUAT"),
        ("_GDP_Ref.xlsx GDP growth 2024 to 2050", "3.8 percent a year", "output only", "sourced",
         "the high GDP growth case of PEGT 2020-2034 (3.8 percent; low case 3.0)", "PEGT2020"),
        ("_GDP_Ref.xlsx sheets Elasticities and Intensities", "e_Passenger 2.4, -6.2, 1.6 to 2024, 0.8 in 2050; e_Freight 1.8, -3.6, 1.1, 0.8; i_NT_elec 560.7 to 392.5; i_NT_fossil 617.8 to 497.9",
         "read by no script of the model (A2 and B1 read only the GDP sheet)", "unexplained", "no source recorded; no effect on any compiled value", ""),
        ("A-Xtra_Projections.xlsx Variation_GDP 2019 to 2023", "3.2 percent a year", "drives the four road transport demands (2019 to 2024 included)",
         "unexplained", "appears in no plan; Banguat's observed growth is 4.02, -1.79, 8.04, 4.15, 3.52 percent (average 3.54)", "BANGUAT"),
        ("A-Xtra_Projections.xlsx Variation_GDP 2024 to 2050", "3.8 percent a year", "drives the four road transport demands", "sourced",
         "the high GDP growth case of PEGT 2020-2034", "PEGT2020"),
        ("A-Xtra_Projections.xlsx e_Passenger", "2.4 (2019), 1.7 (2020 to 2024), 2.4 (2025) falling to 0.43 (2050), every year typed", "passenger demands",
         "unexplained", "no source recorded; no national document found with a transport demand elasticity", ""),
        ("A-Xtra_Projections.xlsx e_Freight", "1.6 (2019 to 2024), 1.8 (2025), 1.7, 1.7, 1.0, 0.8, 0.6 (2030), linear to 0.12 (2050)", "freight demands",
         "unexplained", "no source recorded", ""),
        ("A-O_Demand.xlsx transport base year 2018", "85.38 Gpkm private, 14.46 Gpkm public, 17.36 Gtkm heavy, 23.72 Gtkm light", "starting point of the four road transport demands",
         "unexplained", "each equals fleet times occupancy times annual distance in the workbook's share rows; fleet counts not yet sourced (vehicle registry, manual download); occupancy and distance carry no source", ""),
    ]
    write([dict(zip(["item", "model_value", "what_it_drives", "class", "basis", "source_ids"], g)) for g in gdp], "gdp_basis.csv")

    conv = []
    for y, flow, kbep, gwh, src in [(2018, "electricity imports", 511.62, 826, "BE2018;CNEE2022"), (2018, "electricity exports", 1549.24, 2500, "BE2018;CNEE2022"),
                                     (2021, "electricity imports", 706.93, 1141, "BE2021;CNEE2024"), (2021, "electricity exports", 691.32, 1116, "BE2021;CNEE2024"),
                                     (2023, "electricity imports", 1204.66, 1900, "BE2023;CNEE2024"), (2023, "electricity exports", 659.41, 1053, "BE2023;CNEE2024")]:
        conv.append({"year": y, "flow": flow, "balance_kbep": kbep, "regulator_gwh": gwh, "gwh_per_kbep": round(gwh / kbep, 4),
                     "mem_factor_gwh_per_kbep": round(1 / 0.6196, 4), "model_factor_gwh_per_kbep": round(6.1178 / 3.6, 4), "source_ids": src})
    write(conv, "conversion_check.csv")


if __name__ == "__main__":
    sys.exit(main())
