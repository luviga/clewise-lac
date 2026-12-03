"""Section 4 baseline: copy every compiled <scenario>_0 data file of the 24 models, the 18 FINAL files of the six
Stage 3 models and the 77 Stage 4 files of the seven energy-chain models to a folder (same relative paths), and write
baseline_files.csv (kind, model, scenario, file, bytes, sha256) in the job folder. Missing files are listed with
sha256 'missing'.
Usage: python -I baseline.py <dest folder> [--csv-only]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import hashlib
import shutil
import sys
from pathlib import Path

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import stage4_apply as S4  # noqa: E402


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def file_list():
    out = []
    finals = {r["scenario"]: r["stage3_folder"] for r in S4._csv(ROOT / "config" / "scenarios" / "scenario_catalogue.csv")
              if r["stage3_folder"]}
    cases = list(dict.fromkeys(r["case"] for r in S4._csv(ROOT / "config" / "scenarios" / "stage4_cases.csv")))
    s4names = ["OPT", "LTSOPT"] + [f"{s}_{c}" for s in ("BAU", "NDC", "LTS") for c in cases]
    for m in S4._csv(ROOT / "config" / "gates" / "models.csv"):
        ex = ROOT / m["path"] / "Executables"
        for s in m["scenarios"].split("|"):
            out.append(("compiled", m["model"], s, ex / f"{s}_0" / f"{s}_0.txt"))
        if m["stage3"] == "yes":
            for s in ("BAU", "NDC", "LTS"):
                f = finals[s]
                out.append(("final", m["model"], s, ex / f / f"{f}.txt"))
        if m["kind"] in ("energy", "transport"):
            for n in s4names:
                f = S4.folder_of(ROOT, n)
                out.append(("stage4", m["model"], n, ex / f / f"{f}.txt"))
    return out


def main():
    dest = Path(sys.argv[1])
    rows = []
    for kind, model, scen, p in file_list():
        rel = p.relative_to(ROOT).as_posix()
        if not p.exists():
            rows.append(dict(kind=kind, model=model, scenario=scen, file=rel, bytes=0, sha256="missing"))
            continue
        if "--csv-only" not in sys.argv:
            d = dest / rel
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, d)
        rows.append(dict(kind=kind, model=model, scenario=scen, file=rel, bytes=p.stat().st_size, sha256=sha(p)))
    out = Path(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else JOB / "baseline_files.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(Counter((r["kind"], r["sha256"] == "missing") for r in rows))


if __name__ == "__main__":
    main()
