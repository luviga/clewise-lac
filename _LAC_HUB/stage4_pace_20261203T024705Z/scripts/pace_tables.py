"""Step 2 tables of LAC_STAGE4_PACE, from the OPT run (stage4_apply.py opt --classes-out work/opt_classes.csv
--sets-out work/opt_sets.csv) and from stage4_apply.pathway_pace on the FINAL files. Run after headroom_pace.py
(which writes build_rate_headroom.csv and an older form of pace_against_pathways.csv that this script replaces).

  opt_build_limits.csv      the columns of LAC_STAGE4_FIX plus pathway_pace_gw, pathway_scenario, pathway_year and
                            limit_basis (record, pathway, committed build, existing lower limit)
  pace_limits_by_group.csv  country, model, group, technologies, record limit, pathway pace with its scenario and
                            year, limit written, limit at the head (the record of the head rule, from the
                            opt_build_limits.csv of LAC_STAGE4_FIX)
  pace_against_pathways.csv the rows of LAC_STAGE4_FIX plus the new limit of the group, the first projection year
                            flag and above_new_limit; rows are also compared with that job's table (same FINAL files)
Usage: python -I pace_tables.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter, defaultdict

from keydiff import read

ROOT, JOB = M.ROOT, M.JOB
FIX = ROOT / "_LAC_HUB" / "stage4_fix_20261203T013100Z"
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402
from gates import gmpl  # noqa: E402

LAST = int(LT.controller("history_end_year"))
BASIS = {"committed build above the limit": "committed build", "file maximum below the limit kept":
         "existing lower limit"}


def write(name, rows, fields):
    with open(JOB / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


def r6(x):
    return "" if x in ("", None) else round(float(x), 6)


def main():
    classes = list(csv.DictReader(open(JOB / "work" / "opt_classes.csv", encoding="utf-8")))
    sets = defaultdict(dict)
    for r in csv.DictReader(open(JOB / "work" / "opt_sets.csv", encoding="utf-8")):
        if r["rule"] == "OPT7":
            sets[r["model"]][r["technology"]] = dict(x.split("=", 1) for x in r["details"].split(";") if x)
    head = {}
    for r in csv.DictReader(open(FIX / "opt_build_limits.csv", encoding="utf-8")):
        head.setdefault((r["model"], r["group"]), r["record_limit_gw"])
    head_keys = {(r["model"], r["technology"], r["year"]): float(r["value_written_gw"])
                 for r in csv.DictReader(open(FIX / "opt_build_limits.csv", encoding="utf-8"))}
    build, bygroup, pace_rows = [], [], []
    for m in S4.models(ROOT):
        mod, c = m["model"], m["country"]
        rows7 = [r for r in classes if r["model"] == mod and r["rule"] == "OPT7"]
        if rows7:
            bf = read(S4.data_path(ROOT, m, LT.scenario("base")), m["path"])
            mi = bf.params.get("TotalAnnualMinCapacityInvestment")
            for r in rows7:
                k = tuple(r["key"].split("|"))
                t, d = r["technology"], sets[mod][r["technology"]]
                build.append(dict(model=mod, technology=t, group=d["group"], year=r["year"],
                                  record_limit_gw=r6(d["record_gw"]),
                                  committed_build_gw=mi.values.get(k, mi.default) if mi is not None else "",
                                  value_written_gw=round(float(r["opt_value"]), 6), guard=r["guard"] or "none",
                                  pathway_pace_gw=r6(d["pathway_pace_gw"]), pathway_scenario=d["pathway_scenario"],
                                  pathway_year=d["pathway_year"],
                                  limit_basis=BASIS.get(r["guard"], d["limit_basis"]),
                                  value_at_head_gw=head_keys.get((mod, t, r["year"]), "")))
        if m["kind"] != "energy":
            continue
        groups = S4.build_rate_groups(ROOT, c)
        dims = gmpl.model_dims(str(ROOT / m["path"] / "OSeMOSYS_Model.txt"))
        views = {sc: S4.pace_view(S4.data_path(ROOT, m, sc), dims) for sc in LT.scenarios("in_use")}
        pace, rows = S4.pathway_pace(views, groups, LAST)
        lim = {}
        for g, (techs, rec) in groups.items():
            pc = pace.get(g)
            lim[g], basis = S4.group_limit(rec, pc[0] if pc else None)
            present = [t for t in techs if any(t in v.techs for v in views.values())]
            bygroup.append(dict(country=c, model=mod, group=g, technologies="|".join(techs),
                                technologies_in_model="|".join(present), record_limit_gw=r6(rec),
                                pathway_pace_gw=r6(pc[0]) if pc else "", pathway_scenario=pc[1] if pc else "",
                                pathway_year=pc[2] if pc else "", limit_written_gw=r6(lim[g]),
                                limit_basis=basis or "no limit", limit_at_head_gw=r6(head.get((mod, g), "")) or "",
                                limit_rose="yes" if lim[g] is not None and (rec is None or lim[g] > rec + 1e-12)
                                else ""))
        for r in rows:
            b, nl, rec = r["build_needed_gw"], lim[r["group"]], r["record_limit_gw"]
            pace_rows.append(dict(country=c, model=mod, scenario=r["scenario"], group=r["group"], year=r["year"],
                                  capacity_needed_gw=round(r["capacity_needed_gw"], 6),
                                  increase_gw=round(r["increase_gw"], 6),
                                  residual_fall_gw=round(r["residual_fall_gw"], 6),
                                  build_needed_gw=round(b, 6), record_limit_gw=r6(rec),
                                  above_record="yes" if rec is not None and b > rec + 1e-9 else "",
                                  new_limit_gw=r6(nl), first_projection_year="yes" if r["first_projection_year"]
                                  else "", above_new_limit="yes" if nl is not None and b > nl + 1e-9 else ""))
    write("opt_build_limits.csv", build, list(build[0]))
    write("pace_limits_by_group.csv", bygroup, list(bygroup[0]))
    # same rows as the table of LAC_STAGE4_FIX (same FINAL files, the computation moved into stage4_apply.py)
    old = {(r["model"], r["scenario"], r["group"], r["year"]): r
           for r in csv.DictReader(open(FIX / "pace_against_pathways.csv", encoding="utf-8"))}
    new = {(r["model"], r["scenario"], r["group"], r["year"]): r for r in pace_rows}
    diff = [k for k in set(old) | set(new) if k not in old or k not in new or any(
        abs(float(old[k][f] or 0) - float(new[k][f] or 0)) > 1e-9 for f in
        ("capacity_needed_gw", "increase_gw", "residual_fall_gw", "build_needed_gw", "record_limit_gw"))
        or old[k]["above_record"] != new[k]["above_record"]]
    print("pace rows", len(pace_rows), "LAC_STAGE4_FIX rows", len(old), "rows that differ", len(diff))
    write("pace_against_pathways.csv", pace_rows, list(pace_rows[0]))
    after = [r for r in pace_rows if not r["first_projection_year"]]
    print("above record", sum(bool(r["above_record"]) for r in pace_rows),
          Counter(r["scenario"] for r in pace_rows if r["above_record"]))
    print("after the first projection year: above record", sum(bool(r["above_record"]) for r in after),
          "above new limit", sum(bool(r["above_new_limit"]) for r in after))
    print("first projection year above new limit", sum(bool(r["above_new_limit"]) for r in pace_rows
                                                       if r["first_projection_year"]))
    print("basis", Counter(r["limit_basis"] for r in build))
    print("groups", Counter(r["limit_basis"] for r in bygroup), "rose", sum(r["limit_rose"] == "yes" for r in bygroup))


if __name__ == "__main__":
    main()
