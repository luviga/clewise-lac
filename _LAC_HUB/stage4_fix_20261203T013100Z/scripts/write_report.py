"""Fill the REPORT template (work/report_template.md) with the tables of the job folder and write
REPORT_LAC_STAGE4_FIX_<stamp>.md. Markers: {{BUILD}} {{ZERO}} {{NOCOST}} {{TRANS}} {{PACE}} {{GLPSOL}}
{{GLPSOL_SHORT}} {{COMMITS}} (commit titles from work/commits.txt, one per line).
Usage: python -I write_report.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
from collections import Counter, defaultdict

ROOT, JOB = M.ROOT, M.JOB


def rows(name, folder=JOB):
    return list(csv.DictReader(open(folder / name, encoding="utf-8")))


def table(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in body]
    return "\n".join(out)


def build():
    body = []
    for r in rows("build_rate_limits.csv", ROOT / "config" / "scenarios" / "rules"):
        loc = r["note"].split(":")[0] if r["largest_addition_mw"] else r["note"]
        body.append((r["country"], r["technology_group"], r["technologies"].replace("|", ", "),
                     r["largest_addition_mw"] or "none", r["year_of_addition"], r["source_id"], loc))
    return table(["Country", "Group", "Plants", "MW", "Year", "Source", "Locator"], body)


def zero():
    return table(["Model", "Technology", "Compiled BAU", "BAU FINAL", "OPT"],
                 [(r["model"], r["technology"], r["compiled_bau"], r["bau_final"], r["opt"])
                  for r in rows("opt_zero_capacity.csv")])


def nocost():
    return table(["Model", "Technology", "Lowest CapitalCost after 2024", "Keys kept"],
                 [(r["model"], r["technology"], r["lowest_capital_cost_after_history"], r["keys_kept"])
                  for r in rows("opt_no_cost.csv")])


def trans():
    d = defaultdict(list)
    for r in rows("opt_transport_structure.csv"):
        d[(r["model"], r["rule"])].append(r)
    body = []
    for (m, ru), rs in d.items():
        names = ", ".join(x["technology"] for x in rs) if ru == "OPT6a" else f"{len(rs)} technologies"
        body.append((m, ru, names, sum(int(x["keys_kept"]) for x in rs)))
    return table(["Model", "Rule", "Technologies", "Keys kept"], body)


def pace():
    g = defaultdict(list)
    for r in rows("pace_against_pathways.csv"):
        if r["above_record"] == "yes":
            g[(r["country"], r["scenario"], r["group"])].append(
                (int(r["year"]), float(r["build_needed_gw"]), float(r["record_limit_gw"])))
    body = []
    for k, v in sorted(g.items()):
        v.sort()
        mx = max(v, key=lambda x: x[1])
        yrs = ", ".join(str(y[0]) for y in v) if len(v) <= 4 else f"{len(v)} years, {v[0][0]} to {v[-1][0]}"
        body.append((k[0], k[1], k[2], yrs, f"{mx[1] * 1000:.1f} ({mx[0]})", f"{mx[2] * 1000:.1f}"))
    return table(["Country", "Scenario", "Group", "Years above the record", "Largest build needed, MW (year)",
                  "Record, MW"], body)


def glpsol():
    rs = rows("glpsol_check_all.csv")
    c = Counter((r["kind"], r["translation"]) for r in rs)
    short = (f"`glpsol --check` translates {sum(v for (k, t), v in c.items() if t == 'translated')} of {len(rs)} "
             f"files ({c[('final', 'translated')]} base FINAL, {c[('stage4', 'translated')]} Stage 4).")
    by = defaultdict(dict)
    for r in rs:
        by[r["model"]][r["scenario"] if r["kind"] == "stage4" else r["scenario"] + " FINAL"] = \
            (r["translation"], r["rows"], r["columns"])
    body = []
    for m, d in by.items():
        for s, (t, ro, co) in d.items():
            body.append((m, s, t, f"{int(ro):,}" if ro else "", f"{int(co):,}" if co else ""))
    return short, table(["Model", "File", "Result", "Rows", "Columns"], body)


def main():
    s = open(JOB / "work" / "report_template.md", encoding="utf-8").read()
    short, gl = glpsol()
    commits = open(JOB / "work" / "commits.txt", encoding="utf-8").read().strip().splitlines() \
        if (JOB / "work" / "commits.txt").exists() else ["(commits not made yet)"]
    rep = {"{{BUILD}}": build(), "{{ZERO}}": zero(), "{{NOCOST}}": nocost(), "{{TRANS}}": trans(),
           "{{PACE}}": pace(), "{{GLPSOL}}": gl, "{{GLPSOL_SHORT}}": short,
           "{{COMMITS}}": "\n".join(f"{i}. {c}" for i, c in enumerate(commits, 1))}
    for k, v in rep.items():
        s = s.replace(k, v)
    assert "{{" not in s
    out = JOB / f"REPORT_LAC_STAGE4_FIX_{JOB.name.split('_')[-1]}.md"
    open(out, "w", encoding="utf-8", newline="\n").write(s)
    print(out.name, len(s.splitlines()), "lines")


if __name__ == "__main__":
    main()
