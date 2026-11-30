"""Gate 9: gate_counts.csv, the counts per check of the suite at b1 of this job (gates_final/gate_summary.csv) beside
the head's counts (the original job's gates_final/gate_summary.csv).
Usage: python -I fx_gate_counts.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv


def load(f):
    return {(r['model'], r['check'], r['class']): int(r['count']) for r in csv.DictReader(open(f, encoding='utf-8'))}


head = load(M.ROOT / '_LAC_HUB' / 'sectors_cr_20261130T070101Z' / 'gates_final' / 'gate_summary.csv')
now = load(M.JOB / 'gates_final' / 'gate_summary.csv')
with open(M.JOB / 'gate_counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['point', 'model', 'check', 'class', 'count_head', 'count_now', 'equal'])
    for k in sorted(set(head) | set(now)):
        a, b = head.get(k, 0), now.get(k, 0)
        w.writerow(['b1', *k, a, b, 'yes' if a == b else 'no'])
print('FAIL now:', sum(v for k, v in now.items() if k[2] == 'FAIL'), '| differing counts:',
      sum(1 for k in set(head) | set(now) if head.get(k, 0) != now.get(k, 0)))
