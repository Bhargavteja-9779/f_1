# Review R01: plant breeding and quantitative genetics referee

**Manuscript:** "Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift"
**Journal / section:** Frontiers in Plant Science, Plant Breeding
**Reviewer:** R1 (plant breeding / quantitative genetics)
**Round:** 1
**Starting position:** reject unless the manuscript shows otherwise.

## What I read and checked

I read `manuscript/build/Manuscript.md` in full, all of `supplementary/Supplementary_Material.md` (Methods S1–S2, Results S1, Tables S1–S10), the release figures (Fig. 2, 3, 4, 5 and 7 viewed as PNG) and Tables 1–4. I also read the code in `src/gscs/` (`models.py`, `selection.py`, `experiments.py`, `data.py`) and the group files in `data/groups/`.

I re-analysed the per-partition release outputs (`results/runs/E1|E2/*/release/*/*/metrics.csv.gz`), restricted to the seven plant datasets with q = 0.2 and α = 0.2 unless stated. Every number below that is marked "(my re-analysis)" comes from these files. The manuscript does not report any of them.

I checked the manuscript against every theme in `REVIEW/real_reviewer_patterns.md` (T1–T17 and the Section 3 checklist). The mapping is at the end of this report.

## Summary of the submission

The authors take seven public plant genomic-prediction datasets from EasyGeSe, with pig and oyster as external checks. They ask how often lines picked from GBLUP predictions are "truly superior", defined as a phenotype above the 80th percentile of the training lines. They compare truncation, plug-in, Gaussian-interval, Bayesian-FDR and conformal-selection rules, and test the conformal rules under three calibration designs, under random splits and under "new genetic group" splits.

- The pre-registered main rule (RM-CS) fails under shift.
- A rule added by amendment (LGO-CS) controls the pooled FDR, but only borderline at unit level.
- Post hoc analyses show that the α-controlled rules reach average control mostly by returning nothing, and that returned lists have error rates of 0.3–0.6.
- The title and the take-home message rest on these post hoc results.

## Overall assessment

The statistical bookkeeping is unusually transparent: lock, access log, deviations and amendments. I credit that. Transparency about a flawed design does not make the design fit for this journal's readers, though.

From a breeding standpoint the study has four problems:

1. It evaluates "superiority" in the wrong direction for a large share of the traits.
2. Its primary endpoint is estimated on candidate cohorts of about ten lines drawn from diversity panels, not from breeding programmes.
3. Its headline truncation numbers are a re-expression of predictive ability, which the paper never reports.
4. It frames informative abstention as a defect, while leaving out the breeder-relevant outcome, selection response, that it pre-registered and computed.

The central statistical lesson is that the FDR is not the positive FDR, and that BH on a monotone score only picks a cut-off on the ranking. That lesson is textbook (Storey 2002/2003; Jin and Candès 2023). It does not by itself justify a 8,100-word Original Research article in a plant breeding section.

Previous rounds seem to have concentrated on the statistical validity criterion and on pre-registration hygiene. They missed the domain problems below, and several of these change what the results mean.

## Issues

### R01-01 — FATAL — "Truly superior" is the wrong tail for a large share of the traits; the independent validation datasets contain almost no trait for which the top 20% is superior

**Location:** Methods "Breeding decision and error rates" (line 53); Methods "Data" (line 43, trait rule); Table 1; `src/gscs/experiments.py::run_replicate` (`c = quantile(y[tr], 1 - q)`, `sup = y > c`); `src/gscs/selection.py` (every rule selects the upper tail).

**Evidence.** Every trait is treated as higher-is-better, and no selection direction is coded anywhere. The analysed traits (from the `*Y.csv` headers after the authors' own `trait_list` rule) include:

- **Disease scores** (higher means more diseased or susceptible): wheat FHB, SEP and DTR; barley BaMMV and BaYMV (the only two barley traits); pine gall and rustbin; rice Straighthead_susceptibility and Blast_resistance (10-level score); soybean Wilt.
- **Phenology**, where "superior" depends on the target environment and is usually not the latest: wheat HD; rice flowering time at Arkansas and Aberdeen, two FT ratios, and Year06/Year07 Arkansas flowering time; bean DF and DPM; lentil DTF, VEG, DTM, DTS and REP (all five lentil traits).
- **Traits with intermediate optima or no breeding direction:** plant height in wheat and rice, rice culm habit, seed length/width ratios, and soybean C13.

Of the 14 new-group units from the four "never-used" plant datasets (the paper's independent evidence), only bean Yd, PHI and X100SdW, and arguably soybean C13, are traits for which the top 20% is plausibly "superior". The other ten units are disease or phenology scores. For those, the paper measures how reliably GBLUP finds the most susceptible or latest-flowering lines.

**Why it matters.** The paper asks "how often genomically selected lines are truly superior" and tells breeders that "the best-predicted lines of a genuinely new population [are] wrong more often than right". Neither statement holds for a breeding objective when the selected lines are the most diseased ones. The FDR mechanics are roughly symmetric, so the statistical point might survive. Upper and lower tails are not exchangeable, though, once you have skew (wheat SEP skew 1.3, rice panicle fertility −1.6, pig PFAI 2.0), major-gene resistance (barley rym loci), or structure-driven phenology (photoperiod-sensitivity groups in rice and lentil). For these reasons the numbers cannot simply be carried over.

**Fix.**
1. Assign each trait a documented selection direction, or an "intermediate/no direction" label, before re-analysis, using the original publications.
2. Re-run E1–E3 and E7 with the correct tail.
3. Make the primary endpoint traits with a defined breeding direction, with the others as sensitivity analyses.
4. Report per-trait direction in Table 1.

**New experiment:** yes (a re-run of the existing pipeline with trait-specific direction; no new data).

### R01-02 — MAJOR — The primary endpoint is estimated on tiny, undisclosed candidate cohorts; a quarter of partitions contain no superior line

**Location:** Methods "Experiments" (E2, line 83/87); Results line 111 and Fig. 7A/B; Table 2; Supplementary Table S10. The manuscript never states candidate-set sizes.

**Evidence (my re-analysis of E2 release, plant datasets).**
- Candidate-set size m: median 11, 10th–90th percentile 6–36. Medians by dataset: wheat 9, rice 8, pine 12.
- Truly superior candidates per partition: median 2.
- 26% of partitions contain **no** superior candidate (36% when m ≤ 10). In those partitions every non-empty list has FDP = 1 by definition.
- Truncation lists under shift have median size 2, and 28% are single lines (Table S10).
- The E7 "top 1, 2, 5, 10%" truncation points in Fig. 7B are, for most partitions, all the same single line, because `truncation()` uses `max(1, round(prop*m))`. The near-flat "frontier" in Fig. 7B is therefore an artefact of m, not evidence that "no fixed list size is reliable".
- Training sets are also small (median 84 lines in wheat and 89 in rice for E2).

For fairness, I checked whether the abstention result is merely a small-m effect. LGO-CS returned a list in 33%, 27%, 28% and 28% of partitions for m in (0,10], (10,20], (20,50] and > 50. So the return rate does not increase with m in these data. The authors should show this themselves, because it supports them. The > 50 stratum is only 453 partitions from a few locked datasets.

**Why it matters.** Breeders using genomic selection choose among hundreds to thousands of genotyped candidates per cycle, trained on hundreds to thousands of phenotyped lines. A conclusion about "lists returned in 29% of cycles" and "returned lists with error 0.44" is drawn mostly from cohorts of 5–20 lines. In those cohorts, one line is 5–20% of the list and many cohorts contain nothing to find. Readers cannot judge transferability, because m, n_cal, n_train and n_superior are not reported anywhere in the manuscript.

**Fix.**
1. Report the distributions of m, n_cal, n_train and the number of superior candidates per scenario and dataset in the main text (Table 1 or a new table).
2. Stratify FDR, return rate and returned-list FDR by m and by number of superior candidates.
3. Remove the 1/2/5/10% truncation points wherever they collapse to one line, or plot by absolute list size.
4. Add a scenario with realistic candidate numbers, for example new groups drawn from barley (1,438 lines) and pig (1,709), or a larger programme dataset (see R01-06).

**New experiment:** yes, for the realistic-size scenario. Reporting and stratification need no new runs.

### R01-03 — MAJOR — The truncation "FDR" headline is predictive ability in disguise; neither predictive ability nor a random-selection baseline is reported, and the authors' explanation of the shift result does not fit their own data

**Location:** Abstract; Results line 109–111; Discussion line 151 and 181; Table 2.

**Evidence.**

*Truncation is selection on a bivariate normal pair.* When you truncate the top 20% on ŷ and score against the top 20% on y, the expected FDP is fixed by the correlation r between ŷ and y. My calculation of 1 − P(Y > z, Ŷ > z)/0.2 gives 0.67 for r = 0.3, 0.56 for r = 0.5 and 0.50 for r = 0.6. The E1 value of 0.510 therefore corresponds to a predictive ability of about 0.6, and the E2 value of 0.680 to about 0.3.

*No accuracy is reported.* Predictive ability (overall or within group) appears nowhere in the paper or the supplement.

*No random baseline is given.* Random selection has FDR ≈ 1 − n_sup/m. My re-analysis gives a random-selection FDR of **0.807 (E1) and 0.790 (E2)**. Under shift, truncation (0.680) is therefore only 0.11 better than choosing lines at random:

| Dataset | Truncation FDR | Random-selection FDR |
|---|---|---|
| Barley | 0.758 | 0.792 |
| Soybean | 0.730 | 0.783 |
| Lentil | 0.725 | 0.785 |

*The authors' explanation does not fit.* They explain the shift result as "partly definitional, because a new group with a low mean contains few lines above a threshold set on the reference population" (line 111). Their own data contradict this as the main driver: on average 21% of new-group candidates are superior, the same share as in the reference population. The driver is that GBLUP ranks within an unrelated group little better than chance. Low within-family and within-subpopulation accuracy has been known since Habier et al. (2007) and Riedelsheimer et al. (2013).

**Why it matters.** A breeder reading "two thirds of a truncation list from a new group is not superior" will think this is new information about selection. It is a restatement of near-zero within-group predictive ability. Without r and a random baseline, the reader cannot tell whether a rule adds anything.

**Fix.**
1. Report, per unit and pooled, the overall and within-candidate-set predictive ability (Pearson and Spearman of ŷ with y among candidates).
2. Report the random-selection FDR, and the bivariate-normal expected truncation FDR at the observed r, beside every truncation estimate.
3. Remove or correct the "definitional" explanation.

**New experiment:** no. Per-line predictions need re-running only if they were not stored, which by line 135 they were not; computing r requires a re-run of the existing partitions.

### R01-04 — MAJOR — Abstention is informative, and treating it only as a defect misreads its breeding value

**Location:** Abstract "Discussion"; Results line 127–129; Discussion line 151–157 and 181; Fig. 7C.

**Evidence (my re-analysis, E2 release, α = 0.2):**

| Rule | Returns a list: ≥ 1 superior candidate | Returns a list: no superior candidate | Returns a list: ≥ 3 superior candidates |
|---|---|---|---|
| LGO-CS | 38% | 7% | 48% |
| Shared calibration | 32% | 8% | — |
| Bayesian FDR | 8% | 0.2% | — |

Only 6% of LGO-CS's returned lists come from partitions with no superior candidate, against 26% of all partitions. So whether a rule abstains strongly separates groups worth sampling from groups that are not.

**Why it matters.** For a breeder evaluating an exotic, introgression or new-cross population, "this population contains nothing above the elite threshold, do not advance any of it" is a decision with real value (pre-breeding triage, choosing donor populations). The manuscript concludes the opposite: that FDR rules "achieve average control mainly by abstaining" and are of little use. That conclusion does not follow from the evidence. Abstention is the part of the procedure that distinguishes it from truncation. The size-matched comparison (line 129) conditions on the size of the returned list and so removes exactly that information.

**Fix.**
1. Report the return rate conditional on the number of superior candidates (or on the group's true superior share), with a discrimination measure such as an ROC for "group contains ≥ k superior lines".
2. Compare this with simple group-level baselines (predicted group mean vs c; max ŷ vs c).
3. Revise the abstract, the Discussion and the conclusion to state what abstention does and does not achieve.

**New experiment:** no (re-analysis of stored outputs).

### R01-05 — MAJOR — The breeder-relevant outcome, response to selection, was pre-registered, computed and then not reported; FDR at a binary threshold is not a breeding objective

**Location:** Supplementary Methods S2 §5 (pre-registered secondary endpoint "realised selection differential"); `src/gscs/experiments.py::metrics` (`seldiff`); stored as the `seldiff` column in every metrics file. The manuscript has no mention of it. Discussion line 169.

**Evidence.**
- The pre-registration lists "realised selection differential (mean phenotype of selected − mean of candidates, in candidate SD units)" as a secondary endpoint. It is computed for every rule and partition but never reported.
- My re-analysis gives a mean selection differential of 0.46 SD for truncation under shift and 0.63 SD for LGO-CS's returned lists. Abstaining partitions contribute zero gain, which the FDR framing hides.
- FDP counts a line at the 79th percentile as a full error and a line at the 99th as a full success. Breeders care about the expected merit of what is advanced, given fixed nursery or trial capacity.

**Why it matters.** This is selective outcome reporting of a pre-registered endpoint. It is also the endpoint that would let a breeder judge whether conformal selection is worth using: the genetic gain lost by abstaining in roughly 70% of cycles against the gain kept by avoiding poor lists. Response to selection R = i·r·σ_A is how this readership evaluates selection rules. A paper on "selection decisions" with no gain metric will not be read as relevant.

**Fix.**
1. Report the selection differential (and its genetic-value analogue in E5/E8) for every rule, including zero-gain abstentions, at fixed α and under fixed capacity.
2. Add a regret or expected-merit comparison against an oracle and against truncation.
3. State in the Methods that this endpoint was pre-registered, and explain why it was omitted.

**New experiment:** no (stored data). The genetic-value version for E5/E8 is also stored.

### R01-06 — MAJOR — The datasets and shift designs do not represent breeding programmes: diversity panels, k-means clusters, half-sib "new families", and no temporal validation

**Location:** Methods "Data" (line 43–45); Limitations (line 177); `data/groups/pine_family.csv`.

**Evidence.**

*The populations.* Wheat (European cultivars), rice (Zhao et al. 2011 diversity panel), barley (genebank accessions, with 1,033 near-duplicate pairs among 1,438 lines), lentil and soybean (diversity panels) are association-mapping panels, not breeding populations. Only the bean MAGIC population and the pine CCLONES population resemble breeding material.

*The "new genetic groups".* These are k-means clusters on PCs. In cultivar panels such clusters mostly reflect geographic or company origin, not "new crosses".

*Pine families.* All 71 pine families share at least one parent with another family (43 parents; my check of `pine_family.csv`). The pine "new set of crosses" is therefore a set of half-sib families of training families. That is realistic for a breeding programme, but it is not the "whole new genetic group" the paper claims, and it probably explains why pine "met the criterion".

*Temporal shift.* The main shift breeders actually face is from one cycle to the next: training on past cycles and predicting progeny of selected parents. The paper does not evaluate it, and the Limitations section only acknowledges it.

**Why it matters.** The title makes a general claim about "genomic selection lists", and the abstract speaks of "breeding cycles". The evidence comes from panels and clusters whose relationships to each other do not resemble those between training and candidate sets in a programme.

**Fix.**
1. Add at least one dataset with a real cycle or year structure from an operating programme, evaluated forward in time. Several are public, for example multi-cycle wheat yield-trial data from CIMMYT or from T3/Triticeae Toolbox programmes, or the rye and maize multi-cycle sets cited in the Introduction (Auinger et al. 2016; Michel et al. 2016). The authors' worry about choosing data "with knowledge of the outcome" can be handled by pre-registering the dataset choice now.
2. Describe the pine design honestly as half-sib families.
3. Narrow the title and abstract to the populations actually studied.

**New experiment:** yes.

### R01-07 — MAJOR — The title and take-home message rest on post hoc analyses, while the paper is presented as a pre-registered evaluation

**Location:** Title; Abstract; Introduction line 37; Supplementary Methods S2, Amendment 3.

**Evidence.**
- The title's claim ("Controlling the average FDR does not make GS lists reliable") and the abstract's Discussion sentence come from the FDR of returned lists and size-matched truncation. Both were added after the release run, in response to an AI-agent pre-submission review (Amendment 3), with an extra access to the locked data.
- The pre-registered primary hypothesis (H2) failed. The amendment hypothesis (H2b) was rejected.
- The "pre-registration" was committed to the authors' own repository about 2 h before the release run (Methods S2: 2026-11-30T02:43Z; release 04:37Z). It was not lodged with an independent registry (OSF, AsPredicted), and the exploratory runs that shaped it used the same development lines.
- "Pre-registered" in the subtitle therefore labels a study whose confirmatory results are negative and whose message is exploratory.

**Why it matters.** Readers will take "pre-registered" as a quality signal attached to the title's claim. It is not attached to that claim.

**Fix.**
1. Retitle so that the claim matches the confirmatory result (for example "…: a negative result for split-conformal selection under genetic shift"), or drop "pre-registered" from the title.
2. State in the abstract that the returned-list analyses are exploratory.
3. Lodge the plan and amendments with an independent time-stamped registry, and give its identifier.

**New experiment:** no.

### R01-08 — MAJOR — Limited novelty and weak practical yield for this journal's readers

**Location:** Introduction line 35–37; Discussion line 155–157 and 169; Conclusion.

**Evidence.** The main lessons are known or follow directly from known results:

- FDR ≠ positive FDR, and pFDR ≈ FDR / P(R > 0) (Storey 2002, 2003). The paper itself cites this.
- BH on conformal p-values from a single monotone score selects a top-k by ŷ. This follows from the p-value formula (line 67) and needs no experiment. The paper presents it as a finding (line 129, "reproduced their error exactly").
- Accuracy falls with relatedness, and across-group prediction fails (Habier 2007; Riedelsheimer 2013; Lehermeier 2014). The paper cites these too.

The breeding recommendation reduces to "treat nominal FDR as a long-run property". No usable tool is offered: no list-level error estimate, no group-level decision rule, no capacity-aware procedure. This corresponds to pattern T4 ("just an application") and T7 (practical relevance unclear).

**Why it matters.** Frontiers in Plant Science (Plant Breeding) readers need either a method they can adopt or evidence that changes how they evaluate GS. The manuscript mostly explains why a statistical guarantee from another field does not answer their question.

**Fix.** Provide a constructive contribution. One option is a list-level error estimate for truncation lists (for example from within-group predictive ability, or from the Bayesian posterior, which here gave returned-list error of 0.188, close to the target). Another is a validated group-level go/no-go rule (see R01-04), or a gain-versus-risk analysis under fixed capacity (R01-05). Otherwise shorten the paper substantially and reframe it as a Brief Research Report or Perspective.

**New experiment:** partly (depends on the route chosen).

### R01-09 — MODERATE — Pseudo-replication and unbalanced unit weighting: rice traits dominate and many are redundant

**Location:** Table 1; Statistical analysis (line 101); Tables 2–3; Table 4 (rice has 60 of 124 E2 units).

**Evidence.**

*Rice carries half the weight.* Rice contributes 30 traits × 2 groupings = 60 of 124 E2 units (48%), pine 34, and the four independent datasets 14.

*Many rice traits are near-duplicates:*
- seed length, width, volume and surface area for paddy and for brown rice (8 traits), plus two length/width ratios;
- flowering time at Arkansas, plus the same trait in Year06 and Year07;
- flowering time at Aberdeen, plus two FT ratios computed from these.

*Lentil's five traits are phenology traits derived from each other* (DTF, DTM, VEG, REP, DTS).

*Effect on the analysis.* The pooled point estimates, the Wilcoxon tests and the "≤ 5% of units" criterion all treat these units as independent. The two-stage bootstrap (post hoc) widens intervals but does not change the weighting of point estimates or of the unit-level criterion.

**Why it matters.** The pooled verdicts are mostly a rice-and-pine verdict, driven by correlated traits. The unit-level criterion is especially sensitive, because the LGO-CS verdict turns on a single unit (6 vs 7 of 124).

**Fix.**
1. Collapse redundant traits (one per correlated cluster, chosen by a pre-stated rule on genetic correlation).
2. Report dataset-weighted pooled estimates as primary or co-primary.
3. Give the unit-level criterion per dataset.

**New experiment:** no.

### R01-10 — MODERATE — The pre-registered RM-CS design calibrates on one rice subpopulation and three wheat clusters; the H2 failure is partly built in

**Location:** Methods line 71; `src/gscs/experiments.py::e2_split` (`ntr = int(round(0.7 * len(others)))`); Results line 119.

**Evidence.**
- For rice there are 6 subpopulations. One is the target, which leaves 5, and `round(3.5) = 4` training groups, so RM-CS always calibrates on a **single** subpopulation. If that subpopulation is the aromatic group (9 lines), the partition is infeasible and skipped.
- For k = 10 clusters, calibration uses 3 clusters.
- The authors' own development analysis shows RM-CS error falling from 0.253 to 0.152 as the number of clusters rises (Fig. 4A).
- A calibration set made of one subpopulation cannot represent the candidate subpopulation's mean offset. The largest RM-CS excess was in rice (0.249).

**Why it matters.** H2's rejection is presented as evidence about relationship-matched calibration in general. In rice it is evidence about calibrating on a single group, a design no statistician would expect to work. Breeders reading "relationship-matched calibration fails" may wrongly dismiss holding out related material for validation.

**Fix.**
1. Report the number of calibration groups per unit.
2. Report RM-CS FDR as a function of that number on the locked data.
3. State explicitly in the Results that rice RM-CS used one calibration group.

**New experiment:** no.

### R01-11 — MODERATE — The GBLUP score model ignores population structure; the "high-mean new group" failure is the textbook bias of shrinking to a single mean

**Location:** Methods "Score models" (line 57); `src/gscs/models.py::GBLUP` (intercept-only fixed effects); Results line 133 and Fig. 4B.

**Evidence.**
- GBLUP is fitted as y = 1μ + g + e, with no PCs, subpopulation effects or genetic-group (unknown-parent-group, metafounder) terms. With strongly structured panels such as rice, Q + K models or PC covariates are standard.
- The exploratory finding that group-level FDR rises with the new group's phenotypic mean (ρ = 0.50; LGO-CS FDR 0.197 in the upper tercile) is exactly what intercept-only GBLUP predicts: a weakly related group's predictions regress to the training mean.
- The RKHS and LightGBM comparison (E4) does not address this, because it was run on development data only, without structure covariates.

**Why it matters.** Corresponds to patterns T1 and T10 (handicapped baseline; population structure not handled). Part of what the paper calls "the limit is the ranking accuracy of the prediction model" may be a limit of this specific model.

**Fix.** Add GBLUP with the top PCs (computed on genotypes only, as the GRM is) as fixed covariates. At minimum re-run E2 and E3, on development data first and then on the locked data under a dated amendment, and report whether the group-mean-shift dependence weakens.

**New experiment:** yes.

### R01-12 — MODERATE — Heritability, phenotype type and accuracy are computed but not reported or used; pine heritability estimates are implausible

**Location:** Table 1; Methods "Data" ("Phenotypes were the adjusted means supplied"); the stored `h2` column (GBLUP h²) in every release metrics file; Discussion section "Phenotype, genetic value and heritability".

**Evidence.**

*Heritability.* My re-analysis of the GBLUP h² stored by the pipeline (E1 release, median over partitions per trait) gives:

| Dataset | Median h² (range over traits) |
|---|---|
| Pine | 0.86 (0.71–0.95) |
| Lentil | 0.72 |
| Wheat | 0.64 (0.12–0.87) |
| Rice | 0.44 |
| Pig | 0.23 |

Published narrow-sense heritabilities for CCLONES growth and disease traits are much lower. Pine h² estimates of 0.7–0.95 suggest that the EasyGeSe pine phenotypes are de-regressed EBVs or clonal means that already carry pedigree information. If so, the "truth" shares family information with the predictor.

*Missing information.* None of this is reported. Table 1 has no h², no phenotype type and no number of environments. GxE is ignored, while the same trait measured at different rice sites and years enters as separate "traits".

*The heritability section.* The Discussion section titled "heritability" covers only the simulated E5 heritability levels.

**Why it matters.** Corresponds to pattern T10. Differences between datasets (pine "meets the criterion") cannot be interpreted without h², predictive ability and the nature of the phenotype.

**Fix.**
1. Add per-trait h², predictive ability, n, phenotype type (adjusted mean, BLUE, de-regressed EBV, clonal mean) and number of environments to Table 1 or a supplementary table.
2. Relate unit-level FDR and returned-list FDR to h² and r.
3. Check the pine phenotype definition against Resende et al. (2012) and state it.

**New experiment:** no.

### R01-13 — MODERATE — The "random split" on the locked development data is not random; the unit-level failure is explained by a hypothesis that is not tested

**Location:** Results line 115; Abstract ("a post hoc breakdown places these failures in datasets whose candidate cohort was fixed"); `src/gscs/experiments.py::e1_split` (release: candidates = locked lines in every partition).

**Evidence.**
- In the release run, 63 of 77 E1 units used the same locked 20% cohort as candidates in all 100 partitions. Only training and calibration were re-drawn.
- The FDR estimated there is conditional on one cohort, which the conformal guarantee does not cover.
- The paper offers this as "an explanation to be tested" and puts it in the abstract.

**Why it matters.** The "random split, exchangeable" scenario, meant as the sanity check where theory must hold, is for 82% of its units a different estimand. Untested explanations do not belong in an abstract.

**Fix.**
1. Test the explanation with a simulation or a re-run in which candidates are re-drawn from the locked pool. This is possible without touching new data, by re-partitioning the locked 20% into training-free candidate draws.
2. Otherwise remove the explanation from the abstract and label the E1 estimand as cohort-conditional throughout.

**New experiment:** yes (small).

### R01-14 — MODERATE — The local-calibration design is arithmetically bound to fail, and is then used to argue about the cost of group-level control

**Location:** Methods E3 (line 89); Results line 135; Discussion line 165; Fig. 5.

**Evidence.**
- With m local calibration lines, the smallest conformal p-value is 1/(m + 1).
- With m = 10 at α = 0.2, BH can select only if k·0.2/n_cand ≥ 1/11, that is, if at least about 45% of candidates are selected. The authors note this themselves (line 135).
- The "phenotyping cost" result (lists returned in 9% and 15% of partitions) therefore follows from arithmetic, not from data.
- A breeder who phenotypes 10–20 lines of a new population would add them to the training set, or use them to estimate the group offset, and would not use them as the only calibration set. The authors tried offsets only in "early development experiments" (Results S1), which were not pre-registered and are not reported in detail.

**Why it matters.** The Discussion's conclusion that group-level control is costly "in breeding terms" rests on a design nobody would use.

**Fix.**
1. Either drop the cost conclusion, or evaluate a realistic design: local lines added to training plus LGO-CS calibration, or pooled Mondrian/hierarchical calibration combining historical and local lines (Dunn et al. 2023; Lee and Ren 2025).
2. Report the arithmetic constraint as the cause.

**New experiment:** yes, if the claim is kept.

### R01-15 — MODERATE — The superiority threshold and α are not justified in breeding terms

**Location:** Methods line 53; Results line 121 (threshold sensitivity); Supplementary Table S2 (q = 0.1).

**Evidence.**
- c is the 80th percentile of training-line phenotypes. Breeders benchmark candidates against check cultivars grown in the same trials, or against a within-cohort percentile. A threshold set on a reference population grown in other environments or years is not how advancement decisions are made.
- The only sensitivity analysis moves c to "all non-candidate lines", which is the same kind of reference.
- α = 0.1–0.2 is never justified as a tolerable error for a breeder, and the paper does not ask what α a breeder would accept given that power at α = 0.1 is 0.08–0.17 (Table 2).
- The pre-registered q ∈ {0.1, 0.2, 0.3} sensitivity is reported only for q = 0.1.

**Why it matters.** Corresponds to pattern T7. The FDR magnitudes depend directly on c, and a different, breeding-relevant c changes what "superior" means.

**Fix.**
1. Add a within-candidate-cohort threshold, and where datasets carry checks, a check-based threshold.
2. Report q = 0.3 as pre-registered.
3. Discuss the operating α and the empty-list action in breeding terms.

**New experiment:** no (re-analysis), except for any check-based threshold.

### R01-16 — MODERATE — "Relationship-matched" is asserted, never measured

**Location:** Methods line 71 ("calibration lines are as unrelated to the training set as the new candidates are"); Fig. 1 (a schematic only).

**Evidence.** The paper shows no distribution of relatedness to the training set (for example the mean of the five largest GRM entries, already computed for the weights) for candidates, RM-CS calibration lines and shared calibration lines. The weighted rules' failure suggests that relatedness does not capture the shift. That makes it all the more important to show whether the "matching" holds.

**Why it matters.** The RM-CS design, and the Discussion's mechanism ("calibration lines as unrelated as candidates"), rest on an unverified premise.

**Fix.** Add a supplementary figure with the relatedness distributions per design and grouping, and the overlap between them.

**New experiment:** no (genotype-only computation).

### R01-17 — MODERATE — The "long run over breeding cycles" reading and the recommendation for early-generation screening are unsupported

**Location:** Discussion line 155 ("A breeding programme that uses such a rule every cycle would indeed see about α…"), line 169 ("Conformal selection is preferable … early-generation screening where many cycles are run and individual mistakes are cheap"), Conclusion line 181.

**Evidence.**
- The FDR here is an expectation over random partitions of a fixed panel, not over breeding cycles.
- Real cycles are dependent: the training set accumulates, and candidates are progeny of earlier selections. A programme runs one cycle per season, so the "long run" amounts to a breeder's career.
- Early-generation screening involves thousands of candidates with fixed advancement capacity. That is the setting where the paper itself says (line 169) that FDR rules add nothing over truncation.

**Why it matters.** This is the only concrete recommendation to breeders, and it contradicts the paper's own evidence.

**Fix.** Delete the early-generation recommendation, or support it with an analysis at realistic m and fixed capacity. Rephrase "over breeding cycles" as "over random partitions of these panels".

**New experiment:** no, if deleted.

### R01-18 — MINOR — Figure 7B collapses several truncation fractions onto one line

**Location:** Fig. 7A/B; Results line 111.

**Evidence.** Because of `max(1, round(prop*m))` and a median m of 11 under shift, the top 1, 2, 5 and 10% are mostly all one line, so the visible "frontier" has about two distinct points.

**Fix.** Plot against absolute list size (1, 2, 3, … lines), or restrict the fractions to partitions where they differ.

**New experiment:** no.

### R01-19 — MINOR — Ordinal traits and ties

**Location:** Data trait rule (line 43).

**Evidence.**
- Rice Blast_resistance has exactly 10 levels and passes the "≥ 10 distinct values" rule. Soybean Wilt (49 values, skew 1.4) and rice Protein_content (80 values) are coarse. Barley's 1,033 near-duplicate pairs among 1,438 accessions show heavy redundancy.
- With ties at c, "top 20%" can be a much larger or smaller share, and conformal p-values need a tie-breaking convention, which is not stated.

**Fix.**
1. Report ties at c.
2. Exclude ordinal scores, or use randomised tie-breaking.
3. Report the effective number of distinct genotypes in barley.

**New experiment:** no.

### R01-20 — MINOR — Readability for breeders and clutter in the supplement

**Location:** Whole manuscript; Supplementary Methods S1–S2.

**Evidence.**
- The text uses about a dozen acronyms (RM-CS, LGO-CS, CS-z, WCS-r, WBH-r, E1–E8, H1–H5, A1–A4).
- Table 2 has 36 rows, including the CS-z and weighted rules that the authors themselves call "for completeness".
- The supplement contains commit-level engineering (cache builds, checkpoints, "streaming genotype reader 15x faster").
- At about 8,100 words, the breeding message is hard to find (pattern T5).

**Fix.**
1. Cut Table 2 to the 5–6 rules a breeder would consider.
2. Move engineering logs to the repository.
3. Add a plain-language box: "What should a breeder do with this?"

**New experiment:** no.

### R01-21 — MINOR — The submission is incomplete

**Location:** Title page; Data availability; Author contributions; Funding; Generative AI statement.

**Evidence.** Authors, affiliations, the repository URL and DOI, the AI model version, the CRediT roles and the funding statement are all placeholders. The data-availability statement promises code "at [REPOSITORY URL…]". The journal's data policy is therefore not yet met (pattern T14).

**Fix.** Complete all of these, and deposit the repository with a DOI before re-review.

**New experiment:** no.

### R01-22 — MINOR — Missing related work on selection under constraints and adaptive conformal selection

**Location:** Introduction line 35; Discussion.

**Evidence.** The breeding literature on capacity-constrained and diversity-aware selection is not cited: selection index, usefulness criterion, optimal contribution selection. On the conformal side, adaptive or information-sharing conformal selection (ACS, InfoSCOP-type methods; checklist item T16) is not discussed, even though these target the power-from-abstention problem the paper identifies.

**Fix.** Add these and position the paper relative to them.

**New experiment:** no.

## Check against `REVIEW/real_reviewer_patterns.md`

| Theme | Status in manuscript | Issue(s) |
|---|---|---|
| T1 baselines | No random-selection baseline; GBLUP without structure covariates; no plain BH / Bonferroni on model p-values (minor) | R01-03, R01-11 |
| T2 data realism / diversity | Diversity panels; 14 independent units; no programme data | R01-06, R01-02 |
| T3 design choices / sensitivity | 70/30 group split gives 1 calibration group in rice; q = 0.3 not reported | R01-10, R01-15 |
| T4 novelty | pFDR vs FDR and the top-k equivalence are known | R01-08 |
| T5 clarity | Acronym density, 36-row Table 2, engineering in the supplement | R01-20 |
| T6 exchangeability | Well discussed; fixed-cohort E1 not | R01-13 |
| T7 practical relevance | α, c, empty list, capacity | R01-04, R01-05, R01-15, R01-17 |
| T8 computation | Reported (adequate) | — |
| T9 theory | Cross-conformal guarantee caveat stated (adequate) | — |
| T10 h², structure, GxE, correlated traits | h² and r not reported; trait direction; GxE ignored | R01-01, R01-12, R01-11 |
| T11 overclaiming | Title and conclusion on post hoc analyses; general GS claim from panels | R01-07, R01-06 |
| T12 validation leakage / grouped splits | Grouped splits present; temporal absent; pine families are half-sibs | R01-06 |
| T13 metrics | Gain or selection differential missing (pre-registered) | R01-05 |
| T14 reproducibility | Placeholders | R01-21 |
| T15 variability | Adequate (100 partitions, CIs) | — |
| T16 related work | Breeding selection theory and adaptive CS missing | R01-22 |
| T17 calibration cost | Local calibration is a straw man | R01-14 |

## Scores (1–10)

| Criterion | Score | Comment |
|---|---|---|
| Novelty | 3 | The statistical lessons are known; the breeding application is new but not constructive |
| Rigour | 4 | Exemplary bookkeeping; trait direction, cohort sizes and design artefacts undermine the domain conclusions |
| Statistics | 5 | Careful intervals and a pre-specified criterion; pseudo-replication, the fixed cohort and a missing random baseline |
| Reproducibility | 6 | Code and logs are strong; repository and DOI missing; key quantities (m, r, h²) unreported |
| Clarity | 4 | Dense and acronym-heavy; the breeding message is buried |
| Journal fit | 3 | Little a plant breeder can act on in its current form |

## Recommendation

**Reject** in the current form. I would encourage resubmission as a new manuscript if the authors:

- (i) re-run the analysis with the correct selection direction per trait (R01-01);
- (ii) report and justify candidate-set sizes, predictive ability, heritability and a random baseline (R01-02, R01-03, R01-12);
- (iii) report the pre-registered selection differential and reassess abstention as a group-level decision (R01-04, R01-05);
- (iv) add at least one dataset with a real cycle or year structure from a breeding programme (R01-06);
- (v) align the title and conclusions with the confirmatory, not the post hoc, evidence (R01-07).

The number of MAJOR+MODERATE issues (16) is well above five, so no explanation is needed for a shortfall.
