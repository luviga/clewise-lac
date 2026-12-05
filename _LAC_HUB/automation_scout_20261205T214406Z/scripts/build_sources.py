"""Step A5: write sources.csv and sources_pending.csv from the staging tables in downloads/.

Staging tables (untracked, one per collection):
  downloads/ndc/ndc_files.csv          the 25 NDC and LTS documents (metadata from the NDC scout sources table)
  downloads/country/agent_sources.csv  country documents
  downloads/agency/agent_sources.csv   agency reports
  downloads/lit/agent_sources.csv      literature
  downloads/*/agent_pending.csv        documents not fetched
SHA-256 and page counts are computed here from the files themselves.
"""
import csv
import hashlib
from pathlib import Path

from pypdf import PdfReader

JOB = Path(__file__).resolve().parent.parent
REPO = JOB.parent.parent
NDC_SRC = REPO / "_LAC_HUB" / "ndc_scout_20261121T204620Z" / "sources.csv"
COLS = ["id", "channel", "country_or_region", "kind", "url_or_doi", "title", "publisher", "date",
        "accessed", "sha256", "file", "pages", "language", "read_level"]
PCOLS = ["id", "channel", "title", "publisher", "urls_tried", "reason"]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def npages(p):
    if p.suffix.lower() != ".pdf":
        return ""
    try:
        return len(PdfReader(str(p)).pages)
    except Exception:
        return ""


def read(p):
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    rows = []
    meta = {r["id"]: r for r in read(NDC_SRC)}
    for r in read(JOB / "downloads" / "ndc" / "ndc_files.csv"):
        m = meta[r["id"]]
        rows.append({"id": "NDC-" + r["id"], "channel": "all", "country_or_region": m["country"],
                     "kind": m["kind"], "url_or_doi": m["URL"].split()[0], "title": m["title"],
                     "publisher": m["publisher"], "date": m["date"], "accessed": "2026-12-05",
                     "file": "downloads/ndc/" + r["file"], "language": m["language"], "read_level": "full text"})
    for sub in ("country", "agency", "lit"):
        for r in read(JOB / "downloads" / sub / "agent_sources.csv"):
            rows.append({k: r.get(k, "") for k in COLS})
    seen = set()
    for r in rows:
        if r["id"] in seen:
            raise SystemExit(f"duplicate id {r['id']}")
        seen.add(r["id"])
        p = JOB / r["file"]
        if not p.exists():
            raise SystemExit(f"missing file for {r['id']}: {r['file']}")
        r["sha256"] = sha(p)
        r["pages"] = npages(p)
        r["accessed"] = r["accessed"] or "2026-12-05"
    with open(JOB / "sources.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    pend = []
    for sub in ("country", "agency", "lit"):
        for r in read(JOB / "downloads" / sub / "agent_pending.csv"):
            pend.append({k: r.get(k, "") for k in PCOLS})
    with open(JOB / "sources_pending.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=PCOLS, lineterminator="\n")
        w.writeheader()
        w.writerows(pend)
    print(len(rows), "sources,", len(pend), "pending")


if __name__ == "__main__":
    main()
