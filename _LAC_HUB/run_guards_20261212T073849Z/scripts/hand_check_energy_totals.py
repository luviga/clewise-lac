"""Step 4.3 hand checks: the energy rows of published_totals_comparison.csv written by the new writer from the tables
of a results folder, against (a) the rows of the same table in that folder and (b) cuts computed here from
paper_indicators.csv of that folder (energy_emissions labels of the country summed; BAU minus NDC; the cumulative
cut as the plain sum of the yearly cuts from from_year). Writes energy_totals_hand_check.csv in the job folder.

    python -I hand_check_energy_totals.py <results folder> [<comparison table to set beside, default the folder's>]
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
sys.path.insert(0, str(ROOT))
import clewise  # noqa: E402,F401
import lac_tables as LT  # noqa: E402
import sector_tables as ST  # noqa: E402


def rd(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main():
    res = Path(sys.argv[1])
    old = {r["value_id"]: r for r in rd(Path(sys.argv[2]) if len(sys.argv) > 2 else res /
                                        "published_totals_comparison.csv")}
    new = {r["value_id"]: r for r in ST.published_totals(ROOT, res, rd(res / "sector_emissions.csv"))}
    tab = {r["value_id"]: r for r in rd(ROOT / "inputs" / "scenarios" / "published_energy_totals.csv")}
    labels = {(new[v]["model"], lab) for v in tab for lab in new[v]["labels"].split("|")}  # the labels of each row
    ind = defaultdict(float)
    for r in rd(res / "paper_indicators.csv"):
        if r["case"] == "" and r["indicator"].startswith("energy_emissions:") and \
                (r["model"], r["indicator"].split(":", 1)[1]) in labels:
            ind[(r["model"], r["scenario"], int(r["year"]))] += float(r["value"])
    out = []
    for vid, t in tab.items():
        mo, s, y = t["model"], t["scenario"], int(t["year"]) if t["year"].isdigit() else None
        hand = ""
        if y is not None and (mo, s, y) in ind:
            if t["comparison"] == "level":
                hand = ind[(mo, s, y)]
            elif t["comparison"] == "cut against BAU":
                hand = ind[(mo, "BAU", y)] - ind[(mo, s, y)]
            else:
                hand = sum(ind[(mo, "BAU", yy)] - ind[(mo, s, yy)] for yy in range(int(t["from_year"]), y + 1))
        n = new[vid]
        mk = n["model_kt"]
        ok = (mk == "" and hand == "") or (mk != "" and hand != "" and abs(float(mk) - hand) <= 1e-9 * max(1, abs(hand)))
        out.append(dict(value_id=vid, comparison=t["comparison"], scenario=s, year=t["year"],
                        from_year=t["from_year"], published_kt=n["published_kt"], model_kt_new=mk,
                        model_kt_hand=hand if hand == "" else round(hand, 6), new_equals_hand=ok,
                        model_kt_main=old[vid]["model_kt"], comparison_main=old[vid]["comparison"],
                        model_kt_unchanged=(mk == old[vid]["model_kt"]) or (mk != "" and old[vid]["model_kt"] != "" and
                                                                           abs(float(mk) - float(old[vid]["model_kt"])) <= 1e-9 * max(1, abs(float(mk))))))
    f = JOB / "energy_totals_hand_check.csv"
    with open(f, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r["value_id"], r["comparison"], r["model_kt_new"], r["model_kt_hand"], r["new_equals_hand"],
              r["model_kt_main"], r["model_kt_unchanged"])
    sector_new = [r for r in ST.published_totals(ROOT, res, rd(res / "sector_emissions.csv")) if r["value_id"] not in tab]
    sector_old = [r for r in old.values() if r["value_id"] not in tab]
    print("sector rows equal to the folder's table:", [ {k: str(v) for k, v in a.items()} for a in sector_new] ==
          [{k: str(v) for k, v in b.items()} for b in sector_old] or sum(
              1 for a, b in zip(sector_new, sector_old) if str(a["model_kt"]) == b["model_kt"]), "of", len(sector_old))


if __name__ == "__main__":
    main()
