"""Step A4 part 1: gather the 25 NDC, LTS and LTS-national-not-submitted documents.

Takes each file from the archive index when its SHA-256 matches, else downloads it
from its URL. Files go to downloads/ndc/. Writes downloads/ndc/ndc_files.csv.
Usage: python -I ndc_fetch.py ARCHIVE_INDEX_CSV
"""
import csv
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
REPO = JOB.parent.parent
SRC = REPO / "_LAC_HUB" / "ndc_scout_20261121T204620Z" / "sources.csv"
OUT = JOB / "downloads" / "ndc"
KINDS = {"NDC", "LTS", "LTS-national-not-submitted"}
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    idx = {}
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            idx.setdefault(r["sha256"], r["path"])
    rows = []
    with open(SRC, newline="", encoding="utf-8-sig") as f:
        docs = [r for r in csv.DictReader(f) if r["kind"] in KINDS]
    for d in docs:
        want = d["SHA-256"].strip().lower()
        ext = Path(d["file"]).suffix or ".pdf"
        dest = OUT / (d["id"] + ext)
        how = ""
        if dest.exists() and sha(dest) == want:
            how = "already here"
        elif want in idx:
            shutil.copyfile(idx[want], dest)
            how = "archive"
        else:
            subprocess.run(["curl.exe", "-sSL", "-A", UA, "-o", str(dest), d["URL"].split()[0]], check=False)
            how = "download"
        got = sha(dest) if dest.exists() else ""
        rows.append({"id": d["id"], "kind": d["kind"], "file": dest.name, "how": how,
                     "sha_expected": want, "sha_got": got, "match": got == want})
        print(d["id"], how, got == want)
    with open(OUT / "ndc_files.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
