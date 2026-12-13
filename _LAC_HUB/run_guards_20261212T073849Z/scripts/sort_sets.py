"""Step 1.1: in the A2 compiler and B1 runner of every row of config/gates/models.csv (and, from step 5, every
script of config/execution/model_scripts.csv), a list built from a set,
list(set(...)), becomes sorted(set(...)), except in a membership test (`if x in list(set(...))`, whose order reaches
nothing). Only the code part of a line changes (text after a # is left alone); trailing spaces of a changed line are
dropped; the file keeps its own bytes and line ends otherwise. Writes changed_lines_step1.csv (file, lines
changed) in the job folder.

    python -I sort_sets.py            apply
    python -I sort_sets.py --dry      count only
"""
import csv
import re
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
PAT = re.compile(rb"\blist(\s*)\((\s*)set(\s*)\(")
MEMBER = re.compile(rb"\bin\s+list\s*\(\s*set\s*\(")


def code_end(line):
    """Index of the first # outside a string literal (len(line) if none)."""
    q = None
    i = 0
    while i < len(line):
        ch = line[i:i + 1]
        if q:
            if ch == b"\\":
                i += 2
                continue
            if ch == q:
                q = None
        elif ch in (b"'", b'"'):
            q = ch
        elif ch == b"#":
            return i
        i += 1
    return len(line)


def patch(data):
    out, n = [], 0
    for line in data.splitlines(keepends=True):
        end = code_end(line)
        code, rest = line[:end], line[end:]
        if MEMBER.search(code) and not code.lstrip().startswith(b"for "):
            out.append(line)
            continue
        new, k = PAT.subn(rb"sorted\1(\2set\3(", code)
        if k:
            n += 1
            full = new + rest
            eol = b"\r\n" if full.endswith(b"\r\n") else (b"\n" if full.endswith(b"\n") else b"")
            body = full[: len(full) - len(eol)].rstrip(b" \t")
            out.append(body + eol)
        else:
            out.append(line)
    return b"".join(out), n


def main():
    dry = "--dry" in sys.argv
    rows = list(csv.DictReader(open(ROOT / "config" / "gates" / "models.csv", encoding="utf-8")))
    files = [ROOT / "areas" / r["path"] / r[col] for r in rows for col in ("a2_compiler", "b1_runner") if r[col]]
    steps = ROOT / "config" / "execution" / "model_scripts.csv"  # the scripts of the models of kind scripts (step 5)
    if steps.exists():
        files += [ROOT / "areas" / r["path"] / r["script"] for r in csv.DictReader(open(steps, encoding="utf-8"))]
    res = []
    for f in files:
        if True:
            data = f.read_bytes()
            new, n = patch(data)
            res.append((f.relative_to(ROOT).as_posix(), n))
            if n and not dry:
                f.write_bytes(new)
    with open(JOB / "changed_lines_step1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["file", "lines_changed"])
        w.writerows(res)
    print(sum(n for _, n in res), "lines in", sum(1 for _, n in res if n), "files")


if __name__ == "__main__":
    main()
