"""Step 3.1 of LAC_STAGE4_PACE: every file of the baseline (the #30 head files in the temporary folder `head`: 18
FINAL and 77 Stage 4 files) against the file now. A file with the same SHA-256 is byte-identical. Otherwise it is
compared key by key (keydiff, the suite's parser) and each differing key is explained only when the file is an OPT or
LTSOPT file, the key is TotalAnnualMaxCapacityInvestment after history_end_year and its new value is the value of
opt_build_limits.csv for that model, technology and year; any other differing key is unexplained.
Writes compile_diff.csv (file, kind, scenario, result, keys that differ, keys explained) and
compile_diff_unexplained.csv (every key not explained).
Usage: python -I compare_pace.py <baseline folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

from keydiff import diff, read

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

LAST = int(LT.controller("history_end_year"))
PARAM = "TotalAnnualMaxCapacityInvestment"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    base = Path(sys.argv[1])
    paths = {m["model"]: m["path"] for m in S4._csv(ROOT / "config" / "gates" / "models.csv")}
    opt_names = {S4.catalogue(ROOT)["opt"]["scenario"], S4.catalogue(ROOT)["lts_optimal"]["scenario"]}
    written = {(r["model"], r["technology"], r["year"]): float(r["value_written_gw"])
               for r in csv.DictReader(open(JOB / "opt_build_limits.csv", encoding="utf-8"))}
    rows, unexpl = [], []
    for b in csv.DictReader(open(JOB / "baseline_files.csv", encoding="utf-8")):
        now = ROOT / b["file"]
        if not now.exists():
            rows.append(dict(file=b["file"], kind=b["kind"], scenario=b["scenario"], result="missing now",
                             keys_differ="", keys_explained=""))
            continue
        if sha(now) == b["sha256"]:
            rows.append(dict(file=b["file"], kind=b["kind"], scenario=b["scenario"], result="byte-identical",
                             keys_differ=0, keys_explained=0))
            continue
        d = diff(read(base / b["file"], paths[b["model"]]), read(now, paths[b["model"]]))
        n_ok = 0
        for p, key, va, vb in d:
            ok = (b["scenario"] in opt_names and p == PARAM and len(key) == 3 and int(key[2]) > LAST
                  and (b["model"], key[1], key[2]) in written
                  and abs(written[(b["model"], key[1], key[2])] - vb) <= 1e-9 * max(1.0, abs(vb)))
            if ok:
                n_ok += 1
            else:
                unexpl.append(dict(file=b["file"], parameter=p, key="|".join(map(str, key)), head=va, now=vb))
        rows.append(dict(file=b["file"], kind=b["kind"], scenario=b["scenario"],
                         result="only build limits differ" if n_ok == len(d) else "unexplained keys",
                         keys_differ=len(d), keys_explained=n_ok))
    for name, data, fields in (("compile_diff.csv", rows, ["file", "kind", "scenario", "result", "keys_differ",
                                                            "keys_explained"]),
                               ("compile_diff_unexplained.csv", unexpl, ["file", "parameter", "key", "head", "now"])):
        with open(JOB / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    print(Counter((r["kind"], r["result"]) for r in rows))
    print("keys that differ", sum(int(r["keys_differ"] or 0) for r in rows), "unexplained", len(unexpl))


if __name__ == "__main__":
    main()
