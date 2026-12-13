"""Dump every Demand_Projection row of both Jamaica models with year-on-year growth (inspection)."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
JOB = Path(__file__).resolve().parents[1]
OUT = JOB / "work"
for model in ["JAM_ENERGY", "JAM_TRANSPORT"]:
    p = ROOT / "areas" / "Jamaica" / model / "A1_Outputs" / "A-O_Demand.xlsx"
    df = pd.read_excel(p, sheet_name="Demand_Projection")
    years = [c for c in df.columns if str(c).replace(".0", "").isdigit()]
    lines = []
    for _, r in df.iterrows():
        vals = [r[y] for y in years]
        g = []
        for a, b in zip(vals[:-1], vals[1:]):
            try:
                g.append("%.2f" % (100 * (float(b) / float(a) - 1)) if float(a) else "na")
            except Exception:
                g.append("x")
        lines.append("%s | %s | %s | %s | %s" % (r.iloc[1], r.iloc[2], r["Projection.Mode"], r["Projection.Parameter"], r["Target.Unit"]))
        lines.append("   vals: " + " ".join(str(round(float(v), 4)) if isinstance(v, (int, float)) else str(v) for v in vals[:16]))
        lines.append("   g%:   " + " ".join(g[:30]))
    (OUT / ("rows_%s.txt" % model)).write_text("\n".join(lines), encoding="utf-8")
    print(model, len(df), "rows; years", years[0], years[-1], "; modes", df["Projection.Mode"].value_counts().to_dict())
