"""Shared paths, readers and the model-to-balance map of the Ecuador demand trace."""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
JOB = HERE.parent
ROOT = JOB.parent.parent
MODEL = ROOT / "areas" / "Ecuador" / "ECU_Energy"
YEARS = list(range(2021, 2051))
# Balance unit: 10^3 kWh of electricity = 0.6196 BEP (BEN 2024, Factores de Conversion, PDF p.158),
# so 1 kBEP = 3.6 / 0.6196 TJ = 0.0058102 PJ.
PJ_PER_KBEP = 3.6 / 0.6196 / 1000.0
TOL_REL = 0.02
TOL_ABS = 0.05

# Model demand fuel -> list of (balance row, balance column); several pairs are summed.
BEN_MAP = {
    "E5COMDSL": [("COMERCIAL, SERV. PUB.", "DIESEL OIL")],
    "E5COMELE": [("COMERCIAL, SERV. PUB.", "ELECTRICIDAD")],
    "E5COMFOI": [("COMERCIAL, SERV. PUB.", "FUEL OIL")],
    "E5COMLPG": [("COMERCIAL, SERV. PUB.", "GAS LICUADO DE PETROLEO")],
    "E5COMGSL": [("COMERCIAL, SERV. PUB.", "GASOLINA")],
    "E5INDCOK": [("INDUSTRIA", "COQUE")],
    "E5INDDSL": [("INDUSTRIA", "DIESEL OIL")],
    "E5INDELE": [("INDUSTRIA", "ELECTRICIDAD")],
    "E5INDFOI": [("INDUSTRIA", "FUEL OIL")],
    "E5INDLPG": [("INDUSTRIA", "GAS LICUADO DE PETROLEO")],
    "E5INDNGS": [("INDUSTRIA", "GAS NATURAL")],
    "E5INDGSL": [("INDUSTRIA", "GASOLINA")],
    "E5INDFIR": [("INDUSTRIA", "LENA")],
    "E5INDBIM": [("INDUSTRIA", "PRODUCTOS DE CANA")],
    "E5VEGWAS": [("INDUSTRIA", "OTRA BIOMASA")],
    "E5INDCOA": [],
    "E5INDRDF": [],
    "E5INDOID": [],
    "E5INDHYD": [],
    "E5RESELE": [("RESIDENCIAL", "ELECTRICIDAD")],
    "E5RESLPG": [("RESIDENCIAL", "GAS LICUADO DE PETROLEO")],
    "E5RESNGS": [("RESIDENCIAL", "GAS NATURAL")],
    "E5RESKER": [("RESIDENCIAL", "KEROSENE/JETFUEL")],
    "E5RESFIR": [("RESIDENCIAL", "LENA")],
    "E5TAEGSL": [("AEREO", "GASOLINA")],
    "E5TAEJET": [("AEREO", "KEROSENE/JETFUEL")],
    "E5TMADSL": [("MARITIMO", "DIESEL OIL")],
    "E5TMAFOI": [("MARITIMO", "FUEL OIL")],
    "E5TMAGSL": [("MARITIMO", "GASOLINA")],
    "E5TCADSL": [("TERRESTRE CARGA", "DIESEL OIL")],
    "E5TCAGSL": [("TERRESTRE CARGA", "GASOLINA")],
    "E5TRODSL": [("TERRESTRE PASAJEROS", "DIESEL OIL")],
    "E5TROELE": [("TERRESTRE PASAJEROS", "ELECTRICIDAD")],
    "E5TROLPG": [("TERRESTRE PASAJEROS", "GAS LICUADO DE PETROLEO")],
    "E5TROGSL": [("TERRESTRE PASAJEROS", "GASOLINA")],
    "E5TRNFOI": [("TRANSPORTE", "FUEL OIL")],
    "E5TRONGS": [("TRANSPORTE", "GAS NATURAL")],
    "E5TROFOI": [],
    "E5TROBGS": [("TRANSPORTE", "ETANOL"), ("TRANSPORTE", "BIODIESEL")],
    "E5ALLTRNDSL": [],
    "E5ALLTRNELE": [],
    "E5ALLTRNFOI": [],
    "E5ALLTRNLPG": [],
    "E5ALLTRNGSL": [],
    "E5ALLTRNJET": [("BUNKERS / BUNKERS AEREOS", "KEROSENE/JETFUEL")],
    "E5CONDSL": [("OTROS SECTORES", "DIESEL OIL")],
    "E5CONELE": [("OTROS SECTORES", "ELECTRICIDAD")],
    "E5CONLPG": [("OTROS SECTORES", "GAS LICUADO DE PETROLEO")],
    "E5CONGSL": [("OTROS SECTORES", "GASOLINA")],
    "E5CONKER": [("OTROS SECTORES", "KEROSENE/JETFUEL")],
    "E5CONOPE": [("OTROS SECTORES", "NO ENERGETICOS")],
    "E5CONFOI": [("OTROS SECTORES", "FUEL OIL")],
    "E5AGRDSL": [("AGRO,PESCA,MINER.", "DIESEL OIL")],
    "E5AGRLPG": [("AGRO,PESCA,MINER.", "GAS LICUADO DE PETROLEO")],
    "E5AGRGSL": [("AGRO,PESCA,MINER.", "GASOLINA")],
    "E5AGROTP": [("AGRO,PESCA,MINER.", "NO ENERGETICOS")],
    "E5EXPCRU": [("EXPORTACION", "PETROLEO")],
    "E5EXPDSL": [("EXPORTACION", "DIESEL OIL")],
    "E5EXPJET": [("EXPORTACION", "KEROSENE/JETFUEL")],
    "E5EXPFOI": [("EXPORTACION", "FUEL OIL")],
}
# Rows the model holds that are not energy flows of the balance (rail share, transport service demands).
NOT_ENERGY = {"Techs_Rail", "E6TDFREHEA", "E6TRNOMOT"}


def demand_workbook():
    d = pd.read_excel(MODEL / "A1_Outputs" / "A-O_Demand.xlsx", "Demand_Projection")
    return d


def compiled_demand():
    d = pd.read_csv(MODEL / "B1_Output_Params" / "BAU" / "SpecifiedAnnualDemand.csv")
    return d.pivot_table(index="FUEL", columns="YEAR", values="Value")


def ben():
    return pd.read_csv(JOB / "ben_matrix.csv")


def ben_value(b, edition, year, pairs):
    if not pairs:
        return None
    tot = 0.0
    for row, col in pairs:
        x = b[(b.edition == edition) & (b.year == year) & (b.row == row) & (b.column == col)]
        if x.empty:
            raise KeyError((edition, year, row, col))
        tot += float(x.kbep.iloc[0])
    return tot


def within(model_pj, ref_pj):
    return abs(model_pj - ref_pj) <= max(TOL_ABS, TOL_REL * abs(ref_pj))


if __name__ == "__main__":
    sys.exit(0)
