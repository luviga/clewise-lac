"""Print the text of PDF pages as rows rebuilt from word positions.

Usage: python -I pdf_rows.py <pdf> <page numbers, 1-based, comma separated> [x0 x1]
Words whose vertical centres lie within 3 points are joined into one row, left to right.
"""
import sys

import fitz


def page_rows(page, x0=None, x1=None, tol=3.0):
    words = page.get_text("words")
    if x0 is not None:
        words = [w for w in words if w[0] >= x0 and w[2] <= x1]
    words.sort(key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    rows = []
    for w in words:
        yc = (w[1] + w[3]) / 2
        if rows and abs(rows[-1][0] - yc) <= tol:
            rows[-1][1].append(w)
        else:
            rows.append([yc, [w]])
    out = []
    for yc, ws in rows:
        ws.sort(key=lambda w: w[0])
        out.append((round(yc, 1), " | ".join(w[4] for w in ws)))
    return out


def main():
    doc = fitz.open(sys.argv[1])
    pages = [int(p) for p in sys.argv[2].split(",")]
    x0 = float(sys.argv[3]) if len(sys.argv) > 3 else None
    x1 = float(sys.argv[4]) if len(sys.argv) > 4 else None
    for p in pages:
        page = doc[p - 1]
        print(f"===== page {p} size {page.rect.width:.0f}x{page.rect.height:.0f}")
        for yc, text in page_rows(page, x0, x1):
            print(f"{yc:7.1f}  {text}")


if __name__ == "__main__":
    main()
