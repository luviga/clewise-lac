"""Step A5, second way: for records not fetched, ask OpenAlex for every location's PDF URL
(repository copies, preprints) and try each, with Windows curl and then Git Bash curl.

Imports the untracked search script from the temporary folder for its authenticated GET;
the key stays in a header. Usage: python -I fetch_lit2.py SEARCH_SCRIPT_DIR
"""
import csv
import subprocess
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
OUT = JOB / "downloads" / "lit"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
BASH_CURL = "C:/Program Files/Git/mingw64/bin/curl.exe"


def get(exe, url, dest):
    subprocess.run([exe, "-sSL", "--max-time", "90", "-A", UA, "-H", "Accept: application/pdf,*/*",
                    "-o", str(dest), url], check=False)
    return dest.exists() and dest.read_bytes()[:4] == b"%PDF"


def main():
    sys.path.insert(0, sys.argv[1])
    import openalex_search as oa
    key = oa.key()
    log_path = OUT / "fetch_log.csv"
    with open(log_path, newline="", encoding="utf-8") as f:
        log = list(csv.DictReader(f))
    for r in log:
        if r["file"] or not r["key"].startswith("W"):
            continue
        w = oa.get(f"https://api.openalex.org/works/{r['key']}?select=locations,best_oa_location,doi", key)
        urls = []
        for loc in (w.get("locations") or []):
            for k in ("pdf_url", "landing_page_url"):
                u = loc.get(k)
                if u and u not in urls and u not in r["urls_tried"].split():
                    urls.append(u)
        extra = []
        for u in urls:
            if "mdpi.com" in u and "/pdf" in u:
                extra.append(u.split("?")[0])
        urls = extra + urls
        tried = r["urls_tried"].split()
        for u in urls:
            for exe in ("curl.exe", BASH_CURL):
                tried.append(u if exe == "curl.exe" else u + " (bash curl)")
                tmp = OUT / (r["key"] + ".tmp")
                if get(exe, u, tmp):
                    dest = OUT / (r["key"] + ".pdf")
                    tmp.replace(dest)
                    r["file"], r["status"] = dest.name, "pdf (second way)"
                    break
                tmp.unlink(missing_ok=True)
            if r["file"]:
                break
        r["urls_tried"] = " ".join(tried)
        print(r["key"], r["status"])
    import hashlib
    for r in log:
        if r["file"]:
            r["sha256"] = hashlib.sha256((OUT / r["file"]).read_bytes()).hexdigest()
    with open(log_path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(log[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(log)


if __name__ == "__main__":
    main()
