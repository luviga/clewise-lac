"""Step 4.4: in the Stage 2 country correction files (_STAGE2_INPUTS/STAGE2_OVERWRITES*.csv), every BAU row with a
year after history_end_year and up to cutoff_year (the rows Stage 2 uses) that the decision table replaces by the rule
is turned into a comment line (the loader skips lines that start with '#'), with the reason in front; a kept row stays.
Rows after cutoff_year are left as they are (the loader skips them). Line ends of each file are kept.
Usage: python -I apply_corrections.py <decision table csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
_Msys.path.insert(0, str(M.ROOT))
import csv  # noqa: E402

import lac_tables as LT  # noqa: E402


def main(dec_path):
    last, cut = int(LT.controller('history_end_year')), int(LT.controller('cutoff_year'))
    base = LT.scenario('base')
    dec = list(csv.DictReader(open(dec_path, encoding='utf-8')))
    total = 0
    for f in sorted((M.ROOT / '_STAGE2_INPUTS').glob('STAGE2_OVERWRITES*.csv')):
        raw = f.read_bytes()
        bom = raw.startswith(b'\xef\xbb\xbf')
        text = raw.decode('utf-8-sig')
        nl = '\r\n' if '\r\n' in text else '\n'
        out, n = [], 0
        for line in text.split(nl):
            keep = line
            if line.strip() and not line.lstrip().startswith('#') and not line.startswith('Country'):
                try:
                    p = next(csv.reader([line]))
                    c, s, t, y = p[0].strip(), p[1].strip(), p[2].strip(), int(float(p[3]))
                except (ValueError, IndexError, StopIteration):
                    p = None
                if p and s == base and last < y <= cut:
                    d = next((r for r in dec if r['country'] == c and r['technology'] in (t, '*') and
                              int(r['first_year']) <= y <= int(r['last_year'])), None)
                    if d and d['decision'] != 'kept':
                        keep = '# LAC_RUN_FIX2 step 4.4, replaced by the normal hydrology rule (no published source): ' \
                               + line
                        n += 1
            out.append(keep)
        if n:
            body = nl.join(out).encode('utf-8')
            f.write_bytes((b'\xef\xbb\xbf' if bom else b'') + body)
        total += n
        print(f.name, n, 'rows replaced by the rule')
    print('total', total)


if __name__ == '__main__':
    main(_Msys.argv[1])
