# GAPS LAC_RULES_FIX (stamp 20261130T070102Z)

## Judgement calls and their reasons

- **Hygiene.** The copy of the brief in the job folder holds the brief as written (its machine paths and its rule on
  attribution lines). `PIPELINE_WORKFLOW.md` and `stage3_apply.py` hold em dashes in lines written before this job; the
  lines this job added hold none.

### Setup and checks

- **Start check.** The tree of `origin/main` equals the tree the brief names. The SHA-256 of PLANMICC printed in the
  brief has two characters swapped (`...be7f97a2...`); the archived file and every register give `...b75f97a2...`, so
  the archived file was used.
- **Models table builder.** `py -I -m gates.models_table` cannot find the package (isolated mode leaves the working
  folder off the import path, as for the suite itself). The builder runs as `py -I gates/models_table.py` from the
  root, or `py -m gates.models_table`; the docstring and PIPELINE_WORKFLOW.md say so. The tracked table keeps LF line
  endings, as on main.
- **R11 scope.** The check reads every tracked CSV under `inputs/` and `config/`, as the brief states, so the
  description columns of the configuration tables are read too; their flagged descriptions were rewritten. The term
  list adds to the brief's terms: agents, briefs, review, reviewer, commit, registers, `decision (`, earlier compile,
  as on main, could not be found, cell, CSV, script, SHA-256. The Dominican record's "new agents" (generating
  companies) became "new market participants".
- **Order-only files.** The compiles rewrite some tracked `B1_Output_Params` tables in a row order that changes between
  runs (13 files already on the baseline compile of main). Files whose sorted content equals main were restored to
  main before commit 3.
- **Scope.** The blend conversion is in `lac_tables.py` (the one blend rule the runners call) and the LTS rule of the
  controller in `stage3_apply.py` (the one place Stage 3 reads the controller). Both files sit at the root, outside the
  write scope of the brief; no other place reaches these values (Decisions for Luis, item 5).

### Wording (D6)

- 140 cells rewritten (`wording_cells.csv`). Each sentence now states the value, unit and coverage, the reason and a
  public check; process words, history words, file names and failed searches are gone. Where a sentence leaned on an
  owner ruling (stage controller, Ecuador agriculture), it now states the reason the ruling rested on.
- The Jamaica blend sentences name a ramp to E10 and B5 without a source: no technology of the Jamaica models takes a
  blend share, so the values reach no model input.

### Blend energy shares (D3)

- **Gasoline heating value.** AFDC prints 112,114 to 116,090 Btu per US gallon for Gasoline/E10. The upper end is
  gasoline with no ethanol (0.9 x 116,090 + 0.1 x 76,330 = 112,114, the lower end), so 116,090 is Hf. E10 by volume is
  6.81 percent of the energy.
- **Line before conversion.** Published shares are interpolated by volume between published years and each year is
  converted; a straight line in volume is a slightly curved line in energy.
- **Heating values moved.** The price rule now computes 21.2745 and 33.3207 MJ per litre from the printed Btu values
  instead of the rounded 21.27 and 33.32: biofuel prices per GJ move by about 0.02 percent (step 2 in the compile diff).
- **Ecuador instruments.** Decree 675 of 2015 (Registro Oficial 512, text read in the Derecho Ecuador reproduction)
  sets ECOPAIS gasoline at up to 10 percent anhydrous bioethanol, the rest naphtha, without naming the basis. Decree
  1303 of 2012 is cited through the IEA policies database (a 5 percent biodiesel mandate); its full text sits behind an
  account wall (`manual_downloads.csv`). Both are read as volume shares. The model path is kept.

### LTS equals NDC through 2035 (D1)

- **Exact 2035 knots.** The NDC share of 2035 of each class was taken from the runner itself (`scripts/ta_dump.py`: the
  unchanged runner with one line that writes its class shares), so the LTS 2035 knot is the NDC value to the last digit
  and the compiled LTS equals NDC through 2035 in every activity limit.
- **Restriction types.** A row carries one restriction type for every year. LTS takes the NDC type, except where the
  runner cannot compile it: the Costa Rica runner stops when a Min/Max class has a falling share ("Decreasing MaxCap
  Unresolved"), so TRNSUVDSL and TRNTAXDSL keep their LTS Min, and Guatemala TRAUTFlex_Fuel keeps its Min/Max (its
  capacity comes only from the maximum the row writes; through 2035 that maximum is the NDC share 0, as in NDC). The
  INTRANT classes are Min/Max (D2). The 88 keys of `lts_ndc_check.csv` are the maximum capacities this leaves different
  before 2036.
- **Class group fill.** After the write only the Costa Rica sedan and SUV groups have minimum shares above 1 (1.010 and
  1.048 in 2050), as on main: the published 0.95 electric share (CR-T086) plus the model's own diesel and LPG
  minimums. Scaling those minimums down makes Min/Max shares fall, which the runner cannot compile; they were left as
  on main (`group_check.csv`). Other groups above 1 in history years or by 1e-4 are on main as well.
- **Mode shift.** The LTS logistic mode-shift rows of CR, GUA and HON (L and C larger than NDC) take the NDC parameters
  in every year: the logistic rule has no straight-line form after 2035.
- **Guatemala hybrids.** The LTS-only zero-share Tech_Adoption rows of TRAUTHG and TRAUTPHG were removed (NDC has none);
  the LTS lower limit rows keep the compiled values through 2035 and run on a line to 0.22 PJ in 2050 (the runner's
  Interpolate rule on intact years); the upper limit rows hold the no-limit value through 2035 and run on a line to
  their 2050 value, so they stay open until close to 2050.
- **Ecuador and Jamaica energy.** Their LTS road transport demands differed from NDC in 2026 to 2035 (Efficiency rows);
  these were outside the 637 rows of #22 and follow D1 like the Tech_Adoption rows.
- **Stage 3.** The controller rows of LTS and NDC rest on separate Stage 0 solves and differed before 2036 in every
  energy model; Stage 3 now writes the NDC controller values for LTS up to `lts_equals_ndc_until`.

### INTRANT (D2)

- **Private cars.** The plan's 70 percent of the private fleet is applied to automobiles and jeeps; official fleets
  (100 percent, about 10 percent of automobiles) are not added, so the national share is the conservative 0.70 (0.73
  with official fleets). Motorcycles: 35 percent of the private fleet (official fleets not added).
- **Light freight.** The plan's 50 percent is the share of the fleets of private companies (37 percent of trucks); it
  is applied to the whole light freight class.
- **Buses.** Public transport buses are the buses and minibuses or microbuses of the plan (p.59); tourism buses and
  taxis have no target in the plan and follow D1. A fully electric bus fleet leaves no room for the fossil bus classes,
  which fall to 0 in 2050.
- **Motorcycles 2040.** The line from 0.20 (2035) to 0.35 (2050) lies below the NDC path (0.30 from 2040) in 2036 to
  2044; LTS takes the NDC share in 2040, so it is never below NDC (R10).

### Sector models

- **W_trend.** PLANMICC prints no 2050 value of the trend scenario for waste; Figura 35 plots it. The figure is a vector
  drawing, so the line was read at the x of 2050 and converted three ways (axis spacing, the 7.200 label of 2070, the
  3,650 target of Fase III); the median, 5,825.7 Gg CO2e, was used.
- **Ecuador waste factor.** The factor of main (8.4892) is already the physical bound; the lower D4 target asks for more
  reduction, so the factor stays and no ECU_WASTE input changes.
- **Dominican HFC.** The measure sits in three rows per refrigerant: the demand and the activity lower and upper limits
  of the equipment. All three take 0.95 x BAU in 2030 (the first attempt changed the demand only and left NDC
  infeasible).
- **Dominican waste routes.** With the recycled share exact, the scaled route shares are kept and every flow is rebuilt
  from its parent; shares are kept in [0, 1] (at factor 1.0020 the scaled collected and landfill shares reached 1.0002
  and 1.0021).
- **Sector values in the documents.** The solved sector figures (cuts, Ecuador waste) are quoted because the brief asks
  for them in REPORT and "For the Discussion"; no energy result is quoted (the energy chain was not solved).

### Honduras r (D9)

- P2 at final finds no row with r = 0.40 after the changes; r stays 0.40.

## For the Discussion

| Model | Figure | Published | Solved | Gap | What stops it |
|---|---|---|---|---|---|
| RD_IPPU | DR-SF-IPPU, NDC cut of CO2e_IPPU against BAU, 2030 | 191.71 kt CO2e | 149.50 kt CO2e | -22.0 percent | With HFC imports exactly 5 percent below BAU (DR-SM-01), no other NDC measure of the model moves CO2e_IPPU; the cut is the same at factors 1.0 and 1.2 |
| ECU_WASTE | ECU-P127 under D4, LTS CO2e_WASTE 2050 = model BAU 2050 x 2,785 / 5,825.7 | 6.948 Mt CO2e | 11.830 Mt CO2e | +70.3 percent | The scaling factor sits at the physical bound (8.4892, domestic wastewater demand at 0); the landfill gas demand is not tied to the waste generated |

## Known-limitation candidates

- `CostaRica/CR_ENERGY` runner: a Min/Max class cannot have a falling share (the run stops); LTS diesel SUVs and taxis
  keep a minimum-only restriction.
- Every B1 runner with Tech_Adoption: one restriction type per row for all years, so a class cannot be a minimum
  before 2036 and exact after it (88 maximum-capacity keys, REPORT).
- `CostaRica/CR_ENERGY`, `Guatemala/GUA_ENERGY`, `Honduras/HON_ENERGY` Mode_Shift: logistic rows have no straight-line
  form after 2035; LTS takes the NDC parameters.
- `CostaRica/CR_ENERGY` Tech_Adoption LTS 2050: the sedan and SUV groups hold minimum shares above 1 (published 0.95
  electric plus fossil minimums).
- `inputs/scenarios/blend_shares.csv` Ecuador: ECOPAIS gasoline has been sold since 2010 at about 5 percent ethanol
  (considerations of Decree 675), while the model path is 0 through 2023.
- `inputs/scenarios/blend_shares.csv` Costa Rica LTS 0.40 ethanol in 2050: the NDC pace of volume shares (D3 converts
  it to 0.305 of the energy).
- `Ecuador/ECU_WASTE`: the landfill gas demand is not tied to the waste generated, which also bounds the LTS factor.
- `DominicanRepublic/RD_IPPU`: the NDC carries one measure that moves CO2e_IPPU.
- `Jamaica/JAM_WASTE` LTS upper bounds of AERO_PTAR_RU: the line from 0 (2035) to 0.0097 (2050) replaces a step of
  0.0097 in 2036.

## Left unchecked

- Nothing of the energy chain was solved: whether the LTS scenarios with the new paths solve is known only from the
  checks (0 FAIL, P2 included).
- The full text of Decree 1303 (Ecuador biodiesel) was not read (`manual_downloads.csv`).
- The INTRANT plan's projected fleet counts were not compared with the model's fleet.
- The jobs running beside this one (Costa Rica, Guatemala, Honduras sector models) are not on main; R11 and the models
  table will read their tables after their merge (run `py -I gates/models_table.py` then).

## Manual downloads

- `manual_downloads.csv`: the full text of Ecuador Decree 1303 (no value waits for it).

## Incidents

- Bash heredocs in this harness halved backslashes and broke on apostrophes; long scripts and documents were written
  with the editor instead.
- Compile round 1 stopped in the Costa Rica runner ("Decreasing MaxCap Unresolved") for the restriction reason above;
  the rows were corrected and Costa Rica recompiled. The suite run after round 2 flagged R10 (Dominican motorcycles)
  and B8 (Guatemala flex-fuel cars); both rows were corrected and recompiled (round 3).
- The Excel lock folder was created for every workbook save and removed after; it was never found held by another
  job, and no stale lock was met.
- Free disk on C: stayed above 140 GB.
- The temporary folder of the job holds the scratch worktree of main, the compile copies and the check results; it is left for Luis
  to delete (the scratch worktree with `git worktree remove`).
