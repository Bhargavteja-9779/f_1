# Review R03 — statistician + competing researcher

Manuscript: "Design-matched pilots for false-discovery-controlled genomic selection in new genetic groups" (Frontiers in Plant Science, Plant Breeding, Original Research).

Reviewer stance: reject by default. I read only the manuscript build (manuscript/build/), supplementary/Supplementary_Material.md, figures/, tables/, experiments/PREREGISTRATION.md, results/, src/, scripts/, run_all.py, results/test_access_log.csv and REVIEW/real_reviewer_patterns.md. I did not read STATE/, DECISIONS.md or earlier reviews and responses. Numbers marked "recomputed" are my own recomputations from the committed result files, using the authors' own functions (scripts/oracle_frontier.curves) where relevant.

## Summary of the submission

Part 1 (planned and post hoc, locked data) shows that truncation selection of candidates from a new genetic group has an FDR close to random selection, and that FDR-controlling rules (RM-CS, LGO-CS, shared calibration, hCe, OptCS) reach the nominal FDR mainly by abstaining, with high error in the lists they do return. The pre-registered hypotheses H2 and H2b are rejected and reported as such. This part is careful, honest and well documented.

Part 2 (all post hoc, written up after the release) introduces an "information ceiling" and pilot-informed rules (PM-LGO, PM-LGO-FE, PPA, PPA-PM) built on "design matching". They were evaluated in one pre-specified post hoc run on the locked data (E15, Amendment 10; primary hypothesis H10), on pig and oyster (E16, Amendment 11), and in development-pool experiments (simulation, pilot size, biased pilots). The title, abstract, cover letter and conclusion are now built around Part 2.

The core problem: the claims of Part 2 are stronger than its evidence. The pre-specified primary hypothesis (H10) failed, and the abstract leads with an unadjusted secondary comparison. FDR "control" is claimed in settings where the authors' own result files show the FDR above α. The ceiling's headline statement ("no score-based rule can return lists with error ≤ 0.2") is contradicted by the authors' own rules and by the ceiling computed per partition. The obvious baselines that would isolate "design matching" are missing. The locked evaluation rests on 33 target groups in 5 datasets, with 55% of the unit weight on 2 pine clusters. Part 1 would be publishable more or less as is. Part 2 needs substantial reanalysis, rewording and at least one small new experiment.

## Integrity spot-check (headline numbers against result files)

I checked 40 numbers against the result files. All of the following match (to rounding):

| Manuscript claim | Source file | Value in file |
|---|---|---|
| Truncation FDR, new group: 0.680 (0.661–0.701) | results/release/pooled_E1E2_allgroupings.csv (E2, α = 0.2) | 0.680 (0.661–0.701) |
| Truncation FDR, E1: 0.510 (0.470–0.553) | same file | 0.510 (0.470–0.553) |
| Plug-in rule: 0.295 (E1), 0.094 (E2); power 0.133 | same file | 0.295; 0.094; 0.133 |
| RM-CS 0.215 (0.203–0.227) | same file | 0.215 (0.203–0.227) |
| LGO-CS 0.120 (0.104–0.135); power 0.312 | same file | 0.120 (0.104–0.135); 0.312 |
| LGO-CS lists returned in 29% of partitions, returned-list error 0.439 (0.397–0.479) | same file (prop_empty 0.709; cfdr) | 0.291; 0.439 (0.397–0.479) |
| Shared calibration 25% / 0.516; RM-CS 37% / 0.586; Bayesian FDR 5% / 0.188 | same file | match |
| E15: PM-LGO gain 0.051 (0.019–0.090); power 0.323 vs 0.273; FDR 0.128 vs 0.129 | results/release/e15_paired.csv, e15_summary.csv | match |
| E15: PPA-PM power 0.358, ratio 1.31, FDR 0.171 (0.133–0.213); H10 interval −0.005 to 0.238 | e15_h10.json | match (supported: false) |
| E15: 78% / 55% of the ceiling; ceiling 0.403 at 0.200; lists in 46% of partitions | e15_oracle.csv | 0.315/0.403 = 0.78; 0.223/0.403 = 0.55; 0.456 |
| E15: m = 20, 0.349 vs 0.248, ratio 1.41, FDR 0.147, 16 units | e15_summary.csv, e15_paired.csv | match |
| E15: returned-list error 0.559 vs 0.385; PM-LGO-FE better in 77% of units | e15_summary.csv, e15_paired.csv | match |
| E16: PA 0.142; truncation 0.748; PM-LGO 0.183, PM-LGO-FE 0.175, LGO-CS 0.130; PPA-PM 0.078 / 0.105 (pig 0.170, oyster 0.041) | e16_summary.csv, e16_by_dataset.csv | match |
| Conditional ceiling: pine 0.08 (ρ 0.69, π 0.14), bean 0.02; dataset medians of ρ 0.18–0.69 | recomputed from e15/*.csv.gz with design_chart.points | match |
| Simulation: 1.7–4.8× (α = 0.2), 2.1–6.1× (α = 0.1); LGO-CS 0.154 → 0.116; PPA-PM 0.260 → 0.403; truncation 0.604–0.758; conditional ceiling ≤ 0.131 | results/exploratory/extra_B.csv, extra_B_oracle.csv | match |
| Development pool: LGO-CS 0.195, PM-LGO 0.230 at FDR 0.127, PPA-PM 0.281 at 0.149, TRUNC-P 0.634, LOCAL 7% / 0.070, 5,300 partitions | extra_D.csv | match |
| Biased pilot: 0.345, 0.198, 0.337, 0.330, PM-LGO 0.063/0.145 vs 0.143/0.237 | extra_D.csv | match |
| Pilot size: PM-LGO 0.276 → 0.381, PPA-PM 0.271 → 0.414, LOCAL m = 40 0.216; selection differentials 0.241 / 0.191 / 0.130 / 0.668 | extra_C.csv | match |
| Word count 11,920 (Introduction to Discussion) | recomputed from build files | 11,920 |

Mismatches and problems found: the access-log count (2,418 stated, 2,429 in the file; see R03-11) and the "78% of the ceiling" mixed denominators (R03-02). Several numbers are reported correctly but described wrongly. The text gives 0.107 and 0.110 at α = 0.1 while calling them "control" (R03-03), and "most powerful" contradicts the numbers in the same paragraph (R03-09).

Methods versus code (scripts/explore_pilot.py, one_partition, ppa_select, ppa_core; scripts/explore_biased_pilot.py). PM-LGO, PM-LGO-FE, OFF-LGO, PPA and PPA-PM are implemented as described in Methods and Amendment 10: eligibility ≥ m + 5 for calibration groups, the target pilot in every fold's training set, a line-weighted ρ̂, a Beta prior by method of moments refitted without the pseudo-target, and λ taken as the most liberal grid value with mean pseudo-target FDP ≤ α. No candidate phenotype enters any selection, so I found no leakage. Two discrepancies: (i) the rules live in a script whose docstring says "exploratory, DEVELOPMENT POOL ONLY; never locked lines or datasets", yet it drives the locked run E15; (ii) the rules have no unit tests and are not reachable from run_all.py (R03-12).

## Issues

### R03-01 — MAJOR — The headline ceiling claim ("no score-based rule can return lists with error ≤ 0.2") is contradicted by the paper's own data

- **Location.** Abstract (Results); Introduction, last paragraph; Results, "What limits FDR-controlled selection…"; Discussion, "A small pilot…"; Conclusion; cover letter.
- **Evidence.**
  - The abstract says: "at the observed within-group predictive abilities (dataset medians 0.18–0.69), no score-based rule can return lists with error ≤ 0.2". Results: "no score-based rule can return lists whose own error is controlled".
  - (a) The paper's own score-based rules returned lists with error ≤ 0.2 under new-group shift. In E2 the Bayesian FDR rule's returned lists had error 0.188 (0.130–0.257) and the one-sided interval's 0.167 (pooled_E1E2_allgroupings.csv). In E15 (e15_summary.csv, α = 0.2, m = 10) EB-FDR had returned-list error 0.107 with power 0.122, and PB-FDR had 0.140 with power 0.152. These rules threshold the GBLUP score.
  - (b) The conditional ceiling was evaluated only at each dataset's median (ρ, π). The function is strongly nonlinear, so a value at the median says little about the distribution. I applied the authors' own `curves()` to each E15 partition's own (ρ, π), the same inputs the marginal ceiling uses (m = 10, α = 0.2, partitions with at least one line above c). The conditional ceiling was non-zero in 47% of partitions, with mean conditional power 0.17. "0.00 for barley, lentil and soybean" is a statement about the median partition, not about what a rule can achieve.
  - (c) The "ceiling" is the expected FDP or power under a bivariate-normal working model, with ρ and π set to their realised values in candidate sets of 6–34 lines. It is a model-based reference, not a bound, and actual rules can exceed it. The paper itself concedes this for pilot-informed scores (Figure 10 caption), but uses "no rule can" language everywhere else.
- **Why it matters.** This is the paper's bridge from Part 1 to Part 2 and is repeated in the abstract, conclusion and cover letter. As worded it is false for the paper's own rules. Confusing per-partition conditional control with the average error of returned lists (the positive FDR) is exactly the distinction the paper criticises elsewhere.
- **Fix.**
  - Rephrase as a model-based statement about per-partition expected FDP: "under a bivariate-normal model, at the median within-group predictive ability of most datasets, no top-k list has expected FDP ≤ α".
  - Report the distribution of the per-partition conditional ceiling (share of partitions with non-zero conditional power, and its mean), not only the medians.
  - State explicitly that rules can still return lists with low average error by selecting rarely (Bayesian FDR, EB-FDR, PB-FDR).
  - Remove "no score-based rule can" from the abstract, conclusion and cover letter.
- **New experiment.** No (reanalysis of existing files).

### R03-02 — MODERATE — The ceiling comparisons ("78% of the ceiling", the Figure 9 star) mix partition subsets, weightings and scores

- **Location.** Abstract ("78% of the ceiling"); Results (E15); Figure 9 and its caption; cover letter.
- **Evidence.**
  - scripts/analyze_e15.py computes the ceiling only on partitions with `n_sup > 0`, which conditions on the truth. Rows are partition-weighted and use ρ from the truncation score without the pilot. On that subset PPA-PM has power 0.315 and FDR 0.185 (e15_oracle.csv), which gives "78%".
  - The abstract pairs "1.31 times the power of LGO-CS (FDR 0.171)", which is unit-weighted over all partitions (0.358 / 0.273), with "78% of the ceiling", which is computed on the other basis. On the ceiling basis the ratio to LGO-CS is 1.41.
  - Figure 9 plots the ceiling star (subset, partition-weighted) beside unit-weighted rule means over all partitions, but the caption says "on the same partitions".
  - The ceiling uses the score without the pilot, while PPA-PM's score uses the pilot (PA 0.566 vs 0.545). The paper itself says such a ceiling "is not an upper bound for rules whose score uses the pilot" (Figure 10 caption), yet it reports a percentage of it for E15.
- **Why it matters.** The efficiency figures are not comparable quantities and the caption is incorrect.
- **Fix.**
  - Compute the ceiling on all partitions (a partition with π = 0 contributes FDP 1 for any non-empty list, which can be handled in closed form) and with the same weighting as the rule estimates.
  - Compute it also for the pilot-augmented score (TRUNC-P or the PM-LGO score).
  - Report the percentage only against the matching ceiling, and correct the Figure 9 caption.
- **New experiment.** No.

### R03-03 — MAJOR — FDR "control" is claimed for the pilot rules where the result files show FDR above α, and the development and simulation results carry no intervals

- **Location.** Abstract ("In simulation they controlled the FDR in every setting, including non-normal residuals"; "unless calibration groups' pilots were chosen likewise (0.198)"; "any genotype-based pilot protocol works"); Results (simulation, pilot size, biased pilot, E16); Discussion ("Design matching makes the pilot protocol a free choice"); Statistical analysis ("Every estimate in the Results has a 95% interval…").
- **Evidence.**
  - *Simulation* (results/exploratory/extra_B.csv, extra_B2_nonnormal.csv): at α = 0.1, PM-LGO-FE 0.110 (h² = 0.2, τ² = 0.1) and PPA-PM 0.107 (h² = 0.8, τ² = 0.5). With non-normal residuals, PPA-PM 0.106 (skewed) and 0.110 (t₃). The Results text quotes 0.107 and 0.110 itself yet says every rule "kept the FDR at or below α in all 12 combinations".
  - *Biased pilot* (extra_D.csv): in the matched design at α = 0.1, PPA-PM 0.132 and PM-LGO-FE 0.124, a 24–32% excess. The text reports "(0.132 at α = 0.1)" as if this were a success. At α = 0.2, the 0.198 of the matched design has no interval.
  - *Pilot size* (extra_C.csv): at α = 0.1, PPA-PM 0.103 (m = 20) and 0.121 (m = 40), and PPA 0.116 (m = 40), against the claim of "steadily more power without loss of control". At m = 40, PPA-PM rows number 1,970 instead of 2,000, so the comparison is not on identical partitions.
  - *E15*: PPA-PM fails the criterion at α = 0.1, m = 10 (acknowledged).
  - *E16* (e16_summary.csv): PM-LGO 0.100 (upper limit 0.123) and PM-LGO-FE 0.096 (0.124) at α = 0.1, m = 20, both flagged `valid = False`. The text reports α = 0.2 only.
  - *Missing intervals*: Figures 10–12 have no error bars (scripts/fig_pilot.py adds error bars only to Figure 9), and Supplementary Table S20 has no intervals. None of the development-pool numbers (0.195 → 0.230, 0.281, 0.345, 0.198, the 1.7–4.8× ratios, the pilot-size curves) has an interval, which contradicts the Methods' blanket statement.
- **Why it matters.** "Controls the FDR" is the property the new rules are sold on. Without intervals, and with point estimates above α at the stricter level, the claim is not supported. PPA's λ is the most liberal grid value whose mean FDP over the 3–9 pseudo-targets is at most α. With so few pseudo-targets and a choice of maximum over the grid, an anti-conservative bias of exactly the observed size is expected. It should be discussed, not hidden.
- **Fix.**
  - Add cluster-bootstrap intervals (over simulated datasets × target groups, and over development target groups) to every Part 2 estimate and to Figures 10–12. Apply the paper's own three-part validity criterion.
  - Rewrite the claims along the lines of "approximately controlled at α = 0.2; exceedances of up to 0.12 at α = 0.1 (target 0.1)".
  - Drop "in every setting", "without loss of control" and "a free choice".
  - Discuss the small-sample bias of the λ calibration, and consider a finite-sample correction (for example, require mean FDP ≤ α − a margin based on the number of pseudo-targets).
- **New experiment.** No new design is needed (bootstrap reanalysis of the stored rows), but rerunning the PPA calibration with a corrected margin would be a new development-pool run.

### R03-04 — MAJOR — The primary hypothesis H10 failed, but the abstract leads with an unadjusted secondary comparison, and the inference rests on a bootstrap over 5 clusters

- **Location.** Title; abstract; cover letter ("narrowly missed"); Results (E15); Discussion.
- **Evidence.**
  - Amendment 10 makes "PPA-PM minus LGO-CS power, α = 0.2, m = 10" the single primary comparison. e15_h10.json gives `supported: false` (−0.005 to 0.238).
  - The abstract never says "not supported". It opens with the PM-LGO gain "0.051 (95% CI 0.019 to 0.090)", a secondary comparison, and calls the primary interval one that "just includ[es] zero".
  - e15_paired.csv holds 20 paired comparisons with LGO-CS, none adjusted for multiplicity (the Methods promise Holm adjustment over pre-specified families). The PM-LGO interval excludes zero in only 1 of its 4 pre-specified settings: −0.018 to 0.071 (α = 0.1, m = 10), −0.072 to 0.077 (α = 0.1, m = 20), −0.007 to 0.102 (α = 0.2, m = 20).
  - All intervals come from a two-stage percentile bootstrap over 5 datasets. Such intervals are known to have poor coverage with so few clusters, in both directions.
  - Recomputed: both PM-LGO and PPA-PM gain over LGO-CS in all 5 datasets. The labelling of PM-LGO as significant and PPA-PM as not therefore reflects between-dataset heterogeneity in a 5-cluster bootstrap, not a difference in the strength of evidence.
- **Why it matters.** This is outcome switching in emphasis. A reader of the abstract and title will believe the paper confirmed a new method, when its only pre-specified confirmatory test failed. (T11 overclaiming and T15 CIs in real_reviewer_patterns.md.)
- **Fix.**
  - Abstract: "The pre-specified primary comparison (PPA-PM vs LGO-CS power) was not supported (0.085, 95% CI −0.005 to 0.238)."
  - Present PM-LGO as one of several secondary comparisons, with Holm adjustment over the 20 E15 comparisons (or at least over the four PM-LGO settings), and report all four settings.
  - Add a small-cluster sensitivity analysis declared as such: an exact dataset-level sign or permutation test (5/5 positive gives p = 0.0625, two-sided), or a wild cluster bootstrap.
  - Reconsider the title: the evidence supports "pilot-informed rules are promising", not a confirmed method.
- **New experiment.** No.

### R03-05 — MAJOR — Unit of analysis in E15: 31 "units" are mostly pseudo-replicates of a few target groups

- **Location.** Results (E15); Methods (E15); Table S17 and S19; H10 criterion.
- **Evidence.** Recomputed from results/release/e15/*.csv.gz (m = 10):
  - Of the 31 units, 17 are pine traits evaluated on only 2 target clusters. The rest are bean 5 units on 10 groups, lentil 5 on 6, barley 2 on 10 and soybean 2 on 5. That is 33 distinct target groups in total.
  - Rice and wheat contributed nothing: no locked group met the ≥ m + 15 rule, although the design set out to include them.
  - Units of one dataset share target groups, folds and candidate sets, but the FDR intervals, including the FDR part of the H10 criterion, bootstrap units as if independent.
  - Unit weighting gives pine 55% of the weight. Dataset-weighted means differ materially (recomputed): LGO-CS power 0.208 vs 0.273, PM-LGO 0.270 vs 0.323, PPA-PM FDR 0.180 vs 0.171.
  - Separately, the Results say "the only violation of the stricter validity criterion was PPA-PM at α = 0.1". The E15 `valid` flag in analyze_e15.py checks only the pooled FDR and its upper limit, not the third part of the criterion (≤ 5% of units with an interval above α). It was never computed for E15.
- **Why it matters.** The confirmatory evidence for Part 2 is much thinner than "31 units from 5 datasets" suggests. The FDR intervals are too narrow, and "stricter criterion" misdescribes what was computed.
- **Fix.**
  - Report the number of target groups by dataset.
  - Use target-group-level (or dataset-level) cluster bootstrap intervals for E15 FDRs, and report dataset-weighted estimates alongside the unit-weighted ones.
  - Compute the unit-level part of the validity criterion from the per-unit replicates, or stop calling it the "stricter criterion".
  - State in the abstract that the locked evaluation rests on 33 groups in 5 datasets.
- **New experiment.** No.

### R03-06 — MODERATE — Group-conditional error of the new rules is not reported, although the paper stresses it for the old rules

- **Location.** Results (E15); Discussion ("Marginal versus group-level error"; the pilot section).
- **Evidence.** e15_summary.csv (α = 0.2, m = 10), share of target groups with group-level FDR > α: PPA-PM 0.375, PPA 0.389, PM-LGO-FE 0.306, PM-LGO 0.285, against LGO-CS 0.236. Share of units with FDR > α: PPA-PM 0.419 vs LGO-CS 0.226. Neither appears in the main text. Part 1 devotes a section and Figure 5 to group-level error ("A breeder evaluating one new set of crosses experiences their own group…").
- **Why it matters.** The power gain of PPA-PM is bought partly with more groups in which the breeder's own error exceeds α. This is exactly the trade-off the paper warns about elsewhere.
- **Fix.** Report the group-level exceedance for every E15 and E16 rule in the main text and in Figure 9 or a new panel, and discuss it in the pilot section of the Discussion.
- **New experiment.** No.

### R03-07 — MAJOR — Missing baselines: "design matching" is never isolated, and simpler uses of the pilot are not tested

- **Location.** Methods (pilot rules); Results (E15, development pool); Discussion.
- **Evidence.** The comparators are TRUNC, TRUNC-P, LOCAL, LGO-CS (no pilot), OFF-LGO, EB-FDR and PB-FDR (explore_pilot.py). Missing:
  - (a) **LGO-CS with the target pilot in every fold's training set but no pilots for the calibration groups.** This is the natural "pilot as training data" baseline. Without it, the PM-LGO gain over LGO-CS (which never uses the 10 target phenotypes) cannot be attributed to matching rather than to 10 extra training records of the target group. The comparison with LGO-CS is unfair in exactly this sense: PM-LGO uses phenotypes that LGO-CS discards. The biased-pilot experiment addresses matching only for top-predicted pilots.
  - (b) **Truncation sized by pilot prevalence**: advance the top round(π̂·n) candidates, or abstain when the pilot contains no line above c and otherwise apply LGO-CS or truncation. This is the obvious simple version of PPA without the bivariate-normal model and λ calibration.
  - (c) **Two-stage selection**: phenotype m lines (random or top-predicted) and advance the phenotyped lines above c (FDP 0 on the phenotype scale). Then report power over all superior lines of the group, pilot included. This is classical two-stage or multi-stage selection in breeding, which the paper neither cites nor compares with. In the top-predicted design the pilot itself probably captures a large share of the group's superior lines.
- **Why it matters.** A competing researcher would first ask whether the paper's main mechanism is needed at all. Without (a), "design matching" is a name for a correlation, not a demonstrated cause. Without (b) and (c), the practical recommendation may be dominated by simpler procedures breeders already use. (T1 in real_reviewer_patterns.md is the most frequent real reviewer complaint.)
- **Fix.**
  - Add (a) and (b) as rules in one_partition, and compute (c) from the stored pilot draws.
  - Run them on the development pool. If they enter the locked comparison, do so in a dated amendment written before the run, and report them alongside PM-LGO and PPA-PM.
  - Cite and discuss two-stage selection theory.
- **New experiment.** Yes. A development-pool run is cheap; a further locked run would need an amendment.

### R03-08 — MAJOR — Pilot cost and applicability: the pilot rules do not apply to the typical new group of Part 1, and the cost is not accounted for

- **Location.** Abstract ("a small pilot"); Discussion ("For a breeder, the cost…"); cover letter.
- **Evidence.**
  - Part 1's new groups have a median of 11 candidates (10th–90th percentile 6–34). E15 requires target groups of at least m + 15 = 25 lines, which excluded every locked rice and wheat group.
  - E15 candidate medians after the pilot (recomputed): pine 18.5, lentil 28.5, bean 32.5, soybean 43, barley 143.5. A 10-line pilot is about 35% of a pine group and about 25% of a lentil or bean group, which is not "small".
  - Power is computed only on the non-pilot candidates. The value of the phenotyped pilot lines and the cost of phenotyping them never enter the comparison. No cost-equivalent alternative is evaluated, for example spending the same m phenotypes to enlarge training or to phenotype the top-m (see R03-07c).
- **Why it matters.** The practical recommendation, a "practical recipe" for breeders, is evaluated on a population of groups different from the one the paper says breeders face, with phenotyping costs left out.
- **Fix.**
  - Report the distribution of group sizes eligible for E15 against E2, and what fraction of E2 new groups could host a pilot of m = 5, 10 or 20.
  - Add power over all superior lines of the group, pilot included.
  - Add a cost-normalised comparison (gain per phenotyped line), and state the minimum group size for the recipe in the abstract.
- **New experiment.** Mostly reanalysis. The cost-equivalent alternatives need the same small development run as R03-07.

### R03-09 — MODERATE — Post hoc evidence designed after E15 is presented as corroboration, and some descriptive claims are false

- **Location.** Abstract (simulation, pilot size, biased pilot); Results; Discussion ("PPA-PM … the most powerful FDR-controlling rule on the locked data, in the simulation … and at every pilot size").
- **Evidence.**
  - Git history: scripts/sim_known_truth.py and explore_biased_pilot.py were added on 2026-12-04 at 04:59 and their results between 05:42 and 06:33, after the E15 results were committed (00:27). No amendment specifies them.
  - The development pool is the data on which the rules were developed (pilot_v1–v4), so the development numbers (0.195 → 0.230 → 0.281) are in-sample for rule development.
  - The simulation draws g ~ N(0, K), GBLUP's own model, and adds a group offset that is unpredictable by construction. This is the best case for a pilot, and the text admits as much ("the setting where pilot-informed rules should help most"). The "4.8-fold" figure is 0.310 / 0.065 (h² = 0.2, τ² = 0.5), a ratio of small powers.
  - The "most powerful" claims are false in several settings:
    - E15, α = 0.1, m = 10: PM-LGO 0.234 against PPA-PM 0.231, and PPA-PM was not valid there.
    - Simulation, α = 0.2, h² = 0.2, τ² = 0: PM-LGO-FE 0.207 against PPA-PM 0.138. PPA beats PPA-PM at (0.5, 0.25) and (0.8, 0.25).
    - Pilot size m = 5, α = 0.2: PM-LGO-FE 0.293 and PM-LGO 0.276 against PPA-PM 0.271. The Results paragraph prints 0.276 and 0.271 itself.
  - In the biased-pilot experiment the top-predicted pilot "gave the most power of any design" (0.337 against 0.281), but the candidate sets differ: the top-predicted lines are removed. Power over different candidate sets is not comparable.
- **Fix.**
  - Label the simulation, pilot-size and biased-pilot analyses as "post hoc, designed after the locked E15 result".
  - Give absolute differences, not only fold changes, and remove "4.8-fold" from the abstract or give the absolute numbers.
  - Correct the "most powerful" statements.
  - Compare pilot protocols on a common basis: all superior lines of the group, pilot included.
  - Add a simulation in which the offset is correlated with genotype, or in which the score model is misspecified (for example sparse QTL).
- **New experiment.** Optional (extra simulation settings); the rest is rewording and reanalysis.

### R03-10 — MODERATE — Reuse of the "locked" data: E15 is labelled "Confirmation", but the locked data had been opened many times and shaped the motivation

- **Location.** Results heading "Confirmation on the locked data (E15)"; Methods ("the four other plant datasets were never used for any decision").
- **Evidence.**
  - Before E15 the locked lines and datasets had been read in at least 8 earlier runs: the release, the E5 re-run, and Amendments 3, 4, 5, 7, 8 and 9 (test_access_log.csv).
  - Amendment 10's stated reason ("All FDR-controlling rules evaluated so far reach control under new-group shift mainly by abstaining") is a finding obtained on those locked data.
  - Settings were fixed before E15 and the rules were developed on the development pool, which is commendable. But the locked data no longer form an untouched hold-out, and the eligibility rule chosen (≥ m + 15) removed two of the three development datasets.
- **Fix.**
  - Rename the section "Post hoc evaluation on the locked data (E15)".
  - Qualify "never used for any decision": state that the locked data were never used to set a rule or parameter, but that their earlier results motivated Part 2.
  - Add a sentence to Limitations.
- **New experiment.** No.

### R03-11 — MODERATE — The test-access log does not match the Methods, and an extra locked access is undisclosed

- **Location.** Methods ("2418 log entries"); Supplementary Methods S2 (table of runs; "has 2418 entries"; Amendment 5 last access 2026-12-03T14:37:19Z).
- **Evidence.**
  - results/test_access_log.csv has 2,429 entries. Eleven entries dated 2026-12-04T08:14:50Z (Amendment 5 / E10, commit 10d658c) carry the note "duplicate re-run in session 17 while GitHub was unreachable; E10 already complete on another branch; outputs discarded unread". Neither the manuscript nor the Supplementary run table mentions them.
  - The reason field of these rows contains embedded carriage returns, so `pandas.read_csv` produces spurious empty rows. The log is malformed as distributed.
- **Why it matters.** The paper's credibility rests on the access log ("every access to locked data was logged"). A stale count and an undisclosed locked re-run, even one discarded unread, undermine that claim.
- **Fix.**
  - Update the count to 2,429 and disclose the duplicate E10 access in Methods and in Supplementary Methods S2, with its note.
  - Repair the CSV (strip the CR characters).
  - Regenerate the Supplementary run table from the log automatically.
- **New experiment.** No.

### R03-12 — MODERATE — Reproducibility: the primary new rules are untested exploratory code outside the pipeline

- **Location.** Methods ("checked by unit tests of the partitions, rules and determinism"); Data availability.
- **Evidence.**
  - PM-LGO, PM-LGO-FE, OFF-LGO, PPA and PPA-PM exist only in scripts/explore_pilot.py, whose header reads "exploratory, DEVELOPMENT POOL ONLY; never locked lines or datasets". E15 and E16 are driven by scripts/run_e15.py and run_e16.py.
  - tests/ contains no test of any pilot rule (test_conformal, test_fdp_bound, test_gblup_pc, test_hierarchical, test_models, test_optcs, test_pooling, test_splits), and run_all.py does not reach E15 or E16.
  - The code is "available on request", not deposited.
- **Fix.**
  - Move the pilot rules into src/gscs with unit tests (for example PPA sizing on a known bivariate-normal case, and invariance of PM-LGO to pilot relabelling) and expose E15 and E16 through run_all.py.
  - Deposit the code and results (Zenodo DOI) rather than offering them on request. Frontiers expects public code for methods papers.
- **New experiment.** No.

### R03-13 — MODERATE — Journal fit and coherence after the rewrite

- **Location.** Whole manuscript; Manuscript.md header ("Figures: 12. Tables: 4."); Discussion "What a breeder can take from this"; Conclusion; keywords.
- **Evidence.**
  - 12 figures plus 4 tables makes 16 display items, above the Frontiers Original Research limit of 15.
  - The main text is 11,920 words (limit 12,000) even after a whole section was moved to the supplement (08_supplementary_moved.md, 3,353 words). The paper is effectively two papers.
  - After the rewrite, the "Four practical points" for breeders do not mention the pilot, the paper's new recommendation.
  - The first half of the Conclusion restates the old framing.
  - The keywords lack "pilot" or "two-stage selection".
  - The Introduction's last paragraph still describes Part 1 as "the planned part … negative", which is accurate, but the title and abstract now present the paper as a positive methods paper.
- **Fix.**
  - Cut to at most 15 display items: move Figure 1 or Figure 6, or Table 3, to the supplement.
  - Integrate the pilot recommendation into the breeder guidance, and align the title with what was confirmed.
  - Alternatively, split into two papers: Part 1 as a pre-registered negative result, and Part 2 as a methods paper with a fresh, pre-registered evaluation.
- **New experiment.** No.

## Minor issues (5 at most)

1. Abstract "77 traits" vs Methods "79 traits in total": say that the two extra traits are pig and oyster.
2. The Methods call the 70:30 group split "the pre-registered 70:30 split". The plan specified 60:40, changed to 70:30 by Deviation 1 before the release. Say "the 70:30 split fixed before the release (Deviation 1)".
3. Figure 9C is partition-weighted (e15_by_dataset.csv) while the text is unit-weighted. In pine, PPA-PM is below LGO-CS when partition-weighted (0.319 vs 0.340) but above when unit-weighted. State the weighting in the caption.
4. E16 intervals over 2 units (Supplementary Table S18) are meaningless. Omit them rather than print and disclaim them.
5. "Pre-specified post hoc run" (abstract) is confusing. Use "a post hoc evaluation specified in advance (Amendment 10)".

## Why not FATAL

No number I checked was fabricated, and the code does what the Methods describe without leakage. The planned negative results are reported honestly. The failures are overclaiming, selective emphasis, incomplete inference and missing baselines. All are correctable, mostly by reanalysis plus one small development-pool experiment, but they affect the paper's central new claims.

## Scores (1–10)

- Novelty: 6. Design-matched pilot calibration is a reasonable idea. The ceiling is a standard bivariate-normal computation, and two-stage selection is not discussed.
- Rigour: 5. Part 1 is strong. Part 2 lacks intervals, isolating baselines and an honest primary-outcome framing.
- Statistics: 4. Pseudo-replicated units, a 5-cluster bootstrap, no multiplicity adjustment, "control" claimed above α, and the ceiling misinterpreted.
- Reproducibility: 6. There is an excellent access log and a script for every number, but the access-log count is stale, the new rules are untested exploratory code, and the code is available only on request.
- Clarity: 6. Dense but readable. Two papers in one, with leftovers of the old framing.
- Journal fit: 6. The topic suits the Plant Breeding section, but the paper exceeds the display-item limit and sits at the word limit.

## Recommendation

**Major revision.** This borders on reject in its current framing. Part 1 is publishable. Part 2 needs:

- an abstract that states H10 failed;
- the false claims corrected (R03-01, R03-03, R03-09);
- reanalysis at the target-group level with intervals (R03-04, R03-05);
- the missing isolating and simpler baselines (R03-07);
- an honest treatment of pilot cost and applicability (R03-08).
