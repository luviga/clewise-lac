"""Step 4.4: correction_csv_after_history.csv: every row of the Stage 2 country correction files
(_STAGE2_INPUTS/STAGE2_OVERWRITES*.csv) for BAU with a year after history_end_year, read as stage2_apply_v2.load_overrides
reads them (first file in name order wins a key), with its note, rationale and reference, whether Stage 2 uses it
(rows after cutoff_year are skipped by the loader), and the decision of step 4.4 from the decision table given
(country, tech or '*', year, decision, reason).
Usage: python -I correction_rows.py <decision table csv> <out csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
_Msys.path.insert(0, str(M.ROOT))
import csv  # noqa: E402
from pathlib import Path  # noqa: E402

import lac_tables as LT  # noqa: E402


def main(dec_path, out):
    last = int(LT.controller('history_end_year'))
    cut = int(LT.controller('cutoff_year'))
    base = LT.scenario('base')
    dec = list(csv.DictReader(open(dec_path, encoding='utf-8'))) if Path(dec_path).exists() else []
    seen, rows = set(), []
    for f in sorted((M.ROOT / '_STAGE2_INPUTS').glob('STAGE2_OVERWRITES*.csv')):
        for line in open(f, encoding='utf-8-sig'):
            if line.lstrip().startswith('#') or line.startswith('Country') or not line.strip():
                continue
            p = next(csv.reader([line]))
            try:
                key = (p[0].strip(), p[1].strip(), p[2].strip(), int(float(p[3])))
                pct = float(p[4])
            except (ValueError, IndexError):
                continue
            if key in seen:
                continue
            seen.add(key)
            c, s, t, y = key
            if s != base or y <= last:
                continue
            d = next((r for r in dec if r['country'] == c and r['technology'] in (t, '*') and
                      int(r['first_year']) <= y <= int(r['last_year'])), None)
            rows.append(dict(file=f.name, country=c, scenario=s, technology=t, year=y, share_pct=pct,
                             note=p[5] if len(p) > 5 else '', rationale=p[6] if len(p) > 6 else '',
                             reference=p[7] if len(p) > 7 else '',
                             used_by_stage2='yes' if y <= cut else f'no (the loader skips years after {cut})',
                             decision=d['decision'] if d else 'undecided', reason=d['reason'] if d else ''))
    with open(out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(len(rows), 'rows;', sum(r['used_by_stage2'] == 'yes' for r in rows), 'used by Stage 2')
    for r in rows:
        if r['used_by_stage2'] == 'yes':
            print(r['country'], r['technology'], r['year'], r['share_pct'], '|', r['note'][:110], '|',
                  r['reference'][:80], '|', r['decision'])


if __name__ == '__main__':
    main(*_Msys.argv[1:3])
