"""Step 9.3 gates on inputs/scenarios/fuel_prices_cases.csv:
  1. every central row has one fuel_high and one fuel_low row;
  2. years that are not projected (factor 1) equal the central value, and every year up to history_end_year does;
  3. high >= central and low <= central in every projected year where the WEO paths order that way (CPS >= STEPS >=
     NZE for the row's series); rows where they do not are listed with the WEO values;
  4. Ecuador crude rows follow R3: DIST_CRU, EXTT_CRU and T5CRUEXP on the WEO crude path of the case, T5CRUEXP equal
     to minus EXTT_CRU in every year and case;
  5. the blended central value rebuilt by the blend rule equals the compiled NDC and LTS cell (GUA, HON blends).
Usage: python -I fuel_gates.py ; writes fuel_gates.csv and fuel_rows_out_of_order.csv"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

LAST = int(LT.controller("history_end_year"))
rows = list(csv.DictReader(open(ROOT / "inputs" / "scenarios" / "fuel_prices_cases.csv", encoding="utf-8")))
by = defaultdict(dict)
for r in rows:
    by[(r["model"], r["technology"], r["mode"], int(r["year"]))][r["case"]] = r
g = defaultdict(int)
bad = []
order = []
for k, cs in by.items():
    c = cs.get("central")
    if not c or "fuel_high" not in cs or "fuel_low" not in cs:
        g["1 missing case row"] += 1
        continue
    g["1 central rows with both cases"] += 1
    cv, hv, lv = float(c["value"]), float(cs["fuel_high"]["value"]), float(cs["fuel_low"]["value"])
    fh, fl = float(cs["fuel_high"]["factor"]), float(cs["fuel_low"]["factor"])
    if k[3] <= LAST or (fh == 1.0 and fl == 1.0):
        if abs(hv - cv) > 1e-4 or abs(lv - cv) > 1e-4:
            g["2 history or unprojected year not equal to central"] += 1
            bad.append(k)
        else:
            g["2 history or unprojected years equal to central"] += 1
        continue
    # projected: compare with the WEO ordering (factor >= 1 for high, <= 1 for low); a negative price (export credit)
    # turns the inequality, so compare on the factor
    if fh >= 1.0 and fl <= 1.0:
        g["3 projected rows in order (high >= central >= low)"] += 1
    else:
        g["3 projected rows where WEO paths are not ordered"] += 1
        order.append(dict(model=k[0], technology=k[1], mode=k[2], year=k[3], central=cv, high=hv, low=lv,
                          factor_high=fh, factor_low=fl, benchmark=cs["fuel_high"]["benchmark"]))
# 4. Ecuador R3
ecu = {t: {y: {c: float(by[(m, tt, mo, y)][c]["value"]) for c in ("central", "fuel_high", "fuel_low")}
           for (m, tt, mo, y) in by if tt == t and m == "ECU_Energy"} for t in ("DIST_CRU", "EXTT_CRU", "T5CRUEXP")}
r3_ok = all(abs(ecu["T5CRUEXP"][y][c] + ecu["EXTT_CRU"][y][c]) < 1e-3 for y in ecu["T5CRUEXP"]
            for c in ("central", "fuel_high", "fuel_low") if y in ecu["EXTT_CRU"])
g["4 Ecuador T5CRUEXP = minus EXTT_CRU in every year and case"] = "yes" if r3_ok else "no"
same_path = all(abs(by[("ECU_Energy", t, "1", y)]["fuel_high"]["factor"] == by[("ECU_Energy", "DIST_CRU", "1", y)]
                    ["fuel_high"]["factor"]) for t in ("EXTT_CRU", "T5CRUEXP") for y in ecu[t] if y in ecu["DIST_CRU"])
g["4 Ecuador crude rows on one WEO crude factor per year and case"] = "yes" if same_path else "no"
# 5. blends: central rebuilt by the blend rule equals the compiled cell of NDC and LTS
nb = 0
for m in S4.models(ROOT):
    supply = LT.tech_map("blend_supply", m["country"])
    if not supply:
        continue
    for sc in ("NDC", "LTS"):
        p = S4.data_path(ROOT, m, sc)
        if not p.exists():
            continue
        cells = S4.DataFile(p).cells("VariableCost")
        for (mm, t, mo, y), cs in by.items():
            if mm != m["model"] or t not in supply:
                continue
            b = LT.blend_shares(m["country"], sc, supply[t], [y])[0]
            pr = LT.biofuel_prices_gj(supply[t], [y])[0]
            v = float(cs["central"]["value"])
            want = round((1 - b) * v + b * pr, 4) if b > 0 else v
            got = cells.get(("" + (S4.DataFile(p).region), t, mo, str(y)))
            if got is None or abs(got[2] - want) > 1e-3:
                nb += 1
g["5 blended NDC and LTS cells not equal to the blend rule on the central value"] = nb
out = [dict(gate=k, result=v) for k, v in g.items()]
with open(JOB / "fuel_gates.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["gate", "result"], lineterminator="\n")
    w.writeheader()
    w.writerows(out)
with open(JOB / "fuel_rows_out_of_order.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["model", "technology", "mode", "year", "central", "high", "low", "factor_high",
                                       "factor_low", "benchmark"], lineterminator="\n")
    w.writeheader()
    w.writerows(order)
for r in out:
    print(r)
