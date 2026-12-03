"""Step 6.2: every file of the baseline (the #30 head files in the temporary folder `head`: 72 compiled `_0`, 18 FINAL,
77 Stage 4) against the file now, key by key, each differing key put in its allowed category or marked unexplained.

Allowed differences:
  base files (_0 and FINAL)     the Guatemala cells of step 1 (GUA_ENERGY EmissionActivityRatio of DIST_FOI, DIST_GSL,
                                DIST_LPG on CO2e_sources);
  OPT and LTSOPT                the plants of OPT rule 2 at maximum capacity 0 (value of the compiled BAU); the keys of
                                the technologies kept by rules 3 and 6 back at their BAU FINAL value; the
                                TotalAnnualMaxCapacityInvestment keys of rule 7; the Guatemala cells;
  fuel case files               the Guatemala cells;
  dry hydro case files          hydro CapacityFactor after history_end_year (new factor), the cells of
                                dry_hydro_cells.csv at their after value, the Guatemala cells.
Inputs in the job folder: baseline_files.csv, opt_sets.csv (stage4_apply.py opt --sets-out), dry_hydro_cells.csv.
Writes compile_diff.csv (file, kind, keys that differ, by category) and compile_diff_unexplained.csv.
Usage: python -I compare_baseline.py <baseline folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

from keydiff import diff, read

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

LAST = int(LT.controller("history_end_year"))
GUA = {"DIST_FOI", "DIST_GSL", "DIST_LPG"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    base = Path(sys.argv[1])
    models = {m["model"]: m for m in S4.models(ROOT)}
    paths = {r["model"]: r["path"] for r in csv.DictReader(open(ROOT / "config" / "gates" / "models.csv"))}
    sets = defaultdict(lambda: defaultdict(set))
    for r in csv.DictReader(open(JOB / "opt_sets.csv", encoding="utf-8")):
        sets[r["model"]][r["rule"]].add(r["technology"])
    cells = {}
    for r in csv.DictReader(open(JOB / "dry_hydro_cells.csv", encoding="utf-8")):
        cells[(r["model"], r["scenario"], r["technology"], r["parameter"], r["year"])] = float(r["after"])
    bau_final = {}
    rows, bad = [], []
    for r in csv.DictReader(open(JOB / "baseline_files.csv", encoding="utf-8")):
        now = ROOT / r["file"]
        model, scen, kind = r["model"], r["scenario"], r["kind"]
        if not now.exists():
            rows.append(dict(file=r["file"], kind=kind, result="missing now"))
            bad.append(dict(file=r["file"], parameter="", key="", before="", after="", why="file missing"))
            continue
        if sha(now) == r["sha256"]:
            rows.append(dict(file=r["file"], kind=kind, result="identical bytes", keys_differ=0))
            continue
        a, b = read(base / r["file"], paths[model]), read(now, paths[model])
        d = diff(a, b)
        cat = Counter()
        hyd = set(S4.hydro_techs(b.sets.get("TECHNOLOGY", []), models[model]["country"])) if model in models else set()
        for p, k, x, y in d:
            why = None
            if model == "GUA_ENERGY" and p == "EmissionActivityRatio" and k[1] in GUA and k[2] == "CO2e_sources":
                why = "Guatemala cells"
            elif kind == "stage4" and scen in ("OPT", "LTSOPT") and p.startswith("set:") is False and len(k) > 2:
                t, yr = k[1], k[-1]
                if model not in bau_final:
                    bau_final[model] = read(S4.data_path(ROOT, models[model], "BAU"), paths[model])
                bf = bau_final[model].params.get(p)
                bv = bf.values.get(k, bf.default) if bf is not None else None
                if p == "TotalAnnualMaxCapacity" and t in sets[model]["OPT2"] and y == 0:
                    why = "rule 2 capacity 0"
                elif any(t in sets[model][x2] for x2 in ("OPT3", "OPT6a")) and bv is not None and \
                        abs(y - bv) <= 1e-9 * max(1, abs(bv)):
                    why = "kept by rule 3 or 6 at the BAU FINAL value"
                elif model == "JAM_TRANSPORT" and bv is not None and abs(y - bv) <= 1e-9 * max(1, abs(bv)):
                    why = "kept by rule 6 (JAM_TRANSPORT) at the BAU value"
                elif p == "TotalAnnualMaxCapacityInvestment" and t in sets[model]["OPT7"] and \
                        yr.isdigit() and int(yr) > LAST:
                    why = "rule 7 build limit"
            elif kind == "stage4" and scen.endswith("_dry_hydro") and len(k) > 2:
                sc0 = scen[: -len("_dry_hydro")]
                t = k[1]
                if p == "CapacityFactor" and t in hyd and int(k[-1]) > LAST:
                    why = "hydro CapacityFactor at the new factor"
                elif (model, sc0, t, p, k[-1]) in cells and abs(cells[(model, sc0, t, p, k[-1])] - y) <= 1e-9:
                    why = "dry hydro limit cell"
            if why is None:
                bad.append(dict(file=r["file"], parameter=p, key="|".join(map(str, k)), before=x, after=y,
                                why="unexplained"))
                cat["unexplained"] += 1
            else:
                cat[why] += 1
        rows.append(dict(file=r["file"], kind=kind, result="FAIL" if cat["unexplained"] else "explained",
                         keys_differ=len(d), **{"by_category": "; ".join(f"{k} {v}" for k, v in sorted(cat.items()))}))
        print(rows[-1], flush=True)
    fields = ["file", "kind", "result", "keys_differ", "by_category"]
    with open(JOB / "compile_diff.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(JOB / "compile_diff_unexplained.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "parameter", "key", "before", "after", "why"], lineterminator="\n")
        w.writeheader()
        w.writerows(bad)
    print(Counter(r["result"] for r in rows), "unexplained keys:", len(bad))


if __name__ == "__main__":
    main()
