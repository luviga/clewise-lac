"""Write sources.csv and manual_downloads.csv of the Dominican Republic demand trace.

usage: python -I write_sources.py
"""
import csv
import os

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

UNSD_URL = "https://unstats.un.org/unsd/energystats/pubs/balance/{ed}/bcf.pdf"
SOURCES = [
    ["DR-PEN2022", "Plan Energetico Nacional 2022-2036", "Comision Nacional de Energia (CNE)", "national official", 2022,
     "https://www.cne.gob.do/wp-content/uploads/2022/08/Plan-Energetico-Nacional-WEB-2022.pdf",
     "pen/DR_CNE_PEN2022-2036.pdf",
     "PDF p.89 Grafico 47 (REFIDOMSA yield); PDF p.178 (distributor losses 36 percent in 2009, 27 percent in 2019); "
     "PDF p.186 Tabla 59 (energy billed 68, 69, 67 percent 2018-2020); PDF p.221 Tabla 71; PDF p.224 Tabla 75; "
     "PDF p.225 (electricity demand 3.41 percent a year 2018-2036); PDF p.227 Tabla 77 (residential); PDF p.230 Tabla 83 "
     "(commerce, services and public); PDF p.244 Tabla 117 (industry); PDF p.262 Tabla 157 (transport); PDF p.263 Tablas 159 "
     "and 161 (road; rest of sectors); all ktep, tendential scenario"],
    ["DR-OC2024", "Memoria Anual 2024", "Organismo Coordinador del Sistema Electrico Nacional Interconectado (OC-SENI)",
     "national official", 2025, "https://www.oc.do/Informes/Administrativos/Memoria-Anual",
     "oc/DR_OC_Memoria_Anual_2024.pdf",
     "PDF p.133 Tabla 38 Retiros de energia 2001-2024 (transmission losses, percent of injections); "
     "PDF p.72 (2024: 397.94 GWh, 1.73 percent of injections)"],
    ["DR-SIEN-MET", "Metodologia, Sistema de Informacion Energetica Nacional (sieDO)", "Comision Nacional de Energia (CNE)",
     "national official", 2026, "https://sien.cne.gob.do/WebForms/Utilidades/contenido.aspx?archivo=contenido3.1.html",
     "web/sien_metodologia.html", "section Perdidas: technical losses of the SENI; non-technical losses added to residential, "
     "commercial and industrial consumption"],
    ["DR-BCRD-PIB", "Producto Interno Bruto (PIB) por sectores de origen, trimestral 2018-2026, referencia 2018",
     "Banco Central de la Republica Dominicana (BCRD)", "national official", 2026,
     "https://cdn.bancentral.gov.do/documents/estadisticas/sector-real/documents/pib_origen_2018.xlsx",
     "bcrd/pib_origen_2018.xlsx",
     "sheet PIBK_Trim_Acum, block TASAS DE CRECIMIENTO POR ACTIVIDAD ECONOMICA, columns E-D 2019-2025: rows Producto Interno "
     "Bruto, Transporte y Almacenamiento, Comercio, Manufactura Local, Construccion"],
    ["DR-MFMP2026", "Marco Fiscal de Mediano Plazo 2026-2030 (abril 2026)", "Ministerio de Hacienda y Economia",
     "national official", 2026, "https://www.hacienda.gob.do/wp-content/uploads/2026/06/MFMP-2026-2030-Abril-2026-vf.pdf",
     "hacienda/MFMP-2026-2030-Abril-2026-vf.pdf",
     "PDF p.46 Cuadro 5 Panorama macroeconomico 2026-2030, row Crecimiento del PIB real (2.12, 3.75, 5.00, 5.00, 5.00, 5.00)"],
]
SIEDO = "https://sien.cne.gob.do/WebForms/Reportes/"
CNE_I = "Comision Nacional de Energia (CNE), Sistema de Informacion Energetica Nacional (sieDO)"
SOURCES += [
    ["DR-CNE-SIEDO-SERIES", "Series de oferta y demanda, Republica Dominicana 2000-2022 (sieDO export of 10 March 2026)", CNE_I,
     "national official", 2026, SIEDO + "ReporteOD.aspx?subsectorId=0&or=720&ss=2&v=1",
     "cne/siedo/Series de oferta y demanda 20260310190057525.xlsx",
     "one block per year 2018-2022, terajoules: rows Residencial, Comercial servicios y publico, Industrial, Construccion y otros, "
     "Transporte carretero, Transporte aereo, Exportacion, Refineria, Perdidas tecnicas, Consumo final; columns by energy source"],
    ["DR-CNE-SIEDO-MATRIX", "Matriz de balance energetico, Republica Dominicana 2000-2022 (sieDO export of 10 March 2026)", CNE_I,
     "national official", 2026, SIEDO + "ReporteBalanceEnergetico.aspx?or=600&ss=2&v=1",
     "cne/siedo/Matriz de balance energetico 20260310185723394.xlsx",
     "sheets 2018-2022, terajoules; read to check the series: equal in all 2,199 values 2018-2022"],
    ["DR-CNE-SIEDO-ELE", "Electrico, Consumo por sectores, Republica Dominicana 2000-2024 (sieDO export of 10 March 2026)", CNE_I,
     "national official", 2026, SIEDO + "ReporteDato6.aspx?escenarioid=1&subsectorid=2&areaid=1&oc=44&or=596&ss=2&v=1",
     "cne/siedo/Electrico - Consumo por sectores 2026031019161745.xlsx",
     "one block per year and sector, Consumo final neto, GWh; years 2023 and 2024; CNE factor 3.598240 TJ per GWh"],
    ["DR-CNE-SIEDO-HC", "Hidrocarburos, Consumo por sectores, Republica Dominicana 2000-2024 (sieDO export of 10 March 2026)", CNE_I,
     "national official", 2026, SIEDO + "ReporteDato6.aspx?escenarioid=1&subsectorid=1&areaid=1&oc=32&or=558&ss=2&v=1",
     "cne/siedo/Hidrocarburos - Consumo por sectores 20260310194327716.xlsx",
     "one block per year and sector, Consumo final neto, thousand barrels (natural gas million m3); years 2023 and 2024; "
     "CNE factors in TJ per thousand barrels: diesel 5.815202, gasolinas 5.187575, LPG 3.890699, querosene and avtur 5.564536, "
     "fuel oil 5.983144; natural gas 34.727201 TJ per million m3"],
    ["DR-CNE-SIEDO-COAL", "Carbon mineral, Consumo por sectores, Republica Dominicana 2000-2024 (sieDO export of 10 March 2026)", CNE_I,
     "national official", 2026, SIEDO + "ReporteDato6.aspx?escenarioid=1&subsectorid=3&areaid=1&oc=72&or=566&ss=2&v=1",
     "cne/siedo/Coke - Consumo por sectores 20260310190840203.xlsx",
     "one block per year and sector, thousand t of coal and petroleum coke; years 2023 and 2024; CNE factors 29.287765 (coal) "
     "and 28.451517 (petroleum coke) TJ per thousand t"],
    ["DR-CNE-SIEDO-REN", "Renovables, Consumo por sectores, Republica Dominicana 2000-2024 (sieDO export of 10 March 2026)", CNE_I,
     "national official", 2026, SIEDO + "SistemaNumerico.aspx?ss=2",
     "cne/siedo/Renovables - Consumo por sectores 20260310194649329.xlsx",
     "menu Oferta y demanda, Renovables, Consumo por sectores (the item was no longer in the menu read for this job); one block per "
     "year and sector; years 2023 and 2024; CNE factors 15.062151 (firewood) and 28.867579 (charcoal) TJ per thousand t, "
     "5.806556 TJ per thousand bep (bagasse)"],
    ["DR-CNE-SIEDO-LOSS", "Electrico, Perdidas de electricidad, Republica Dominicana 2000-2024 (sieDO export of 10 March 2026)", CNE_I,
     "national official", 2026, SIEDO + "ReporteDato3.aspx?oc=45&or=595&ss=2&v=1",
     "cne/siedo/Electrico - Perdidas de electricidad 20260310191708741.xlsx",
     "row Perdidas tecnicas de electricidad, GWh, columns 2018-2024"],
    ["DR-CNE-SIEDO-HCEXP", "Hidrocarburos, Exportacion, Republica Dominicana 2016-2024 (sieDO export of 10 March 2026)", CNE_I,
     "national official", 2026, SIEDO + "ReporteDato3.aspx?oc=743&or=748&ss=2&v=1",
     "cne/siedo/Hidrocarburos - Exportacion 20260310194448407.xlsx",
     "row Gas Natural, annual columns 2018-2024, million m3 (2023: 1.621, 2024: 0.720)"],
    ["DR-CNE-SIEDO-RENEXP", "Renovables, Exportacion, Republica Dominicana 2012-2018 (sieDO export of 10 March 2026)", CNE_I,
     "national official", 2026, SIEDO + "ReporteDato3.aspx?oc=746&or=750&ss=2&v=1",
     "cne/siedo/Renovables - Exportacion 20260310194705107.xlsx",
     "Carbon Vegetal, Volumen total, thousand t; the report ends in 2018 (2.53 thousand t); no charcoal exports after 2018"],
]
for ed, yrs in ((2019, "2018 and 2019"), (2020, "2019 and 2020"), (2021, "2020 and 2021"), (2022, "2021 and 2022")):
    SOURCES.append([f"UNSD-EB{ed}", f"{ed} Energy Balances (countries C to F)", "United Nations Statistics Division",
                    "international official", ed, UNSD_URL.format(ed=ed),
                    f"unsd/UNSD_EB{ed}_bcf.pdf",
                    f"Dominican Republic, printed p.98-99 (PDF p.43-44), terajoules, data years {yrs}; used only for domestic "
                    "aviation and aviation bunkers, which the CNE balance does not separate"])

MANUAL = [
    ["https://sien.cne.gob.do/WebForms/Reportes/ReporteBalanceEnergetico.aspx?or=600&ss=2&v=1",
     "Matriz de balance energetico 2023 and 2024 (CNE, sieDO), export to Excel in TJ",
     "industrial fuel oil 2023-2024 (no fuel oil block in the hydrocarbon sector export after 2022) and the refinery rows 2023-2024; "
     "the exports read end in 2022; the report server answered HTTP 473 to every request from this machine"],
    ["https://sien.cne.gob.do/WebForms/Reportes/ReporteBalanceCentros.aspx?oc=33&or=556&ss=2&v=1",
     "Hidrocarburos, Balance por centros 2018-2024 (CNE, sieDO), as exported",
     "refinery crude input and product output 2023-2024 against the model REF_* limits; the copy found was edited after export, "
     "so it was not used"],
]


def w(path, header, rows):
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def main():
    w(os.path.join(JOB, "sources.csv"),
      ["source_id", "title", "issuer", "national_or_international_official", "year", "url", "download_file", "pages_or_tables_used"],
      SOURCES)
    w(os.path.join(JOB, "manual_downloads.csv"), ["url", "title", "what_it_would_settle"], MANUAL)
    print(len(SOURCES), "sources", len(MANUAL), "manual")


if __name__ == "__main__":
    main()
