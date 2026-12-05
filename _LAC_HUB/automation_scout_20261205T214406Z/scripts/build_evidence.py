"""Step B1: write evidence.csv from the staging tables downloads/{agency,country,lit}/agent_evidence.csv.

Every row was checked on its page with check_values.py before it entered a staging table.
Evidence ids are assigned in a fixed order: agency, country, literature, each in file order.
"""
import csv
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
COLS = ["evidence_id", "source_id", "locator", "channel", "quantity", "low", "central", "high", "unit",
        "geography", "base_year", "target_year", "scenario", "relative_to", "method", "peer_reviewed",
        "read_level", "note"]


def main():
    rows = []
    for sub in ("agency", "country", "lit"):
        p = JOB / "downloads" / sub / "agent_evidence.csv"
        if not p.exists():
            continue
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                rows.append({k: (r.get(k) or "").strip() for k in COLS})
    for i, r in enumerate(rows, start=1):
        r["evidence_id"] = f"E{i:03d}"
    with open(JOB / "evidence.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "evidence rows")


if __name__ == "__main__":
    main()
