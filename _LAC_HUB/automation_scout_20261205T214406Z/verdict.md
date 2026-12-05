# Verdict: robotics and automation against the six energy models

Sizes are percentages of the BAU lever in `model_levers.csv` (electricity demand, passenger demand, energy use per vehicle-km or car capital cost), from `sizing.csv`. Low, central and high are filled only where a source prints them. Every size rests on a transfer from world, regional or United States figures; no source prints a value for any of the six countries. Nothing here enters BAU, NDC or LTS.

| Channel | Evidence rows by read level | Evidence rows by method | Sourced range | Size 2035, % of BAU lever (lowest to highest across countries) | Size 2050, % of BAU lever (lowest to highest across countries) | Class |
| --- | --- | --- | --- | --- | --- | --- |
| D1 industrial robots | 24: full text 19, press release 5 | measured 15, expert judgement 6, modelled 3 | no: robot stock only for the world, the Americas, Mexico and Brazil; no electricity per robot per year | not sized | not sized | C |
| D2 service and humanoid robots | 18: full text 16, press release 2 | modelled 9, measured 6, vendor claim 3 | yes (world scenarios, one author) | 0.007 to 4.5 (central 0.04 to 0.07) | 0.2 to 10.9 (central 2.7) | A |
| D3 data centres | 68: full text 66, press release 1, abstract 1 | modelled 49, measured 10, expert judgement 8, vendor claim 1 | yes (regional points: IEA 2030, OLADE 2035, OLACDE NET0 2050) | 3.6 (central only) | 9.3 (central only); 2030: 0.07 to 0.09 | A (B for a separate flat load) |
| T1 automated passenger vehicles | 37: full text 37 | modelled 28, measured 5, expert judgement 4 | yes (United States) | not sized (no source prints 2035) | passenger demand +4 to +60 (central +14); car energy per km -25 to +22 | A (B for a shared taxi technology) |
| T2 automated freight | 22: full text 22 | measured 12, modelled 7, expert judgement 3 | yes (United States fleet data) | not sized | heavy truck energy per km -1.7 to -5.7 (central -4) | A |
| C1 power technology costs | 7: full text 7 | measured 4, modelled 2, expert judgement 1 | no: no printed change in capital or O&M cost | not sized | not sized | C |
| C2 vehicle and service costs | 13: full text 13 | modelled 6, vendor claim 5, expert judgement 2 | yes for car price (vendor prices); no for service cost | car capital cost +9.1 to +49.2 (central +30.4 to +49.2) | car capital cost +9.3 to +50.1 (central +30.9 to +50.1) | A (C for service cost) |
| P1 precedents | 14: full text 14 | modelled 14 | not a size | n/a | n/a | n/a |

Percentages are the same in every country for D2, D3, T1 and T2 because each is a transferred share. C2 varies with each model's distance per car and car capital cost. Ecuador has no vehicle technology (no T2, C2 or car energy rows) and enters T1 through road gasoline demand.

## Ranking by size in 2050 (central value, or the printed range where no central exists)

1. C2 car capital cost: +30.9 to +50.1 percent (Costa Rica highest, Guatemala lowest). This is a cost lever, not energy, and the fleet share that carries the system is open.
2. T1 private passenger demand: +14 percent (range +4 to +60). In energy units the central is 3.8 Gpkm (Jamaica) to 45.8 Gpkm (Guatemala), and 26.3 PJ of road gasoline in Ecuador. Car energy per km runs both ways, -25 to +22 percent, with no central value.
3. D3 data centre electricity: +9.3 percent (OLACDE NET0), 1.5 PJ (Jamaica) to 18.6 PJ (Dominican Republic).
4. T2 heavy truck energy per km: -4 percent (range -1.7 to -5.7).
5. D2 humanoid robot electricity: +2.7 percent (range 0.2 to 10.9), 0.4 PJ (Jamaica) to 5.4 PJ (Dominican Republic).

D1 and C1 have no sourced size.

## Central value under 1 percent of the BAU lever in 2050 in every country

No sized channel stays under 1 percent in 2050. Below 1 percent in earlier years:

- D3 on the IEA basis is 0.07 to 0.09 percent in 2030. The IEA prints no regional value beyond 2030.
- D2 central is 0.04 to 0.07 percent in 2035.

The regional data centre points disagree by more than an order of magnitude:
- IEA: 1.7 TWh in Central and South America in 2024.
- OLADE: about 1.6 percent of regional electricity in 2023, built from a count of data centres times a world average use per centre. That is about 29 TWh against 1,817 TWh of regional generation, a derived value whose region also includes Mexico.
- An equipment maker quoted by OLACDE: 30 TWh in 2025.

Whether any change enters the models as a Stage 4 case is Luis's decision.
