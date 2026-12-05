"""Check that a reported value is printed on the cited page of its downloaded file.

Usage: python -I check_values.py ITEMS_CSV OUT_CSV
ITEMS_CSV columns: id, file (path relative to the job folder), page (1-based PDF page
index, or empty for an HTML page or a whole file), value (as printed).
A value is found when any of its printed forms (with spaces, commas or dots as
thousands or decimal marks) appears in the page text. Pages next to the cited page
are also searched and reported, to catch an index that is one page off.
"""
import csv
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
PDFTOTEXT = "C:/Program Files/Git/mingw64/bin/pdftotext.exe"


@lru_cache(maxsize=None)
def pages(path):
    p = JOB / path
    if p.suffix.lower() == ".pdf":
        out = subprocess.run([PDFTOTEXT, "-enc", "UTF-8", "-layout", str(p), "-"], capture_output=True)
        txt = out.stdout.decode("utf-8", "replace")
        pg = txt.split("\f")
        if sum(len(x) for x in pg) < 200:
            from pypdf import PdfReader
            pg = [(x.extract_text() or "") for x in PdfReader(str(p)).pages]
        return pg
    raw = p.read_bytes().decode("utf-8", "replace")
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.S | re.I)
    # chart data of embedded figures sits in script blocks: search the visible text and the raw page
    return [re.sub(r"<[^>]+>", " ", text) + " " + raw]


def norm(s):
    s = s.replace("\u2009", " ").replace("\u00a0", " ").replace("\u2212", "-")
    return re.sub(r"\s+", " ", s)


def forms(v):
    v = v.strip().replace("\u00a0", " ")
    out = {v}
    digits = re.sub(r"[ ,]", "", v)
    out.add(digits)
    if re.fullmatch(r"-?\d+(\.\d+)?", digits):
        ip, _, dp = digits.partition(".")
        sign = "-" if ip.startswith("-") else ""
        ip = ip.lstrip("-")
        groups = []
        while len(ip) > 3:
            groups.insert(0, ip[-3:])
            ip = ip[:-3]
        groups.insert(0, ip)
        for th, dec in ((",", "."), (".", ","), (" ", "."), (" ", ","), ("", ".")):
            s = sign + th.join(groups) + ((dec + dp) if dp else "")
            out.add(s)
    return [f for f in out if f]


def found(text, v):
    t = norm(text)
    for f in forms(v):
        if re.search(r"(?<![\d.,])" + re.escape(f) + r"(?![\d])", t):
            return True
    return False


def main():
    rows = list(csv.DictReader(open(sys.argv[1], newline="", encoding="utf-8")))
    out = []
    for r in rows:
        pg = pages(r["file"])
        cited = [int(x) for x in r["page"].split(";")] if r.get("page") else []
        i = cited[0] if cited else None
        if i is None:
            ok = any(found(x, r["value"]) for x in pg)
            near = ""
        else:
            ok = any(0 < j <= len(pg) and found(pg[j - 1], r["value"]) for j in cited)
            near = ";".join(str(j) for j in range(max(1, i - 2), min(len(pg), i + 2) + 1)
                            if j != i and found(pg[j - 1], r["value"]))
        out.append(dict(r, found_on_page="yes" if ok else "no", found_near=near))
    with open(sys.argv[2], "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(sum(r["found_on_page"] == "yes" for r in out), "of", len(out), "found on the cited page")
    for r in out:
        if r["found_on_page"] == "no":
            print("  not found:", r["id"], r["file"], r["page"], r["value"], "near:", r["found_near"])


if __name__ == "__main__":
    main()
