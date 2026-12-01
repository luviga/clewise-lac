# PROGRESS LAC_RULES_FIX 20261130T070102Z

Full clone, branch job/rules-fix from origin/main (tree fe96f6a18be53df5af1f2eb693b26987d6e702c2, matches the brief).
Scripts in scripts/ (machine.json excluded from git); reference copies of earlier job scripts in scripts/energy,
scripts/sectors_dr, scripts/sectors_ecu, scripts/sectors_jam.

| Step | State | Note |
|---|---|---|
| Setup | done | clone, job folder, brief, scripts, machine.json excluded |
| 0 Tests and baseline | done | tests pass; 51 baseline data files; baseline suite (R5 only, cause in GAPS) |
| 1 Wording | done | process_words.csv, R11, 140 cells rewritten, models.csv descriptions |
| 2 Blend energy shares | done | fuel_heating_values.csv, basis column, lac_tables conversion, R9, Ecuador decrees |
| 3 LTS equals NDC through 2035 | done | Tech_Adoption, Efficiency, Electrical, Mode_Shift rows; 2035 milestone in three runners; Stage 3 rule; corrections after rounds 1 and 2 |
| 4 INTRANT | done | readings, mapping, LTS rows, published values |
| 5 Sector models | done | ECU_WASTE D4 (bound), JAM_WASTE D5, RD_IPPU and RD_WASTE D7 refit; 12 solves OPTIMAL |
| 6 Checks table and registers | done | gates/models_table.py, R5 union, registers |
| 7 REPORT line | done | |
| 8 Gates | done | 0 FAIL at b1 and final; compile diff 0 unexplained; history 0; LTS-NDC 88 keys (restriction types) |
| 9 Pull request | done | draft #28; commits 1 to 3 pushed, commit 4 with the job folder |
