#!/usr/bin/env python3
"""D.2-D.4: merge JCR quartiles (Frontiers impact table) with measured timelines; apply hard filters."""
import csv, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "journal_selection"
imp = {r["journal"]: r for r in csv.DictReader(open(JS / "frontiers_impact_table_2026.csv"))}
summ = json.loads((JS / "timeline_samples" / "_summary.json").read_text())
name_map = json.loads((JS / "name_map.json").read_text())
import statistics as st
def pct(xs, q):
    xs = sorted(xs); k = (len(xs) - 1) * q; f = int(k); c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)
# journals not indexed in PubMed: use article-page sample (Original Research only), 12-month window
for key in list(summ):
    if key.startswith("_") or summ[key].get("n", 0):
        continue
    fsec = JS / "timeline_samples" / f"{key}_by_section.csv"
    if fsec.exists():
        d = [int(r["days_sub_to_acc"]) for r in csv.DictReader(open(fsec))]
        summ[key] = {"issn": summ[key]["issn"], "n": len(d), "median": st.median(d), "q1": pct(d, .25), "q3": pct(d, .75),
                     "p10": pct(d, .10), "p90": pct(d, .90), "share_le_50": round(sum(x <= 50 for x in d) / len(d), 3),
                     "share_le_70": round(sum(x <= 70 for x in d) / len(d), 3), "source": "article pages (Crossref list), 12 mo"}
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

# ---- D.4 weighted scoring of survivors ----
J = json.loads((JS / "d4_judgments.json").read_text())
scored = []
for r in rows:
    if not r["passes_speed_and_Q1"]:
        continue
    j = J[r["journal"]]
    speed = max(1.0, min(5.0, 5 - (r["median_days"] - 55) / 4))          # 55 d -> 5, 71 d -> 1
    impact = max(1.0, min(5.0, 1 + (float(r["JIF_2025"]) - 3.0)))         # JIF 3 -> 1, JIF 7 -> 5
    total = 0.30 * j["scope_fit"] + 0.25 * speed + 0.20 * impact + 0.15 * j["similarity"] + 0.10 * j["reviewer_risk"]
    scored.append({"journal": r["journal"], "scope_fit(30%)": j["scope_fit"], "speed(25%)": round(speed, 2),
                   "impact(20%)": round(impact, 2), "similarity(15%)": j["similarity"], "reviewer_risk(10%)": j["reviewer_risk"],
                   "weighted_total": round(total, 3), "median_days": r["median_days"], "JIF_2025": r["JIF_2025"]})
scored.sort(key=lambda x: -x["weighted_total"])
with open(JS / "d4_scores.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(scored[0])); w.writeheader(); w.writerows(scored)
print("\nD.4 weighted scores:")
for x in scored:
    print(f"  {x['weighted_total']:.3f}  {x['journal']}")
