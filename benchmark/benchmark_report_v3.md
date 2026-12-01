# Benchmark report v3 independent rescoring of full draft

Reference set: 22 Frontiers in Plant Science Original Research GP papers (benchmark/reference_set.csv); scores from full-text reading (benchmark/rubric_scores.csv).
Our scores: benchmark/our_scores.csv (scorer: independent subagent (fresh context); basis: full draft (abstract to discussion) after novelty iteration 2).

| Item | Ours | Ref median | Ref P75 | ≥ median | ≥ P75 |
|---|---|---|---|---|---|
| novelty | 4.0 | 2.0 | 2.00 | yes | yes |
| gap | 4.0 | 2.0 | 3.00 | yes | yes |
| datasets | 4.0 | 2.0 | 3.00 | yes | yes |
| baselines | 3.0 | 2.0 | 3.00 | yes | yes |
| ablation | 3.0 | 2.0 | 3.00 | yes | yes |
| statistics | 4.0 | 2.0 | 3.00 | yes | yes |
| robustness | 4.0 | 3.0 | 3.00 | yes | yes |
| interpretability | 3.0 | 2.0 | 3.00 | yes | yes |
| reproducibility | 4.0 | 3.0 | 3.00 | yes | yes |
| significance | 3.0 | 3.0 | 3.00 | yes | yes |
| clarity | 3.0 | 3.0 | 3.00 | yes | yes |

Total (sum of items): ours 39.0; reference median total 27.0; reference max total 36.0.

Raw counts (reference median / ours):

- n_datasets: 1 / 9
- n_baselines: 4 / 8
- n_ablation_rows: 3 / 9
- n_seeds_or_reps: 10 / 100
- n_figures: 5 / 6
- n_tables: 2 / 4
- n_references: 62 / 76
- word_count: 6852 / 6037

Gate (a) every item ≥ median: PASS
Gate (b) novelty and ≥2 other items ≥ P75: PASS (items ≥ P75: novelty, gap, datasets, baselines, ablation, statistics, robustness, interpretability, reproducibility, significance, clarity)
Gate (c) not made redundant by a reference paper: PASS — No prior application of conformal selection to genomic-selection candidates found; core method Jin & Candès 2023/2025; Lee & Ren 2025 cover hierarchical/grouped selection with conformal e-values; LGO-CS is a CV+-style adaptation; contribution is applied/empirical for breeding plus one modest method variant; not redundant

**VERDICT: GATE PASSED**
