# Running notes for GAPS (draft, merged into the GAPS file at the end)

- Rule E before the first published year: the path starts at the last history year (2024) with the BAU value and
  runs straight to the first published value (blends, storage, distributed capacity); Tech_Adoption keeps the
  runner's own start (y_ini share).
- Guatemala E10 from 2026: GUA-T014 states the E10 blend "iniciada en 2026" (p.27, p.46, p.106), so 2026 is a
  published year of the same value; 2025 lies on the line from 0 in 2024.
- Blend shares are applied as published (volume shares for Costa Rica and Guatemala, an energy share for Honduras)
  in the energy units of the models; the conversion of a volume share to an energy share (ethanol has about two
  thirds of the heating value of gasoline per litre) is not made: the model carries more biofuel energy than a
  volume share implies.
- Honduras HON-T024 (5 percent of transport final energy) applies one share to gasoline and diesel; the diesel
  rule scales the diesel supply DIST_DSL, so the biodiesel share applies to all diesel sold, not only transport.
- Biofuel cost: no biofuel supply technology was added to Guatemala and Honduras (their A1 structures hold no
  biofuel fuel or technology; a separate supply needs a new fuel, a new technology and a two-input end-use rule).
  The blend rule gives the biofuel a cost on the existing supply technology instead: variable cost of DIST_GSL
  (DIST_DSL) = (1 - b) x its cost + b x the OECD-FAO world price of the biofuel.
- Costa Rica fossil emission factors scaled for the blend: CO2 and CO2e labels of the end-use technologies that
  take blended gasoline or diesel (emissions sit on end use: CO2e_TRN on T4GSL_*, CO2e_DE on T5GSLIND); CH4, N2O
  and black carbon are left unscaled.
- Ecuador and Jamaica blend numbers move to blend_shares.csv as ASSUMPTIONs (no technology list, no model effect);
  they are in every scenario so the table's history is identical.
- Honduras long-term: SEN ENME 2023 (15 percent electric fleet in 2050) loaded under rule E part 3; the document
  calls itself a proposal under socialisation but is published by the energy secretariat as the official version.
- Dominican INTRANT plan (2050 proposed targets) meets both tests of step 1 but is not loaded (step 2 covers the
  Tech_Adoption of Costa Rica and Honduras only); Decision for Luis.
- Discount rates: Dominican Republic 0.12 to 0.081 (MEPyD 2022, official); Jamaica recomputed as the mean of the
  five (0.09482) although decision (e) quoted 0.10262 (the mean rule is the decision; Decision for Luis).
- Costa Rica distributed solar: CR-T042 and CR-T043 load on PP_SPV_DG ("Solar distributed", to E3_ELE);
  PWRSPVDTR ("Photovoltaic in Distribution") keeps its BAU path. Stage 3 treated PP_SPV_DG as an orphan (activity
  capped at 0 from 2025); a Stage 3 rule now keeps plants with a capacity target out of the orphan rule in the
  scenarios that carry the target, so the capacity can run.
- Storage technologies STOELE of Honduras and Jamaica are battery proxies (E1ELE to E2ELE, capacity factor 0.13,
  Jamaica input 1.15) named "Secondary - Battery Storage" / "Secondary - Storage"; no OSeMOSYS storage set is used.
  Costa Rica gets the same kind of technology (ATB 2024 2-hour battery). Jamaica's BAU minimum investments of
  STOELE after 2024 (0.5 GW in 2030-2037) would exceed JAM-T120; the policy rows set them to 0 from 2025.
- History-equal-to-BAU rows removed (Costa Rica 36, Guatemala 54, Honduras 20): values of an earlier compile that
  overrode Tech_Adoption and distance rules.
- JAM_TRANSPORT: policy-only activity ratio rows (TRANE6NOMOT) set to 0 in history by a runner rule.
- Costa Rica writer: default blocks skipped for parameters with data (TotalAnnualMinCapacity was written twice).
- Ecuador emission factors: rounding to 4 digits erased CH4 and N2O factors; 12 digits now; BAU factors change.
- Build rate limits: a group limit is written on every technology of the group (OSeMOSYS has no group investment
  constraint), so a group of several plants can exceed the record in sum.
- Caps: computed from the tracked LAC_ALIGN results (NDC 2035, BAU 2050) with r of scenario_values.csv in the
  stage3 build, not from the tracked EMISSION_CAPS.csv (which holds Honduras r 0.37).
- Stage 1 and Stage 2 controller regenerated (stage1_share_analyzer_v16.py, stage2_apply_v2.py; no solve) from the
  tracked Stage 0 outputs: on clean main they reproduce the tracked controller exactly (every sheet, max difference
  0); with rule E part 6 in renewable_targets.py the controller changes only for Ecuador NDC and LTS (0.89 from 2032)
  and Jamaica NDC (0.63 held after 2035). Without this, R10 fails for Ecuador LTS after 2035 and Jamaica NDC goes
  beyond its published share. LAC_RUN recomputes Stages 0 to 2 after new Stage 0 solves.
- Costa Rica runner adds the residual capacity of an electric class to its activity lower limit (Block 7), so the
  compiled share is above the sheet share by residual / group (taxis 2035: 0.2021 against 0.2); R9 uses the suite's
  target tolerance (0.005, x2_tolerance).
- History cases of #19 (step 6.2) all need a structural choice rather than a record value (class splits, history
  cap rows over 30 years, yearly capacity factors where the record gives one year): Known-limitation candidates.
