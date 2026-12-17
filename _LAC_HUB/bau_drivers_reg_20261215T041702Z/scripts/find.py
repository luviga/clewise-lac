"""Search a PDF. Usage: find.py <file name> <regex> [context characters]"""
import sys, re, pathlib, pymupdf as fitz
sys.stdout.reconfigure(encoding="utf-8")
d = fitz.open(pathlib.Path(__file__).resolve().parents[1] / "downloads" / sys.argv[1])
c = int(sys.argv[3]) if len(sys.argv) > 3 else 150
print("pages", len(d))
for i, p in enumerate(d):
    t = p.get_text()
    for m in re.finditer(sys.argv[2], t, re.I):
        print(f"[pdf p{i+1} label {p.get_label()}]", t[max(0, m.start()-c):m.end()+c].replace("\n", " | "))
