#!/usr/bin/env python3
"""Summarise *_by_section.csv samples (Original Research only) per specialty section."""
import csv, glob, statistics as st, collections, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1] / "journal_selection" / "timeline_samples"
def pct(xs, q):
    xs = sorted(xs); k = (len(xs) - 1) * q; f = int(k); c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)
out = []
for fn in sorted(glob.glob(str(ROOT / "*_by_section.csv"))):
    rows = [r for r in csv.DictReader(open(fn)) if r["article_type"].upper() == "ORIGINAL RESEARCH"]
    g = collections.defaultdict(list)
    for r in rows: g[r["section"]].append(int(r["days_sub_to_acc"]))
    g["__ALL__"] = [int(r["days_sub_to_acc"]) for r in rows]
    for sec, d in g.items():
        out.append({"journal_file": Path(fn).name, "section": sec, "n": len(d), "median": st.median(d), "q1": pct(d, .25),
                    "q3": pct(d, .75), "p10": pct(d, .1), "p90": pct(d, .9),
                    "share_le_50": round(sum(x <= 50 for x in d) / len(d), 3), "share_le_70": round(sum(x <= 70 for x in d) / len(d), 3)})
with open(ROOT / "_section_summary.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(f"wrote {len(out)} rows")
