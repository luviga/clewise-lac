"""Steps 8.1 to 8.3 and 2: compiled inputs of this job against the baseline compile, file by file and key by key
(A2_Output_Params and B1_Output_Params of JAM_AFOLU and JAM_WASTE, Scenario column dropped). Each difference gets the
change of this job that explains it, or none:
  history          an NDC or LTS key in a year up to the last history year that now equals BAU (step 2)
  new scenario     a key of the new JAM_WASTE NDC scenario that equals the BAU key (rule 1e)
  LTS equals NDC   an LTS key up to 2035 that now equals the NDC key (step 6)
  measure          a key of a register row of this job naming a published value (JAM-T...) (steps 5 and 6)
  demand row off   the LTS waste demand row switched off: the LTS key now equals BAU (step 6)
Writes compile_diff.csv, compile_diff_unexplained.csv, history_identity.csv and lts_ndc_check.csv in the job folder.
Usage: python -I compile_diff_jam.py <baseline root>"""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jamlib as J  # noqa: E402

base_root = Path(sys.argv[1])
NDC_END = 2035
reg = {}
for r in csv.DictReader(open(J.JOB / 'scenario_difference_register.csv', encoding='utf-8')):
    if r['source'].startswith('LAC_SECTORS_JAM'):
        reg.setdefault((r['model'], r['parameter'], r['scenario'], r['technology'], r['fuel'], r['emission']), []).append(
            (int(r['first_year']), int(r['last_year']), r['source'].replace('LAC_SECTORS_JAM ', '')))
diff, unexp, hist, ltsck = [], [], [], []
for m in J.MODELS:
    for folder in ('A2_Output_Params', 'B1_Output_Params'):
        new_all = {s: J.read_scenario(J.ROOT, m, s, folder) for s in J.SCEN}
        old_all = {s: J.read_scenario(base_root, m, s, folder) for s in J.SCEN}
        for s in J.SCEN:
            new, old = new_all[s], old_all[s]
            if not new and not old:
                continue
            for p in sorted(set(new) | set(old)):
                rn, cols = new.get(p, ({}, []))
                ro, c2 = old.get(p, ({}, []))
                cols = cols or c2
                for k in sorted(set(rn) | set(ro)):
                    a, b = ro.get(k, '<none>'), rn.get(k, '<none>')
                    y = J.year_of(k, cols)
                    g = lambda c: k[cols.index(c)] if c in cols else ''  # noqa: E731
                    if folder == 'B1_Output_Params' and s != 'BAU' and y is not None and y <= J.HIST_END:
                        bv = new_all['BAU'].get(p, ({}, []))[0].get(k)
                        if not J.same(b, bv):
                            hist.append([m, s, p, '|'.join(k), y, 'still differs', a, b, bv])
                    if folder == 'B1_Output_Params' and s == 'LTS' and (y is None or y <= NDC_END):
                        nv = new_all['NDC'].get(p, ({}, []))[0].get(k)
                        if not J.same(b, nv):
                            ltsck.append([m, p, '|'.join(k), y, nv, b])
                    if J.same(a, b):
                        continue
                    bau_new = new_all['BAU'].get(p, ({}, []))[0].get(k)
                    ndc_new = new_all['NDC'].get(p, ({}, []))[0].get(k)
                    why = ''
                    if s == 'BAU':
                        why = ''
                    elif not old and J.same(b, bau_new):
                        why = 'new scenario (equal to BAU)'
                    elif y is not None and y <= J.HIST_END and J.same(b, bau_new):
                        why = 'history'
                        if folder == 'B1_Output_Params':
                            hist.append([m, s, p, '|'.join(k), y, 'changed to BAU', a, b, bau_new])
                    elif s == 'LTS' and m == 'JAM_WASTE' and p == 'SpecifiedAnnualDemand' and J.same(b, bau_new):
                        why = 'demand row off (LTS equals BAU)'
                    elif s == 'LTS' and (y is None or y <= NDC_END) and J.same(b, ndc_new) and not J.same(a, ndc_new):
                        why = 'LTS equals NDC'
                        for f0, l0, vid in reg.get((J.MODELS[m], p, s, g('TECHNOLOGY'), g('FUEL'), g('EMISSION')), []):
                            if f0 <= (y or 0) <= l0 and 'JAM-T' in vid:
                                why = 'LTS equals NDC; measure ' + vid
                    else:
                        for f0, l0, vid in reg.get((J.MODELS[m], p, s, g('TECHNOLOGY'), g('FUEL'), g('EMISSION')), []):
                            if f0 <= (y or 0) <= l0 and 'JAM-T' in vid:
                                why = 'measure ' + vid
                    row = [m, folder, s, p, '|'.join(k), y, a, b, why]
                    diff.append(row)
                    if not why:
                        unexp.append(row)
hdr = ['model', 'folder', 'scenario', 'parameter', 'key', 'year', 'baseline', 'job', 'explained_by']
J.write_csv(J.JOB / 'compile_diff.csv', hdr, diff)
J.write_csv(J.JOB / 'compile_diff_unexplained.csv', hdr, unexp)
J.write_csv(J.JOB / 'history_identity.csv', ['model', 'scenario', 'parameter', 'key', 'year', 'state', 'before', 'after',
                                             'BAU'], hist)
J.write_csv(J.JOB / 'lts_ndc_check.csv', ['model', 'parameter', 'key', 'year', 'NDC', 'LTS'], ltsck)
print(len(diff), 'differences,', len(unexp), 'unexplained;', Counter(r[-1].split(';')[0] for r in diff))
print('history: changed', sum(h[5] == 'changed to BAU' for h in hist), 'still differs', sum(h[5] == 'still differs' for h in hist))
print('LTS vs NDC through 2035 differing keys:', len(ltsck))
for r in unexp[:15]:
    print(r)
