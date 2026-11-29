#!/usr/bin/env python3
"""E.6.4 benchmark gate. Reads benchmark/rubric_scores.csv (reference papers) and benchmark/our_scores.csv
(one row, same rubric) and writes benchmark/benchmark_report_v<k>.md.
Gate: (a) every item >= reference median; (b) novelty AND >= 2 other items >= reference 75th percentile;
(c) redundancy check is a manual verdict recorded in our_scores.csv column 'redundancy_ok' (true/false)."""
import sys, numpy as np, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; B = ROOT / "benchmark"
ITEMS = ["novelty", "gap", "datasets", "baselines", "ablation", "statistics", "robustness", "interpretability",
         "reproducibility", "significance", "clarity"]
COUNTS = ["n_datasets", "n_baselines", "n_ablation_rows", "n_seeds_or_reps", "n_figures", "n_tables", "n_references", "word_count"]

def main(k, label=""):
    ref = pd.read_csv(B / "rubric_scores.csv"); ours = pd.read_csv(B / "our_scores.csv").iloc[-1]
    med, q75 = ref[ITEMS].median(), ref[ITEMS].quantile(0.75)
    rows = []
    for it in ITEMS:
        rows.append((it, float(ours[it]), float(med[it]), float(q75[it]), float(ours[it]) >= med[it], float(ours[it]) >= q75[it]))
    a = all(r[4] for r in rows)
    top = [r[0] for r in rows if r[5]]
    b = ("novelty" in top) and (len([t for t in top if t != "novelty"]) >= 2)
    c = str(ours.get("redundancy_ok", "false")).lower() == "true"
    passed = a and b and c
    L = [f"# Benchmark report v{k} {label}", "", f"Reference set: {len(ref)} Frontiers in Plant Science Original Research GP papers (benchmark/reference_set.csv); scores from full-text reading (benchmark/rubric_scores.csv).",
         f"Our scores: benchmark/our_scores.csv (scorer: {ours.get('scorer', '?')}; basis: {ours.get('basis', '?')}).", "",
         "| Item | Ours | Ref median | Ref P75 | ≥ median | ≥ P75 |", "|---|---|---|---|---|---|"]
    L += [f"| {r[0]} | {r[1]:.1f} | {r[2]:.1f} | {r[3]:.2f} | {'yes' if r[4] else '**NO**'} | {'yes' if r[5] else 'no'} |" for r in rows]
    L += ["", f"Total (sum of items): ours {sum(r[1] for r in rows):.1f}; reference median total {ref[ITEMS].sum(1).median():.1f}; reference max total {ref[ITEMS].sum(1).max():.1f}.", "",
          "Raw counts (reference median / ours):", ""]
    for cnt in COUNTS:
        if cnt in ref and cnt in ours:
            v = ref[cnt].replace(-1, np.nan)
            L.append(f"- {cnt}: {v.median():.0f} / {ours[cnt]}")
    L += ["", f"Gate (a) every item ≥ median: {'PASS' if a else 'FAIL'}",
          f"Gate (b) novelty and ≥2 other items ≥ P75: {'PASS' if b else 'FAIL'} (items ≥ P75: {', '.join(top) or 'none'})",
          f"Gate (c) not made redundant by a reference paper: {'PASS' if c else 'FAIL'} — {ours.get('redundancy_note', '')}", "",
          f"**VERDICT: {'GATE PASSED' if passed else 'GATE FAILED'}**"]
    (B / f"benchmark_report_v{k}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L)); return passed

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1, " ".join(sys.argv[2:]))
