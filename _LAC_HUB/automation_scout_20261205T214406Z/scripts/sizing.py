"""Step D1: sizing.csv, the evidence sized in model units per country, channel, year and level.

Every constant is a reference: 'E###:level' (a value of evidence.csv) or a lever of
model_levers.csv. A level is written only when the source prints it. Formulas:
  SHARE_RISE   q = B * ((1 - s0/100) / (1 - s1/100) - 1)   share of electricity rises from s0 to s1 percent
  DELTA_SHARE  q = B * (t1 - t0) / E                       regional TWh growth over regional TWh of electricity
  SHARE        q = B * t / W                               world TWh of a load over world electricity TWh
  PCT          q = B * sign * p / 100                      percentage change of the lever
  VEH_COST     q = c / km * 1000                           USD per vehicle over km per vehicle-year, in M USD per Gvkm
where B is the BAU value of the lever in the year. pct_of_bau = 100 * q / B.
"""
import csv
import re
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
YEARS = (2030, 2035, 2050)
COUNTRIES = [
    # country, energy model, transport model
    ("Costa Rica", "CR_ENERGY", "CR_ENERGY"),
    ("Dominican Republic", "RD_ENERGY", "RD_ENERGY"),
    ("Ecuador", "ECU_Energy", "ECU_Energy"),
    ("Guatemala", "GUA_ENERGY", "GUA_ENERGY"),
    ("Honduras", "HON_ENERGY", "HON_ENERGY"),
    ("Jamaica", "JAM_ENERGY", "JAM_TRANSPORT"),
]
PAS = {"CR_ENERGY": ("SpecifiedAnnualDemand", "", "DEMTRNPASPRI"), "ECU_Energy": ("SpecifiedAnnualDemand", "", "E5TROGSL")}
TRUCK = {"CR_ENERGY": "TRNFREHEADSL", "RD_ENERGY": "TRYTKDSL", "GUA_ENERGY": "TRYTKDSL",
         "HON_ENERGY": "TRYTKDSL", "JAM_TRANSPORT": "TRYTKDSL"}
CAR = {"CR_ENERGY": ("TRNSED", "TRNSED"), "RD_ENERGY": ("TRAUT", "Techs_Auto"), "GUA_ENERGY": ("TRAUT", "Techs_Auto"),
       "HON_ENERGY": ("TRAUT", "Techs_Auto"), "JAM_TRANSPORT": ("TRAUT", "Techs_Auto")}

A_D3_IEA = ("ASSUMPTION of transfer: the growth of data centre electricity in the IEA Central and South America region "
            "from 2024 to 2030 spreads over countries in proportion to their electricity demand, measured against the "
            "1,817 TWh of regional generation in 2024 printed by OLACDE. The denominator includes Mexico, which the IEA "
            "region leaves out, so the share is somewhat understated; across the 2025 report and the 2026 update the "
            "growth equals 0.07 to 0.09 percent of electricity demand.")
A_D3_OLADE = ("ASSUMPTION of transfer: the regional share of artificial intelligence in electricity consumption printed "
              "by OLADE, 1.6 percent in 2023 rising to 5 percent in 2035, applies to each country, with the 2023 share "
              "taken as already inside BAU demand. The OLADE figure multiplies a count of data centres by a world average "
              "use per centre; the IEA regional estimate is near 0.1 percent of regional generation (1.7 TWh against "
              "1,817 TWh), so the share ranges from about 0.1 to 5 percent.")
A_D3_NET0 = ("ASSUMPTION of transfer: the OLACDE NET0 share of data centres in regional electricity in 2050, 10 percent, "
             "applies to each country, starting from the 1.6 percent of 2023 printed by OLADE and taken as already "
             "inside BAU demand. The OLACDE BAU scenario carries no data centre driver, and the NET0 value is the upper "
             "end of the regional figures, which run from about 0.1 percent (IEA, 2024) to 10 percent (2050).")
A_D2 = ("ASSUMPTION of transfer: each country's electricity for humanoid robots takes the world share of the source "
        "scenario, global humanoid electricity over world electricity of 33,600 TWh (IEA projection for 2030, used for "
        "2035) or 50,000 TWh (IEA Stated Policies, 2050). The 2030 world total understates 2035 demand, so the 2035 "
        "share is an upper value of each scenario; the scenarios print 2.5 to 1,519 TWh in 2035 and 103 to 5,427 TWh "
        "in 2050.")
A_T1 = ("ASSUMPTION of transfer: the percentage change in United States light-duty vehicle-km applies to the model's "
        "private passenger-km in 2050, with occupancy unchanged. The sources print 4 to 60 percent from cheaper travel "
        "time (low automation to level 4) and 14 percent in a national model's autonomous cases against its reference.")
A_T1_ECU = (" Ecuador has no passenger service demand, so the change applies to road gasoline demand, which stands for "
            "light-duty travel.")
A_T1E = ("ASSUMPTION of transfer: vehicle-level changes in energy use per km reported for automated cars apply to the "
         "model's gasoline car in 2050, taken as the year of full adoption. The sources print savings of 2 to 25 percent "
         "across studies and increases of 7 to 22 percent from higher highway speeds, so the effect runs in both "
         "directions.")
A_T2 = ("ASSUMPTION of transfer: the fleet-level fuel saving of United States long-haul truck platooning applies to "
        "the energy use per vehicle-km of the model's heavy diesel truck in 2050, taken as the year of full adoption. "
        "The sources print 1.7 to 5.7 percent (fleet data sensitivity) and 4 percent (cited by the national energy "
        "agency); single-truck tests give 2 to 15 percent.")
A_C2 = ("ASSUMPTION: the printed price of the automation system, 1,500 to 3,000 USD for levels 1 to 2 and 5,000 USD "
        "added for level 4 (prices of 2016 to 2018), holds in every year and is spread over the model's base-year "
        "distance per car. Sensor packages printed at 7,500 to 7,999 USD give a higher value and announced solid-state "
        "lidar at 10 to 250 USD each a lower one.")


def num(s):
    s = s.strip().replace(" ", " ").replace(" ", "")
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", s):
        s = s.replace(",", "")
    return float(s)


def main():
    ev = {r["evidence_id"]: r for r in csv.DictReader(open(JOB / "evidence.csv", encoding="utf-8"))}
    lev = list(csv.DictReader(open(JOB / "model_levers.csv", encoding="utf-8")))

    def E(ref):
        eid, lvl = ref.split(":")
        return num(ev[eid][lvl])

    def lever(model, channel, parameter, technology, fuel, col):
        for r in lev:
            if (r["model"], r["parameter"], r["technology"], r["fuel"]) == (model, parameter, technology, fuel) \
                    and channel in r["channel"].split(";"):
                return r, float(r[col])
        raise KeyError((model, channel, parameter, technology, fuel, col))

    rows = []

    def add(country, model, ch, year, level, basis, formula, consts, lref, quantity_unit, words, assumption):
        lr, B = lever(*lref, f"bau_{year}")
        vals = {}
        for k, ref in consts.items():
            if ref.startswith("lever:"):
                parts = ref[6:].split("|")
                vals[k] = lever(*parts)[1]
            else:
                vals[k] = E(ref)
        if formula == "SHARE_RISE":
            q = B * ((1 - vals["s0"] / 100) / (1 - vals["s1"] / 100) - 1)
        elif formula == "DELTA_SHARE":
            q = B * (vals["t1"] - vals["t0"]) / vals["E"]
        elif formula == "SHARE":
            q = B * vals["t"] / vals["W"]
        elif formula == "PCT":
            q = B * consts_sign[0] * vals["p"] / 100
        elif formula == "VEH_COST":
            q = vals["c"] / vals["km"] * 1000
        eids = sorted({c.split(":")[0] for c in consts.values() if not c.startswith("lever:")})
        sids = sorted({ev[e]["source_id"] for e in eids})
        rows.append({"country": country, "model": model, "channel": ch, "year": year, "level": level,
                     "basis": basis, "formula_code": formula,
                     "constants": ";".join(f"{k}={v}" for k, v in consts.items()) + (f";sign={consts_sign[0]}" if formula == "PCT" else ""),
                     "evidence_ids": ";".join(eids), "source_ids": ";".join(sids),
                     "lever_ref": "|".join(lref), "lever_unit": lr["unit"], "bau_value": round(B, 6),
                     "quantity": round(q, 6), "quantity_unit": quantity_unit,
                     "pct_of_bau": round(100 * q / B, 6), "formula": words, "assumption": assumption})

    consts_sign = [1]
    for country, em, tm in COUNTRIES:
        # D3
        for year, basis, formula, consts, words, a in (
            (2030, "IEA Energy and AI (2025), Central and South America, Base Case", "DELTA_SHARE",
             {"t1": "E013:central", "t0": "E012:central", "E": "E070:central"},
             "BAU electricity demand times (3.3 TWh in 2030 minus 1.7 TWh in 2024, IEA Central and South America data centres) over 1,817 TWh of regional generation in 2024", A_D3_IEA),
            (2030, "IEA Key Questions on Energy and AI (2026), Central and South America, Base Case", "DELTA_SHARE",
             {"t1": "E030:central", "t0": "E028:central", "E": "E070:central"},
             "BAU electricity demand times (2.7 TWh in 2030 minus 1.4 TWh in 2024, IEA Central and South America data centres) over 1,817 TWh of regional generation in 2024", A_D3_IEA),
            (2035, "OLADE bulletin March 2025, AI share of regional electricity", "SHARE_RISE",
             {"s0": "E033:central", "s1": "E034:central"},
             "BAU electricity demand times ((1 minus 1.6 percent) over (1 minus 5 percent) minus 1): the load that lifts the share of artificial intelligence from its 2023 level to 5 percent", A_D3_OLADE),
            (2050, "OLACDE Panorama 2025, NET0 scenario", "SHARE_RISE",
             {"s0": "E033:central", "s1": "E038:central"},
             "BAU electricity demand times ((1 minus 1.6 percent) over (1 minus 10 percent) minus 1): the load that lifts the data centre share from the 2023 level to 10 percent", A_D3_NET0),
        ):
            lref = (em, "D3", "SpecifiedAnnualDemand", "", lever_fuel(lev, em))
            add(country, em, "D3", year, "central", basis, formula, consts, lref, "PJ", words, a)
        # D2
        for year, eid, basis, W in ((2035, "E145", "Electricity demand from humanoid robots to 2050, Table 2 scenarios (Constrained, Reference, Abundance)", "E201"),
                                    (2035, "E147", "Electricity demand from humanoid robots in 2035, Table 3 (Low, Central, High)", "E201"),
                                    (2050, "E143", "Electricity demand from humanoid robots to 2050, Table 2 scenarios (Constrained, Reference, Abundance)", "E202")):
            for level in ("low", "central", "high"):
                lref = (em, "D2", "SpecifiedAnnualDemand", "", lever_fuel(lev, em))
                wt = "33,600 TWh (2030)" if W == "E201" else "50,000 TWh (2050)"
                add(country, em, "D2", year, level, basis, "SHARE", {"t": f"{eid}:{level}", "W": f"{W}:central"}, lref, "PJ",
                    f"BAU electricity demand times global humanoid robot electricity ({ev[eid][level]} TWh, {level}) over world electricity of {wt}", A_D2)
        # T1
        pm = tm
        lref = (pm, "T1", "SpecifiedAnnualDemand", "", PAS.get(pm, ("", "", "E6TDPASPRI"))[2])
        unit = "PJ" if pm == "ECU_Energy" else "Gpkm"
        a = A_T1 + (A_T1_ECU if pm == "ECU_Energy" else "")
        for level, ref, basis in (("low", "E075:low", "Help or hindrance (2016), generalized-cost effect, low automation"),
                                  ("high", "E075:high", "Help or hindrance (2016), generalized-cost effect, level 4"),
                                  ("central", "E200:central", "EIA AEO2018 autonomous vehicle cases against the Reference case")):
            consts_sign[0] = 1
            add(country, pm, "T1", 2050, level, basis, "PCT", {"p": ref}, lref, unit,
                f"BAU {'road gasoline demand' if pm == 'ECU_Energy' else 'private passenger demand'} in 2050 times {ev[ref.split(':')[0]][ref.split(':')[1]]} percent", a)
        # T1, energy use per vehicle-km of the gasoline car (both directions kept)
        if pm in TRUCK:
            ctech = "TRNSEDGSL" if pm == "CR_ENERGY" else "TRAUTGSL"
            lref = (pm, "T1", "InputActivityRatio", ctech, "E4GSL_PRI")
            for level, ref, sign, basis in (
                    ("low", "E092:low", -1, "Review of connected and automated vehicles (2018), vehicle-level savings across studies"),
                    ("high", "E092:high", -1, "Review of connected and automated vehicles (2018), vehicle-level savings across studies"),
                    ("low", "E078:low", 1, "Help or hindrance (2016), higher highway speeds"),
                    ("high", "E078:high", 1, "Help or hindrance (2016), higher highway speeds")):
                consts_sign[0] = sign
                add(country, pm, "T1", 2050, level, basis, "PCT", {"p": ref}, lref, "PJ per Gvkm",
                    f"BAU gasoline use per vehicle-km of the car in 2050 times {'minus ' if sign < 0 else ''}{ev[ref.split(':')[0]][ref.split(':')[1]]} percent", A_T1E)
        # T2
        if pm in TRUCK:
            lref = (pm, "T2", "InputActivityRatio", TRUCK[pm], "E4DSL_HEA")
            for level, ref, basis in (("low", "E125:low", "Effect of heavy-truck platooning on overall fuel efficiency, full sensitivity"),
                                      ("high", "E125:high", "Effect of heavy-truck platooning on overall fuel efficiency, full sensitivity"),
                                      ("central", "E116:central", "EIA AEO2018 citing the US Department of Energy")):
                consts_sign[0] = -1
                add(country, pm, "T2", 2050, level, basis, "PCT", {"p": ref}, lref, "PJ per Gvkm",
                    f"BAU diesel use per vehicle-km of the heavy truck in 2050 times minus {ev[ref.split(':')[0]][ref.split(':')[1]]} percent", A_T2)
        # C2
        if pm in CAR:
            grp, kmrow = CAR[pm]
            lref = (pm, "C2", "CapitalCost", grp, "")
            for year in YEARS:
                for level, ref, basis in (("low", "E176:low", "EIA AEO2018, price of level 1 to 2 automation systems"),
                                          ("high", "E176:high", "EIA AEO2018, price of level 1 to 2 automation systems"),
                                          ("central", "E178:central", "EIA 2017 study, added cost of a level 4 system")):
                    add(country, pm, "C2", year, level, basis, "VEH_COST",
                        {"c": ref, "km": f"lever:{pm}|T1|A-O_Demand Ref.km.BY|{kmrow}||base_year_value"}, lref, "M USD per Gvkm",
                        f"{ev[ref.split(':')[0]][ref.split(':')[1]]} USD per vehicle over the model's base-year distance per car, times 1,000 to give M USD per Gvkm, against the mean capital cost of the car group", A_C2)
    with open(JOB / "sizing.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


def lever_fuel(lev, model):
    for r in lev:
        if r["model"] == model and r["lever"] == "electricity demand, total":
            return r["fuel"]
    raise KeyError(model)


if __name__ == "__main__":
    main()
