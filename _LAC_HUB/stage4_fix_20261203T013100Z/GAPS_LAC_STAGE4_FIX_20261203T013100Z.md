# GAPS LAC_STAGE4_FIX 20261203T013100Z

## Judgement calls

1. **A `computed_set` column beside `selection`.** The brief asks for a column `selection` (`pattern` or `computed`). A computed row also has to name its computation, so `config/scenarios/opt_limit_classes.csv` gains a second column `computed_set` (`zero_in_compiled_base`, `capital_cost_at_or_below_placeholder`, `output_fuel_has_demand`, `build_rate_table`). The row's `basis` names the table and parameter it reads. `stage4_apply.py` maps each name to one function; no technology name enters the code.
2. **Order of the new rows.** They sit after R03b and before R04, in this order: OPT6b (JAM_TRANSPORT, all keys kept), OPT2 (TotalAnnualMaxCapacity), OPT6a (class and mode technologies), OPT3 (no sourced cost), OPT7 (TotalAnnualMaxCapacityInvestment). First match still decides. A row with parameter `all` takes its technologies away from every later computed row, so each technology has one rule for its keys.
3. **Rule 2 before rule 3 on TotalAnnualMaxCapacity.** Four plants are both held at zero in the compiled BAU and without a sourced cost: CR PWRSUG and PP_WNDOFS, ECU PPGEO and PPPVDS. They get maximum capacity 0 by rule 2 and keep every other key of BAU by rule 3. This is the reading that changes least: both rules close the plant.
4. **Rule 7 and the kept technologies.** Rule 7 writes build limits only on power plants that no earlier `all` row has taken. CR PWRSUG and PP_WNDOFS, and ECU PPGEO and PPPVDS, therefore get no build limit; they are closed by rules 2 and 3. Rule 2 plants that are not kept by rule 3 (RD PPCCFOIDSL, PPCCTNGSDSL; HON PPBGS, PPCOA, PPNGS, PPNUC; and the plants already at 0) do get a build limit row where their group holds one. It has no effect at capacity 0.
5. **Rule 3 beyond the expected set.** The rule finds 15 technologies, against 10 expected at least. The five extra are CR PP_WNDOFS and PWRSUG (no capital cost), ECU PPGEO (capital cost 1.0), and ECU PPWNDOFF and PPWNDONS (no cost, no limit key, no output; 0 keys kept). All five are closed anyway, so they need no change.
6. **R13 "vehicle type".** R13 reads any technology outside group `power_plant_prefix` that has a released key as a vehicle type. In the energy-chain models only transport technologies have released keys outside the power plants (rule R09).
7. **Step 1 gate on DIST_GSL in NDC and LTS.** The B1 runner scales DIST_GSL by the ethanol blend and writes the result with 4 decimals. So the ratio of new to old (for example 0.0648 / 0.0589 in 2026) differs from 0.0695568 / 0.0631568 in the fourth decimal. The gate passes a year when one unrounded blend factor gives both the old and the new value after that rounding. That holds in all 26 cells from 2025 to 2050 of each scenario and file. The ratio is exact in 2018 to 2024.
8. **Dry hydro "no-limit stays".** A hydro limit at or above the no-limit value of its parameter is left as it is. In practice only upper limits reach that value.
9. **Three case rows for one case.** `config/scenarios/stage4_cases.csv` holds the dry hydro case as three rows with the same `case` value. Every reader of the table (`stage4_apply.py`, the job scripts, `gates/run.py`) takes the distinct case names in order.
10. **IPCC table.** The copy of the 2006 IPCC Guidelines, Volume 2, Chapter 2 in `LAC_sources_archive` was reused rather than downloaded again. It has the same SHA-256 as the copy of an earlier job. Table 2.2 confirms the order fuel oil 77,400, gasoline 69,300, LPG 63,100 kg CO2 per TJ.
11. **Fossil groups by fuel.** The CEPAL series split fossil capacity by machine type (steam, diesel engines, gas turbines, coal) only up to 2012, and give "Termica" alone after that. The model's plants are split by fuel (PPDSL, PPFOI, PPNGS, PPCOA). The groups therefore follow the Dominican rows, by fuel:
    - oil engines and turbines (diesel and gas turbine columns added), coal, natural gas;
    - Costa Rica has oil plants only;
    - Honduras' single fossil row of #30 becomes three rows: oil 322.9 MW (2004), coal 60.0 MW (2016), and natural gas with no record;
    - Jamaica's oil plants come as two fuels in the source (automotive diesel oil, heavy fuel oil), so it has two oil rows.
12. **Group membership of plant variants.** Plant types with storage, or a second variant of the same source, go to the group of their energy source:
    - HON PPPVT2, PPPVTS and PPPVDS to solar, and PPWNDS to wind;
    - GUA PPPVT2, PPPVTS and PPPVDS to solar;
    - ECU PPWNDONS, PPWNDOFF and PPWNDD to wind;
    - JAM PPPVTS, PPPVDS, PPWNDONS and PPWNDOFF to their sources.
    Several of these are closed by rule 2, so their row has no effect.
13. **Guatemala, 2023 against 2024 edition.** For 2016 to 2023 the 2024 CEPAL edition prints Guatemala on an effective-capacity basis (its 2023 values equal the "capacidad efectiva" column of the 2023 edition). The rows use the 2023 edition (installed) for those years, so that the window has one basis.
14. **Ecuador on effective capacity.** ARCONEL publishes nominal and effective capacity; the effective series is the one complete from 2000 to 2024, so all Ecuador rows use it (hydro 2016: effective +2,016.66 MW, nominal +2,038.75 MW).
15. **Ecuador oil.** Oil turbines are split from gas turbines only up to 2006. The row takes the rise of the multiannual "No Renovable Termica" series in 2006 (+243.05 MW); the natural gas turbines fell that year (151.37 to 130.00 MW), so the rise is oil. The per-edition tables by unit type give +338.06 MW for the same year. Both are ARCONEL; the multiannual series is the revised one.
16. **Guatemala coal and Jamaica years.**
    - Guatemala coal is not given apart in 2013 and 2014, so its row reads the 2015 plant-additions chart (Jaguar Energy 300 MW).
    - Jamaica has no national table by technology and year, so its renewable rows read plant lists with in-service years (2018 IRP Figure 63).
    - The year of the 65.5 MW heavy fuel oil addition (2012) is derived from its 20-year contract ending in 2032.
17. **Headroom check.** A plant with no output (no OutputActivityRatio above 0) is skipped: ECU PPWNDONS and PPWNDOFF. A plant that no build limit or capacity limit bounds counts as unbounded, and a year with an unbounded plant cannot show a gap; this applies to Guatemala PPNGS (natural gas, no record). The table therefore also carries the shortfall of the bounded plants alone; it is 0 in every country and year as well.
18. **Pace table, first year.** The rows of 2025 measure the step from the last history year to the first Stage 3 pin year, and the capacity needed uses the capacity factor the file holds. Large 2025 steps (for example the Dominican oil group, +2.76 GW) reflect that step and the low capacity factors of the oil plants in the model, not a build programme.
19. **Ember fallback not used.** Every group of the six countries is read from a national statistic or the CEPAL series, so no row uses the Ember file. The file stays the source of the dry hydro factors.
20. **Dominican rows.** One error was found and corrected. PPPVTHYD is a solar plant (output E7ELE, capital cost 939 to 1,020) that is open in OPT and was in no group. It now belongs to the Dominican solar group. The other Dominican rows stay as they were.

## Known-limitation candidates

- **DIST_FLEXFUEL in Guatemala** (A-Xtra_Emissions.xlsx, sheet GHGs, row 5): 0.0631568, the value of LPG, with no origin in the sheet. Flex fuel vehicles use it in these scenarios and years (`flexfuel_years.csv`):
  - BAU: TRAUTFlex_Fuel and TRMOTFlex_Fuel are held at capacity 0; their activity upper limit is above 0 from 2018 to 2050.
  - NDC: TRMOTFlex_Fuel has a lower limit and maximum capacity above 0 from 2026 to 2050.
  - LTS: TRMOTFlex_Fuel from 2026 to 2050 and TRAUTFlex_Fuel from 2036 to 2050.
- **ECU PPWNDOFF and PPWNDONS** are stubs. They have no OutputActivityRatio, no cost and no limit key, and their OperationalLife (31.536) equals their CapacityToActivityUnit. They produce nothing, so they do no harm, but they read like a data error.
- **Small solar records.** Costa Rica's solar record is 10.1 MW (2024): the CEPAL and ICE series leave out distributed solar, and PP_SPV_DG is in the group. Ecuador's solar record is 22.5 MW (2014). Under rule 7, OPT can add capacity only at these paces; `pace_against_pathways.csv` shows that NDC and LTS need far more.
- **Guatemala natural gas** (PPNGS) has no addition on record and so no build limit in OPT. The other no-record groups are closed in OPT (rule 2) or are small (DR biogas, JAM biogas and geothermal).
- **Committed builds above the record.** In 12 technology-years the committed build of BAU is above the record, so it becomes the limit: GUA PPGEO, PPPVD, PPPVT, PPPVTS, PPWNDON; JAM PPHROR, PPPVT (`opt_build_limits.csv`, guard).
- **2025 steps in the pace table.** In several groups the step from 2024 to 2025 needs more than the record (CR, DR, GUA, JAM oil; ECU biogas, biomass and natural gas). The base pins may hold a jump at the first projection year.

## Left unchecked

- R13 was not run on the #30 OPT files. The two new tests show that it fails on a plant with a placeholder cost and an open limit, and passes on a vehicle type without cost that keeps its BAU limits. On the new files it finds nothing.
- Ecuador 2014 and 2017 unit-type tables are image-only PDFs, so fossil additions by unit type in those years were not read. The multiannual series covers them.
- Turbogas in Ecuador is split by fuel only up to 2006. A later natural gas addition (Machala expansions) cannot be read; the natural gas record is 145.75 MW (2002).
- The type of the Costa Rica thermal rise of 140 MW in 2024 is not stated in any source found. The oil record is 240.8 MW (2008), so it does not change the row.
- The ministry Balance Energetico of Ecuador could not be checked (domain does not resolve).

## Files Luis must download

- OLADE SIELAC needs a login. Export installed capacity by source for Ecuador and Jamaica, 2000-2024, from https://sielac.olade.org (a cross-check of the ECU and JAM rows).
- JPS Annual Report 2019 (jamstockex.com answered 403 to scripts): https://www.jamstockex.com/wp-content/uploads/2020/05/JPS-ANNUAL-REPORT-2019.pdf (Jamaica fossil capacity by unit).

## Incidents

- A research agent ran `rm -f` on one file inside the `downloads\builds` folder of the job's temporary folder: `hdr_tmp.txt`, an HTTP header file its own curl command had written seconds before. This breaks the rule that nothing under `downloads` is deleted. No other file was touched, and no downloaded document was lost.
- `downloads\builds\JAM_UNdata_EDATA_EC_Jamaica.zip` is a 3,769-byte HTML 404 page saved by mistake. It stays, because nothing under `downloads` may be deleted, and no row or source reads it.
- Sites that refused scripts or did not answer:
  - mem.gob.gt answered 403;
  - sepse.go.cr and cnd.hn did not answer;
  - controlrecursosyenergia.gob.ec has a TLS name mismatch, so arconel.gob.ec, which holds the same files, was used;
  - recursosyenergia.gob.ec does not resolve;
  - rise.esmap.org answered 403 for one PIOJ survey;
  - the UNdata CSV handler answered 404, so the record-view pages were saved instead.
- The first suite run at `b1` gave 1 FAIL: R11 found the term "sheet" in the new OPT description of `config/scenarios/scenario_catalogue.csv`. The word was replaced and the rerun gives 0 FAIL.
