"""Step 8.7: files of the job folder and the files changed against main: no em dash in files this job wrote, no
machine path, no attribution line, no file above 50 MB. Usage: py -I hygiene.py <file> [<file> ...]"""
import os
import re
import sys

EM = chr(0x2014)
PATH = re.compile(r'[A-Za-z]:[\\/](c' + 'lw|U' + r'sers)|/c/c' + 'lw|c' + 'lw_rules|c' + 'lw_machine|luis' + 'fernando')
ATTR = re.compile('Co-' + 'Authored-By|Generated with ' + 'Claude')
n, bad = 0, []
for f in sys.argv[1:]:
    if not os.path.isfile(f):
        continue
    n += 1
    if os.path.getsize(f) > 50e6:
        bad.append(('size', f))
    if f.endswith(('.xlsx', '.pickle', '.pdf')):
        continue
    t = open(f, encoding='utf-8', errors='replace').read()
    for tag, test in (('em dash', EM in t), ('machine path', bool(PATH.search(t))), ('attribution', bool(ATTR.search(t)))):
        if test:
            bad.append((tag, f))
for b in bad:
    print(*b)
print('checked', n, 'files;', len(bad), 'findings')
