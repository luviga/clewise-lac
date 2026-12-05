"""Index the read-only source archive by SHA-256 (PDF, HTML, XLSX, CSV files only).

Usage: python -I archive_index.py ARCHIVE_DIR OUT_CSV
The output holds machine paths and stays outside the repository.
"""
import csv
import hashlib
import sys
from pathlib import Path

EXT = {".pdf", ".html", ".htm", ".xlsx", ".xls", ".csv", ".zip"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    rows = []
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in EXT:
            rows.append({"sha256": sha(p), "bytes": p.stat().st_size, "path": str(p)})
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["sha256", "bytes", "path"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "files indexed")


if __name__ == "__main__":
    main()
