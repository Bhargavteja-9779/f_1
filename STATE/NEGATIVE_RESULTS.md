# NEGATIVE RESULTS

(append-only; every idea that failed and why)

## 2026-11-30T02:24:58Z — EXPLORATORY (dev pool): relatedness-aware z-score for conformal selection gives no material power gain
- Idea: score s(x) = (c − μ̂)/√PEV instead of c − μ̂ to down-rank weakly related candidates.
- Result (results/exploratory/dev_explore_v3.log, 30 reps × 6 traits × 3 dev datasets): power LCO α=0.2 0.159 vs 0.144 (CS); random 0.145 vs 0.143; violation share under LCO not reduced (0.133 vs 0.100).
- Decision: not a headline contribution; may remain as an ablation row.

## 2026-11-30T02:24:58Z — EXPLORATORY: density-ratio weighted conformal selection (WCS/WBH) has zero power under leave-cluster-out
- results/exploratory/dev_explore_v1.csv: power 0.000 for WCS and WBH under LCO at α=0.1 and 0.2; genetic clusters are nearly separable on PCs, weights degenerate.

## 2026-11-30T02:40:49Z — EXPLORATORY: anchored conformal selection (group offsets from m anchor lines) does not restore conditional validity
- results/exploratory/dev_explore_v4.csv: α=0.2, m=10: power 0.220 vs 0.145 (CS_hist) but cluster-unit violation share 0.190 vs 0.131; RT (retrain with anchors) 0.202 violation. Local-only calibration valid (0 violations) but power 0.045.
- Diagnosis: calibration lines in v2–v4 shared clusters with the training set, so their residuals understate candidate residuals for an unrelated cluster; offsets do not fix variance mismatch.
