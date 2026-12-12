"""Step 4.1: inputs/scenarios/published_energy_totals.csv, one row per energy total that published_totals_comparison.csv
of main lists (22 rows, in its order), with the columns of inputs/scenarios/published_sector_totals.csv plus
from_year. The published value and unit are those of the published values table the check suite reads (newest
published_values_loaded table of config/gates/registers); document, page, the quantity as printed and the kind of
comparison come from the published documents (PDF pages), read in this job, with the verified values table of the
LAC_NDC_VERIFY job as the lead.

    python -I build_published_energy_totals.py
"""
import csv
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
OUT = ROOT / "inputs" / "scenarios" / "published_energy_totals.csv"
REGISTER = ROOT / "config" / "gates" / "registers" / "published_values_loaded_3_rules_fix.csv"
FIELDS = ["value_id", "country", "sector", "model", "labels", "comparison", "scenario", "year", "published_value",
          "unit", "document", "page", "quantity_as_printed", "basis", "from_year"]

ECU_DOC = "Ecuador PLANMICC, Plan Nacional de Mitigacion del Cambio Climatico (2024)"
GUA_DOC = "Guatemala NDC 3.0 (2026)"
HON_DOC = "Honduras NDC 3.0 (2026)"
JAM_DOC = "Jamaica NDC 3.0, ICTU report (2025)"

ECU_TARGET = ("Figura 19 (Metas del sector Energia) prints the emission level of the energy sector, transport "
              "included, for each phase; the value is a level of the year.")
ECU_PATH = ("Figura 17 (Escenarios del sector Energia) prints the emissions of the Compromiso Climatico 2070 scenario, "
            "energy sector with transport, in the year; the value is a level of the year.")
JAM_LEVEL = ("Item 6(d) and 6(e) print the energy sector emissions in the year under the target; the value is a level "
             "of the year.")

ROWS = [
    # value_id, model, comparison, page, quantity as printed, basis, from_year
    ("ECU-T020", "ECU_Energy", "level", "p.102", "39.200 Gg CO2 eq (Fase I, 2035)", ECU_TARGET, ""),
    ("ECU-T021", "ECU_Energy", "level", "p.102", "35.800 Gg CO2 eq (Fase II, 2050)", ECU_TARGET, ""),
    ("ECU-T022", "ECU_Energy", "level", "p.102", "33.900 Gg CO2 eq (Fase III, 2070)", ECU_TARGET, ""),
    ("ECU-P105", "ECU_Energy", "level", "p.101; p.102", "38.400 (2018, E. CC 2070)", ECU_PATH, ""),
    ("ECU-P106", "ECU_Energy", "level", "p.101; p.102", "39.200 (2035, E. CC 2070)", ECU_PATH, ""),
    ("ECU-P107", "ECU_Energy", "level", "p.101; p.102", "35.800 (2050, E. CC 2070)", ECU_PATH, ""),
    ("ECU-P108", "ECU_Energy", "level", "p.101; p.102", "33.900 (2070, E. CC 2070)", ECU_PATH, ""),
    ("GUA-T005", "GUA_ENERGY", "cut against BAU", "p.26; p.27; p.29",
     "1,184.9 kt CO2 eq (potencial de mitigacion en 2035, Cuadro 1; Reduccion, Cuadro 2)",
     "Cuadro 1 prints the mitigation potential of the energy and transport measures in 2035, and Cuadro 2 the "
     "reduction of the mitigation scenario (27,320.2) against the trend scenario (28,505.1) in 2035; the value is a "
     "cut against BAU in the year.", ""),
    ("GUA-T006", "GUA_ENERGY", "level", "p.29", "27,320.2 kt CO2 eq (Escenario de mitigacion, 2035, Cuadro 2)",
     "Cuadro 2 prints the net emissions of the energy sector, transport included, in the mitigation scenario in "
     "2035; the value is a level of the year.", ""),
    ("GUA-T007", "GUA_ENERGY", "cumulative cut against BAU", "p.26; p.27",
     "7,211.6 kt CO2 eq (acumulado 2026-2035, Cuadro 1)",
     "Cuadro 1 prints the mitigation of the energy and transport measures accumulated from 2026 to 2035 against the "
     "trend scenario; the value is the sum of the yearly cuts against BAU from 2026 to 2035.", "2026"),
    ("GUA-P028", "GUA_ENERGY", "level", "p.29", "27,320.2 kt CO2 eq (Escenario de mitigacion, 2035, Cuadro 2)",
     "Cuadro 2 prints the net emissions of the energy sector, transport included, in the mitigation scenario in "
     "2035; the value is a level of the year.", ""),
    ("HON-T008", "HON_ENERGY", "cut against BAU", "p.25",
     "ENERGIA 5% en reduccion de emisiones respecto al BAU en 2030; mitigacion de 2,519.1 Gg CO2e",
     "The NDC states a 5 percent reduction of energy emissions against BAU in 2030; 2,519.1 Gg is 5 percent of the "
     "national BAU of 2030 that the NDC prints (50,381.3 Gg CO2e, p.22), so the value is a cut against BAU in the "
     "year.", ""),
    ("HON-T009", "HON_ENERGY", "cut against BAU", "p.25",
     "ENERGIA 5.8% en reduccion de emisiones respecto al BAU en 2035; mitigacion de 3,778.6 Gg CO2e",
     "The NDC states a 5.8 percent reduction of energy emissions against BAU in 2035, in the same words as the 2030 "
     "row; the value is a cut against BAU in the year.", ""),
    ("HON-T055", "HON_ENERGY", "level", "p.11", "10,880 Gg CO2e (energy, 2022, 50 percent of the total)",
     "The NDC prints the energy sector emissions of the 2022 inventory; the value is a level of the year.", ""),
    ("JAM-T017", "JAM_ENERGY", "level", "p.21", "5.8 MtCO2eq (energy sector, 2030, unconditional)", JAM_LEVEL, ""),
    ("JAM-T018", "JAM_ENERGY", "level", "p.21", "5.7 MtCO2eq (energy sector, 2035, unconditional)", JAM_LEVEL, ""),
    ("JAM-T019", "JAM_ENERGY", "level", "p.21", "5.5 MtCO2eq (energy sector, 2030, conditional)", JAM_LEVEL, ""),
    ("JAM-T020", "JAM_ENERGY", "level", "p.21", "4.9 MtCO2eq (energy sector, 2035, conditional)", JAM_LEVEL, ""),
    ("JAM-P004", "JAM_ENERGY", "level", "p.21", "5.8 MtCO2eq (energy sector, 2030, unconditional)", JAM_LEVEL, ""),
    ("JAM-P005", "JAM_ENERGY", "level", "p.21", "5.7 MtCO2eq (energy sector, 2035, unconditional)", JAM_LEVEL, ""),
    ("JAM-P006", "JAM_ENERGY", "level", "p.21", "5.5 MtCO2eq (energy sector, 2030, conditional)", JAM_LEVEL, ""),
    ("JAM-P007", "JAM_ENERGY", "level", "p.21", "4.9 MtCO2eq (energy sector, 2035, conditional)", JAM_LEVEL, ""),
]
DOCS = {"ECU": ECU_DOC, "GUA": GUA_DOC, "HON": HON_DOC, "JAM": JAM_DOC}


def main():
    reg = {r["value_id"]: r for r in csv.DictReader(open(REGISTER, encoding="utf-8"))}
    out = []
    for vid, model, comp, page, printed, basis, from_year in ROWS:
        r = reg[vid]
        out.append(dict(value_id=vid, country=r["country"], sector="energy", model=model, labels="", comparison=comp,
                        scenario=r["scenario"], year=r["year"], published_value=r["value_standard"],
                        unit=r["unit_standard"], document=DOCS[vid[:3]], page=page, quantity_as_printed=printed,
                        basis=basis, from_year=from_year))
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(OUT.relative_to(ROOT).as_posix(), len(out))


if __name__ == "__main__":
    main()
