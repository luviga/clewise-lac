"""List the tracked files the working tree changed and say whether each differs from HEAD only in row order (the same
multiset of lines, line ends ignored) or in content (count of lines only on one side). With --restore, files that
differ only in order are restored from HEAD. Usage: python -I order_only.py [path ...] [--restore]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import subprocess
import sys
from collections import Counter

paths = [a for a in sys.argv[1:] if not a.startswith('--')]
st = subprocess.run(['git', 'diff', '--name-only', '--', *paths], cwd=M.ROOT, capture_output=True, text=True).stdout.split()
order, content = [], []
for f in st:
    if f.endswith(('.xlsx', '.pickle')):
        content.append((f, 'binary'))
        continue
    head = subprocess.run(['git', 'show', f'HEAD:{f}'], cwd=M.ROOT, capture_output=True).stdout
    a = Counter(l.rstrip(b'\r') for l in head.split(b'\n') if l.strip())
    b = Counter(l.rstrip(b'\r') for l in (M.ROOT / f).read_bytes().split(b'\n') if l.strip())
    if a == b:
        order.append(f)
    else:
        content.append((f, f'{sum((a - b).values())} only at HEAD, {sum((b - a).values())} only now'))
print(len(order), 'order only;', len(content), 'content')
for f, d in content:
    print('  CONTENT', f, d)
if '--restore' in sys.argv and order:
    subprocess.run(['git', 'checkout', 'HEAD', '--', *order], cwd=M.ROOT)
    print('restored', len(order))
