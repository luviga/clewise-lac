"""Step D2: recompute every row of sizing.csv from evidence.csv and model_levers.csv.

Fails (exit 1) when the BAU value, the quantity or the percentage differs by more than
0.1 percent, when a constant cannot be resolved, or when an evidence id or source id is
missing. Independent of sizing.py: it reads only the three tables.
"""
import csv
import re
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
TOL = 0.001


def num(s):
    s = s.strip().replace(" ", " ").replace(" ", "")
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", s):
        s = s.replace(",", "")
    return float(s)


def close(a, b):
    if b == 0:
        return abs(a) < 1e-12
    return abs(a - b) / abs(b) <= TOL


def main():
    ev = {r["evidence_id"]: r for r in csv.DictReader(open(JOB / "evidence.csv", encoding="utf-8"))}
    src = {r["id"] for r in csv.DictReader(open(JOB / "sources.csv", encoding="utf-8"))}
    lev = list(csv.DictReader(open(JOB / "model_levers.csv", encoding="utf-8")))

    def lever(model, channel, parameter, technology, fuel, col):
        hits = [r for r in lev if (r["model"], r["parameter"], r["technology"], r["fuel"]) ==
                (model, parameter, technology, fuel) and channel in r["channel"].split(";")]
        if len(hits) != 1:
            raise KeyError(f"lever {model}|{channel}|{parameter}|{technology}|{fuel}: {len(hits)} rows")
        return float(hits[0][col])

    rows = list(csv.DictReader(open(JOB / "sizing.csv", encoding="utf-8")))
    fails = []
    for i, r in enumerate(rows, start=2):
        try:
            m, ch, par, tech, fuel = r["lever_ref"].split("|")
            B = lever(m, ch, par, tech, fuel, f"bau_{r['year']}")
            v = {}
            for kv in r["constants"].split(";"):
                k, ref = kv.split("=", 1)
                if ref.startswith("lever:"):
                    v[k] = lever(*ref[6:].split("|"))
                elif re.fullmatch(r"E\d{3}:(low|central|high)", ref):
                    eid, lvl = ref.split(":")
                    if ev[eid]["source_id"] not in src:
                        raise KeyError(f"source {ev[eid]['source_id']} not in sources.csv")
                    v[k] = num(ev[eid][lvl])
                else:
                    v[k] = float(ref)
            f = r["formula_code"]
            if f == "SHARE_RISE":
                q = B * ((1 - v["s0"] / 100) / (1 - v["s1"] / 100) - 1)
            elif f == "DELTA_SHARE":
                q = B * (v["t1"] - v["t0"]) / v["E"]
            elif f == "SHARE":
                q = B * v["t"] / v["W"]
            elif f == "PCT":
                q = B * v["sign"] * v["p"] / 100
            elif f == "VEH_COST":
                q = v["c"] / v["km"] * 1000
            else:
                raise KeyError(f"formula {f}")
            pct = 100 * q / B
            for sid in r["source_ids"].split(";"):
                if sid not in src:
                    raise KeyError(f"source {sid} not in sources.csv")
            for eid in r["evidence_ids"].split(";"):
                if eid not in ev:
                    raise KeyError(f"evidence {eid} missing")
            bad = [n for n, a, b in (("bau_value", float(r["bau_value"]), B), ("quantity", float(r["quantity"]), q),
                                     ("pct_of_bau", float(r["pct_of_bau"]), pct)) if not close(a, b)]
            if bad:
                fails.append(f"line {i}: {', '.join(bad)} differ (recomputed q={q:.6g}, pct={pct:.6g})")
        except Exception as e:  # noqa: BLE001
            fails.append(f"line {i}: {e}")
    print(f"{len(rows)} rows checked, {len(fails)} failures")
    for x in fails:
        print("  ", x)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
