"""One-off patch of stage4_apply.py for LAC_RUN_FIX step 4 (decisions D2, D3, D4 of 6 December 2026).
Run once: python -I patch_stage4.py <repo root>."""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / 'stage4_apply.py'
s = p.read_text(encoding='utf-8')


def rep(a, b, count=1):
    global s
    assert s.count(a) == count, (s.count(a), a[:90])
    s = s.replace(a, b)


# ------------------------------------------------------------------ docstring
rep('''Commands (from the repository root; nothing is solved):
  py stage4_apply.py opt                      OPT_FINAL_0 of every energy-chain model from the BAU FINAL file
  py stage4_apply.py ltsopt                   LTSOPT_FINAL_0 from the OPT file plus AnnualEmissionLimit rows on the
                                              labels of group energy_cap after history_end_year, holding placeholder
                                              values (the no-limit default) until the run writes them
  py stage4_apply.py ltsopt-limits --lts-output <glpsol -o file of the solved LTS> --country <Country>
                                              writes the LTSOPT limits of one country from the solved LTS energy
                                              emissions of the same run (used by LAC_RUN)
  py stage4_apply.py case <fuel_high|fuel_low|dry_hydro> --scenarios BAU NDC LTS ...
                                              <scenario>_<case>_FINAL_0 from the FINAL file of each named scenario''',
    '''Commands (from the repository root; nothing is solved, but OPT and LTSOPT read the solved base scenario):
  py stage4_apply.py opt                      OPT_FINAL_0 of every energy-chain model from the BAU FINAL file and the
                                              solved BAU output beside it
  py stage4_apply.py ltsopt                   LTSOPT_FINAL_0 from the LTS FINAL file and the solved LTS output beside
                                              it, by the same rules as OPT, plus AnnualEmissionLimit rows on the labels
                                              of group energy_cap after scenario_start_year: the solved LTS emissions
  py stage4_apply.py ltsopt-limits --lts-output <glpsol -o file of the solved LTS> --country <Country>
                                              writes the LTSOPT emission limits of one country again from an LTS output
  py stage4_apply.py case <fuel_high|fuel_low|dry_hydro> --scenarios BAU NDC LTS ...
                                              <scenario>_<case>_FINAL_0 from the FINAL file of each named scenario
  py stage4_apply.py base-check [--out FILE]  feasibility gate before the Stage 4 solves: every limit of each OPT and
                                              LTSOPT file is met by the solved values of its base scenario (BAU for OPT,
                                              LTS for LTSOPT) within rel_tol and solver_abs_tol; exit 1 on a failure

Release of OPT and LTSOPT (decisions D2, D3 and D4 of 6 December 2026; stage controller scenario_start_year s and
release_years N): through s the file equals its base scenario, except the build limits of power plants, which hold
the solved builds of the base scenario of those years (rule 8, no building in the past). After s a limit key of class
pin is released little by little with the factor f(y) = max(0, 1 - (y - s) / N): a lower limit or minimum capacity
is released value + f(y) x (base value - released value), never above the base value; an upper limit or maximum
capacity takes its released value. OPT rule 7 gives each plant of a plant group, after s, the larger of the group
limit shared equally among the plants of the group on the menu of the scenario, and the largest build of the plant in
any year after s in the solved base scenario.''')

# ------------------------------------------------------------------ helpers
rep('''def history_end():
    return int(LT.controller("history_end_year"))
''', '''def history_end():
    return int(LT.controller("history_end_year"))


def start_year():
    """scenario_start_year of the stage controller: the last year in which every scenario equals its base (D1)."""
    return int(LT.controller("scenario_start_year"))


def release_years():
    return int(LT.controller("release_years"))


def release_factor(y, s=None, n=None):
    """f(y) of the gradual release (D4): 1 up to the start year s, max(0, 1 - (y - s) / N) after."""
    s = start_year() if s is None else s
    n = release_years() if n is None else n
    y = int(y)
    return 1.0 if y <= s else max(0.0, 1.0 - (y - s) / float(n))


def ceil_sig(v, digits=6):
    """v rounded up at its sixth significant digit (0 stays 0)."""
    if v <= 0:
        return 0.0 if v == 0 else -ceil_sig(-v, digits)
    e = math.floor(math.log10(v)) - digits + 1
    q = 10.0 ** e
    return round(math.ceil(round(v / q, 6)) * q, max(0, -e) + 1)


def base_scenario_of(root, scenario):
    """The scenario a Stage 4 scenario is written from: the base scenario for role opt, LTS for role lts_optimal."""
    cat = catalogue(root)
    if scenario == cat["lts_optimal"]["scenario"]:
        return LT.scenario("lts")
    return LT.scenario("base")


def solved(output, variables):
    """{variable: {indices: value}} of a solved output (stage3_results.parse_glpk_output)."""
    from stage3_results import parse_glpk_output
    res = parse_glpk_output(Path(output), list(variables))
    return {v: {tuple(k): val for k, val in res[v]} for v in variables}
''')

# compiled base of the scenario
rep('''def compiled_base_path(root, m):
    """The compiled base data file of a model (Executables/<base>_0), the file before Stage 3."""
    b = LT.scenario("base")
    return root / m["path"] / "Executables" / f"{b}_0" / f"{b}_0.txt"''',
    '''def compiled_base_path(root, m, scenario=None):
    """The compiled data file of the base scenario of a model (Executables/<base>_0, the file before Stage 3), or of
    the given scenario (LTS for LTSOPT)."""
    b = scenario or LT.scenario("base")
    return root / m["path"] / "Executables" / f"{b}_0" / f"{b}_0.txt"''')

# pathway pace read after the start year
rep('''            if r["first_projection_year"] or r["build_needed_gw"] <= 0:
                continue''', '''            if int(r["year"]) <= start_year() or r["build_needed_gw"] <= 0:  # pathways read after the start year
                continue''')
rep('''    """OPT rule 7, pathway pace: {group: (GW, scenarios, year)}, the largest build needed of the group over the
    scenarios (views: {scenario: View} of their FINAL files) and every year after the first projection year, with''',
    '''    """OPT rule 7, pathway pace: {group: (GW, scenarios, year)}, the largest build needed of the group over the
    scenarios (views: {scenario: View} of their FINAL files) and every year after scenario_start_year, with''')

# computed sets: compiled file of the base scenario of the file
rep('''def computed_sets(root, m, df, classes, compiled=None):''', '''def computed_sets(root, m, df, classes, compiled=None, base_scen=None):''')
rep('''    last = history_end()
    if compiled is None:
        p = compiled_base_path(root, m)
        compiled = DataFile(p) if p.exists() else None
    techs = technologies(df)''', '''    last = history_end()
    if compiled is None:
        p = compiled_base_path(root, m, base_scen)
        compiled = DataFile(p) if p.exists() else None
    techs = technologies(df)''')

# ------------------------------------------------------------------ opt_release
a0 = s.index('def build_limit_value(limit, min_inv, file_max):')
a1 = s.index('def write_values(df, items):')
new_release = '''def build_limit_value(limit, min_inv, file_max):
    """OPT rule 7 for one technology and year: the limit of the plant, except where the base file commits a larger
    build (TotalAnnualMinCapacityInvestment above the limit: the committed build) or already holds a smaller maximum
    (TotalAnnualMaxCapacityInvestment below the limit: the file's value). Returns (value, guard)."""
    if file_max is not None and file_max < limit:
        return file_max, "file maximum below the limit kept"
    if min_inv is not None and min_inv > limit:
        return min_inv, "committed build above the limit"
    return limit, ""


def plant_build_limits(root, m, df, sets, newcap, held_zero):
    """OPT rule 7 per plant (D3): {tech: (value GW, group, group limit, plants on the menu, share term, base term)} for
    the plants of the computed rule record_or_pathway_pace. The value is the larger of (a) the group limit divided by
    the number of plants of the group on the menu of the scenario (in the data file and not held at capacity 0 by OPT
    rule 2) and (b) the largest new capacity of the plant in any year after scenario_start_year in the solved base
    scenario of the file (newcap: {(tech, year): GW})."""
    s = start_year()
    det = {}
    for rule, sel in sets.items():
        for t, d in sel.items():
            if "limit_gw" in d:
                det[t] = d
    groups = defaultdict(list)
    for t, d in det.items():
        groups[d["group"]].append(t)
    techs = set(technologies(df))
    out = {}
    for g, members in groups.items():
        lim = det[members[0]]["limit_gw"]
        menu = sorted(t for t in build_rate_groups(root, m["country"]).get(g, ([], None))[0]
                      if t in techs and t not in held_zero)
        n = max(1, len(menu))
        share = lim / n
        for t in members:
            b = max([v for (tt, y), v in newcap.items() if tt == t and y > s] or [0.0])
            out[t] = dict(value=max(share, ceil_sig(b)), group=g, group_limit_gw=lim, plants_on_menu=len(menu),
                          share_term_gw=share, base_term_gw=ceil_sig(b))
    return out


def opt_release(root, m, df, classes, digits, compiled=None, base_scen=None, newcap=None):
    """OPT (or LTSOPT) from the FINAL data of its base scenario (BAU, or LTS for LTSOPT): through scenario_start_year
    every key keeps the base value; after it a pin key is released gradually (release_factor; a lower-type limit never
    above the base value, an upper-type limit at its released value), every kept and physical key stays, and the
    computed rules apply (rule 2: plants at 0 in the compiled base keep 0; rule 7: build limits per plant). Rule 8 (no
    building in the past): every power plant gets, in every year up to the start year, TotalAnnualMaxCapacityInvestment
    equal to its solved new capacity of that year in the base scenario (newcap: {(tech, year): GW}), rounded up at
    the sixth significant digit. Returns the classification rows (one per key written or examined) and the sets."""
    s = start_year()
    base_scen = base_scen or LT.scenario("base")
    params = limit_parameters(root)
    sets = computed_sets(root, m, df, classes, compiled, base_scen)
    floors = floor_lower(root, m["country"], base_scen) if m.get("stage3") == "yes" else {}
    keys = limit_keys(df, params, s)
    have = {(p, key) for p, key, *_ in keys}
    # keys the computed rules write that the base file does not hold (the block default applies there)
    for r in classes:
        if r.get("selection") == "computed" and r.get("release_to") and r.get("_set") and r["parameter"] in params \\
                and r.get("_set_model") == m["model"]:
            for t in sorted(r["_set"]):
                for y in df.years:
                    k = (df.region, t, y)
                    if int(y) > s and (r["parameter"], k) not in have and r["parameter"] in df.blocks:
                        keys.append((r["parameter"], k, t, y, df.default(r["parameter"])))
                        have.add((r["parameter"], k))
    c0 = compiled
    if c0 is None:
        p0 = compiled_base_path(root, m, base_scen)
        c0 = DataFile(p0) if p0.exists() else None
    cache = {}

    def cells(p, f=df):
        if (id(f), p) not in cache:
            cache[(id(f), p)] = f.cells(p)
        return cache[(id(f), p)]
    held_zero = {t for r in classes if r.get("computed_set") == "zero_in_compiled_base"
                 for t in sets.get(r["rule_id"], {})}
    plant_lim = plant_build_limits(root, m, df, sets, newcap or {}, held_zero)
    rows = []
    for p, key, tech, year, v in keys:
        cls = classify(classes, m["model"], p, tech)
        c = cls["class"] if cls else "physical"
        basis = cls["basis"] if cls else "no traceable origin: kept as physical"
        rel = cls.get("release_to", "") if cls else ""
        new, guard, f = v, "", ""
        if c == "pin":
            if rel == "floor_lower":
                released = round(floors.get(tech, {}).get(int(year), 0.0), digits) if year else 0.0
            elif is_upper(p):
                released = no_limit_default(root, m["model"], p, df)
            else:
                released = 0.0
            if is_upper(p) or not year:
                new = released
            else:
                f = release_factor(year, s)
                released = min(released, v)  # a release never tightens a lower limit
                new = math.floor((released + f * (v - released)) * 10 ** FILE_DIGITS + 1e-6) / 10 ** FILE_DIGITS
                if f >= 1.0:
                    new = v
        elif rel == "compiled_base" and c0 is not None:
            new = value_of(c0, cells(p, c0), p, key)
        elif rel == "build_rate_limit":
            lim = plant_lim[tech]["value"] if tech in plant_lim else sets[cls["rule_id"]][tech]["limit_gw"]
            mi = value_of(df, cells("TotalAnnualMinCapacityInvestment"), "TotalAnnualMinCapacityInvestment", key)
            fm = cells(p)[key][2] if key in cells(p) else None
            new, guard = build_limit_value(lim, mi, fm)
        rows.append(dict(model=m["model"], parameter=p, technology=tech, year=year, key="|".join(key), value=v,
                         cls=c, basis=basis, rule=cls.get("rule_id", "") if cls else "none", opt_value=new,
                         traced="yes" if cls else "no", selection=cls.get("selection", "pattern") if cls else "",
                         in_base_file="yes" if key in cells(p) else "no", guard=guard, release_factor=f))
    # rule 8: no building in the past
    mi_p, ma_p = "TotalAnnualMinCapacityInvestment", "TotalAnnualMaxCapacityInvestment"
    if newcap is not None and ma_p in df.blocks:
        for t in sorted(t for t in technologies(df) if is_power_plant(t)):
            for y in df.years:
                if int(y) > s:
                    continue
                key = (df.region, t, y)
                v = value_of(df, cells(ma_p), ma_p, key)
                mi = value_of(df, cells(mi_p), mi_p, key) or 0.0
                new = max(ceil_sig(newcap.get((t, int(y)), 0.0)), mi)
                rows.append(dict(model=m["model"], parameter=ma_p, technology=t, year=y, key="|".join(key), value=v,
                                 cls="past", basis="rule 8: solved new capacity of the base scenario up to the start "
                                 "year (no building in the past)", rule="OPT8", opt_value=new, traced="yes",
                                 selection="computed", in_base_file="yes" if key in cells(ma_p) else "no",
                                 guard="", release_factor=""))
    write_values(df, [(r["parameter"], tuple(r["key"].split("|")), r["opt_value"]) for r in rows
                      if abs(r["opt_value"] - r["value"]) > 1e-12])
    return rows, dict(sets, _plant_limits=plant_lim)


'''
s = s[:a0] + new_release + s[a1:]

# ------------------------------------------------------------------ LTSOPT limits
rep('''def write_ltsopt_limits(ltsopt_file, glpk_output, country, out_file=None):
    """The LTS-OPT rule: AnnualEmissionLimit of each energy_cap label in every year after history_end_year = the
    solved LTS energy emissions of the label and year of the same run. Returns the values written."""
    df = DataFile(ltsopt_file)
    labels = ltsopt_labels(country)
    em = lts_emissions(glpk_output, df.region, labels)
    last = history_end()
    written = {}
    for lab in labels:
        for y in df.years:
            if int(y) > last:
                v = round(em.get((lab, int(y)), 0.0), 6)
                df.set("AnnualEmissionLimit", (df.region, lab, y), v)
                written[(lab, int(y))] = v''', '''def write_ltsopt_limits(ltsopt_file, glpk_output, country, out_file=None, df=None):
    """The LTS-OPT rule: AnnualEmissionLimit of each energy_cap label in every year after scenario_start_year = the
    solved LTS energy emissions of the label and year of the same run, rounded up at the sixth significant digit
    (through the start year the file equals LTS and needs no limit). Returns the values written."""
    own = df is None
    df = DataFile(ltsopt_file) if own else df
    labels = ltsopt_labels(country)
    em = lts_emissions(glpk_output, df.region, labels)
    s = start_year()
    written = {}
    for lab in labels:
        for y in df.years:
            if int(y) > s:
                v = ceil_sig(em.get((lab, int(y)), 0.0))
                df.set("AnnualEmissionLimit", (df.region, lab, y), v)
                written[(lab, int(y))] = v''')
rep('''    df.lines = [ln for ln in df.lines if not ln.startswith("# LTSOPT: the AnnualEmissionLimit values")]
    df._index()
    df.write(out_file or ltsopt_file)
    return written''', '''    df.lines = [ln for ln in df.lines if not ln.startswith("# LTSOPT: the AnnualEmissionLimit values")]
    df._index()
    if own:
        df.write(out_file or ltsopt_file)
    return written''')

# ------------------------------------------------------------------ cases after the start year
rep('''    for (tech, mode), ys in by.items():
        blend = {}''', '''    s = start_year()
    by = {k: {y: v for y, v in ys.items() if int(y) > s} for k, ys in by.items()}  # through the start year: base
    for (tech, mode), ys in by.items():
        blend = {}''')
rep('''def apply_dry_hydro(root, m, df, cells_out=None, zero=None):
    """The dry hydro case on any base file, in every year after history_end_year: CapacityFactor of every hydro plant''',
    '''def apply_dry_hydro(root, m, df, cells_out=None, zero=None):
    """The dry hydro case on any base file, in every year after scenario_start_year: CapacityFactor of every hydro plant''')
rep('''    hyd = hydro_techs(techs, m["country"])
    last = history_end()
    digits = int(LT.controller("limit_digits", "2"))''', '''    hyd = hydro_techs(techs, m["country"])
    last = start_year()  # a case differs from its base only after the start year (D1)
    digits = int(LT.controller("limit_digits", "2"))''')

# ------------------------------------------------------------------ base check
rep('''# ------------------------------------------------------------------------------------------------ main
def log(path, rows):''', '''# ------------------------------------------------------------------------------------------------ base check
CHECK_VARS = {"TotalAnnualMaxCapacity": ("TotalCapacityAnnual", "max"),
              "TotalAnnualMinCapacity": ("TotalCapacityAnnual", "min"),
              "TotalAnnualMaxCapacityInvestment": ("NewCapacity", "max"),
              "TotalAnnualMinCapacityInvestment": ("NewCapacity", "min"),
              "TotalTechnologyAnnualActivityUpperLimit": ("TotalTechnologyAnnualActivity", "max"),
              "TotalTechnologyAnnualActivityLowerLimit": ("TotalTechnologyAnnualActivity", "min"),
              "TotalTechnologyModelPeriodActivityUpperLimit": ("TotalTechnologyModelPeriodActivity", "max"),
              "TotalTechnologyModelPeriodActivityLowerLimit": ("TotalTechnologyModelPeriodActivity", "min"),
              "AnnualEmissionLimit": ("AnnualEmissions", "max"),
              "ModelPeriodEmissionLimit": ("ModelPeriodEmissions", "max")}


def base_check(root, m, scen, data, base_data, base_output, thr):
    """Rows of the feasibility gate for one OPT or LTSOPT file: every explicit limit of the parameters of CHECK_VARS
    (limit_parameters of the thresholds table and the emission limits) against the solved value of its base scenario.
    A limit is met when the solved value lies on the right side within rel_tol x |limit| + solver_abs_tol; a limit
    at or above the declared no-limit value is met. Every failing key and every key whose value differs from the base
    file is written; the others are counted."""
    rel, ab = float(thr["rel_tol"]), float(thr["solver_abs_tol"])
    df, bf = DataFile(data), DataFile(base_data)
    want = {CHECK_VARS[p][0] for p in CHECK_VARS if p in df.blocks}
    sol = solved(base_output, sorted(want))
    rows, n, nfail = [], 0, 0
    for p, (var, side) in CHECK_VARS.items():
        if p not in df.blocks:
            continue
        nolim = no_limit_default(root, m["model"], p, df)
        bcells = bf.cells(p)
        for key, (_, _, lim) in df.cells(p).items():
            if side == "max" and lim >= min(nolim, float(thr["no_limit_at_or_above"])):
                continue
            n += 1
            v = sol[var].get(tuple(key), 0.0)
            tol = rel * abs(lim) + ab
            ok = v <= lim + tol if side == "max" else v >= lim - tol
            base_v = bcells[key][2] if key in bcells else bf.default(p)
            changed = base_v is None or abs(lim - base_v) > 1e-12
            if not ok:
                nfail += 1
            if not ok or changed:
                rows.append(dict(model=m["model"], scenario=scen, parameter=p, key="|".join(key), limit=lim,
                                 base_value=round(v, 9), side=side, limit_in_base_file=base_v,
                                 result="met" if ok else "FAIL"))
    return rows, n, nfail


# ------------------------------------------------------------------------------------------------ main
def log(path, rows):''')

# ------------------------------------------------------------------ main
rep('''    ap.add_argument("command", choices=["opt", "ltsopt", "ltsopt-limits", "case"])''',
    '''    ap.add_argument("command", choices=["opt", "ltsopt", "ltsopt-limits", "case", "base-check"])''')
rep('''    ap.add_argument("--log", default="", help="CSV file to append one line per file written")''',
    '''    ap.add_argument("--log", default="", help="CSV file to append one line per file written")
    ap.add_argument("--out", default="", help="base-check: CSV of the checked keys that fail or differ from the base")
    ap.add_argument("--limits-out", default="", help="opt and ltsopt: CSV of the build limit of every plant (rule 7)")''')
a0 = s.index('    if a.command == "opt":')
a1 = s.index('    elif a.command == "ltsopt-limits":')
new_main = '''    if a.command in ("opt", "ltsopt"):
        classes = load_classes(root)
        digits = int(LT.controller("limit_digits", "2"))
        name = opt if a.command == "opt" else ltsopt
        bsc = base_scenario_of(root, name)
        allrows, allsets, lims = [], [], []
        for m in ms:
            src = data_path(root, m, bsc)
            df = DataFile(src)
            outp = src.with_name(src.stem + "_output.txt")
            if not outp.exists():
                raise SystemExit(f"{m['model']}: no solved {bsc} output {outp.name}; the base scenario is solved first")
            sol = solved(outp, ["NewCapacity"])["NewCapacity"]
            newcap = {(k[1], int(k[2])): v for k, v in sol.items()}
            classes = load_classes(root)
            rows, sets = opt_release(root, m, df, classes, digits, base_scen=bsc, newcap=newcap)
            note_extra = ""
            if a.command == "ltsopt" and (m.get("stage3") == "yes" or m["kind"] == "energy"):
                w = write_ltsopt_limits(None, outp, m["country"], df=df)
                note_extra = f"; {len(w)} emission limits from the solved {bsc}"
            allrows += rows
            for t, d in sorted(sets.pop("_plant_limits").items()):
                lims.append(dict(model=m["model"], scenario=name, technology=t, **d))
            for rule, sel in sets.items():
                for t, det in sorted(sel.items()):
                    allsets.append(dict(model=m["model"], rule=rule, technology=t,
                                        details=";".join(f"{k}={v}" for k, v in det.items())))
            dst = out_path(root, m, name)
            df.write(dst)
            n = sum(1 for r in rows if abs(r["opt_value"] - r["value"]) > 1e-12)
            cnt = {c: sum(r["cls"] == c for r in rows) for c in ("pin", "physical", "kept", "past")}
            out.append(dict(command=a.command, model=m["model"], scenario=name, file=dst.relative_to(root).as_posix(),
                            changed=n, note=", ".join(f"{v} {k} keys" for k, v in cnt.items()) + note_extra))
            print(out[-1], flush=True)
        for f, data in ((a.classes_out, allrows), (a.sets_out, allsets), (a.limits_out, lims)):
            if f and data:
                with open(f, "w", newline="", encoding="utf-8") as fh:
                    w = csv.DictWriter(fh, fieldnames=list(data[0]), lineterminator="\\n")
                    w.writeheader()
                    w.writerows(data)
    elif a.command == "base-check":
        thr = thresholds(root)
        allrows, bad = [], 0
        for name in (opt, ltsopt):
            bsc = base_scenario_of(root, name)
            for m in ms:
                data, bdata = out_path(root, m, name), data_path(root, m, bsc)
                outp = bdata.with_name(bdata.stem + "_output.txt")
                if not data.exists() or not outp.exists():
                    out.append(dict(command="base-check", model=m["model"], scenario=name, file="", changed=0,
                                    note="no data file or no solved base output"))
                    bad += 1
                    continue
                rows, n, nfail = base_check(root, m, name, data, bdata, outp, thr)
                allrows += rows
                bad += nfail
                out.append(dict(command="base-check", model=m["model"], scenario=name,
                                file=data.relative_to(root).as_posix(), changed=nfail,
                                note=f"{n} limits checked against the solved {bsc}, {nfail} not met"))
                print(out[-1], flush=True)
        if a.out:
            with open(a.out, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=["model", "scenario", "parameter", "key", "limit", "base_value",
                                                   "side", "limit_in_base_file", "result"], lineterminator="\\n")
                w.writeheader()
                w.writerows(allrows)
        log(a.log, out)
        if bad:
            raise SystemExit(1)
        return
'''
s = s[:a0] + new_main + s[a1:]
p.write_bytes(s.encode('utf-8'))
print('patched')
