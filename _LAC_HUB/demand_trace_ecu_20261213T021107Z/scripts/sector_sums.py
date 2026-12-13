"""Step 2 sum check: model demand rows summed by balance sector against the balance sector total (BEN 2023 edition).
Writes sector_sum_check.csv. Usage: python -I sector_sums.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trace_common import BEN_MAP, JOB, PJ_PER_KBEP, ben, compiled_demand  # noqa: E402

SECTORS = {
    "TRANSPORTE": ["TERRESTRE CARGA", "TERRESTRE PASAJEROS", "MARITIMO", "AEREO", "TRANSPORTE"],
    "INDUSTRIA": ["INDUSTRIA"], "RESIDENCIAL": ["RESIDENCIAL"], "COMERCIAL, SERV. PUB.": ["COMERCIAL, SERV. PUB."],
    "AGRO,PESCA,MINER.": ["AGRO,PESCA,MINER."], "OTROS SECTORES": ["OTROS SECTORES"],
}


def main():
    b = ben()
    comp = compiled_demand()
    out = []
    for y in (2021, 2022, 2023):
        for sec, rows in SECTORS.items():
            codes = [c for c, pairs in BEN_MAP.items() if pairs and pairs[0][0] in rows]
            model = sum(float(comp.loc[c, y]) for c in codes)
            tot = b[(b.edition == "BEN 2023") & (b.year == y) & (b.row == sec) & (b.column == "TOTAL")].kbep
            bal = float(tot.iloc[0]) * PJ_PER_KBEP
            out.append({"year": y, "balance_sector": sec, "model_rows": " ".join(codes), "model_pj": round(model, 3),
                        "balance_total_pj": round(bal, 3), "difference_pj": round(model - bal, 3),
                        "difference_pct": round(100 * (model - bal) / bal, 2)})
        extra = ["E5INDCOA", "E5INDRDF", "E5INDOID"]
        out.append({"year": y, "balance_sector": "INDUSTRIA, rows with no balance cell", "model_rows": " ".join(extra),
                    "model_pj": round(sum(float(comp.loc[c, y]) for c in extra), 3), "balance_total_pj": "",
                    "difference_pj": "", "difference_pct": ""})
    df = pd.DataFrame(out)
    df.to_csv(JOB / "sector_sum_check.csv", index=False, lineterminator="\n")
    print(df.to_string())


if __name__ == "__main__":
    main()
