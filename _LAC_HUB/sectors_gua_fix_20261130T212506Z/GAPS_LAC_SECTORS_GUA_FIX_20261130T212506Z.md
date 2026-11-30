# GAPS LAC_SECTORS_GUA_FIX 20261130T212506Z

Judgement calls, limitations and incidents of this job (new commits on pull request #25). Where the brief left a
choice, the option that changes least was taken.

## 1. Judgement calls

1. **Source of the model's own values.** The NDC values before any factor were taken from the copies the original job
   kept in its temporary folder right after its steps 2 to 4 (`pre_scaling/<model>.xlsx` for GUA_IPPU and GUA_WASTE,
   `afolu_pre_scaling/<scenario>/data_land.txt` for GUA_AFOLU). They equal the `before` column of
   `scaling_cells_head.csv` in all 2,510 cells, and the original scaling scripts rerun with factor 1 give the same value
   in every cell, so no disagreement had to be resolved. These two folders were kept when the temporary folder was
   emptied of old runs.
2. **15 significant digits in GUA_AFOLU.** The data files print the workbook values with 15 significant digits. Restored
   NDC cells take that value; 332 NDC cells that were never scaled differ from it only beyond the 15th digit and were
   left as they are in the workbook.
3. **LTS after 2035 with factor 1.** GUA_IPPU and GUA_WASTE: BAU plus the model NDC difference from BAU continued on its
   2030 to 2035 straight line, rounded to the runners' 4 decimals, no value below 0 (none fell below). GUA_AFOLU: straight
   line from the NDC 2035 value to the 2050 value of the model's own long-term case, rounded to 6 decimals as the
   original job wrote it. Gross deforestation runs from the measure value 0.020833 Mha in 2035 to the long-term case's
   own 2050 value before step 3.
4. **Groups that move together under rule N2** (`lts_ndc_groups.csv`). GUA_IPPU: each HFC demand with the lower and
   upper activity limit of the technology that supplies it. GUA_WASTE: solid waste generation with the lower limits of
   its 16 routes (a flow and the flows it feeds); domestic wastewater, collected and not collected, with their limits
   (shares of one whole); industrial wastewater with its limits. GUA_AFOLU: the lower and upper limit of each
   technology. Gross deforestation is a transition limit; the land areas follow from it inside the model, so no other
   row was moved with it.
5. **"Closer to BAU" read cell by cell and year by year:** an LTS cell moves when the distance of its value from BAU is
   smaller than the distance of the NDC value from BAU (exact ties stay). Within a group, one such cell moves the whole
   group in that year.
6. **Every CO2e label.** The labels whose name holds "co2e" (any case) are one per model: CO2e_IPPU, CO2e_WASTE, co2e.
   GUA_WASTE's gas labels (CH4_WASTE, CO2_WASTE, N2O_WASTE) are not CO2e and were not checked under rule N2.
7. **Head gate counts.** The head's suite counts in `gate_counts.csv` are the final counts of the original job, whose
   last suite run was on the content that became the head; the suite was not rerun on the head copy, which holds only
   compiled tables and workbooks.
8. **Comparison table entries.** NDC 3.0 prints no value id for the 0.0 cuts of agriculture and waste in Cuadro 2;
   their rows are named "Cuadro 2 agriculture" and "Cuadro 2 waste". GUA-T064 and GUA-T065 have rows with no model value
   (one label for both sectors) and a combined row with the model value. GUA-T056 is compared with the three sector
   models only; the energy models are outside this job. The strategy's economy-wide projection (203 Mt in 2050, 83 Mt
   with the strategy, p.58) was read from the downloaded copy of the original job for this table.
9. **Register text.** The regenerated register keeps the columns of the original and describes each measure in words
   with no factor and no process words; its 120 rows cover every input that differs between BAU and NDC or LTS.
10. **Tests run without -I.** In Python 3.12, `-I` also drops the script folder from the import path, so the three
    root test files cannot import their root modules that way; they were run as `python test_*.py` from the clone root
    (35, 5 and 4 tests pass). This job's own scripts run with `-I`.
11. **Reuse of the original scripts.** The scripts of the original job are imported unchanged from its folder through
    `scripts/fix_env.py` (this job's `machine.py` copy gives this job's folder and tables); new or changed logic is in
    new files named `fix_*.py`. `fix_wording.py` is `gua_wording.py` with this job's table list.
12. **Search for readers of the scaling table.** The sparse clone holds only some folders, so the 1,081 Python, YAML,
    Markdown and CSV files outside `_LAC_HUB/` other than the CSV model data of the five other countries were fetched
    and searched on the branch (0 matches); the GitHub code search of the repository finds the name only under
    `_LAC_HUB/`. The 4,683 CSV model data files of the other countries were not fetched (about 1 GB).

## 2. Known-limitation candidates

- `inputs/scenarios/sector_scaling_dr.csv`, `sector_scaling_ecu.csv`, `sector_scaling_jam.csv`: still hold factors
  other than 1 for the Dominican Republic, Ecuador and Jamaica sector models; rule N1 may apply to them as well.
- `Guatemala/GUA_AFOLU`: the check suite still cannot read this model's layout; it was checked by this job's own
  script (`gua_afolu_checks.csv`).
- `Guatemala/GUA_IPPU/GUAOutput.csv`, `GUAInput.csv` and the GUA_WASTE ones: not regenerated (the B2 results creators
  need a file that is not in the repository), as in the original job.
- `config/gates/models.csv`: still lists BAU|NDP|NDPhigh|NDPlow for GUA_IPPU and GUA_WASTE (the suite ran on a scratch
  root with BAU|NDC|LTS), as in the original job.
- `Guatemala/GUA_AFOLU/1_csv_generation.py`: writes data file blocks in set order; the BAU data file was restored to the
  tracked version after each compile (same lines).
- Rule N2 checks emissions only: in GUA_IPPU 2050 and GUA_AFOLU after 2035, LTS inputs that go further than NDC stay,
  so LTS differs from NDC there while emitting less.

## 3. Unchecked

- The NDC 3.0 sector BAU against the model BAU (IPPU 4,404.3 kt against 6.218 Mt; land use 32,198.1 kt against the
  AFOLU label) is reported in the comparison table, not reconciled.
- Results point of the suite (X1 to X3): no results summary for sector models.
- r1_unchecked 495 for GUA_WASTE in the suite run (value register rows whose compiler converts units), not a FAIL, as
  at the head.

## 4. Incidents

- Excel lock: held by another job at the first workbook write; the script waited and took it when it was free. No stale
  lock was met.
- Disk: 141 GB free or more on C: throughout; solver outputs were deleted after reading.
- The first wording scan design would have flagged the word "rule" in two register source texts; they were reworded
  before the scan and the suite rerun.
- The first output of the test files was lost when old runs were deleted from the temporary folder; the tests were
  rerun at the end (logs `fix_test_*.log` in the temporary folder).
- No restart of the brief happened.
