"""Step A5: download the kept literature records and the literature leads of section 3.

Tries the OpenAlex open access URL, then the DOI resolver; keeps a file only when it is
a PDF (or an HTML page for the leads that are web pages). Writes downloads/lit/fetch_log.csv
with every URL tried.
Usage: python -I fetch_lit.py
"""
import csv
import glob
import hashlib
import subprocess
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
OUT = JOB / "downloads" / "lit"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
LEADS = [
    ("L-WADUD2016", ["https://eprints.whiterose.ac.uk/id/eprint/92861/1/Wadud_MacKenzie_Leiby_TRA_2016_accepted.pdf",
                     "https://eprints.whiterose.ac.uk/id/eprint/92861/"], "pdf"),
    ("L-TAIEBAT2018", ["https://arxiv.org/pdf/1901.10581"], "pdf"),
    ("L-BROWN2019", ["https://pmc.ncbi.nlm.nih.gov/articles/PMC6961821/pdf/nihms-1062364.pdf",
                     "https://pmc.ncbi.nlm.nih.gov/articles/PMC6961821/"], "pdf"),
    ("L-EIA2018AV", ["https://www.eia.gov/outlooks/aeo/av.php"], "html"),
    ("L-EIA2017CAV", ["https://www.eia.gov/analysis/studies/transportation/automated/pdf/automated_vehicles.pdf"], "pdf"),
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def get(url, dest):
    subprocess.run(["curl.exe", "-sSL", "--max-time", "90", "-A", UA, "-o", str(dest), url], check=False)
    if not dest.exists() or dest.stat().st_size < 2000:
        return "empty"
    head = dest.read_bytes()[:1024]
    if head.startswith(b"%PDF"):
        return "pdf"
    if b"<html" in head.lower() or b"<!doctype" in head.lower():
        return "html"
    return "other"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    oa = {}
    for p in glob.glob(str(JOB / "downloads" / "openalex" / "S[0-9]*.csv")):
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                oa[r["openalex_id"]] = (r["oa_url"], r["doi"])
    items = []
    seen = set()
    with open(JOB / "screening.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["decision"] == "kept" and r["openalex_id"] not in seen:
                seen.add(r["openalex_id"])
                u, d = oa[r["openalex_id"]]
                urls = [x for x in (u, d) if x]
                items.append((r["openalex_id"].rsplit("/", 1)[-1], urls, "pdf"))
    items += LEADS
    log = []
    for key, urls, want in items:
        done = [p for p in OUT.glob(key + ".*")]
        if done:
            log.append({"key": key, "status": "already here", "file": done[0].name, "sha256": sha(done[0]),
                        "urls_tried": " ".join(urls)})
            continue
        status, fname = "not fetched", ""
        tried = []
        for u in urls:
            tried.append(u)
            tmp = OUT / (key + ".tmp")
            kind = get(u, tmp)
            if kind == "pdf" or (kind == "html" and want == "html"):
                dest = OUT / (key + (".pdf" if kind == "pdf" else ".html"))
                tmp.replace(dest)
                status, fname = kind, dest.name
                break
            tmp.unlink(missing_ok=True)
            status = f"not fetched ({kind})"
        log.append({"key": key, "status": status, "file": fname,
                    "sha256": sha(OUT / fname) if fname else "", "urls_tried": " ".join(tried)})
        print(key, status)
    with open(OUT / "fetch_log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["key", "status", "file", "sha256", "urls_tried"], lineterminator="\n")
        w.writeheader()
        w.writerows(log)


if __name__ == "__main__":
    main()
