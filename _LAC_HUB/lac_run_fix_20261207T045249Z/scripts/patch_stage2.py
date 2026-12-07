"""One-off patch of stage2_apply_v2.py for LAC_RUN_FIX step 3.3: the plant generation the controller shares multiply
in a year after history_end_year is the generation the demand of that year needs with the controller's mix.
Run once: python -I patch_stage2.py <repo root>."""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / 'stage2_apply_v2.py'
s = p.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)


rep('''def recalc_limits(s2_shares, s1_data, total_gen, years):
    """Recalculate lower = share × total_gen, upper = max(lower×1.05, s1_upper)."""
    s2_lower = {}
    s2_upper = {}
''', '''def load_delivery(stage0_denominators_path):
    """Plant need and delivery factors of the Stage 0 solves (stage0_collect_outputs.delivery; LAC_RUN_FIX step 3):
    ({(country, scenario, year): delivered PJ the plants must supply}, {(country, scenario, year): {tech: factor}}).
    Empty when Stage 0 wrote neither (an older Stage 0 output)."""
    need, fac = {}, defaultdict(dict)
    try:
        dd = pd.read_excel(stage0_denominators_path, sheet_name="ALL")
    except (ValueError, FileNotFoundError):
        return need, fac
    if "Plant_Need_Delivered_PJ" not in dd.columns:
        return need, fac
    for _, r in dd.iterrows():
        if r["Plant_Need_Delivered_PJ"] == r["Plant_Need_Delivered_PJ"]:
            need[(r["Country"], str(r["Scenario"]).replace("_S0", ""), int(r["Year"]))] = float(r["Plant_Need_Delivered_PJ"])
    f = Path(stage0_denominators_path).with_name("STAGE0_DELIVERY.csv")
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            fac[(r["Country"], str(r["Scenario"]).replace("_S0", ""), int(r["Year"]))][str(r["Technology"])] = \\
                float(r["Delivery_Factor"])
    return need, fac


def needed_lower(c, s, y, shares, tg, need, fac):
    """Lower limits {tech: PJ} of one country, scenario and year after history_end_year whose output delivers the
    plant need of the year (LAC_RUN_FIX step 3, decision D2: the generation the controller shares multiply is the
    generation the demand of that year needs). A plant of the FROZEN sheet keeps share x total generation (its frozen
    output); every other plant gets share x total generation x k, one factor k for the year, so that the sum over the
    plants of delivery factor x lower limit equals the plant need; a plant whose lower limit would fall below its
    floor (FLOOR_PJ: frozen output or committed build) keeps the floor and k is found again for the others. None
    when the year has no plant need or no factor can meet it (then lower = share x total generation)."""
    nd = need.get((c, s, y))
    e = fac.get((c, s, y), {})
    if nd is None or tg <= 0:
        return None
    frozen = {r["Tech"] for r in FROZEN if r["Country"] == c and r["Scenario"] == s}
    lo = {t: sh * tg for t, sh in shares.items()}
    scaled = {t for t in shares if t not in frozen and shares[t] > 0}
    for _ in range(len(shares) + 1):
        fixed = sum(e.get(t, 1.0) * lo[t] for t in shares if t not in scaled)
        base = sum(e.get(t, 1.0) * shares[t] * tg for t in scaled)
        if base <= 0:
            return None
        k = (nd - fixed) / base
        if k <= 0:
            return None
        low = {t for t in scaled if shares[t] * tg * k < FLOOR_PJ.get((c, s, t), {}).get(y, 0.0) - 1e-9}
        for t in scaled:
            lo[t] = shares[t] * tg * k
        if not low:
            return lo
        for t in low:
            lo[t] = FLOOR_PJ[(c, s, t)][y]
        scaled -= low
    return lo


def recalc_limits(s2_shares, s1_data, total_gen, years, need=None, fac=None):
    """Recalculate lower = share × total_gen, upper = max(lower×1.05, s1_upper). In a year after history_end_year the
    lower limits are the ones that deliver the plant need of the Stage 0 solve with the controller's shares
    (needed_lower), when Stage 0 wrote it."""
    s2_lower = {}
    s2_upper = {}
    need, fac = need or {}, fac or {}
    last = int(LT.controller("history_end_year"))
    by_csy = defaultdict(dict)
    for (c, s, t), ys in s2_shares.items():
        for y in years:
            by_csy[(c, s, y)][t] = ys.get(y, 0.0)
    needed = {}
    for (c, s, y), shares in by_csy.items():
        if y > last:
            lo = needed_lower(c, s, y, shares, total_gen.get((c, s, y), 0.0), need, fac)
            if lo is not None:
                for t, v in lo.items():
                    needed[(c, s, t, y)] = v
''')
rep('''            share = year_shares.get(y, 0.0)
            tg = total_gen.get((c, s, y), 0.0)
            lo = share * tg
''', '''            share = year_shares.get(y, 0.0)
            tg = total_gen.get((c, s, y), 0.0)
            lo = needed.get((c, s, t, y), share * tg)
''')
rep('''    print("\\n[6/6] Recalculating limits + writing...")
    s2_lower, s2_upper = recalc_limits(s2_shares, s1_data, total_gen, years)
''', '''    print("\\n[6/6] Recalculating limits + writing...")
    need, fac = load_delivery(args.stage0_denom) if args.stage0_denom.exists() else ({}, {})
    print(f"  Plant need of the Stage 0 solves: {len(need)} (c,s,y) entries (generation the demand needs, step 3)")
    s2_lower, s2_upper = recalc_limits(s2_shares, s1_data, total_gen, years, need, fac)
''')
p.write_bytes(s.encode('utf-8'))
print('patched')
