# PROGRESS

Stamp 20261215T041553Z. Branch job/drivers-gua. Start check: tree as the brief expects (first digits d278ea39).

- Setup done.
- MEM (mem.gob.gt) and SAT (portal.sat.gob.gt) answer HTTP 403; minfin.gob.gt and marn.gob.gt too. Archive lookup refused, not used. These documents go to manual_downloads.csv; other official hosts are used instead.
- Model legs inventoried (demand workbook, compiled files).
- Fleet by type found: transito.gob.gt bulletins (SAT registry), Jul 2021 to Oct 2026; totals only for 2018 to 2020. CEPAL 2018 prints Jun 2017 by type, km/l, km a year.
- GDP: Banguat cuadro 1.1 (to 2025), Informe de Politica Monetaria Sep 2026 p.33 (2026, 2027). Electricity: PEG 2024-2054 p.82 Tabla 6.
- Population: INE 2019 projection, Cuadro 7 (pp.24-26). Firewood shares: ENCOVI 2014 and census 2018 via INE direct links, ENEI 2022, ENCOVI 2023; CEPAL 2023 vol.2 chapter XI. UNSD balances 2018-2023 downloaded as the international balance.
- INE open data (datos.ine.gob.gt): ENCOVI 2011/2014, ENEI 2018/2019/2021, ENIGH 2022-23 household files tabulated with weights (scripts/surveys.py). UNSD API gives road fuel by fuel 2015-2023 with heating values.
- Next: transport legs km and occupancy search, then build tables.
- Legs: CEPAL 2018 (14,900 km, 7.37 km/l), JICA/SIECA 2023 Fig 10.2.2 (51,000 km trucks GTM). Occupancy: road plan PDV 2018-2032 blocked (manual).
- IMF 2026 statement page text garbled: not used.
- All sources read. Factors: UNSD heating values, IEA manual densities (PDF p.181). Building tables with scripts/build_transport.py and scripts/build_parameters.py.
- Tables, gates and outputs written. Left: commit, push, draft pull request.
