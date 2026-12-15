# PROGRESS LAC_BAU_DRIVERS HON (stamp 20261215T041639Z)

- Setup done: Python 3.11.7 (pandas 2.1.4, openpyxl 3.0.10), gh 2.107.0, git 2.49.0. Clone on branch job/drivers-hon from origin/main, head 825b537, tree matches the brief. Own virtual environment for PDF reading.
- Compiled transport chain read (scripts/model_probe.py). Workbook A-O_AR_Model_Base_Year.xlsx sheet Transport equals the compiled fuel per km.
- Next: downloads, then tables.
- Found: BCH Honduras en Cifras (fleet by plate and type, every year 2018 to 2025); SEFIN framework 2027-2030 opened (GDP base case by year to 2031 and 2036, 2046 in the debt table, PDF p.87; range 3.0 to 4.0 on p.62); SEN Prospectiva (households, persons per household, passenger-km and tonne-km 2022 to 2050).
- RISE (World Bank) and UNFCCC copies refuse automated download: left for manual_downloads.csv, not retried.
- Finding for GAPS: Prospectiva 2025-2050 trend scenario rates 4.1 industry, 3.5 transport, 3.4 commerce, 1.6 residential equal the typed rates of the demand rows.
- Origin of model legs found: SEN, Prospectiva Energetica Adopcion de la electromovilidad 2019-2050 (SEN_prospectiva_2024.pdf) Tabla 1 PDF p.26-27: fleet 2019 by type and fuel, energy intensity kWh/100 km (x 0.036 = model MJ/km), load factor. Fleet there is 2019, model labels it 2018.
- Firewood: method and household fractions are in the BEN text (2018 p.29-31, 2020 p.37-40, 2021 p.52-55, 2022 p.50-56, 2023 p.47-52, 2024, 2025). Reading.
- EPHPM databases (INE) downloaded for 2010, 2011, 2018, 2019, 2021 to 2025; scripts/ephpm_cooking.py writes ephpm_cooking.csv (check: 2024 household total 2,624,033 equals the printed INE total). Wood falls, LPG gains, electricity flat or down.
- INE Censo 2013 Tomo 2 Cuadro 10 (PDF p.379) prints dwellings by cooking fuel; CEPAL biomass study Cuadros II.2 to II.4 print 2013 and 2016.
- SEN ENME 2023 Tabla 1 (PDF p.15) prints INE fleet by category 2015 to 2021: 71,800 is heavy vehicles of 2019.
- Next: balance road fuel cells 2018 to 2025 read on page, population, PIEG, GDP history; then build tables.
- Balance road fuel cells read on the rendered pages 2018 to 2025 (kBEP; GSL, DSL, LPG): 2018 4664, 4831, 3; 2019 5219.1, 4854.1, 52.9; 2020 4369, 134 + 3806 unspecified, 154; 2021 5620.52, 5045.95, 206.50; 2022 5865.08, 4975.73, 174.54; 2023 6621.61, 5658.69, 75.24 (total transport only); 2024 7463, 6295, 206; 2025 7844.00, 6577.60, 183.18.
- km per day printed in the PIEG annexes PDF p.36 (30 private, 20 motorcycle, 60 minibus, 50 truck). No national print for bus km, taxi km, truck fuel per km, truck load.
- Decisions: fleet from BCH table; heavy truck = cabezal + volqueta + grua (trailers excluded); light truck = camion + panel + furgoneta; bus public = all autobus; taxi = turismo with hire plate; GDP central from SEFIN debt table base case, range 3.0 to 4.0.
- Next: household vehicle check, GDP scan, build_tables.py.
- transport_legs.csv, transport_bottom_up.csv built, both identities hold (scripts/build_tables.py). Next: parameters.csv, firewood_check.csv, sources.csv, outputs, gates, pull request.
- All tables, REPORT, GAPS and CHANGES written. Gates 2 to 5 pass. Next: gate 1 and 6, commit, push, draft pull request, then the pull request number in REPORT (second commit).
