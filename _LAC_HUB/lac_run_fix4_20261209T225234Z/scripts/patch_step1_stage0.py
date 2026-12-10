"""Step 1.2 patch of stage0_collect_outputs.py: the non-plant supply is never counted above what its limits let it
give, and a backstop is never counted as supply (plant need rule). Applied once to the tracked file."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

p = M.ROOT / 'stage0_collect_outputs.py'
s = p.read_text(encoding='utf-8')
REPL = []
REPL.append(("""#   non-plant supply         technologies that are not power plants (group power_plant_prefix) and not transmission or
#                            distribution technologies, that produce a fuel power plants produce and take no fuel that
#                            power plants or the network carry (electricity imports, a backstop).
#   delivered (y)            sum over plants and non-plant supply of e x production in the Stage 0 solve (PJ)
#   non-plant share          delivered by non-plant supply over delivered, in the anchor year (anchor_year of the stage
#                            controller, a history year): the supply mix of the anchor year, which the controller shares
#                            hold for the plants, is held for the non-plant supply too
#   plant need (y)           (1 - non-plant share) x delivered (y): what the plants must deliver
""", """#   non-plant supply         technologies that are not power plants (group power_plant_prefix) and not transmission or
#                            distribution technologies, that produce a fuel power plants produce and take no fuel that
#                            power plants or the network carry (electricity imports), and that are not a backstop.
#   backstop                 a technology whose VariableCost, FixedCost or CapitalCost in the data file is at or above
#                            backstop_cost_at_or_above (config/gates/thresholds.csv): never counted as supply; what it
#                            gives in the Stage 0 solve is delivered electricity the plants must give (LAC_RUN_FIX2)
#   delivered (y)            sum over plants, non-plant supply and backstops of e x production in the Stage 0 solve (PJ)
#   non-plant share          delivered by non-plant supply over delivered, in the anchor year (anchor_year of the stage
#                            controller, a history year): the supply mix of the anchor year, which the controller shares
#                            hold for the plants, is held for the non-plant supply too, as far as its limits allow
#   most non-plant (y)       sum over non-plant supply of e x its largest output ratio x its largest yearly activity in
#                            the data file (TotalTechnologyAnnualActivityUpperLimit, and TotalAnnualMaxCapacity x
#                            CapacityToActivityUnit, the declared defaults applied; a value at or above
#                            no_limit_at_or_above is no limit) (LAC_RUN_FIX2 step 1)
#   plant need (y)           delivered (y) less the smaller of non-plant share x delivered (y) and most non-plant (y):
#                            what the plants must deliver; the non-plant supply is never counted above what its limits
#                            let it give, so the plants never need a backstop to meet the demand
"""))
REPL.append(("""    nonplant = {t for (t, y), o in oar.items() if t not in plants and t not in tdt and set(o) & pfuels
                and not (set(iar.get((t, y), {})) & net)}
    memo = {}
""", """    nonplant = {t for (t, y), o in oar.items() if t not in plants and t not in tdt and set(o) & pfuels
                and not (set(iar.get((t, y), {})) & net)}
    lim = _supply_limits(data_file)
    back = nonplant & lim["backstops"]
    nonplant -= back
    memo = {}
"""))
REPL.append(("""    pl, npl = defaultdict(float), defaultdict(float)
    for (r, t, f, y), v in res:
        y = int(y)
        if f not in pfuels:
            continue
        if t in plants:
            pl[y] += efac(f, y) * v
        elif t in nonplant:
            npl[y] += efac(f, y) * v
    years = sorted({y for (t, y) in oar})
    tot_a = pl.get(anchor, 0.0) + npl.get(anchor, 0.0)
    mu = npl.get(anchor, 0.0) / tot_a if tot_a > 0 else 0.0
    by_year = [dict(Year=y, Plant_Delivered_PJ=pl.get(y, 0.0), NonPlant_Delivered_PJ=npl.get(y, 0.0),
                    Delivered_PJ=pl.get(y, 0.0) + npl.get(y, 0.0), NonPlant_Share_Anchor=mu,
                    Plant_Need_Delivered_PJ=(1.0 - mu) * (pl.get(y, 0.0) + npl.get(y, 0.0))) for y in years]
""", """    pl, npl, bk = defaultdict(float), defaultdict(float), defaultdict(float)
    for (r, t, f, y), v in res:
        y = int(y)
        if f not in pfuels:
            continue
        if t in plants:
            pl[y] += efac(f, y) * v
        elif t in nonplant:
            npl[y] += efac(f, y) * v
        elif t in back:
            bk[y] += efac(f, y) * v
    years = sorted({y for (t, y) in oar})
    tot_a = pl.get(anchor, 0.0) + npl.get(anchor, 0.0) + bk.get(anchor, 0.0)
    mu = npl.get(anchor, 0.0) / tot_a if tot_a > 0 else 0.0
    most = defaultdict(float)  # most non-plant delivery of each year (LAC_RUN_FIX2 step 1)
    for t in nonplant:
        for y in years:
            o = oar.get((t, y), {})
            fs = [g for g in o if g in pfuels]
            if fs:
                most[y] += max(o[g] * efac(g, y) for g in fs) * lim["largest"](t, y)
    by_year = []
    for y in years:
        dl = pl.get(y, 0.0) + npl.get(y, 0.0) + bk.get(y, 0.0)
        held = min(mu * dl, most.get(y, 0.0))
        by_year.append(dict(Year=y, Plant_Delivered_PJ=pl.get(y, 0.0), NonPlant_Delivered_PJ=npl.get(y, 0.0),
                            Backstop_Delivered_PJ=bk.get(y, 0.0), Delivered_PJ=dl, NonPlant_Share_Anchor=mu,
                            NonPlant_Most_PJ=most.get(y, 0.0) if most.get(y, 0.0) < float("inf") else "",
                            Plant_Need_Delivered_PJ=dl - held))
"""))
REPL.append(("def delivery(output_file, data_file, anchor_year=None):", '''def _supply_limits(data_file):
    """{'backstops': technologies with a VariableCost, FixedCost or CapitalCost at or above backstop_cost_at_or_above,
    'largest': f(tech, year) -> largest yearly activity the data file allows (the smaller of the activity upper limit
    and the maximum capacity times CapacityToActivityUnit, the declared defaults applied; a value at or above
    no_limit_at_or_above is no limit, inf)} (LAC_RUN_FIX2 step 1)."""
    import stage4_apply as S4
    thr = S4.thresholds(Path(__file__).resolve().parent)
    big = float(thr["no_limit_at_or_above"])
    cost_hi = float(thr["backstop_cost_at_or_above"])
    df = S4.DataFile(data_file)
    back = set()
    for p in ("VariableCost", "FixedCost", "CapitalCost"):
        for k, (_, _, v) in df.cells(p).items():
            if v is not None and v >= cost_hi:
                back.add(k[1])
    tabs = {}
    for p in ("TotalTechnologyAnnualActivityUpperLimit", "TotalAnnualMaxCapacity"):
        tabs[p] = ({(k[1], int(k[2])): v for k, (_, _, v) in df.cells(p).items()}, df.default(p))
    cau = {k[1]: v for k, (_, _, v) in df.cells("CapacityToActivityUnit").items()}
    cau_d = df.default("CapacityToActivityUnit")

    def largest(t, y):
        out = float("inf")
        cells, d = tabs["TotalTechnologyAnnualActivityUpperLimit"]
        v = cells.get((t, y), d)
        if v is not None and v < big:
            out = min(out, v)
        cells, d = tabs["TotalAnnualMaxCapacity"]
        v = cells.get((t, y), d)
        c = cau.get(t, cau_d)
        if v is not None and v < big and c is not None:
            out = min(out, v * c)
        return max(out, 0.0)
    return dict(backstops=back, largest=largest)


def delivery(output_file, data_file, anchor_year=None):'''))
REPL.append(("""    Plant_Delivered_PJ, NonPlant_Delivered_PJ, Delivered_PJ, NonPlant_Share_Anchor, Plant_Need_Delivered_PJ.""",
             """    Plant_Delivered_PJ, NonPlant_Delivered_PJ, Backstop_Delivered_PJ, Delivered_PJ, NonPlant_Share_Anchor,
    NonPlant_Most_PJ, Plant_Need_Delivered_PJ."""))
for a, b in REPL:
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)
p.write_bytes(s.encode('utf-8'))
print('patched')
