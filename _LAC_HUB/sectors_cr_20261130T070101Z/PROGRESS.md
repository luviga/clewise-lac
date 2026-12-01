# PROGRESS LAC_SECTORS_CR (stamp 20261130T070101Z)

Clone of the repository on branch `job/sectors-cr` from `origin/main` (tree fe96f6a1, as the brief names it); a
base snapshot of the three model folders and a temporary folder outside the clone; their paths and the interpreter
are in `scripts/machine.json` (untracked; keys anaconda, glpsol, job_tmp, excel_lock, base_snapshot).

## Finished steps

- Setup.
- Step 0: tests pass (35, 5, 4); base runs (runs/base); sector_baseline.csv, emissions_baseline.csv, gate_counts.csv;
  base suite equals the #20 counts.
- Step 1: sources.csv, third_readings.csv, sector_targets.csv.
- Step 2: compilers and runners patched; folders renamed; workbooks restructured; history rule in the runners.
- Step 3: EmissionsPenalty none; no hydrogen; AFOLU history: no BAU change (no source), rule 5 only.
- Step 4: IPPU 198 cells (case A); WASTE and AFOLU none.
- Step 5: all NDC factors 1 (IPPU met; WASTE and AFOLU unreachable at their bound). Clinker measure loaded (IPPU).
- Step 6: rule 4a as a line on the difference from NDC (scripts/cr_scale2.py lts). IPPU f50 = 3.633859 (met,
  work/secant_CR_IPPU_lts_2050.csv); WASTE f50 = 1 (bound; unreachable); AFOLU f50 = 1 (LTS below the plan level:
  met as a maximum). All three workbooks written.

- Step 7: scenario_difference_register.csv (587 rows, CR models only).
- Step 8: compile_diff_unexplained, history_identity_check, lts_ndc_check, names_left empty; all nine solves OPTIMAL;
  suite at b1 0 FAIL (gates_final); wording scan 0 hits; tests pass.
- Step 9: commit 1 (models) pushed; draft pull request #26 opened; commit 2 (factors and this folder).

All steps finished.
