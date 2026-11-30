# Benchmark report v1 (planned study, pre-experiments)

Reference set: 22 Frontiers in Plant Science Original Research GP papers (benchmark/reference_set.csv); scores from full-text reading (benchmark/rubric_scores.csv).
Our scores: benchmark/our_scores.csv (scorer: author (harsh self-score); basis: planned study per PREREGISTRATION.md v1 before experiments; clarity set to reference median because no manuscript exists).

| Item | Ours | Ref median | Ref P75 | ≥ median | ≥ P75 |
|---|---|---|---|---|---|
| novelty | 3.0 | 2.0 | 2.00 | yes | yes |
| gap | 4.0 | 2.0 | 3.00 | yes | yes |
| datasets | 4.0 | 2.0 | 3.00 | yes | yes |
| baselines | 4.0 | 2.0 | 3.00 | yes | yes |
| ablation | 4.0 | 2.0 | 3.00 | yes | yes |
| statistics | 4.0 | 2.0 | 3.00 | yes | yes |
| robustness | 4.0 | 3.0 | 3.00 | yes | yes |
| interpretability | 3.0 | 2.0 | 3.00 | yes | yes |
| reproducibility | 5.0 | 3.0 | 3.00 | yes | yes |
| significance | 3.0 | 3.0 | 3.00 | yes | yes |
| clarity | 3.0 | 3.0 | 3.00 | yes | yes |

Total (sum of items): ours 41.0; reference median total 27.0; reference max total 36.0.

Raw counts (reference median / ours):

- n_datasets: 1 / 10
- n_baselines: 4 / 7
- n_ablation_rows: 3 / 4
- n_seeds_or_reps: 10 / 100
- n_figures: 5 / -1
- n_tables: 2 / -1
- n_references: 62 / -1
- word_count: 6852 / -1

Gate (a) every item ≥ median: PASS
Gate (b) novelty and ≥2 other items ≥ P75: PASS (items ≥ P75: novelty, gap, datasets, baselines, ablation, statistics, robustness, interpretability, reproducibility, significance, clarity)
Gate (c) not made redundant by a reference paper: PASS — Closest reference paper (10.3389/fpls.2026.1951182) evaluates decision-level metrics but states it does not propose a selection rule; no reference paper controls selection error

**VERDICT: GATE PASSED**
