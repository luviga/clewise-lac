"""One-off wording patch after the run fixes of LAC_RUN_FIX (rule 2 floor, Stage 2 one factor, suite R4, R13, P1).
Run once: python -I patch_wording2.py <repo root>."""
import sys
from pathlib import Path

root = Path(sys.argv[1])


def patch(rel, pairs):
    p = root / rel
    s = p.read_text(encoding='utf-8')
    for a, b in pairs:
        assert s.count(a) == 1, (rel, a[:70])
        s = s.replace(a, b)
    p.write_bytes(s.encode('utf-8'))


patch('config/gates/checks.csv', [
    ('a producer\'s least activity rises when the others at their largest cannot cover the requirement)',
     'a producer\'s least activity rises when the others at their largest cannot cover the requirement by more than '
     'p1_raise_rel_tol of it, and never for a technology that charges or discharges storage)'),
    ('(at the final point with --stage4 also every Stage 4 file against BAU);',
     '(at the final point with --stage4 also every Stage 4 file against BAU, the power plant build limits that OPT '
     'rule 8 writes in OPT, LTSOPT and their cases left out);'),
    ('no power plant or vehicle type that has a released limit against the base scenario,',
     'no power plant or vehicle type that has a released limit against the base scenario (LTS for LTSOPT),'),
])
patch('config/scenarios/scenario_catalogue.csv', [
    ('Rule 2: a power plant whose maximum capacity is 0 in every year after history_end_year in the compiled BAU keeps '
     '0 after the start year,',
     'Rule 2: a power plant whose maximum capacity is 0 in every year after history_end_year in the compiled BAU keeps '
     '0 after the start year, never below its capacity in the solved BAU,'),
])
patch('PIPELINE_WORKFLOW.md', [
    ('''2. Menu of power plants: a power plant whose maximum capacity is 0 in every year after `history_end_year` in the
   compiled BAU (the file before Stage 3) keeps 0; hydrogen stays out. Rows `OPT2` (computed) and `R02`, `R02b`.''',
     '''2. Menu of power plants: a power plant whose maximum capacity is 0 in every year after `history_end_year` in the
   compiled base (the file before Stage 3) keeps 0 after `scenario_start_year`, but never less than its capacity in
   the solved base (rounded up at the sixth significant digit), so the solved base stays a solution; hydrogen stays
   out. Rows `OPT2` (computed) and `R02`, `R02b`.'''),
    ('that deliver that need with the controller shares, frozen output and committed builds kept.',
     'that deliver that need with the controller shares: one factor for every plant of a year, so the shares and the '
     'renewable share targets are kept exactly.'),
])
print('patched')
