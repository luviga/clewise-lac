"""Manual screening pass: the records kept after reading titles and abstracts of the rule-kept set.

Every other rule-kept record is dropped with the reason in DROP_REASON. Writes
screening_overrides.csv, which screen.py reads.
"""
import csv
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent

KEEP = {
    # D1 robots and automated production
    "W4378070988": ("D1", "review of industrial robot energy use with per-robot figures"),
    "W4411558044": ("D1", "scoping review of industrial robot energy consumption"),
    "W4387583665": ("D1", "measured breakdown of industrial and collaborative robot energy use"),
    "W2773871650": ("D1", "review of energy saving in robotic and automatic systems"),
    "W4392716285": ("D1", "econometric effect of robot adoption on green efficiency"),
    "W7221507411": ("D1", "econometric effect of industrial robots on urban energy efficiency"),
    "W7155536264": ("D1", "industrial robots and emission intensity of manufacturing"),
    "W7223175884": ("D1", "industrial robots and carbon intensity"),
    "W4411911382": ("D1", "environmental assessment of automated logistics"),
    "W7224904403": ("D1", "systematic review of warehouse automation equipment carbon and energy"),
    "W3148342816": ("D1", "Logistics 4.0 and corporate sustainability performance"),
    # D2 service and humanoid robots
    "W7225418876": ("D2", "national scale electricity demand of humanoid robots to 2050"),
    "W7210293611": ("D2", "electricity demand of humanoid robots in 2035"),
    "W4413122195": ("D2", "measured power use of a humanoid service robot"),
    "W7164934053": ("D2", "measured power model of a commercial humanoid robot"),
    # D3 data centres
    "W7213929719": ("D3", "global share of electricity for AI data centres"),
    "W7164532680": ("D3", "data centre energy demand projections under shared socioeconomic pathways"),
    "W7135056198": ("D3", "scenario forecast of global data centre energy demand"),
    "W2736578080": ("D3", "United States data centre energy use report with measured series"),
    "W7163759728": ("D3", "review scoring published data centre electricity forecasts"),
    "W7242260703": ("D3", "critical review of data centre electricity demand projections"),
    "W4416505845": ("D3", "global data centre energy consumption analysis"),
    "W7135020641": ("D3", "review of AI, data centres and digitalisation effects on energy"),
    "W3136117146": ("D3", "system dynamics forecast of data centre electricity"),
    "W7237059880": ("D3", "illustrative scenario of AI electricity growth"),
    "W7165398521": ("D3", "AI data centre electricity in Europe"),
    "W7213503656": ("D3", "data centres with renewable supply in small island states"),
    "W7216677454": ("D3", "alternative energy for a data facility in Jamaica"),
    # T1 automated passenger vehicles
    "W2259684855": ("T1", "review of travel, energy and carbon effects of automation"),
    "W4387186701": ("T1", "review of energy efficiency of connected automated vehicles"),
    "W2953876079": ("T1", "literature review of automated vehicle effects on road transport"),
    "W2894780976": ("T1", "review of simulations of driverless vehicle effects"),
    "W2405705374": ("T1", "fleet size needed by automated vehicles"),
    "W2884758455": ("T1", "regional travel effects of automated vehicles"),
    "W4321851637": ("T1", "energy effects of shared automated vehicles under pricing"),
    "W3115961424": ("T1", "energy and mobility effects of private automated vehicles"),
    "W4409069717": ("T1", "systematic review of shared automated vehicle travel behaviour"),
    "W2556914683": ("T1", "energy effect of automated vehicle penetration levels"),
    "W4414338514": ("T1", "economy-wide effects of automated vehicle deployment in the EU"),
    "W3113429950": ("T1", "electrification and automation of road transport effects"),
    "W850604540": ("T1", "fleet sizing and empty travel of shared automated vehicles"),
    "W7161597741": ("T1", "measured empty miles of commercial robotaxis in California"),
    "W7221446002": ("T1", "regulatory filings on robotaxi operations"),
    "W7214747620": ("T1", "electric robotaxi deadheading and occupancy"),
    "W2804442660": ("T1", "shared automated vehicle effect on vehicle-km"),
    "W612982081": ("T1", "shared automated taxis in a metropolitan area"),
    "W3045845471": ("T1", "systematic review of shared automated vehicle systems"),
    # T2 automated freight
    "W2461335435": ("T2", "review of truck platooning projects with fuel savings"),
    "W3133929512": ("T2", "empirical truck platooning energy savings in the United States"),
    "W4406628722": ("T2", "systematic review of platooning tests"),
    "W4289870217": ("T2", "platooning benefit with market penetration"),
    "W2936987956": ("T2", "fleet-level fuel effect of truck platooning"),
    "W4412102909": ("T2", "industry review of automated truck market"),
    # C1 power technology costs
    "W2946077977": ("C1", "state of the art of photovoltaic cleaning robots"),
    "W4388938159": ("C1", "review of photovoltaic cleaning robots"),
    "W4392583035": ("C1", "review of automatic photovoltaic cleaning methods"),
    "W4400602296": ("C1", "review of soiling losses and cleaning"),
    "W7129728875": ("C1", "systematic review of soiling mitigation"),
    "W4414158301": ("C1", "review of solar cleaning system performance"),
    "W7211972651": ("C1", "robotic predictive maintenance in utility-scale solar"),
    # C2 vehicle and service cost
    "W3126407732": ("C2", "price and cost of an automated taxi system"),
    "W4409435608": ("C2", "economic benefit of automated trucks"),
    # P1 precedents
    "W7131435467": ("P1", "data centres in power system scenario planning"),
    "W7168346613": ("P1", "capacity expansion under data centre growth"),
    "W7162789977": ("P1", "capacity expansion with data centres and electrified manufacturing"),
    "W7160896850": ("P1", "power system cost of data centre load"),
    "W7169553895": ("P1", "energy system effect of electric and automated vehicles in Saudi Arabia"),
}
DROP_REASON = "manual pass: device, controller or single-site study; no figure usable at national scale"


def main():
    rows = []
    with open(JOB / "screening.csv", newline="", encoding="utf-8") as f:
        scr = list(csv.DictReader(f))
    seen = set()
    for r in scr:
        wid = r["openalex_id"].rsplit("/", 1)[-1]
        if wid in KEEP:
            seen.add(wid)
            ch, why = KEEP[wid]
            rows.append({"search_id": r["search_id"], "openalex_id": r["openalex_id"],
                         "decision": "kept", "channel": ch, "reason": "manual pass: " + why})
        elif r["decision"] == "kept" or r["reason"].startswith("manual pass"):
            rows.append({"search_id": r["search_id"], "openalex_id": r["openalex_id"],
                         "decision": "dropped", "channel": r["channel"], "reason": DROP_REASON})
    missing = set(KEEP) - seen
    if missing:
        raise SystemExit(f"not in screening: {missing}")
    with open(JOB / "screening_overrides.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["search_id", "openalex_id", "decision", "channel", "reason"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "overrides,", len(KEEP), "records kept")


if __name__ == "__main__":
    main()
