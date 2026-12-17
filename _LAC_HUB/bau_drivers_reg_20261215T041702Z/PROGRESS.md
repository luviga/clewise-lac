# PROGRESS LAC_BAU_DRIVERS REG

- Setup done: clone, branch job/drivers-reg, tree d278ea39 as expected, own virtual environment.
- C1 read on page: Balza 2024 (TN-2922, WFDFI copy; IDB site refuses scripts), Burke 2016 (CAMA 45/2016), Izquierdo 2026 (MDPI).
- C4 origin found: SEPSE/DSE 2013 survey (Archive copy) Cuadro 4 p.25 (1.5, 1.1, 1.6) and p.26 (1.86 t and 11.16 t are CAPACITY); RITEVE 2018 yearbook p.42 distances. 8.43 and 0.25 not printed in the report.
- C4 fallback: IDB TN-1877 Table 14 (11, 30, 51 thousand km).
- Next: firewood documents (Pachauri, WB 2013, OLACDE 2025, OLADE-SICA 2013, PAHO), transport elasticities, more fallback vehicle values, then tables.
- All source documents read. Firewood calculation in scripts/firewood_calc.py and firewood_calc.csv.
- Next: scripts/build_tables.py writes parameters.csv, candidates.csv, sources.csv, manual_downloads.csv; then gates, the three outputs, commit, push, draft pull request.
- Tables built, 172 of 172 citations checked on their page. REPORT, GAPS and CHANGES written.
- Next: gates, commit, push, draft pull request, pull request number in REPORT.
- Gates passed; first commit made, push and draft pull request follow.
- Draft pull request #47 open. Job finished; nothing left to do.
