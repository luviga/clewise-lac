"""REPORT_LAC_RUN_FIX3_<stamp>.md: report_head.md (written by hand) followed by stage_logs/report_tables.md, with the
JAM_TRANSPORT blocks dropped where they hold no value (no power plants, no energy emissions). Usage:
python -I report_assemble.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

JOB = M.JOB
head = (JOB / 'report_head.md').read_text(encoding='utf-8')
lines = (JOB / 'stage_logs' / 'report_tables.md').read_text(encoding='utf-8').splitlines()
out, block, in_jt = [], [], False


def flush():
    global block
    if block:
        body = [ln for ln in block if ln.startswith('| ') and not ln.startswith('| scenario') and not ln.startswith('| item')]
        empty = not body or all(ln.count('n/a') >= ln.count('|') - 2 for ln in body)
        if not empty:
            out.extend(block)
    block = []


for ln in lines:
    if ln.startswith('**') or ln.startswith('#'):
        flush()
        in_jt = ln.strip() == '**JAM_TRANSPORT**'
    if in_jt:
        block.append(ln)
    else:
        out.append(ln)
flush()
text = head.rstrip('\n') + '\n\n' + '\n'.join(out).strip('\n') + '\n'
while '\n\n\n' in text:
    text = text.replace('\n\n\n', '\n\n')
(JOB / 'REPORT_LAC_RUN_FIX3_20261208T035915Z.md').write_text(text, encoding='utf-8', newline='\n')
print('REPORT lines', text.count('\n'))
