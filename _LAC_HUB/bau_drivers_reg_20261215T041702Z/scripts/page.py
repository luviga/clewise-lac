"""Print PDF pages as text. Usage: page.py <file name> <first> [last]"""
import sys, pathlib, pymupdf as fitz
sys.stdout.reconfigure(encoding="utf-8")
d = fitz.open(pathlib.Path(__file__).resolve().parents[1] / "downloads" / sys.argv[1])
a = int(sys.argv[2]); b = int(sys.argv[3]) if len(sys.argv) > 3 else a
for i in range(a-1, min(b, len(d))):
    print(f"===== pdf page {i+1} of {len(d)}"); print(d[i].get_text("text", sort=True))
