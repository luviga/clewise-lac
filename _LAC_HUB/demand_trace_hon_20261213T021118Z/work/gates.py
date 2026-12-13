import csv, os, re, subprocess, sys
JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = {r["source_id"]: r for r in csv.DictReader(open(os.path.join(JOB, "sources.csv"), encoding="utf-8"))}
used = set()
for f in ("demand_basis.csv", "loss_basis.csv", "gdp_basis.csv", "recalculation_candidates.csv"):
    for r in csv.DictReader(open(os.path.join(JOB, f), encoding="utf-8")):
        for k, v in r.items():
            if k and ("source" in k) and v:
                for t in re.findall(r"(HON-[A-Z0-9-]+|WB-[A-Z]+|UN-WPP2022)", v):
                    used.add(t)
missing = sorted(used - set(src))
print("source ids used", len(used), sorted(used)); print("missing from sources.csv", missing)
nofile = [s for s, r in src.items() if not os.path.exists(os.path.join(JOB, "downloads", r["download_file"]))]
print("sources without a file in downloads", nofile)
nopage = [s for s, r in src.items() if not r["url"] or not r["pages_or_tables_used"]]
print("sources without url or page", nopage)
bad = [s for s, r in src.items() if re.search(r"readthedocs|github\.com|clw_|_LAC_HUB|\.xlsx$", r["url"]) and "population.un.org" not in r["url"]]
print("internal or CLG hosts in sources", bad)
db = list(csv.DictReader(open(os.path.join(JOB, "demand_basis.csv"), encoding="utf-8")))
from collections import Counter
print("rows", len(db), Counter(r["projection_class"] for r in db), Counter(r["mode"].split(" joint")[0] for r in db))
print("rows without exactly one class", [r["code"] for r in db if r["projection_class"] not in ("sourced", "method recoverable", "unexplained")])
