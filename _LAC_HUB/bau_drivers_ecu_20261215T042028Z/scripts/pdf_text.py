"""Dump the text of each PDF page to downloads/text/<name>.txt with page marks (PDF page numbers, first page is 1)."""
import sys, os, fitz
os.makedirs(os.path.join(sys.argv[1], 'text'), exist_ok=True)
for name in sys.argv[2:]:
    d = fitz.open(os.path.join(sys.argv[1], name))
    out = os.path.join(sys.argv[1], 'text', name[:-4] + '.txt')
    with open(out, 'w', encoding='utf-8') as f:
        for i, p in enumerate(d, 1):
            f.write(f'\n@@PAGE {i}\n'); f.write(p.get_text(sort=True))
    print(name, d.page_count, os.path.getsize(out))
