"""One-off patch of the suite for the Stage 4 files of LAC_RUN_FIX: R13 reads LTSOPT against LTS (its base since D3),
R4 leaves out the build limits of power plants that OPT rule 8 writes in the years up to the start year (as R14 does),
P1 never raises the least activity of a technology that charges or discharges storage (a year's charge and discharge
need not balance, the storage level carries the rest). Run once: python -I patch_gates_stage4.py <repo root>."""
import sys
from pathlib import Path

root = Path(sys.argv[1])


def patch(rel, pairs):
    p = root / rel
    s = p.read_text(encoding='utf-8')
    for a, b in pairs:
        assert s.count(a) == 1, (rel, a[:80])
        s = s.replace(a, b)
    p.write_bytes(s.encode('utf-8'))


patch('gates/standard.py', [
    ('''    below placeholder_cost_at_or_below in any of those years. Such a technology must keep its BAU limits (OPT rule 3).
    roles: {scenario: role} of the scenario catalogue."""
    thr, root = ctx["thr"], ctx["root"]
    base = ctx["base"]
    if base not in views:
        return''', '''    below placeholder_cost_at_or_below in any of those years. Such a technology must keep its BAU limits (OPT rule 3).
    roles: {scenario: role} of the scenario catalogue. The base of a file of role lts_optimal is the scenario of role
    lts (LTSOPT is written from LTS since LAC_RUN_FIX, decision D3 of 6 December 2026)."""
    thr, root = ctx["thr"], ctx["root"]
    base0 = ctx["base"]
    lts = next((s for s, r in roles.items() if r == "lts"), None)
    if base0 not in views:
        return'''),
    ('''    pre = _power_plant_prefixes(root)
    vb = views[base]
    rd = ValueReader(ctx)
    for sc, v in views.items():
        if roles.get(sc) not in ("opt", "lts_optimal"):
            continue
        released = defaultdict(list)''', '''    pre = _power_plant_prefixes(root)
    rd = ValueReader(ctx)
    for sc, v in views.items():
        if roles.get(sc) not in ("opt", "lts_optimal"):
            continue
        base = lts if (roles.get(sc) == "lts_optimal" and lts in views) else base0
        vb = views[base]
        released = defaultdict(list)'''),
    ('''    cls = WARN if (ctx["point"] == "b1" and stage3_model) else FAIL
    note = (" (the pipeline equalises history later with the scenario_rules.py history rule; checked as FAIL at "
            "the final point)") if cls == WARN else ""
    for name, sets in dims.items():
        if "YEAR" not in sets:
            continue
        yi = sets.index("YEAR")
        for sc in scen:
            if sc == base:
                continue''', '''    cls = WARN if (ctx["point"] == "b1" and stage3_model) else FAIL
    note = (" (the pipeline equalises history later with the scenario_rules.py history rule; checked as FAIL at "
            "the final point)") if cls == WARN else ""
    rule8 = ctx.get("_rule8", set())  # Stage 4 files whose history build limits OPT rule 8 writes (left out)
    plants = _power_plant_prefixes(ctx["root"])
    for name, sets in dims.items():
        if "YEAR" not in sets:
            continue
        yi = sets.index("YEAR")
        ti = sets.index("TECHNOLOGY") if "TECHNOLOGY" in sets else None
        for sc in scen:
            if sc == base:
                continue
            skip8 = sc in rule8 and name == "TotalAnnualMaxCapacityInvestment" and ti is not None'''),
    ('''            for k in keys:
                if int(k[yi]) > last:
                    continue
                a = rd.get(pb, name, k)
                b = rd.get(ps, name, k)
                if not rd.equal(name, a, b):
                    grp[k[:yi] + k[yi + 1:]].append((k[yi], a, b))''', '''            for k in keys:
                if int(k[yi]) > last:
                    continue
                if skip8 and str(k[ti]).strip().upper().startswith(plants):
                    continue
                a = rd.get(pb, name, k)
                b = rd.get(ps, name, k)
                if not rd.equal(name, a, b):
                    grp[k[:yi] + k[yi + 1:]].append((k[yi], a, b))'''),
])
patch('gates/run.py', [
    ('''        main_views = {s: v for s, v in views.items() if s not in s4}
''', '''        main_views = {s: v for s, v in views.items() if s not in s4}
        roles_ = {r["scenario"]: r["role"] for r in C.catalogue(root)}
        cr["_rule8"] = {s for s in s4 if roles_.get(s) in ("opt", "lts_optimal")
                        or roles_.get(s4.get(s)) in ("opt", "lts_optimal")}  # OPT rule 8 writes history build limits
'''),
])
patch('gates/layers.py', [
    ('''    dem = {f: v.demand(f, y) for f in v.fuels}
    thr = v.thr
    fuels = set(prod) | set(use) | {f for f in dem if dem[f] > 0}
''', '''    dem = {f: v.demand(f, y) for f in v.fuels}
    thr = v.thr
    fuels = set(prod) | set(use) | {f for f in dem if dem[f] > 0}
    # technologies that charge or discharge storage: a year's charge and discharge need not balance (the storage
    # level carries the rest), so their least activity is never raised by the propagation (LAC_RUN_FIX)
    sto_t = set()
    for name in ("TechnologyToStorage", "TechnologyFromStorage"):
        p = v.d.params.get(name)
        if p is not None:
            sto_t |= {k[1] for k, x in p.values.items() if x and x > 0}
'''),
    ('''                for i, (q, rq) in enumerate(P):
                    others = sum(hi[t] * r for j, (t, r) in enumerate(P) if j != i)''', '''                for i, (q, rq) in enumerate(P):
                    if q in sto_t:
                        continue
                    others = sum(hi[t] * r for j, (t, r) in enumerate(P) if j != i)'''),
])
print('patched')
