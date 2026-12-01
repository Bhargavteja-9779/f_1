# Benchmark report v2 independent rescoring after experiments-v1

Reference set: 22 Frontiers in Plant Science Original Research GP papers (benchmark/reference_set.csv); scores from full-text reading (benchmark/rubric_scores.csv).
Our scores: benchmark/our_scores.csv (scorer: independent subagent (fresh context); basis: experiments-v1 release results; Intro+Methods drafts only).

| Item | Ours | Ref median | Ref P75 | ≥ median | ≥ P75 |
|---|---|---|---|---|---|
| novelty | 3.0 | 2.0 | 2.00 | yes | yes |
| gap | 3.0 | 2.0 | 3.00 | yes | yes |
| datasets | 4.0 | 2.0 | 3.00 | yes | yes |
| baselines | 3.0 | 2.0 | 3.00 | yes | yes |
| ablation | 4.0 | 2.0 | 3.00 | yes | yes |
| statistics | 4.0 | 2.0 | 3.00 | yes | yes |
| robustness | 3.0 | 3.0 | 3.00 | yes | yes |
| interpretability | 3.0 | 2.0 | 3.00 | yes | yes |
| reproducibility | 4.0 | 3.0 | 3.00 | yes | yes |
| significance | 3.0 | 3.0 | 3.00 | yes | yes |
| clarity | 2.0 | 3.0 | 3.00 | **NO** | no |

Total (sum of items): ours 36.0; reference median total 27.0; reference max total 36.0.

Raw counts (reference median / ours):

- n_datasets: 1 / 9
- n_baselines: 4 / 7
- n_ablation_rows: 3 / 26
- n_seeds_or_reps: 10 / 100
- n_figures: 5 / 6
- n_tables: 2 / 6
- n_references: 62 / 74
- word_count: 6852 / 2455

Gate (a) every item ≥ median: FAIL
Gate (b) novelty and ≥2 other items ≥ P75: PASS (items ≥ P75: novelty, gap, datasets, baselines, ablation, statistics, robustness, interpretability, reproducibility, significance)
Gate (c) not made redundant by a reference paper: PASS — No published application of conformal selection to genomic-selection candidates found; core machinery is Jin & Candès 2023/2025; LGO-CS is a cross-conformal adaptation with group folds and no guarantee; group-exchangeable/hierarchical conformal selection (Lee & Ren 2025, arXiv:2501.02514) overlaps methodologically and must be cited and compared

**VERDICT: GATE FAILED**

## Diagnosis (E.6.5 step 1) — novelty iteration 2
- Failing item: clarity 2 < median 3. Cause: manuscript incomplete (Results/Discussion missing at scoring time), placeholders unrendered in Methods, figure defects (Fig 1 overlapping panel titles; Fig 4 release has a single k; Fig 6 lacks CIs; Fig 3 dense), Methods inconsistency on E4 partitions (20 in code vs 50 in pre-registration).
- Items at the reference P75 but below v1 self-score, with the scorer's reasons: gap/significance (truncation FDR partly definitional; valid rules often select nothing), baselines (Bayesian FDR collapses under shift; hierarchical/group conformal selection not engaged), statistics (bootstrap over correlated dataset×trait units), robustness/interpretability (no analysis linking group shift to group-level FDP; fixed-cohort E1 design mislabelled "exchangeable").

## Proposed upgrades (step 2)
1. Complete Results + Discussion; render all placeholders; fix Figs 1, 3, 4 (use development E6 k = 5/10/20), 6 (CIs, LGO-CS absent noted); reconcile E4 partitions with the pre-registration (deviation note).
2. Dataset-level (cluster) bootstrap as a sensitivity analysis for every pooled estimate (analysis-only, labelled as a deviation from §6).
3. Mechanism analysis (exploratory, release E3): relate group-level FDP of each rule to the target group's genetic distance to training and to its phenotypic mean shift; quantify how much of the conditional failure these explain.
4. Prior-art defence for group/hierarchical conformal selection (Lee & Ren 2025 and related); cite, and state precisely what differs (breeding decision, GBLUP shrinkage, empirical multi-species evaluation).
5. Relabel E1 release design as "random split, fixed candidate cohort" for development datasets wherever it appears (tables, figures).
