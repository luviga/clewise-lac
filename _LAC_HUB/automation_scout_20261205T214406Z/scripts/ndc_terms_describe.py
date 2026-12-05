"""Step A4 part 3: write ndc_lts_term_hits.csv, one row per document, page and term.

Descriptions were written after reading each passage in downloads/ndc/term_hits_raw.csv.
Documents with no hit get one row with term 'none'.
"""
import csv
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
D = JOB / "downloads" / "ndc"

DESC = {
    ("CR-01", "37", "digitalisation"): ("Vision for public transport in 2035: a multimodal system that is digitalised and integrated nationally.", "no"),
    ("CR-01", "47", "digitalisation"): ("Unconditional contribution EN-11 on digitalisation: the transport sector applies digitalisation measures; no quantity attached.", "no"),
    ("CR-01", "71", "automation"): ("Urban measure: an automated city-scale environmental and urban health monitoring model with early alerts.", "no"),
    ("CR-01", "72", "automation"): ("Contribution FOLU-4 for 2035: an automated climate and environmental monitoring system in 10 cities; a count of cities, not an energy figure.", "yes (count of cities, not energy)"),
    ("CR-02", "14", "digitalisation"): ("Lists a cross-cutting strategy on digitalisation and a knowledge-based economy among the plan's enabling strategies.", "no"),
    ("CR-02", "33", "data centre"): ("False match: the words 'Input data' are followed by 'Central Bank' in a table of input sources; no data centre content.", "no"),
    ("CR-02", "40", "digitalisation"): ("Repeats the cross-cutting digitalisation and knowledge economy strategy in the list of strategies.", "no"),
    ("CR-02", "52", "digitalisation"): ("Electricity axis: modernise the power system for the challenges of decarbonisation and digitalisation.", "no"),
    ("CR-02", "53", "digitalisation"): ("Electricity axis, 2023 to 2030: strategies for electrification and digitalisation of economic sectors.", "no"),
    ("CR-02", "74", "data centre"): ("Investment attraction: data centres named among key innovation areas with electric mobility and smart cities; no quantity.", "no"),
    ("CR-02", "74", "digitalisation"): ("Same passage: digitalisation named among key innovation areas for investment attraction.", "no"),
    ("CR-02", "75", "automation"): ("Labour transition: names the automation of a port among labour market changes to prepare for.", "no"),
    ("CR-02", "75", "data centre"): ("Digital strategy: consolidate a cluster of data centres outside the Greater Metropolitan Area, attract data centre investment, and build smaller data centres near demand; no capacity or energy figure.", "no"),
    ("CR-02", "75", "digitalisation"): ("Design a digitalisation strategy for public institutions.", "no"),
    ("CR-02", "93", "digitalisation"): ("Freight action linked to the digitalisation strategy: at least one cargo logistics pilot project; a count of pilots, not an energy figure.", "yes (count of pilots, not energy)"),
    ("CR-02", "95", "digitalisation"): ("Electricity action linked to the digitalisation strategy: at least two sectoral electrification plans; a count of plans.", "yes (count of plans, not energy)"),
    ("CR-02", "100", "digitalisation"): ("Industry action 6.2 on sustainable production under a circular economy, linked to the digitalisation strategy; its indicator is an updated official list of exemptions.", "no"),
    ("CR-02", "106", "digitalisation"): ("Agriculture action linked to the digitalisation strategy: innovation processes in value chains to cut emissions.", "no"),
    ("CR-02", "109", "digitalisation"): ("Livestock action linked to the digitalisation strategy: measurement, reporting and verification system for livestock.", "no"),
    ("CR-03", "5", "digitalisation"): ("Table of contents entry for the digitalisation and knowledge economy strategy (Spanish edition of the plan).", "no"),
    ("CR-03", "14", "digitalisation"): ("Lists the digitalisation and knowledge economy strategy among the enabling strategies.", "no"),
    ("CR-03", "40", "digitalisation"): ("Repeats the digitalisation strategy in the list of cross-cutting strategies.", "no"),
    ("CR-03", "52", "digitalisation"): ("Electricity axis vision: by 2050 institutional processes are digitalised for efficiency.", "no"),
    ("CR-03", "53", "digitalisation"): ("Electricity actions: a digitalisation strategy for institutional processes and smart grids.", "no"),
    ("CR-03", "72", "digitalisation"): ("Innovation and competitiveness strategy: knowledge-based digitalisation to raise productivity.", "no"),
    ("CR-03", "73", "digitalisation"): ("Transport governance: a modern and digitalised institutional platform for planning.", "no"),
    ("CR-03", "74", "data centre"): ("Investment attraction: data centres among key innovation areas; no quantity.", "no"),
    ("CR-03", "74", "digitalisation"): ("Same passage: digitalisation among key innovation areas.", "no"),
    ("CR-03", "75", "automation"): ("Labour transition: the automation of a port named as a labour market change.", "no"),
    ("CR-03", "75", "data centre"): ("Consolidate a cluster of data centres outside the Greater Metropolitan Area and a data centre for public cloud services; data centres that use renewable power; no capacity or energy figure.", "no"),
    ("CR-03", "75", "digitalisation"): ("Design a digitalisation strategy for public institutions.", "no"),
    ("CR-03", "93", "digitalisation"): ("Freight action: at least one cargo logistics pilot project under the digitalisation strategy.", "yes (count of pilots, not energy)"),
    ("CR-03", "95", "digitalisation"): ("Electricity action: at least two sectoral electrification plans under the digitalisation strategy.", "yes (count of plans, not energy)"),
    ("CR-03", "100", "digitalisation"): ("Industry action: a circular economy pilot in industry under the digitalisation strategy.", "yes (count of pilots, not energy)"),
    ("CR-03", "106", "digitalisation"): ("Agriculture action: innovation in value chains under the digitalisation strategy.", "no"),
    ("CR-03", "109", "digitalisation"): ("Livestock measurement system under the digitalisation strategy.", "no"),
    ("DR-01", "87", "digitalisation"): ("Industry mitigation options include digitalisation and predictive maintenance among efficiency measures; no separate quantity.", "no"),
    ("DR-01", "185", "digitalisation"): ("Table of co-benefits: smart grid and digitalisation programmes named for the power sector.", "no"),
    ("ECU-03", "169", "digitalisation"): ("Transport fuel action: digital control of fuel flows at the border and identification of end use.", "no"),
    ("ECU-03", "221", "automation"): ("Agriculture: a less bureaucratic and more automated certification process for good farm practices; not energy.", "no"),
    ("HON-01", "57", "digitalisation"): ("Capacity building: training topics include clean technologies and digitalisation.", "no"),
    ("JAM-02", "177", "artificial intelligence"): ("Transparency framework: Jamaica will explore artificial intelligence, blockchain and satellite imagery for data collection and reporting.", "no"),
}


def main():
    hits = {}
    with open(D / "term_hits_raw.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            hits.setdefault((r["doc"], r["page"], r["term"]), 0)
            hits[(r["doc"], r["page"], r["term"])] += 1
    missing = [k for k in hits if k not in DESC]
    if missing:
        raise SystemExit(f"no description for {missing}")
    with open(D / "ndc_files.csv", newline="", encoding="utf-8") as f:
        docs = [r["id"] for r in csv.DictReader(f)]
    rows = []
    for doc in docs:
        keys = sorted([k for k in hits if k[0] == doc], key=lambda k: (int(k[1]), k[2]))
        if not keys:
            rows.append({"document_id": "NDC-" + doc, "page": "", "term": "none",
                         "matches_on_page": 0,
                         "passage": "None of the six terms (English or Spanish) appears in the document.",
                         "carries_number": "no"})
        for k in keys:
            d, num = DESC[k]
            rows.append({"document_id": "NDC-" + doc, "page": k[1], "term": k[2],
                         "matches_on_page": hits[k], "passage": d, "carries_number": num})
    with open(JOB / "ndc_lts_term_hits.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
