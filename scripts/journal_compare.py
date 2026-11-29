#!/usr/bin/env python3
"""D.2-D.4: merge JCR quartiles (Frontiers impact table) with measured timelines; apply hard filters."""
import csv, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "journal_selection"
imp = {r["journal"]: r for r in csv.DictReader(open(JS / "frontiers_impact_table_2026.csv"))}
summ = json.loads((JS / "timeline_samples" / "_summary.json").read_text())
name_map = json.loads((JS / "name_map.json").read_text())
rows = []
for key, s in summ.items():
    if key.startswith("_"):
        continue
    full = name_map[key]; i = imp.get(full, {})
    q = i.get("JIF_rank_quartile", "?"); n = s.get("n", 0)
    fails = []
    if q != "Q1": fails.append("not JCR Q1")
    if n < 40: fails.append(f"sample n={n}<40")
    if n and s["median"] > 70: fails.append(f"median {s['median']}>70 d")
    rows.append({"journal": full, "JIF_2025": i.get("JIF_2025"), "JIF_quartile": q, "n": n,
                 "median_days": s.get("median"), "IQR": f"{s.get('q1')}-{s.get('q3')}" if n else "",
                 "p10_p90": f"{s.get('p10')}-{s.get('p90')}" if n else "",
                 "share_le_50": s.get("share_le_50"), "share_le_70": s.get("share_le_70"),
                 "passes_speed_and_Q1": not fails, "fail_reasons": "; ".join(fails)})
rows.sort(key=lambda r: (r["median_days"] is None, r["median_days"]))
with open(JS / "timeline_summary_table.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['journal'][:42]:42s} JIF {r['JIF_2025']:>4} {r['JIF_quartile']}  n={r['n']:3d} med={r['median_days']} IQR={r['IQR']} <=50:{r['share_le_50']} <=70:{r['share_le_70']} {'PASS' if r['passes_speed_and_Q1'] else 'FAIL: '+r['fail_reasons']}")
