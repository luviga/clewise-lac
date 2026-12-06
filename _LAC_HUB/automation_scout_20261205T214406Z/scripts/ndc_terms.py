"""Step A4 part 2: search the 25 NDC and LTS documents page by page for the job's terms.

Writes downloads/ndc/term_hits_raw.csv with a context window per hit (untracked, for
reading only). The tracked ndc_lts_term_hits.csv is written from it by hand-made
descriptions (ndc_terms_describe.py).
"""
import csv
import re
import subprocess
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
D = JOB / "downloads" / "ndc"
PDFTOTEXT = Path("C:/Program Files/Git/mingw64/bin/pdftotext.exe")

TERMS = {
    "robot": r"rob[oó]t",
    "automation": r"automati[sz]a|automat[ií]za|automatiza|\bautomation\b|\bautomated\b|automatizad|automatisierung",
    "autonomous or automated vehicle": r"autonomous vehicle|veh[ií]culos? aut[oó]nomo|self-driving|driverless|conducci[oó]n aut[oó]noma",
    "data centre": r"data cent|centros? de datos|datacenter",
    "artificial intelligence": r"artificial intelligence|inteligencia artificial|\bIA\b|\bAI\b",
    "digitalisation": r"digitali[sz]a|digitaliza|transformaci[oó]n digital|digital transformation",
}


def pages(pdf):
    txt = D / "text" / (pdf.stem + ".txt")
    if not txt.exists() or txt.stat().st_size < 100:
        from pypdf import PdfReader
        return [(p.extract_text() or "") for p in PdfReader(str(pdf)).pages]
    return txt.read_text(encoding="utf-8", errors="replace").split("\f")


def main():
    out = []
    for pdf in sorted(D.glob("*.pdf")):
        pg = pages(pdf)
        for i, t in enumerate(pg, start=1):
            flat = re.sub(r"\s+", " ", t)
            for term, rx in TERMS.items():
                flags = 0 if term == "artificial intelligence" else re.I
                for m in re.finditer(rx if term != "artificial intelligence" else
                                     r"(?i:artificial intelligence|inteligencia artificial)|\bIA\b|\bAI\b", flat, flags):
                    s, e = max(0, m.start() - 220), min(len(flat), m.end() + 220)
                    out.append({"doc": pdf.stem, "page": i, "npages": len(pg), "term": term,
                                "match": m.group(0), "context": flat[s:e]})
    with open(D / "term_hits_raw.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["doc", "page", "npages", "term", "match", "context"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(Counter((r["doc"], r["term"]) for r in out))
    print(len(out), "hits")


if __name__ == "__main__":
    main()
