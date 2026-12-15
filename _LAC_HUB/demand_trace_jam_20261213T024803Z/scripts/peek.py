"""Print sheet names, headers and first rows of the demand workbooks (inspection only)."""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
for rel in sys.argv[1:]:
    p = ROOT / rel
    xl = pd.ExcelFile(p)
    print("=====", rel, xl.sheet_names)
    for sh in xl.sheet_names:
        df = pd.read_excel(p, sheet_name=sh, header=None, nrows=6)
        print("--", sh, df.shape)
        print(df.iloc[:6, :40].to_string())
