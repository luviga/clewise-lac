"""Print the parsed balance rows (work/balance_<year>.csv) as a row x column table, for checking against the page image."""
import sys
from pathlib import Path
import pandas as pd

JOB = Path(__file__).resolve().parents[1]
pd.set_option("display.width", 320)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 200)
for y in sys.argv[1:]:
    d = pd.read_csv(JOB / "work" / ("balance_%s.csv" % y))
    d["row_label"] = d["row_label"].str.slice(0, 34)
    order = list(dict.fromkeys(d["row_label"]))
    cols = list(dict.fromkeys(d["column"]))
    t = d.pivot_table(index="row_label", columns="column", values="value", aggfunc="sum").reindex(order)[cols]
    t.columns = [c[:8] for c in t.columns]
    print("=====", y)
    print(t.fillna("").to_string())
