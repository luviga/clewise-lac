"""Step 2 patch of the suite (F1 of 7 December 2026): at the final point, R4 and R14 leave out the build limit keys
that rule 8 (stage4_apply.hold_base) writes up to the start year: TotalAnnualMaxCapacityInvestment and
TotalAnnualMinCapacityInvestment of every technology, in the NDC and LTS FINAL files and in every Stage 4 file (OPT,
LTSOPT and the cases). base-check proves that the solved base meets them. Applied once to the tracked files."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402


def patch(path, pairs):
    p = M.ROOT / path
    s = p.read_bytes().decode('utf-8')
    crlf = '\r\n' in s
    if crlf:
        s = s.replace('\r\n', '\n')
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:100])
        s = s.replace(a, b)
    if crlf:
        s = s.replace('\n', '\r\n')
    p.write_bytes(s.encode('utf-8'))
    print('patched', path)


patch('gates/run.py', [
    ("""        cr["_rule8"] = {s for s in s4 if roles_.get(s) in ("opt", "lts_optimal")
                        or roles_.get(s4.get(s)) in ("opt", "lts_optimal")}  # OPT rule 8 writes history build limits""",
     """        # rule 8 (stage4_apply.hold_base) writes the build limits up to the start year: OPT and LTSOPT, and since
        # LAC_RUN_FIX2 (F1 of 7 December 2026) the NDC and LTS FINAL files and every case
        cr["_rule8"] = set(s4) | ({s for s in main_views if s != base} if point == "final" else set())
        cr["_emission_limit"] = {s for s in s4 if roles_.get(s) in ("opt", "lts_optimal")
                                 or roles_.get(s4.get(s)) in ("opt", "lts_optimal")}  # LTS-OPT limit (solved LTS)"""),
])

patch('gates/standard.py', [
    ("""    rule8 = ctx.get("_rule8", set())  # Stage 4 files whose history build limits OPT rule 8 writes (left out)
    plants = _power_plant_prefixes(ctx["root"])""",
     """    rule8 = ctx.get("_rule8", set())  # files whose build limits up to the start year rule 8 writes (left out)
    emlim = ctx.get("_emission_limit", rule8)  # files whose AnnualEmissionLimit is the solved LTS (left out)"""),
    ("""            skip8 = sc in rule8 and name == "TotalAnnualMaxCapacityInvestment" and ti is not None
            if sc in rule8 and name == "AnnualEmissionLimit":  # the LTS-OPT limit written from the solved LTS
                continue""",
     """            skip8 = sc in rule8 and name in RULE8_PARAMETERS and ti is not None
            if sc in emlim and name == "AnnualEmissionLimit":  # the LTS-OPT limit written from the solved LTS
                continue"""),
    ("""                if skip8 and str(k[ti]).strip().upper().startswith(plants):
                    continue""",
     """                if skip8:
                    continue"""),
    ("""def _power_plant_prefixes(root):""",
     """RULE8_PARAMETERS = ("TotalAnnualMaxCapacityInvestment", "TotalAnnualMinCapacityInvestment")


def _power_plant_prefixes(root):"""),
    ("""    out: the keys of config/scenarios/rules/start_year_exceptions.csv of the scenario, in the scenarios of roles
    opt and lts_optimal the TotalAnnualMaxCapacityInvestment of power plants (the build limits of the years up to the
    start year, which hold the solved builds of the base scenario), and in lts_optimal the AnnualEmissionLimit (the
    solved LTS emissions).\"\"\"""",
     """    out: the keys of config/scenarios/rules/start_year_exceptions.csv of the scenario, in the files that rule 8
    writes (ctx _rule8: OPT, LTSOPT and the cases, and at the final point the NDC and LTS FINAL files) the
    TotalAnnualMaxCapacityInvestment and TotalAnnualMinCapacityInvestment of every technology (the build limits of the
    years up to the start year, which hold the solved builds of BAU; decision F1 of 7 December 2026), and in
    lts_optimal the AnnualEmissionLimit (the solved LTS emissions).\"\"\""""),
    ("""    roles = {r["scenario"]: r["role"] for r in C.catalogue(root)}
    plants = _power_plant_prefixes(root)
    for sc, src in sources.items():""",
     """    roles = {r["scenario"]: r["role"] for r in C.catalogue(root)}
    rule8 = ctx.get("_rule8", set())
    for sc, src in sources.items():"""),
    ("""        opt_like = roles.get(sc) in ("opt", "lts_optimal")
        mine = [r for r in exc if r["scenario"] == sc]""",
     """        held = sc in rule8
        mine = [r for r in exc if r["scenario"] == sc]"""),
    ("""                if opt_like and name == "TotalAnnualMaxCapacityInvestment" and str(t).strip().upper().startswith(plants):
                    continue""",
     """                if held and name in RULE8_PARAMETERS:
                    continue"""),
])
