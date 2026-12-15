"""Gates 2 to 4 of the brief plus text checks on the job folder (no em dash, no machine path, no hash-like token)."""
import re
import sys
from pathlib import Path

import pandas as pd

JOB = Path(__file__).resolve().parents[1]


def main():
    ok = True
    inv = pd.read_csv(JOB / "work" / "inventory_demand.csv")
    basis = pd.read_csv(JOB / "demand_basis.csv")
    classes = {"sourced", "method recoverable", "unexplained"}
    g2 = len(inv) == len(basis) and set(inv.code) == set(basis.code) and basis.projection_class.isin(classes).all()
    print("gate 2:", len(inv), "inventory rows,", len(basis), "basis rows,", basis.projection_class.value_counts().to_dict(), "pass" if g2 else "FAIL")
    ok &= g2
    src = pd.read_csv(JOB / "sources.csv")
    ids = set()
    for name, cols in [("demand_basis.csv", ["history_source_ids", "projection_source_ids"]), ("history_check.csv", ["source_id"]),
                       ("loss_basis.csv", ["transmission_source_id", "distribution_source_ids"]), ("gdp_basis.csv", ["source_ids"]),
                       ("recalculation_candidates.csv", ["method_source_ids"]), ("conversion_check.csv", ["source_ids"])]:
        df = pd.read_csv(JOB / name)
        for c in cols:
            for v in df[c].dropna():
                ids.update(x for x in str(v).split(";") if x)
    missing = ids - set(src.source_id)
    dl = JOB / "downloads"
    nofile = [r.source_id for r in src.itertuples() if not (dl / r.download_file).exists()]
    blank = src[src.url.isna() | src.pages_or_tables_used.isna()].source_id.tolist()
    g3 = not missing and not nofile and not blank
    print("gate 3:", len(ids), "source_ids used,", len(src), "in sources.csv; missing", sorted(missing), "; no download", nofile, "; blank", blank, "pass" if g3 else "FAIL")
    ok &= g3
    bad_hosts = ["readthedocs", "github.com", "githubusercontent"]
    hits = [u for u in src.url if any(h in u for h in bad_hosts)]
    g4 = not hits
    print("gate 4: forbidden hosts", hits, "pass" if g4 else "FAIL")
    ok &= g4
    text_bad = []
    for p in JOB.rglob("*"):
        if p.is_dir() or "downloads" in p.parts or p.name.startswith("BRIEF_") or p.suffix not in (".md", ".csv", ".py"):
            continue
        t = p.read_text(encoding="utf-8")
        if chr(0x2014) in t:
            text_bad.append((p.name, "em dash"))
        if re.search(r"[A-Za-z]:[\\/](Users|clw|Program)", t) or ("/c/" + "clw") in t:
            text_bad.append((p.name, "machine path"))
        if re.search(r"\b[0-9a-f]{7,40}\b", t) and re.search(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}\b", t):
            text_bad.append((p.name, "hash-like token"))
        if b"\r\n" in p.read_bytes():
            text_bad.append((p.name, "CRLF"))
    print("text checks:", text_bad if text_bad else "pass")
    ok &= not text_bad
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
