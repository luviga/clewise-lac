"""Convert the literature extraction tables (downloads/lit/lit_extract_*.csv) into the staging
format of build_sources.py and build_evidence.py. Source ids become LIT-<key>.

Locators 'pN' become 'page N' (PDF page index); a printed label in brackets stays.
Method and read level values are mapped onto the brief's vocabulary.
"""
import csv
import re
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
D = JOB / "downloads" / "lit"
METHOD = {"modelled (econometric)": "modelled", "measured (compiled)": "measured"}
READ = {"abstract only": "abstract"}


def loc(s):
    s = re.sub(r"\bp(\d+)\b", r"page \1", s)
    s = s.replace("(label ", "(printed ")
    return s


def main():
    src = list(csv.DictReader(open(D / "lit_extract_sources_new.csv", encoding="utf-8-sig")))
    out = []
    for r in src:
        out.append({"id": "LIT-" + r["key"], "channel": r["channel"], "country_or_region": "",
                    "kind": r["kind"], "url_or_doi": r["url_or_doi"], "title": r["title"],
                    "publisher": r["publisher_or_journal"], "date": r["date"], "accessed": "2026-12-05",
                    "file": "downloads/lit/" + r["file"], "language": r["language"].split()[0],
                    "read_level": READ.get(r["read_level"], r["read_level"])})
    ev = list(csv.DictReader(open(D / "lit_extract_evidence.csv", encoding="utf-8-sig")))
    geo = {}
    rows = []
    for r in ev:
        geo.setdefault("LIT-" + r["key"], set()).add(r["geography"])
        rows.append({"source_id": "LIT-" + r["key"], "locator": loc(r["locator"]), "channel": r["channel"],
                     "quantity": r["quantity"], "low": r["low"], "central": r["central"], "high": r["high"],
                     "unit": r["unit"], "geography": r["geography"], "base_year": r["base_year"],
                     "target_year": r["target_year"], "scenario": r["scenario"], "relative_to": r["relative_to"],
                     "method": METHOD.get(r["method"], r["method"]), "peer_reviewed": r["peer_reviewed"],
                     "read_level": READ.get(r["read_level"], r["read_level"]), "note": r["short_note"]})
    # corrections after the page check (value as printed, locator), and one row the extraction missed
    for r in rows:
        k, q = r["source_id"], r["quantity"]
        if k == "LIT-W2936987956" and q.startswith("share of long-haul distance"):
            r.update(low="0.504", central="0.56", high="0.614", unit="ratio of distance",
                     note="ratio of distance under potential-platooning conditions to total distance; low and high are the vehicles with the lowest and highest ratio")
        if k == "LIT-W2936987956" and q.startswith("overall fleet fuel efficiency gain from platooning, full"):
            r["locator"] = "page 9 to 10 conclusions"
        if k == "LIT-W7135056198" and q.startswith("AI share of global electricity 2050"):
            r["locator"] = "page 2 (central), page 3 (low and high), page 11"
        if k == "LIT-L-EIA2017CAV" and q.startswith("lidar"):
            r.update(quantity="sensor package price (Waymo) and lidar unit price (Velodyne)", low="",
                     central="7,500", high="7,999",
                     note="central is the Waymo sensor package and high the Velodyne VLP-16; solid-state lidar announced at 10 to 250 USD each")
        if k == "LIT-L-EIA2018AV" and q.startswith("AEO2018: transit and commuter rail"):
            r.update(quantity="AEO2018: transit rail use decrease (low) and commuter rail use increase (high) by 2050",
                     low="35", high="48", unit="% (decrease for low, increase for high)")
    rows.append({"source_id": "LIT-L-EIA2018AV", "locator": "Results, light-duty vehicles paragraph (Figure 5)",
                 "channel": "T1", "quantity": "light-duty vehicle miles travelled in 2050 above the Reference case",
                 "low": "", "central": "14", "high": "", "unit": "% increase", "geography": "USA",
                 "base_year": "2017", "target_year": "2050",
                 "scenario": "Autonomous Battery Electric Vehicle and Autonomous Hybrid Electric Vehicle cases",
                 "relative_to": "AEO2018 Reference case", "method": "modelled", "peer_reviewed": "no",
                 "read_level": "full text",
                 "note": "almost 3.8 trillion miles against 3.3 trillion in the Reference case; NEMS national model"})
    rows.append({"source_id": "LIT-W7225418876", "locator": "page 10 section on comparisons",
                 "channel": "D2", "quantity": "global electricity consumption projected for 2030 (cited from the IEA)",
                 "low": "", "central": "33 600", "high": "", "unit": "TWh", "geography": "World",
                 "base_year": "2025", "target_year": "2030", "scenario": "IEA projection",
                 "relative_to": "", "method": "modelled", "peer_reviewed": "no", "read_level": "full text",
                 "note": "28 200 TWh in 2025; used as the world denominator for the humanoid electricity share"})
    rows.append({"source_id": "LIT-W7164532680", "locator": "page 6",
                 "channel": "D2;D3", "quantity": "total world electricity demand projected for 2050 (cited from the IEA Stated Policies Scenario)",
                 "low": "", "central": "50,000", "high": "", "unit": "TWh", "geography": "World",
                 "base_year": "2024", "target_year": "2050", "scenario": "IEA Stated Policies Scenario",
                 "relative_to": "", "method": "modelled", "peer_reviewed": "yes", "read_level": "full text",
                 "note": "used as the world denominator for 2050 shares"})
    for o in out:
        o["country_or_region"] = "; ".join(sorted(g for g in geo.get(o["id"], set()) if g)) or "not stated"
    cols = list(out[0])
    with open(D / "agent_sources.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    with open(D / "agent_evidence.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    pend = list(csv.DictReader(open(D / "lit_extract_pending.csv", encoding="utf-8-sig")))
    with open(D / "agent_pending.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "channel", "title", "publisher", "urls_tried", "reason"],
                           lineterminator="\n")
        w.writeheader()
        for i, p in enumerate(pend, start=1):
            w.writerow({"id": f"P-LIT-{i:02d}", "channel": "", "title": p["title"], "publisher": "",
                        "urls_tried": p["urls_tried"], "reason": p["reason"]})
    print(len(out), "sources,", len(rows), "evidence rows,", len(pend), "pending")


if __name__ == "__main__":
    main()
