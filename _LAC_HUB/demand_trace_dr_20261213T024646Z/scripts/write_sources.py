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
for ed, yrs in ((2019, "2018 and 2019"), (2020, "2019 and 2020"), (2021, "2020 and 2021"), (2022, "2021 and 2022")):
    SOURCES.append([f"UNSD-EB{ed}", f"{ed} Energy Balances (countries C to F)", "United Nations Statistics Division",
                    "international official", ed, UNSD_URL.format(ed=ed),
                    f"unsd/UNSD_EB{ed}_bcf.pdf",
                    f"Dominican Republic, printed p.98-99 (PDF p.43-44), terajoules, data years {yrs}"])

MANUAL = [
    ["https://sien.cne.gob.do/WebForms/Reportes/ReporteBalanceEnergetico.aspx?or=600&ss=2&v=1",
     "Matriz de balance energetico 2018 to 2024 (CNE, sieDO), export to Excel in 10^3 bep or J",
     "the row-by-row history check of every E5 row against the national balance for 2018-2022 (the source the model documentation names "
     "through SieLAC) and the observed 2023-2024 values; the report server answered HTTP 473 to every request from this machine and "
     "the site asks for sign-in for updated data"],
    ["https://sien.cne.gob.do/WebForms/Reportes/ReporteOD.aspx?subsectorId=0&or=720&ss=2&v=1",
     "Series de oferta y demanda (CNE, sieDO), rows Actividad, columns Energetico, one year at a time",
     "same values as the matrix, by sector and fuel; same HTTP 473 failure"],
    ["https://sielac.olade.org/WebForms/Reportes/ReporteBalanceEnergetico.aspx?or=600&ss=2&v=1",
     "OLADE SieLAC Matriz de balance energetico, Republica Dominicana 2018-2022",
     "the international copy of the CNE balance that the model documentation cites; years after 2010 need sign-in"],
    ["https://cne.gob.do/documentos/tecnicos/estudio-energetico/",
     "Balance Nacional de Energia Neta publications of the CNE, if listed in this document library",
     "a downloadable national balance per year; the document list did not load for scripts or the browser pane"],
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
