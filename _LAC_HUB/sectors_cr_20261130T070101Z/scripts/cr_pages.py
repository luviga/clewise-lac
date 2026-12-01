"""Second and third readings of printed values: for each page given, the text as PyMuPDF extracts it (a second
extractor, independent of pdftotext) is written to work/fitz/<doc>_p<page>.txt, and the page is rendered as an image
(work/img/<doc>_p<page>.png) for a visual reading.
Usage: python -I cr_pages.py <pdf> <tag> <page> [<page> ...]   (pages counted from 1)"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import sys

import fitz

pdf, tag, pages = sys.argv[1], sys.argv[2], [int(p) for p in sys.argv[3:]]
doc = fitz.open(pdf)
(M.JOB / 'work' / 'fitz').mkdir(parents=True, exist_ok=True)
(M.JOB / 'work' / 'img').mkdir(parents=True, exist_ok=True)
for p in pages:
    page = doc[p - 1]
    (M.JOB / 'work' / 'fitz' / f'{tag}_p{p}.txt').write_text(page.get_text(), encoding='utf-8')
    page.get_pixmap(dpi=110).save(str(M.JOB / 'work' / 'img' / f'{tag}_p{p}.png'))
print('done', tag, pages)
