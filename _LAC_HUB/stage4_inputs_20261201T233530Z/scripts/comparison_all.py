"""Step 5 (D4): one table of published sector totals against the models, from the four published_totals_comparison.csv
tables of the merged jobs. One output row per input row; nothing is dropped.

Rules (recorded in GAPS):
  * scenario: the table's own scenario column (rules_fix2); otherwise NDC for rows from an NDC document and LTS for
    rows from a long-term document (Costa Rica figure 8 levels, Guatemala ENDBE);
  * modelled value: the model column of that scenario (NDC or LTS); a 'reference' row takes the NDC column the origin
    table compared it with;
  * unit: the published value keeps its printed unit; the modelled value is converted to it (kt and Mt of CO2e);
    a row whose units cannot be made the same keeps its unit and gets no difference;
  * scope: 'measure beside sector total' where the origin row says a part of a sector (one measure) is set beside the
    whole sector cut, 'same scope' where a modelled value of the same quantity exists, empty with no modelled value;
  * difference = modelled - published; percentage = difference / published x 100, only for 'same scope'.
Usage: python -I comparison_all.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import re

HUB = M.ROOT / "_LAC_HUB"
SRC = ["rules_fix2_20261130T212454Z", "sectors_cr_fix_20261130T212450Z", "sectors_gua_fix_20261130T212506Z",
       "sectors_hon_fix_20261130T212507Z"]
FIELDS = ["country", "sector", "model", "scenario", "year", "published_value", "unit", "source_id", "value_id",
          "modelled_value", "difference", "scope", "percentage", "origin_table"]
SECTOR = {"AFOLU": "AFOLU", "IPPU": "IPPU", "WASTE": "waste", "AGR": "agriculture", "USCUSS": "land use (LULUCF)"}


def read(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def num(s):
    s = str(s or "").strip()
    m = re.search(r"-?\d[\d,]*\.?\d*", s)
    if not m:
        return None
    t = m.group(0)
    if "," in t and "." not in t and re.fullmatch(r"-?\d{1,3}(,\d{3})+", t):
        t = t.replace(",", "")
    elif "," in t and "." not in t:
        t = t.replace(",", ".")
    return float(t.replace(",", ""))


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def sector_of(model, text):
    if model:
        parts = []
        for mm in model.split("+"):
            suf = mm.split("_", 1)[-1].upper()
            parts.append(SECTOR.get(suf, suf.lower()))
        return " and ".join(dict.fromkeys(parts))
    t = text.lower()
    for k, v in (("waste", "waste"), ("ippu", "IPPU"), ("cement", "IPPU"), ("forest", "land use (LULUCF)"),
                 ("land", "land use (LULUCF)"), ("livestock", "agriculture"), ("crop", "agriculture"),
                 ("agricult", "agriculture"), ("energy", "energy and cement"), ("economy", "economy-wide")):
        if k in t:
            return v
    return ""


def unit_of(text):
    t = text.lower()
    if "fraction" in t:
        return "fraction"
    if "percent" in t:
        return "percent"
    if "mtco2" in t.replace(" ", "") or "mt co2" in t or "million t" in t:
        return "Mt CO2e"
    return "kt CO2e"


def finish(out, r, modelled, unit_pub, beside, origin):
    pub = r["published_value"]
    r["unit"] = unit_pub
    r["origin_table"] = origin
    if modelled is None or pub is None:
        r.update(modelled_value="", difference="", scope="", percentage="")
    else:
        d = modelled - pub
        r["modelled_value"] = round(modelled, 4)
        r["scope"] = "measure beside sector total" if beside else "same scope"
        r["difference"] = round(d, 4)
        r["percentage"] = round(100.0 * d / pub, 2) if (not beside and pub != 0) else ""
    out.append(r)


def main():
    out = []
    counts = {}
    # 1. rules_fix2 (Dominican Republic, Ecuador, Jamaica)
    rows = read(HUB / SRC[0] / "published_totals_comparison.csv")
    counts[SRC[0]] = len(rows)
    for x in rows:
        q = x["quantity_as_printed"]
        u = unit_of(q)
        pub = num(q)
        sc = x["scenario"]
        mcol = x["model_LTS_kt"] if sc == "LTS" else x["model_NDC_kt"]
        mod = f(mcol)
        if mod is not None and u == "Mt CO2e":
            mod = mod / 1000.0
        if u in ("fraction", "percent"):
            mod = None  # the origin table holds no modelled share
        beside = "part of a sector (one PAM)" in (x.get("basis") or "")
        r = dict(country=x["country"], sector=sector_of(x.get("model", ""), q), model=x.get("model", ""),
                 scenario=sc, year=x["year"], published_value=pub, source_id=x["document"] + " " + x["page"],
                 value_id=x["value_id"])
        finish(out, r, mod, u, beside, f"{SRC[0]}/published_totals_comparison.csv")
    # 2. Costa Rica
    rows = read(HUB / SRC[1] / "published_totals_comparison.csv")
    counts[SRC[1]] = len(rows)
    for x in rows:
        lts = "Scenario 1.5" in x["quantity_as_printed"]
        sc = "LTS" if lts else "NDC"
        mod = f(x["model_LTS_kt"] if lts else x["model_NDC_kt"])
        r = dict(country="Costa Rica", sector=sector_of(x["model"], ""), model=x["model"], scenario=sc,
                 year=x["year"], published_value=f(x["published_kt_CO2e"]), source_id=x["document"] + " " + x["page"],
                 value_id=x["value_id"])
        finish(out, r, mod, "kt CO2e", False, f"{SRC[1]}/published_totals_comparison.csv")
    # 3. Guatemala (model unit Mt CO2e or percent; tonnes written in kt where the unit is Mt CO2e of a year)
    rows = read(HUB / SRC[2] / "published_totals_comparison.csv")
    counts[SRC[2]] = len(rows)
    for x in rows:
        sc = "LTS" if "ENDBE" in x["document"] else "NDC"
        mu = x["model_unit"]
        pub = f(x["published_value_model_unit"])
        mod = f(x["model_LTS"] if sc == "LTS" else x["model_NDC"])
        unit = mu
        if mu == "Mt CO2e" and "cumulative" not in x["quantity_printed"]:
            unit, pub = "kt CO2e", (pub * 1000.0 if pub is not None else None)
            mod = mod * 1000.0 if mod is not None else None
        elif mu == "Mt CO2e":
            unit = "Mt CO2e (cumulative 2019-2050)"
        r = dict(country="Guatemala", sector=sector_of(x.get("model", ""), x["quantity_printed"]), model=x.get("model", ""),
                 scenario=sc, year=x["year"], published_value=pub, source_id=x["document"] + " " + x["page"],
                 value_id=x["value_id"])
        finish(out, r, mod, unit, False, f"{SRC[2]}/published_totals_comparison.csv")
    # 4. Honduras
    rows = read(HUB / SRC[3] / "published_totals_comparison.csv")
    counts[SRC[3]] = len(rows)
    for x in rows:
        unit = x["unit"]
        pub, mod = f(x["published"]), f(x["ndc_model"])
        if "cumulative" in x["quantity"]:
            unit = unit + " (cumulative 2021-2035)"
        r = dict(country="Honduras", sector=sector_of(x["model"], x["printed"]), model=x["model"], scenario="NDC",
                 year=x["year"], published_value=pub, source_id=x["document"] + " " + x["page"],
                 value_id=x["value_id"])
        finish(out, r, mod, unit, False, f"{SRC[3]}/published_totals_comparison.csv")
    dest = M.JOB / "published_totals_comparison_all.csv"
    with open(dest, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    total = sum(counts.values())
    print(counts, "sum", total, "written", len(out), "gate", "pass" if total == len(out) else "FAIL")
    by = {}
    for r in out:
        by[r["scope"] or "no modelled value"] = by.get(r["scope"] or "no modelled value", 0) + 1
    print(by)


if __name__ == "__main__":
    main()
