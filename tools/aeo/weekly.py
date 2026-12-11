#!/usr/bin/env python3
"""Weekly answer-engine check: is Ithil Labs cited for the queries we care about?

    python3 tools/aeo/weekly.py new       # writes this week's worksheet (query x engine)
    python3 tools/aeo/weekly.py add FILE  # appends a filled worksheet to log.csv
    python3 tools/aeo/weekly.py report    # citation rate by week and by engine

Fill the worksheet by hand or have an agent with a browser run each query in a fresh,
signed-out session. Columns to fill:
  cited      yes / no    ithillabs.com appears as a source or link
  mentioned  yes / no    "Ithil Labs" is named in the answer text
  wrong      yes / no    the answer describes Ithil as a space, satellite or crypto company
  cited_url  the ithillabs.com URL shown, if any
  notes      who was cited instead
"""
import csv
import datetime
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINES = ["chatgpt", "perplexity", "google_ai", "copilot"]
FIELDS = ["week", "query", "engine", "cited", "mentioned", "wrong", "cited_url", "notes"]
LOG = HERE / "log.csv"


def queries():
    with open(HERE / "queries.csv", newline="") as f:
        return [r["query"] for r in csv.DictReader(f) if r["weekly_test"] == "yes"]


def new():
    week = datetime.date.today().strftime("%G-W%V")
    out = HERE / f"worksheet-{week}.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        for q in queries():
            for e in ENGINES:
                w.writerow({"week": week, "query": q, "engine": e})
    print(f"wrote {out} ({len(queries()) * len(ENGINES)} checks)")


def add(path):
    with open(path, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r.get("cited")]
    fresh = not LOG.exists()
    with open(LOG, "a", newline="") as f:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        if fresh:
            w.writeheader()
        w.writerows(rows)
    print(f"added {len(rows)} filled rows to {LOG}")


def report():
    if not LOG.exists():
        sys.exit("no log.csv yet")
    by = defaultdict(lambda: [0, 0, 0])
    with open(LOG, newline="") as f:
        for r in csv.DictReader(f):
            for key in ((r["week"], "all"), (r["week"], r["engine"])):
                by[key][0] += 1
                by[key][1] += r["cited"].strip().lower() == "yes"
                by[key][2] += r["wrong"].strip().lower() == "yes"
    print(f"{'week':10} {'engine':12} {'checks':>6} {'cited':>6} {'rate':>6} {'wrong':>6}")
    for (week, engine), (n, c, x) in sorted(by.items()):
        print(f"{week:10} {engine:12} {n:6} {c:6} {c / n:6.0%} {x:6}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "new":
        new()
    elif cmd == "add" and len(sys.argv) > 2:
        add(sys.argv[2])
    elif cmd == "report":
        report()
    else:
        sys.exit(__doc__)
