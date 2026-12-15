# PROGRESS LAC_BAU_DRIVERS ECU (stamp 20261215T042028Z)

- Setup done: tree check passed (d278ea39...), branch job/drivers-ecu, own virtual environment with PDF readers.
- Next: downloads of national sources, model inventory.
- Downloads in hand: BEN 2024 and BEN 2025 (newer than the trace job's), INEC vehicle tables 2021 to 2025, INEC population, central bank programme, PME, ANT freight survey 2022 (km per month), PLANEE, ECLAC BIEE.
- UNFCCC, UNDP, IDB and IIGE copies refuse automated download: listed for manual_downloads.csv (seed in downloads/manual_seed.txt). No archive copy was used.
- Lead behind most published km and km per gallon figures: INER 2014 report, original not located.
- GDP: use the central bank's own series (retropolacion 1965-2024p and Programacion Macroeconomica Sept 2026); the balance's GDP table is an older vintage. Census 2001/2010/2022 cooking fuel parsed from the INEC bulletin. PME base case is Hypothesis 2.
- Source search closed. Sourced km and fuel use: buses, taxis and school vans (Cayambe municipal company, 2024 study), heavy freight km (ANT survey 2022). Private cars, SUVs, pickups, motorcycles, private trucks: printed only in papers (Sierra 2016; Vargas 2020; Diaz-Samaniego 2021 reprinting INER 2014), which section 2 does not allow for legs.
- Model: E5TRO* rows are passenger road; freight road is E5TCADSL and E5TCAGSL. No GDP-coupled row.
- Next: scripts/fleet.py, build tables, bottom-up, outputs, gates, pull request.
- fleet_registered.csv and balance_road.csv built. PME sector figures read from the page image (p.118). Next: scripts/build.py writes the tables; then gates.py, REPORT, GAPS, CHANGES, commit, draft pull request.
- Tables, gates and the three output files written; gates pass. Next: commit, push, draft pull request, then the pull request number in REPORT (second commit).
- Done: draft pull request #45 open; its number is in REPORT. Left for Luis: the decision at the top of GAPS and the files in manual_downloads.csv.
