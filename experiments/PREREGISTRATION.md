# Pre-registration — v1

Project f_1 · target journal Frontiers in Plant Science (section Plant Breeding).
Committed before any release (locked-data) run and before any full study run; the Git commit timestamp is the record.

## 0. Disclosure of prior exploration
Before this document, exploratory runs were performed on the **development pool only** (wheatG, rice, pine; 80% of lines, locked lines excluded) to choose the design: `results/exploratory/dev_explore_v1–v5` (scripts `scripts/dev_explore*.py`). They informed: the calibration designs compared, the use of group-disjoint ("relationship-matched") calibration, dropping PC-based density-ratio weights from the main method (zero power) and dropping anchored offsets (worse validity). Consequently, **results on the development pool are partly exploratory**; the **confirmatory** evidence is the single pre-registered release evaluation on (i) the locked 20% lines of wheatG/rice/pine and (ii) the five locked plant datasets (barley, bean, lentil, maize, soybean), plus pig and oyster as external non-plant checks. No locked phenotype has been opened (`results/test_access_log.csv` does not yet exist).

## 1. Hypothesis and research questions
**Main hypothesis.** When breeding candidates are selected from genomic predictions, commonly used rules do not control the proportion of selected lines that are not truly superior; conformal selection with a calibration set whose relatedness to the training set matches that of the candidates controls this false discovery rate (FDR) at the nominal level, including for candidates from new families/subpopulations, and has more power than a model-based Bayesian FDR rule.

Definitions. Candidate j is *truly superior* if its observed phenotype y_j > c, where c is the (1−q) quantile of training-set phenotypes (top-q of the reference population). FDP = #selected non-superior / max(#selected,1); FDR = E[FDP]; power = #selected superior / #superior candidates.

| RQ | Question | Experiment |
|---|---|---|
| RQ1 | How large is the FDP of standard selection rules (truncation top-q, plug-in ŷ>c, one-sided interval, Bayesian FDR) and what power do they have? | E1, E2 |
| RQ2 | Does conformal selection control FDR at α under random splits and under new-group (family/subpopulation/genetic-cluster) shift, and how does the calibration design (shared vs relationship-matched) affect validity and power? | E1, E2, ablation A1–A3 |
| RQ3 | How variable is FDR conditional on a particular new group, and how many phenotyped lines of that group (local calibration) are needed for an exact per-group guarantee, at what power? | E3 |
| RQ4 | Does the choice of score model (GBLUP, RKHS, LightGBM) change validity or power? | E4 |
| RQ5 | How does FDR defined on phenotypes relate to FDR on genetic values as heritability varies? | E5 (semi-synthetic) |

## 2. Datasets, traits, groups
- Datasets and roles: `data/LOCK.md`, `data/DATASETS.md` (EasyGeSe, Zenodo 15348871, CC-BY-4.0).
- Traits: all traits passing the mechanical rule (≥10 distinct values, ≤20% missing; `gscs.data.trait_list`), in file order.
- Groups for shift scenarios: (a) genetic clusters, k-means (k = 10, 20 initialisations, seed 0) on the top 10 genotype principal components, computed per dataset on the analysed lines (genotype-only); (b) real groups where available: pine full-sib families (Resende et al. 2012 pedigree), rice subpopulations (Zhao et al. 2011). For locked datasets only (a) is used (no labels verified).
- Genomic relationship matrix (GRM): VanRaden method 1 computed once per dataset from all analysed lines' genotypes (allele frequencies from all lines; genotype-only, no phenotypes). Marker QC: MAF ≥ 0.05 on analysed lines.

## 3. Splits and replicates
- Seeds: replicate r of dataset d (index in fixed list DEV+LOCKED+EXTERNAL), trait t (index in trait list), experiment e (index 1..5): seed = 10^6·e + 10^4·d + 100·t + r.
- Near-duplicate genotype pairs (≥ 99% identical calls) are always in the same partition (assigned via union-find before splitting).
- **E1 random (exchangeable):** lines randomly split 50% training / 25% calibration / 25% candidates. R = 100 replicates per dataset–trait.
- **E2 new group:** target group(s) = candidates: one random genetic cluster with ≥ 20 lines; for pine families, 4 random families pooled ("a new set of crosses"); for rice subpopulations, one random subpopulation with ≥ 20 lines. Remaining groups randomly split 60% training groups / 40% calibration groups (relationship-matched calibration = lines of calibration groups). For the comparison A1, a *shared* calibration set of equal size is drawn at random from the training groups' lines and removed from training, so training and calibration sizes are identical between designs. R = 100.
- **E3 conditional:** for every eligible target group (≥ 30 lines; pine: each of 10 fixed random 4-family sets), 50 replicates of the E2 partition of the other groups; per-group FDR. Local calibration: m ∈ {10, 20} random lines of the target group phenotyped and used as the only calibration set (exact exchangeability), remaining target lines as candidates.
- **E4 models:** E1 and E2 with GBLUP, RKHS, LightGBM; development datasets only and the first 6 traits per dataset (compute budget), R = 50.
- **E5 semi-synthetic:** real genotypes (all datasets); genetic values g = Zβ with (i) 100 random QTL with normal effects, (ii) all markers with normal effects; heritability h² ∈ {0.2, 0.5, 0.8}; y = g + e. Superior on genetic value: g > c_g, with c_g the (1−q) quantile of training g. FDR on y and on g for the E1 and E2 designs; R = 50 per setting.

## 4. Methods compared
Score model fitted on training lines only; calibration and candidate labels never used for fitting or tuning.
- Score models: GBLUP (REML variance components, EMMA-type spectral algorithm); RKHS Gaussian kernel ridge (bandwidth × ridge grid 4×3, inner 3-fold CV on training lines); LightGBM (6 configurations, inner 3-fold CV). Same tuning budget principle: each model's only tuning is its inner CV on training lines.
- Rules: truncation (top q fraction of candidates by ŷ); plug-in (ŷ > c); one-sided Gaussian interval (ŷ − z_{1−α}·sd > c, GBLUP predictive sd); Bayesian FDR (GBLUP Gaussian predictive distribution, largest top set with mean posterior null probability ≤ α); conformal selection (CS; Jin & Candès 2023) with relationship-matched calibration (**proposed main rule, "RM-CS"**); CS with shared calibration; weighted CS (Jin & Candès 2025 algorithm with deterministic pruning) and plain BH on weighted p-values, with 1-D relatedness density-ratio weights (relatedness = mean of the 5 largest GRM entries to training lines; logistic regression on (r, r²); weights capped at 20); local-calibration CS (E3).
- Ablations: A1 shared vs relationship-matched calibration; A2 relatedness weights on/off; A3 score = ŷ vs standardised margin (c − ŷ)/sd; A4 pruning (WCS) vs plain BH (WBH).

## 5. Endpoints
- **Primary:** FDR and power of RM-CS with GBLUP at α = 0.2, q = 0.2 in E2 (new group), pooled over all datasets–traits–groupings, and per dataset.
- **Secondary:** same at α = 0.1; E1; all rules; number selected; realised selection differential (mean phenotype of selected − mean of candidates, in candidate SD units); per-group FDR (E3); E4 and E5 metrics; runtime (seconds per replicate, hardware recorded).
- Sensitivity (secondary, development datasets): α ∈ {0.05, 0.1, 0.2, 0.3}; q ∈ {0.1, 0.2, 0.3}; calibration fraction (E1) 0.25 vs 0.40; k ∈ {5, 10, 20} clusters.

## 6. Statistical analysis
- Unit of analysis for validity: dataset–trait(–grouping) unit; FDR estimate = mean FDP over its replicates, 95% CI by percentile bootstrap over replicates (2,000 resamples). Pooled estimates: mean over units with cluster bootstrap over units (2,000).
- **Validity criterion (H2):** a rule "controls FDR" in a scenario if the pooled FDR ≤ α and the upper 95% CI ≤ α + 0.02 (Monte-Carlo tolerance), and the share of units with unit-level FDR > α whose 95% CI lower bound exceeds α is ≤ 5%.
- **Power comparisons (H3, A1–A4):** paired by replicate (same splits); per unit compute the mean paired difference in power; test across units with the Wilcoxon signed-rank test; Holm correction over the family of pre-specified comparisons {RM-CS vs Bayesian FDR, RM-CS vs shared CS, RM-CS vs WCS_r, RM-CS vs WBH_r, ŷ vs z score} × {α=0.1, 0.2} × {E1, E2}. Effect size: median paired difference with bootstrap CI.
- **H1:** truncation and plug-in pooled FDR with CI; claim "does not control" if lower CI > α.
- **H5:** FDR_g − FDR_y per h² with bootstrap CIs; regression of FDR_g on h² (descriptive).
- Unbiased reporting: all rules, all datasets, all traits, both α levels are reported (supplementary tables); failures are reported.

## 7. What counts as failure
- H2 fails if RM-CS does not meet the validity criterion in E2 on the confirmatory (locked) data; then the paper reports this as a negative result and does not claim FDR control under shift.
- H3 fails if RM-CS power is not significantly higher than Bayesian FDR (Holm-adjusted p ≥ 0.05) on confirmatory data.
- Stopping rule: the release evaluation is run once with the code version tagged `prereg-v1`-plus-implementation (commit recorded in the access log). Any re-run after seeing release results must be reported as a deviation with both results shown.

## 8. Test-set lock
`data/LOCK.md`. Release runs: `python run_all.py --mode full --release --reason "<text>"`; every locked access is logged in `results/test_access_log.csv`; the number of release evaluations will be reported in Methods.

## Deviations
(none yet)

### Deviation 1 — 2026-11-30T02:48:12Z (before any full or release run)
- Change: E2/E3 partition of non-target groups from 60% training groups / 40% calibration groups to **70% / 30%**.
- Reason: with the shared-calibration comparison (A1) a set of the same size as the relationship-matched calibration set is removed from training, so 60/40 left only ~20% of non-target lines for training and made splits infeasible for some wheat clusters in quick mode (results/quick, not analysed). 70/30 leaves ~40% for training and ~30% for each calibration set. Decided from feasibility only; no performance result was looked at.

### Deviation 2 — 2026-11-30T02:51:22Z (before any release run; no locked data opened)
- Change: **maize removed** from the locked confirmation datasets (now barley, bean, lentil, soybean; external pig, oyster).
- Reason: sibling project f_3 (same journal) uses Genomes-to-Fields maize with conformal methods; EasyGeSe maize is G2F-derived. Removing it avoids any shared dataset between the two projects (MASTER_PROMPT E.2b). Decided without looking at any maize phenotype.

### Amendment 1 — 2026-11-30T03:05:39Z (novelty-improvement iteration 1, E.6.5; before any release run)
- Observation (development pool, results/dev/): RM-CS validity depends on the number of calibration groups (pooled FDR at α=0.1 in E2/E6: 0.168 with 5 clusters, 0.125 with 10, 0.086 with 20; pine families 0.088); with few calibration groups the group-level prediction bias is not averaged out (75% of replicates select nothing and selected sets have FDP ≈ 0.4–0.5).
- Added rule **LGO-CS (leave-group-out cross-conformal selection)**: all non-target lines N are partitioned by group into K = min(10, #groups) folds (random assignment of groups to folds); model k is fitted on N minus fold k; calibration score of line i in fold k uses model k; candidate j is compared with calibration line i using the same model: p_j = (1 + #{i: y_i ≤ c, μ_k(i)(x_i) > μ_k(i)(x_j)}) / (|N| + 1); BH at α. In E1 (no groups), folds are random over near-duplicate atoms (K = 10). Threshold c is identical to the other rules in the same replicate (quantile of the RM-CS training set), so all rules share one truth definition.
- Hypothesis H2b (added): LGO-CS meets the validity criterion in E2 at α = 0.1 and 0.2 and has higher power than RM-CS (paired Wilcoxon, Holm within the existing family extended by {LGO-CS vs RM-CS, LGO-CS vs bayesFDR} × {α=0.1,0.2} × {E1,E2}).
- Caveat recorded in advance: cross-conformal p-values do not carry the exact finite-sample guarantee of split-conformal p-values (analogous to CV+/jackknife+); validity is assessed empirically.
- Runs: E1, E2, E3 (newgroup design), E6 re-run on the development pool with the added rule (seeds unchanged, so existing rules reproduce exactly); release evaluation will include it.

### Deviation 3 — 2026-11-30T10:23:49Z (bug fix; E5 re-run on development and release data)
- Bug: in run_replicate the GBLUP-estimated heritability (key "h2") overwrote the simulated-heritability tag "h2" of E5 rows, so E5 results could not be grouped by the simulated heritability. Fixed by renaming the estimate to "h2_hat".
- Action: E5 outputs (dev and release) deleted unread for analysis purposes (only a garbled summary table was printed, which could not be interpreted by heritability) and re-run with identical seeds. This is a second access to locked data for E5 only; it is logged in results/test_access_log.csv with this reason. No other experiment is affected (for E1–E4 the column "h2" holds the estimate and is not used by any analysis).

### Deviation 4 — 2026-12-01T21:52:50Z (analysis-only additions after the release; novelty iteration 2)
- Added **sensitivity analysis S1 (dataset-level bootstrap)**: pooled FDR and power with 95% CIs from a two-stage bootstrap that resamples datasets with replacement, then units within the resampled datasets (2,000 resamples), because dataset × trait units within one dataset are correlated. Applied to the release unit summaries already computed; no new model fits, no new access to locked data. The pre-registered unit bootstrap remains the primary analysis; both are reported.
- Added **exploratory analysis X1 (mechanism of group-conditional failure)** on the **development pool only** (results/dev E3; no locked data): per target group, relate the group-level FDR of each rule to (a) the mean genomic relationship of the group's lines with the non-target lines and (b) the group's phenotypic mean relative to the non-target lines (in phenotypic SD units). Descriptive: Spearman correlations and a per-rule linear regression of group FDR on (a) and (b), with bootstrap CIs over groups. Labelled exploratory in the paper.
- Reason: independent benchmark scorer (benchmark/benchmark_report_v2.md) flagged correlated units and the missing explanation of group-conditional failures. Decided before computing either analysis.

### Deviation 5 — 2026-12-01T21:56:38Z (recorded retrospectively; E4 settings)
- The pre-registration (§3) states R = 50 partitions for E4. The pipeline committed 7 minutes after the pre-registration (commit 1c65fbb, 2026-11-30T02:50Z, before any full or release run) set **R = 20** for E4 for compute reasons (LightGBM and RKHS inner cross-validation take ~80 min per rice trait at R = 20). The change was not entered in this log at the time; it is recorded now. E4 is a development-only, secondary experiment; no locked data are involved.
- At the time of this entry E4 was incomplete (11 of 18 dataset × trait units: pine 6/6, wheatG 4/6, rice 1/6) because the earlier session ended during the run. The remaining 7 units are being run with the same code and seeds; E4 results in the paper will be reported only once all 18 units are complete, or, if not, explicitly as 11/18 units.

### Deviation 6 — 2026-12-01T22:02:50Z (analysis code corrected to the pre-registration)
- The analysis script computed unit-level bootstrap intervals with 500 resamples instead of the pre-registered 2,000 (§6); found by the independent benchmark scorer. Corrected to 2,000 and both scopes re-analysed; point estimates are unchanged, intervals and the unit-level part of the validity criterion may change slightly. Both versions are in Git history.
- Also disclosed (not a code change): E2 partitions that were infeasible under the pre-registered minimum sizes (§3, e2_split) were skipped, so the effective number of partitions per unit is below 100 (reported in Methods).

### Deviation 7 — 2026-12-01T22:20:15Z (added uncertainty for E5; no effect on point estimates)
- The pre-registration specified E5 metrics without an interval method, and the E5 summary and Figure 6 carried point estimates only. Added 95% CIs by a cluster bootstrap over datasets (2,000 resamples; datasets resampled with replacement, row-weighted mean FDP and power recomputed). Point estimates are unchanged. Reason: every plotted estimate needs an interval (pre-registered reporting standard). No new runs and no new access to locked data; the release E5 outputs are re-summarised from the committed run files.

### Amendment 2 — 2026-12-01T22:42:35Z (post hoc, after the release run; response to editorial review R00; development data only)
- Reason: the score-model experiment E4 was run before Amendment 1 and did not include LGO-CS, so the validity of the recommended rule had been shown only with GBLUP scores; E4 was also incomplete (11 of 18 units).
- Change: E4 adds LGO-CS for every score model (GBLUP, RKHS, LightGBM), in both the random and the new-group design, using the same leave-group-out folds as in E1/E2 (K = min(10, number of groups); random design: folds over near-duplicate atoms). For RKHS and LightGBM, hyperparameters are tuned once by the model's own inner CV (same grids and budget as before) on all non-candidate lines, and the K fold models are refitted with these fixed hyperparameters. Candidates are never used for tuning. Because tuning sees the labels of all calibration folds, the fold models are not strictly independent of their calibration fold; this is disclosed as a limitation of the RKHS/LightGBM LGO-CS rows. GBLUP refits its variance components in every fold as in E1/E2.
- Partitions: R = 20 per unit as in Deviation 5 (compute: RKHS and LightGBM with inner CV take 12–80 min per unit at R = 20 on 4 CPU cores; R = 50 for all 18 units would take several days). Monte Carlo uncertainty is reported through the unit-level intervals.
- All 18 units (wheat, rice, pine; first 6 traits each) are re-run from scratch with the original seeds; LGO-CS uses its own random stream, so the pre-existing rules reproduce exactly. The previous incomplete E4 outputs are removed from the working tree (kept in Git history).
- No locked lines or datasets are used. All E4 results remain development (exploratory) evidence; LGO-CS rows in E4 are labelled post hoc.

### Amendment 3 — 2026-12-01T22:45:48Z (post hoc, after the release run; response to editorial review R00; one additional logged access to locked data)
All items below are post hoc and are reported as such. None changes a pre-registered verdict.
- **A3.1 Error of returned lists (re-analysis, no new runs).** For every unit: the share of partitions with a non-empty list, the mean false discovery proportion over partitions with a non-empty list (conditional FDR, an estimate of the positive FDR), and the median list size when non-empty. Pooled as means over units that ever returned a list, with a bootstrap over units (2,000 resamples, separate random stream so existing intervals are unchanged).
- **A3.2 Strata and independence (re-analysis).** Primary endpoints reported separately for (a) locked lines of the development datasets and (b) the independent locked datasets; plant-only pooled estimates (pig and oyster excluded) alongside the all-dataset estimates; E3 summarised at the level of distinct target groups (traits averaged within a group); dataset-level (two-stage) resampling also applied to the paired power comparisons; stability of the unit-level count across 20 bootstrap seeds.
- **A3.3 E7 (release, same partitions and seeds as E1/E2).** (i) Truncation of fixed fractions 1, 2, 5, 10 and 20% of candidates (FDR–power frontier); (ii) truncation of exactly as many lines as each α-controlled rule selected in the same partition (matched list size), to separate the effect of calibration from that of selection intensity; (iii) RM-CS and LGO-CS with the superiority threshold c computed from all non-candidate lines instead of the training subset (selection and evaluation), as a sensitivity analysis of the threshold definition. E7 reproduces the E1/E2 rule outputs exactly (checked in quick mode: 288/288 rows identical).
- **A3.4 E8 (release, same partitions and simulated traits as E5).** LGO-CS added to the semi-synthetic experiment, with truth defined on phenotypes and on genetic values.
- Access: E7 and E8 read the locked lines and datasets once, with --release and reason "Amendment 3 (post hoc, review R00)"; logged in results/test_access_log.csv. No method, threshold or setting was chosen on these outputs.

### Deviation 8 — 2026-12-01T23:16:59Z (correction to the pre-registered dataset roles; post hoc)
- The lock (data/LOCK.md, committed before any model was fitted, referenced by §2) designates pig and oyster as "external non-plant checks (release only, supplementary)". The release analysis nevertheless pooled them with the plant datasets in every primary estimate; no deviation recorded this. Pooled (primary) estimates are now computed on the seven plant datasets, as pre-registered; pig and oyster are reported as external checks (by dataset and in a supplementary all-dataset pool). Unit-level summaries are unchanged.
- Disclosure: the effect of this correction was known before it was made. In a re-analysis requested by an internal pre-submission review, the plant-only pool gave 6 of 124 E2 units for LGO-CS (α = 0.2) with an interval above α (allowance 6.2) against 7 of 126 with all datasets; across 20 bootstrap seeds the plant-only count was 6–7 (median 7). The unit-level verdict for LGO-CS at α = 0.2 is therefore borderline in both pools and is reported as not met, whichever count the primary bootstrap seed gives.

### Deviation 9 (2026-12-02): per-replicate checkpoints in E4 (engineering only)
Each E4 unit (one trait, 20 replicates, three score models) takes 1.5-2 h, and repeated interruptions of the compute environment prevented any unit from finishing. The E4 runner now stores the results of each replicate as soon as it finishes and reloads them when a run is restarted. Replicates are seeded independently, so the outputs are unchanged; on wheat, a run interrupted after the first of two replicates and then resumed gave rows identical to an uninterrupted run, apart from wall-clock timings. Design, seeds, metrics and analysis are unchanged.

### Amendment 4 — 2026-12-03T10:28:43Z (post hoc, after the release run; response to review R01; one additional logged access to locked data)
All items below are post hoc and reported as such. None changes a pre-registered verdict.
- **Reason.** The pre-registered definition (§1) calls a candidate superior when its phenotype is in the upper q tail of the training phenotypes, for every trait. For disease scores and some other traits the upper tail is the undesirable one, so "superior" in the pre-registered analysis means "upper phenotypic tail", not "agronomically better" (review R01-01).
- **A4.1 Trait direction table (fixed before any run under this amendment).** data/trait_direction.csv assigns each analysed trait direction +1 (higher is better), −1 (lower is better) or 0 (no single breeding direction, or scoring direction not documented in EasyGeSe), with a one-line reason. It was written from trait names and standard trait meanings only, before any result in the desirable direction was seen; it is not changed after the run.
- **A4.2 E9 (release; development pool also run first as a check).** E1 and E2 (all pre-registered groupings, LGO-CS included) re-run on traits with direction ±1, with the phenotype multiplied by the direction, so that "superior" means the desirable tail. Partitions and seeds are those of E1/E2 (identical split seeds); for direction +1 traits the rows must reproduce E1/E2 exactly, which is checked. Rows also record the predictive ability of GBLUP on the candidates (Pearson correlation of predictions with phenotypes).
- **A4.3 Re-analyses of existing E1/E2 outputs (no new runs):** candidate-set and superior-line counts per partition; FDR of random selection of the same list size (1 − share of superior candidates); realised selection differential (pre-registered secondary endpoint, now reported); heritability estimates; the probability that a conformal rule returns a list given that the candidate set does or does not contain a superior line.
- **Analysis.** The pre-registered analysis (upper tail) stays primary and is relabelled "upper phenotypic tail". The desirable-direction analysis is reported alongside it, on the 26 directed traits (18 with direction +1, 8 with −1), pooled and by stratum, with the same validity criterion. Traits with direction 0 are reported as such and are not used in the desirable-direction analysis.
- **Access.** E9 reads the locked lines and datasets once, with --release and reason "Amendment 4 (post hoc, review R01)"; logged in results/test_access_log.csv. No method, threshold or setting is changed.
- **Erratum (2026-12-03, before the release E9 run).** The direction table committed with this amendment (commit 2ba437a, unchanged since) holds 25 directed traits (18 with direction +1, 7 with −1) and 54 with direction 0; the count "26 (18 with +1, 8 with −1)" above is a counting error in this text. The table is authoritative. Development check: E9 rows for direction +1 traits reproduce the E1/E2 development rows exactly (results/dev/e9_reproduction_check.json, 439,200 rows, maximum difference 0).

### Amendment 5 — 2026-12-03T10:52:40Z (post hoc, after the release run; response to review R01; one additional logged access to locked data)
All items are post hoc and reported as such. None changes a pre-registered verdict.
- **Reason.** (R01-11) The pre-registered GBLUP has an intercept as its only fixed effect; with structured panels a model with principal components (PCs) as fixed covariates is standard, and the observed failure in groups with a high phenotypic mean is the expected bias of shrinking to one mean. (R01-03) Predictive ability on the candidates was not recorded for the pre-registered runs.
- **A5.1 Model GBLUP-PC.** y = Fβ + g + e with F = [1, first 5 PCs of the marker matrix]; g ~ N(0, σ²_g K) with the same VanRaden K; variance components by REML (eigen formulation, determinant of F'H⁻¹F in the REML criterion). PCs are those already stored in the data bundle (computed from genotypes of all lines of the partition pool, like K; no phenotypes). The number of PCs (5) is fixed here and not tuned.
- **A5.2 E10.** E1 and E2 (all pre-registered groupings) on all analysed traits in the pre-registered (upper-tail) direction, with identical seeds and partitions, for two score models: GBLUP (must reproduce the E1/E2 rows exactly; adds predictive ability) and GBLUP-PC. All rules including LGO-CS (fold models of the same class). Rows additionally record the Pearson and Spearman correlations of predictions with phenotypes among the candidates and, for E2, the phenotypic mean of the target group relative to the non-target lines (in phenotypic SD).
- **Analysis.** For each model: pooled FDR, power, FDR of returned lists, validity criterion (as pre-registered), predictive ability; and the Spearman correlation of partition-level FDP of LGO-CS and RM-CS with the target group's relative mean (does the dependence weaken with PCs?). Development pool first (check that GBLUP rows reproduce E1/E2), then release.
- **Access.** E10 reads the locked lines and datasets once, with --release and reason "Amendment 5 (post hoc, review R01): GBLUP-PC and predictive ability"; logged in results/test_access_log.csv.
