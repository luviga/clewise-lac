"""Step 2.3: register rows that name an old scenario, per model, split by rows that name a model parameter (R1 reads
them) and rows that do not (R1 skips them before counting), before (head: unchecked) and after (mapped through
config/gates/scenario_renames.csv: checked under the new name, or retired).
Usage: python -I d2_counts.py <gate_summary.csv of the head b1 run> <gate_summary.csv of the after run>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import re
import sys
from collections import defaultdict

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
from gates import config as C, gmpl  # noqa: E402


def read(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


ren = defaultdict(dict)
for r in read(ROOT / "config" / "gates" / "scenario_renames.csv"):
    ren[r["model"]][r["old_name"]] = r["new_name"]
models = {m["path"]: m for m in C.models(ROOT)}
dims = {p: gmpl.model_dims(str(ROOT / p / "OSeMOSYS_Model.txt")) for p in models}
cnt = defaultdict(lambda: defaultdict(int))
for f in C.job_files(ROOT, "value_register.csv"):
    for r in read(f):
        p = r.get("model", "")
        if p not in ren:
            continue
        hits = set()
        for col, val in r.items():
            for t in re.split(r"[|;,\s]", str(val)):
                if t.strip() in ren[p]:
                    hits.add(t.strip())
        if not hits:
            continue
        names_param = r.get("parameter", "") in dims.get(p, {})
        kind = "names a model parameter" if names_param else "names no model parameter"
        after = "retired" if all(ren[p][h] == "retired" for h in hits) else "renamed"
        cnt[(models[p]["model"] if p in models else p, kind)][after] += 1
        cnt[(models[p]["model"] if p in models else p, kind)]["rows"] += 1
summ = {}
for name, f in (("head", sys.argv[1]), ("after", sys.argv[2])):
    for r in read(f):
        if r["check"] == "R1" and r["class"].startswith("r1_"):
            summ[(name, r["model"], r["class"])] = int(r["count"])
rows = []
for (model, kind), c in sorted(cnt.items()):
    rows.append(dict(model=model, rows=kind, register_rows=c["rows"],
                     before="unchecked (counted in r1_unchecked)" if kind.startswith("names a") else
                     "not counted (R1 skips rows that name no model parameter)",
                     after_renamed=c["renamed"], after_retired=c["retired"]))
with open(JOB / "d2_counts.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r)
print({k: v for k, v in summ.items()})
