# GAPS LAC_AUTOMATION_SCOUT (stamp 20261205T214406Z)

## Judgement calls and their reasons

1. Starting commit. The job started from `origin/main` at the merge of pull request #30, one commit after the commit the brief names. Section 3 was checked by the hub at that earlier commit. The Stage 4 case table was read from `main` (`config/scenarios/stage4_cases.csv`), since #30 was merged before the job began.
2. Search S13. S13 returned 20,129 records and its tightened version S13b returned 2,211. Both were logged and skipped as the brief requires. The word TIMES in the title-and-abstract group matches ordinary text, which likely explains the count. P1 precedents came from the agency reports, the literature leads and the papers kept under other searches.
3. Screening method. Screening ran in two passes over the first 300 records of each search. A written rule kept 728 of 1,982 records: the title names the channel's topic and the abstract prints a quantity or reviews studies. A manual pass over titles and abstracts then kept 67 records with a figure usable at national scale. It dropped controller, device and single-site studies, which make up most of the rule-kept set (eco-driving controllers, robot arm path planning, solar cleaning prototypes). `screening_overrides.csv` records every manual decision.
4. Reference lists. The reference trails of the three most useful reviews per channel were followed for T1 (Wadud and others 2016, Taiebat and others 2018, the EIA 2017 study), T2 (the platooning review and the fleet platooning paper) and C1 (the cleaning robot review, whose references hold product pages and patents only). This added five documents. The trail was not followed for D1, D2, D3, C2 and P1: their evidence comes mainly from agency reports and the two humanoid preprints, which cite one another.
5. NREL O&M cost model (`LIT-R-WALKER2020`). It comes from the NREL site search of step A2, not from a reference list. It is kept because it supplies the O&M cost base that robotic cleaning would act on.
6. Evidence rows with a year the source does not print. The T2 fleet platooning savings, the T1 vehicle-level energy changes and the C2 system prices print no target year. Sizing places the T2 and T1 energy effects in 2050 as full adoption, and holds the C2 prices in every year. The ASSUMPTION sentences of `sizing.csv` say so.
7. Levels drawn from more than one source. Where one source prints a range and another a single value for the same lever (T1 passenger demand, T2 truck energy), the sizing rows carry low and high from the range and central from the single value. Each row names its own basis and source. Where two sources print values for the same year (D3 in 2030, D2 in 2035), both sets of rows are kept with their basis, without choosing between them (B2).
8. Denominator of the IEA data centre share. The IEA prints no total electricity for Central and South America. The growth in data centre electricity is set against the 1,817 TWh of Latin American and Caribbean generation in 2024 printed by OLACDE. That region includes Mexico, which the IEA region leaves out.
9. Humanoid robot shares in 2035. World electricity in 2035 is not printed in the documents read. The 2030 IEA projection quoted in the humanoid preprint, 33,600 TWh, serves as the denominator for 2035. This makes the 2035 share an upper value of each scenario.
10. Proposal ranges for change 1. The proposal names the published data centre points by year (2030 IEA, 2035 OLADE, 2050 OLACDE NET0) without labelling them low, central or high, because they come from three sources and three years.
11. Jamaica's lever split. Jamaica's electricity channels use JAM_ENERGY. Its transport channels (T1, T2, C2) use JAM_TRANSPORT, which holds the passenger and freight service demand and the vehicle technologies.
12. Ecuador's T1 lever. ECU_Energy has no passenger service demand. T1 is sized on road gasoline demand `E5TROGSL`. ECU_Energy has no vehicle technology, so it has no T2, C2 or car energy rows.
13. Vehicle cost groups. The C2 group means leave out hydrogen vehicles and technologies whose cost is zero in every year (`TRYTKFOI` in JAM_TRANSPORT).
14. Storage pattern. `BACKSTOP` in GUA_ENERGY matched the storage token and was left out of C1. GUA_ENERGY and RD_ENERGY hold no battery storage technology.
15. Country evidence kept in `evidence.csv`. The country documents print electric vehicle figures, which are outside the eight channels. Only the Ecuador data centre counts and investment target and the Costa Rica process automation target entered `evidence.csv`. The other figures support the step C2 answers in REPORT.
16. Agency documents not listed as sources. The OLACDE decision page (title only), the OLACDE Panorama executive summary (no channel content) and the UNDP world share chart were read and carry no value used. Three literature PDFs were read and gave no row: an illustrative AI growth paper whose figures are placeholders, a review with no regional numbers, and a forecast scorecard that only repeats United States figures. They stay in `downloads/`.
17. Value corrections after the page check. Six literature values did not match their cited page on the first check:
    - The platooning distance share is printed as a ratio (0.504 to 0.614) and now reads so.
    - The sensor package price row lost a low value of 500 that is not printed.
    - The EIA transit change is printed as a 35 percent decrease and now carries its sign in the unit.
    - Three rows had a page range or two pages and now cite both.
    One EIA row on light-duty vehicle miles (14 percent above the Reference case) was added from the same page. The corrections sit in `scripts/lit_to_staging.py`.

## ASSUMPTION of transfer (every sizing row)

- D3, IEA basis: the 2024 to 2030 growth of data centre electricity in Central and South America, spread over the six countries by their share of regional generation.
- D3, OLADE basis: the regional AI share of electricity, 1.6 percent in 2023 and 5 percent in 2035, applied to each country, with the 2023 share taken as already inside BAU.
- D3, OLACDE NET0 basis: the 10 percent regional data centre share of 2050 applied to each country from the same 2023 start.
- D2: world humanoid robot electricity in each source scenario, as a share of world electricity, applied to each country.
- T1: United States changes in light-duty vehicle-km (4 to 60 percent; 14 percent in the national model) applied to private passenger-km, and to road gasoline demand in Ecuador.
- T1 energy: vehicle-level energy changes of automated cars (minus 2 to minus 25 percent; plus 7 to plus 22 percent from highway speeds) applied to the gasoline car.
- T2: United States fleet-level platooning savings (1.7 to 5.7 percent; 4 percent cited by the national agency) applied to the heavy diesel truck.
- C2: vendor prices of automation systems (2016 to 2018) applied to the car group, spread over each model's base-year distance per car.

## Documents not fetched (for Luis to download by hand)

`sources_pending.csv` lists 21 items with every URL tried. Fourteen of them are documents a person can download from a browser or buy:

1. Brown and Dodder (2019), automated vehicles in the MARKAL model of the United States: PMC and Europe PMC show a challenge to scripts. This is the closest precedent to OSeMOSYS.
2. Tsugawa, Jeschke and Shladover (2016), review of truck platooning projects (IEEE, paid).
3. Dust impact on solar PV performance, Energy Reports 2024 (open access; publisher blocks scripts).
4. Progress and prospects of solar cleaning systems, Solar Compass 2025 (open access; publisher blocks scripts).
5. Scoping review of energy consumption in industrial robotics, MDPI Machines 2025 (open access; publisher blocks scripts). It may print energy per robot.
6. Shared automated vehicles and travel behaviour, MDPI Sustainability 2025 (publisher blocks scripts).
7. Shared automated vehicles and vehicle-km, Journal of Advanced Transportation 2018 (publisher blocks scripts).
8. IEA Energy and AI data file and IEA Key Questions data file (free IEA account needed).
9. IFR World Robotics full reports 2024 to 2026 (paid). They may print country rows beyond Mexico and Brazil.
10. IFR World Robotics 2026 executive summaries (not yet online).
11. The OLACDE technical document behind the 5 percent AI share for 2035 (not found on the OLACDE site).
12. Data Center Map country pages for the six countries (directory behind a bot check; lead only).
13. Costa Rica audit DFOE-SOS-IAD-00005-2026 by the Contraloria General de la Republica, which cites a data centre demand scenario.
14. Dominican Republic Plan Energetico Nacional 2025-2038 (not found as a PDF).

Of the 67 records kept in screening, 30 were downloaded: 29 by the first two ways (open access link, then every OpenAlex location with two curl clients) and one by a third (web fetch of a repository copy). Three section 3 leads and five reference trail or site search documents came in addition. The other 37 kept records are paywalled, or blocked by their publisher, and were of lower priority than those above. `downloads/lit/fetch_log.csv`, which stays out of git, lists them with every URL tried.

## Known-limitation candidates (not fixed)

- `Ecuador/ECU_Energy/B1_Output_Params/BAU/CapitalCost.csv`: `PPPVDS` (distributed solar with storage) has a capital cost of 1.0 M USD per GW in 2024, 2030 and 2050, against 1,180 for `PPPVD`. It looks like a placeholder value.
- `DominicanRepublic/RD_ENERGY/A1_Outputs/A-O_Demand.xlsx` and `Jamaica/JAM_TRANSPORT/A1_Outputs/A-O_Demand.xlsx`: the taxi group `Techs_Taxi` has an occupancy (Ref.OAR.BY) of 0.25 passengers per vehicle. A value below 1 is not physical for passenger occupancy unless it means something else.
- `CostaRica/CR_ENERGY/t1_confection/A1_Outputs/A-O_Demand.xlsx`: every transport demand row, freight included, carries the unit label `Gigapasajeros/1e9`. The freight rows hold tonne-km.
- `DominicanRepublic/RD_ENERGY/A1_Outputs/A-O_Demand.xlsx`: the sheet has no unit column. The PJ, Gpkm and Gtkm units of `model_levers.csv` for RD_ENERGY rest on the same codes in the other models.
- Jamaica holds road fuel demand in JAM_ENERGY (`E5TROGSL` 24.08 PJ and `E5TRODSL` 10.76 PJ in 2024) and passenger and freight service demand in JAM_TRANSPORT. If both models feed one national energy balance, road transport could be counted twice.
- `Jamaica/JAM_TRANSPORT/B1_Output_Params/BAU/CapitalCost.csv`: `TRYTKFOI` has a capital cost of zero in every year.
- Several `A1_Outputs/A-O_Parametrization.xlsx` rows have no unit cell for the capital and fixed costs of power plants (CR_ENERGY plants, JAM_ENERGY `PPPVDS` and `PPWNDONS`). The unit in `model_levers.csv` for those rows is read from the other plants of the same models (M USD per GW).
- The vehicle technologies' `OutputActivityRatio` rows do not point at the passenger or freight demand codes directly, so occupancy enters through the A-O_Demand workbook and the A2 compiler, not a compiled parameter row that a case could change.

## Left unchecked

- The step C2 answers rest on each forecast's description of its method. The demand series were not traced year by year. Any data centre load already running before the forecast base year sits inside the history the forecasts extend.
- The OLADE 5 percent figure could not be traced to its technical document. Its method is known only from the bulletin's own description.
- The two humanoid robot preprints have one author and no peer review.
- Values from the press releases (IFR 2026 figures, OLACDE data centre statements) were not checked against the full reports, which are paid or not published.
- The sizing does not test any figure in a model run, as the brief requires.

## Incidents

- The literature reading agent reported that its curl calls from Bash were denied. It used web fetches instead, which recovered one blocked paper.
- The UNDP blog page blocks scripts. The agency agent saved a copy from a web archive snapshot of 6 June 2026, and the source row says so.
- `rise.esmap.org` showed a bot check to two curl clients for document DR-06. The file came from the NDC scout job's own download, with the same SHA-256 as that job's `sources.csv`.
- `pdftotext` on this machine writes Latin-1 by default. The first NDC term search ran on that text and was repeated on UTF-8 text with the same 69 hits.
- One empty shell heredoc ran during setup and wrote nothing. Every later script went through the file tool, as the brief requires.
- The temporary folder `/c/clw_auto_tmp` (search script, archive index) and the virtual environment stay on the machine. Removing a top-level folder needs Luis's hand.
