# NEGATIVE RESULTS

(append-only; every idea that failed and why)

## 2026-11-30T02:24:58Z — EXPLORATORY (dev pool): relatedness-aware z-score for conformal selection gives no material power gain
- Idea: score s(x) = (c − μ̂)/√PEV instead of c − μ̂ to down-rank weakly related candidates.
- Result (results/exploratory/dev_explore_v3.log, 30 reps × 6 traits × 3 dev datasets): power LCO α=0.2 0.159 vs 0.144 (CS); random 0.145 vs 0.143; violation share under LCO not reduced (0.133 vs 0.100).
- Decision: not a headline contribution; may remain as an ablation row.

## 2026-11-30T02:24:58Z — EXPLORATORY: density-ratio weighted conformal selection (WCS/WBH) has zero power under leave-cluster-out
- results/exploratory/dev_explore_v1.csv: power 0.000 for WCS and WBH under LCO at α=0.1 and 0.2; genetic clusters are nearly separable on PCs, weights degenerate.
