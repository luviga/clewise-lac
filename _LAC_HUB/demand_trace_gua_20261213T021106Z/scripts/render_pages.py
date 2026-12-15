"""Render pages of a downloaded PDF to PNG for reading, and dump word-positioned text.

Usage: render_pages.py <pdf name in downloads> <page numbers, 1-based, comma separated> [zoom]
Images go to downloads/renders (ignored by Git).
"""
import sys
from pathlib import Path

import fitz

JOB = Path(__file__).resolve().parents[1]
DL = JOB / "downloads"


def main():
    pdf = DL / sys.argv[1]
    pages = [int(p) for p in sys.argv[2].split(",")]
    zoom = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
    out = DL / "renders"
    out.mkdir(exist_ok=True)
    doc = fitz.open(pdf)
    for p in pages:
        pix = doc[p - 1].get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        target = out / f"{pdf.stem}_p{p}.png"
        pix.save(target)
        print(target.name, pix.width, pix.height)


if __name__ == "__main__":
    main()
