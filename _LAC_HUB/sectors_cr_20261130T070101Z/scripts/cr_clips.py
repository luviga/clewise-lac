"""Visual reading of printed lines: for each page, the line that starts with a search text (and the contribution
heading of the page) is cut out of the rendered page and the cuts are stacked into one image
(work/img/<tag>_clips.png), each labelled with its page, for reading by eye. The text PyMuPDF extracts from the same
line is written to work/fitz/<tag>_clips.csv (page, text) as the second reading.
Usage: python -I cr_clips.py <pdf> <tag> <search text> <page> [<page> ...]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv
import sys

import fitz

pdf, tag, needle, pages = sys.argv[1], sys.argv[2], sys.argv[3], [int(p) for p in sys.argv[4:]]
doc = fitz.open(pdf)
clips, rows = [], []
for p in pages:
    page = doc[p - 1]
    for r in page.search_for(needle):
        box = fitz.Rect(page.rect.x0 + 20, r.y0 - 4, page.rect.x1 - 20, r.y1 + 6)
        pix = page.get_pixmap(dpi=120, clip=box)
        clips.append((p, pix))
        rows.append([p, ' '.join(page.get_textbox(fitz.Rect(page.rect.x0, r.y0 - 1, page.rect.x1, r.y1 + 1)).split())])
w = max(c[1].width for c in clips) + 90
h = sum(c[1].height + 6 for c in clips)
out = fitz.open()
pg = out.new_page(width=w, height=h)
y = 0
for p, pix in clips:
    pg.insert_text((4, y + pix.height / 2 + 4), f'p.{p}', fontsize=12)
    pg.insert_image(fitz.Rect(80, y, 80 + pix.width, y + pix.height), pixmap=pix)
    y += pix.height + 6
out[0].get_pixmap(dpi=72).save(str(M.JOB / 'work' / 'img' / f'{tag}_clips.png'))
with open(M.JOB / 'work' / 'fitz' / f'{tag}_clips.csv', 'w', newline='', encoding='utf-8') as fh:
    wr = csv.writer(fh, lineterminator='\n')
    wr.writerow(['page', 'text'])
    wr.writerows(rows)
print(len(clips), 'clips')
