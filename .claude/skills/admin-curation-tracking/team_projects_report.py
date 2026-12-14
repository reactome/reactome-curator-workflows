#!/usr/bin/env python3
"""Summarize Team_Projects (primary source) for the primary tracker and monthly report.

Input: the Projects tab as CSV, or JSON from the Sheets get_values call.
Optional --gk: JSON list of rows with id, dr (doRelease), rd (releaseDate) from gk_central.
Optional --team: JSON mapping sheet names to short names (see SKILL.md). Defaults to
team.json in the private configuration directory, which is never part of this repo.

Output: Markdown with counts by curator and release, projects by release, and the
checks that need a person: next-release targets not flagged for release, flagged before
external review, and sheet IDs missing from gk_central.
Writes nothing but stdout.
"""
import argparse, collections, csv, json, os, re

CONFIG_DIR = os.environ.get(
    "REACTOME_TRACKING_CONFIG",
    os.path.expanduser("~/.config/reactome/curation-tracking"))
ID, NAME, CUR, REL, STATUS = 0, 1, 3, 4, 15


def load(path):
    if path.endswith(".json"):
        with open(path) as f:
            d = json.load(f)
        return d["values"] if isinstance(d, dict) else d
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def load_team(path):
    if path and os.path.exists(path):
        with open(path) as f:
            return json.load(f).get("names", {}), True
    return {}, False


def rows(values):
    head = next(i for i, r in enumerate(values) if r and r[0].strip() == "ProjectID")
    out = []
    for r in values[head + 1:]:
        r = (list(r) + [""] * 20)[:20]
        if r[NAME].strip() and "testPath" not in r[NAME]:
            out.append(r)
    return out


def bucket(r, last_shipped, first):
    x = r[REL].strip()
    if x.isdigit():
        if int(x) < first:
            return "older"
        return "shipped" if int(x) <= last_shipped else f"V{x}"
    return "stalled" if x == "Stalled" else "planned"


def dbid(r):
    m = re.match(r"\d+", r[ID].strip())
    return int(m.group()) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("--last-shipped", type=int, required=True, help="e.g. 98")
    ap.add_argument("--next", type=int, required=True, help="next release, e.g. 99")
    ap.add_argument("--gk")
    ap.add_argument("--team", default=os.path.join(CONFIG_DIR, "team.json"))
    ap.add_argument("--from-release", type=int, default=96,
                    help="first release in the shipped column")
    a = ap.parse_args()

    team, mapped = load_team(a.team)
    short = (lambda n: team.get(n, "Others")) if mapped else (lambda n: n.strip() or "Others")
    R = rows(load(a.sheet))
    gk = {}
    if a.gk:
        with open(a.gk) as f:
            gk = {x["id"]: x for x in json.load(f)}

    tab = collections.defaultdict(collections.Counter)
    for r in R:
        tab[short(r[CUR])][bucket(r, a.last_shipped, a.from_release)] += 1
    if mapped:
        order = list(dict.fromkeys(team.values())) + ["Others"]
    else:
        order = sorted(tab)
    later = sorted({k for c in tab.values() for k in c if k[0] == "V"}, key=lambda k: int(k[1:]))
    cols = ["shipped"] + later + ["planned", "stalled"]

    print(f"Rows: {len(R)}\n\n| Curator | " + " | ".join(cols) + " |")
    print("|" + " --- |" * (len(cols) + 1))
    for c in order:
        print(f"| {c} | " + " | ".join(str(tab[c][k]) for k in cols) + " |")
    for k in later:
        print(f"\n## {k}")
        for r in sorted((x for x in R if bucket(x, a.last_shipped, a.from_release) == k),
                        key=lambda x: x[CUR]):
            print(f"- {team.get(r[CUR], r[CUR])}: {r[NAME].strip()} ({r[STATUS] or 'no status'})")
    print(f"\n## V{a.last_shipped} rows\n")
    for r in R:
        if r[REL].strip() == str(a.last_shipped):
            print(f"- {team.get(r[CUR], r[CUR])}: {r[NAME].strip()}")
    if gk:
        print(f"\n## Checks for V{a.next}\n")
        for r in R:
            i = dbid(r)
            if i and i not in gk and r[REL].strip().isdigit() and int(r[REL]) > a.last_shipped:
                print(f"- Sheet ID not in check results: {i} {r[NAME].strip()}")
            if r[REL].strip() != str(a.next) or i not in gk:
                continue
            if not gk[i].get("dr"):
                print(f"- Not flagged for release: {r[NAME].strip()} ({r[STATUS]})")
            elif r[STATUS] == "ReadyForExternalReview":
                print(f"- Flagged before external review: {r[NAME].strip()}")


if __name__ == "__main__":
    main()
