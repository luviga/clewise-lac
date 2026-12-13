"""Read the STATIN tables saved from the statistics institute's site into work/ CSVs.
t50: annual rate of growth at constant (2015) prices (row Gross Domestic Product at constant prices).
t48: main aggregates, GDP at constant prices (levels, to recompute the growth rates).
q56: fiscal-year total value added at constant (2015) prices; column y is the fiscal year ending March y.
Each frame page names 'Statistical Institute of Jamaica' as publisher."""
import csv, html, re
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
D = JOB / "downloads" / "statin"
W = JOB / "work"


def cells(name):
    h = (D / name).read_text(encoding="utf-8", errors="replace")
    assert "Statistical Institute of Jamaica" in h, name
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", "", h)
    t = html.unescape(re.sub(r"<[^>]+>", "|", t))
    return [c.strip() for c in re.split(r"\s*\|[\s|]*", t) if c.strip()]


def row(cs, label, n):
    i = next(k for k, c in enumerate(cs) if c.upper().replace("  ", " ") == label.upper())
    return [float(v.replace(",", "")) for v in cs[i + 1:i + 1 + n]]


def years(cs):
    i = cs.index("Data Table by dataZoa")
    ys = []
    for c in cs[i + 1:]:
        if re.fullmatch(r"\d{4}", c):
            ys.append(int(c))
        else:
            break
    return ys


out = []
c50 = cells("t50_frame.html"); y50 = years(c50)
g50 = row(c50, "GROSS DOMESTIC PRODUCT AT CONSTANT PRICES", len(y50))
c48 = cells("t48_frame.html"); y48 = years(c48)
l48 = row(c48, "Gross Domestic Product at constant prices", len(y48))
lv = dict(zip(y48, l48))
for y, g in zip(y50, g50):
    rec = round((lv[y] / lv[y - 1] - 1) * 100, 2)
    out.append(dict(table="annual 50", measure="GDP at constant (2015) prices, calendar year", year=y, growth_pct=g,
                    recomputed_from_levels=rec, level_million_jmd=lv[y]))
cq = cells("q56_frame.html"); yq = years(cq)
vq = row(cq, "Total Value Added at Basic Prices", len(yq))
for k in range(1, len(yq)):
    out.append(dict(table="quarterly 56", measure="total value added at constant (2015) prices, fiscal year %d/%02d" % (yq[k] - 1, yq[k] % 100),
                    year=yq[k] - 1, growth_pct="", recomputed_from_levels=round((vq[k] / vq[k - 1] - 1) * 100, 2), level_million_jmd=vq[k]))
with open(W / "statin_gdp.csv", "w", newline="\n", encoding="utf-8") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(out[0].keys()), lineterminator="\n")
    wr.writeheader()
    wr.writerows(out)
for r in out:
    print(r)
