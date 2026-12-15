"""Gates 2 to 4 of the brief on the job tables (gates 1 and 5 are git checks run separately)."""
import re
from pathlib import Path
import pandas as pd

JOB = Path(__file__).resolve().parents[1]
d = pd.read_csv(JOB / "demand_basis.csv")
src = pd.read_csv(JOB / "sources.csv")
man = pd.read_csv(JOB / "manual_downloads.csv")
ok = True
# gate 2
cls = d.projection_class.value_counts()
print("gate 2: inventory rows", len(d), "classes", cls.to_dict(), "sum", int(cls.sum()))
ok &= int(cls.sum()) == len(d) and d.projection_class.isin(["sourced", "method recoverable", "unexplained"]).all()
ok &= not d.duplicated(["model", "code"]).any()
# gate 3
ids = set()
for f in ["demand_basis.csv", "loss_basis.csv", "gdp_basis.csv", "recalculation_candidates.csv", "hydrocarbon_chain.csv"]:
    t = pd.read_csv(JOB / f, dtype=str).fillna("")
    for c in t.columns:
        if "source" in c:
            for v in t[c]:
                ids |= set(re.findall(r"(?:JAM|WB)-[A-Z0-9-]+?(?=\s|;|$|,)", v + " "))
ids = {i.rstrip("-") for i in ids}
missing = ids - set(src.source_id)
print("gate 3: source ids used", sorted(ids), "missing from sources.csv", sorted(missing))
ok &= not missing
for _, r in src.iterrows():
    f = JOB / "downloads" / r.download_file
    has = f.exists()
    in_man = r.url in set(man.url)
    print("   ", r.source_id, "url" if isinstance(r.url, str) and r.url.startswith("http") else "NO URL",
          "page" if isinstance(r.pages_or_tables_used, str) and r.pages_or_tables_used else "NO PAGE",
          "downloaded" if has else ("manual" if in_man else "MISSING"))
    ok &= has or in_man
# gate 4
bad = src[src.url.str.contains("readthedocs|github|clewise|file:|[A-Za-z]:\\\\", regex=True)]
print("gate 4: internal or CLG sources:", len(bad))
ok &= len(bad) == 0
intl = src[src.national_or_international_official != "national official"]
print("gate 4: international sources:", len(intl), list(intl.source_id))
ok &= len(intl) == 0
print("GATES 2-4", "PASS" if ok else "FAIL")
