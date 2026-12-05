"""Step A1: write searches.csv, count, add one loosened or tightened version where needed.

Usage: python -I make_searches.py base|adjust
  base    writes searches.csv with S01 to S14
  adjust  reads the count log (downloads/openalex_count/search_log.csv) and appends
          a 'b' version for a search at 0 hits (last AND group dropped) or above
          1,000 hits (AND (scenario OR projection) added)
"""
import csv
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
OUT = JOB / "searches.csv"
COLS = ["search_id", "title", "title_abstract", "anywhere", "from_year", "to_year",
        "extra_filter", "note"]

BASE = [
    ("S01", '(robot OR robots OR robotics OR automation)',
     '("electricity demand" OR "energy demand" OR "electricity consumption") AND (national OR economy OR "energy system" OR scenario)', "D1"),
    ("S02", '("industrial robot" OR "industrial robots")',
     '("energy consumption" OR "electricity consumption") AND (factory OR plant OR manufacturing)', "D1"),
    ("S03", '(automation OR robotization OR robotisation OR "robot adoption")',
     '("energy intensity" OR "energy efficiency" OR "energy consumption") AND (firm OR industry OR country)', "D1"),
    ("S04", '(warehouse OR logistics) AND (automation OR automated OR robot OR robots)',
     '("energy consumption" OR electricity)', "D1"),
    ("S05", '(humanoid OR "service robot" OR "service robots")',
     '("energy consumption" OR "electricity demand" OR "power consumption")', "D2"),
    ("S06", '("data centre" OR "data center" OR "data centres" OR "data centers" OR "artificial intelligence")',
     '("electricity demand" OR "electricity consumption") AND (projection OR scenario OR forecast)', "D3"),
    ("S07", '("data centre" OR "data center" OR "data centres" OR "data centers")',
     '("Latin America" OR Caribbean OR "Costa Rica" OR "Dominican Republic" OR Ecuador OR Guatemala OR Honduras OR Jamaica)', "D3"),
    ("S08", '("automated vehicles" OR "autonomous vehicles" OR "self-driving" OR "vehicle automation" OR driverless)',
     '("energy demand" OR "energy consumption" OR "travel demand") AND (scenario OR review)', "T1"),
    ("S09", '("shared autonomous" OR robotaxi OR robotaxis OR "automated taxi")',
     '("fleet size" OR occupancy OR "empty" OR "cost per")', "T1, C2"),
    ("S10", '("autonomous trucks" OR "automated trucks" OR "truck platooning" OR "automated freight")',
     '(energy OR "fuel consumption") AND (scenario OR cost)', "T2, C2"),
    ("S11", '(solar OR photovoltaic)',
     '(robot OR robotic OR "automated installation" OR "automated construction") AND (cost OR LCOE OR "operation and maintenance")', "C1"),
    ("S12", '(battery OR batteries OR "wind turbine" OR "electric vehicle")',
     '(automation OR robot OR robotic) AND manufacturing AND ("cost reduction" OR "learning rate" OR "learning curve")', "C1, C2"),
    ("S13", '("automated vehicles" OR "autonomous vehicles" OR automation OR robots OR "data centres" OR "data centers")',
     '("energy system model" OR TIMES OR MARKAL OR OSeMOSYS OR MESSAGE OR "capacity expansion" OR "integrated assessment")', "P1"),
    ("S14", '(digitalisation OR digitalization OR automation)',
     '("developing countries" OR "Latin America" OR "Global South") AND ("energy demand" OR "electricity demand")', "D1, D3"),
]


def row(sid, title, ta, note):
    return {"search_id": sid, "title": title, "title_abstract": ta, "anywhere": "",
            "from_year": "2015", "to_year": "2027", "extra_filter": "", "note": note}


def write(rows):
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def drop_last_and(ta):
    parts = ta.split(" AND ")
    return " AND ".join(parts[:-1]) if len(parts) > 1 else None


def main():
    mode = sys.argv[1]
    if mode == "base":
        write([row(*b) for b in BASE])
        return
    with open(OUT, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    log = JOB / "downloads" / "openalex_count" / "search_log.csv"
    with open(log, newline="", encoding="utf-8-sig") as f:
        counts = {r["search_id"]: int(r["meta_count"]) for r in csv.DictReader(f)}
    out = []
    for r in rows:
        out.append(r)
        sid = r["search_id"]
        if sid.endswith("b") or sid + "b" in {x["search_id"] for x in rows}:
            continue
        n = counts.get(sid)
        if n == 0:
            ta = drop_last_and(r["title_abstract"])
            if ta:
                out.append(dict(r, search_id=sid + "b", title_abstract=ta,
                                note=r["note"] + "; loosened: last AND group dropped"))
        elif n is not None and n > 1000:
            out.append(dict(r, search_id=sid + "b",
                            title_abstract=r["title_abstract"] + " AND (scenario OR projection)",
                            note=r["note"] + "; tightened: AND (scenario OR projection) added"))
    write(out)
    print(len(out), "searches")


if __name__ == "__main__":
    main()
