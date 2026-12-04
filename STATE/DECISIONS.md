# DECISIONS

(append-only; each entry: date, decision, alternatives, reason)

## 2026-11-29T21:37:54Z — D.5 Target journal: Frontiers in Plant Science
- Alternatives considered: 27 Frontiers JCR-Q1 journals with timelines measured (journal_selection/journal_comparison.md). 15 passed Q1 + median ≤70 d + n≥40. Weighted D.4 scores: Plant Science 4.17, Bioinformatics 3.73, Big Data 3.30, Microbiology 3.19, Toxicology 3.08, others lower.
- Reason: fastest measured median among Q1 survivors (56 d, 43% ≤50 d), highest JIF among fast journals (5.9, SCIE, Q1 Plant Sciences), and a large, established stream of computational papers (genomic prediction, phenotyping ML) in its Plant Breeding / Technical Advances / Plant Bioinformatics sections.
- Rejected: Frontiers in AI (79 d), Digital Health (82.5 d), Comp. Neuroscience (87 d), Nutrition (72 d), Human Neurosci (71.5 d) on speed; Drug Discovery on sample size (n=33).
- Specialty section deferred to topic choice; constraint satisfied at journal level (median 56 d ≤ 70; preferred ≤ 50 not met at median, 43% of papers ≤ 50 d).

## 2026-11-29T21:41:29Z — E.3 Topic: C1 conformal FDR-controlled selection of breeding candidates under relatedness shift
- Alternatives: 18 directions in literature/candidates.md; C15 (multi-trait) and C3 (GWAS pre-selection leakage) failed the kill test (literature/kill_test.md); C2/C14/C18 already published; C5/C12 GPU-bound/crowded.
- Reason: real decision-level gap acknowledged by two 2026 Frontiers in Plant Science papers; no breeding application of conformal selection found (Europe PMC, arXiv, web search 2026-11-29); CPU-feasible; 10 curated public datasets.
- Condition from kill test: method must include a breeding-specific component (relatedness-aware calibration and/or genetic-merit vs noisy-phenotype handling), tested by ablation.
- Specialty section: provisional "Plant Breeding" (median 63 d, n=45) or "Technical Advances in Plant Science" (56.5 d, n=36); decide at manuscript stage based on reference-set fit.

## 2026-11-29T21:42:40Z — F.2b Test-set lock defined before data use
- Development: wheat, rice, pine (80% development pool each). Locked: 20% lines of those; whole datasets barley, bean, lentil, maize, soybean; external non-plant pig, oyster.
- Alternatives: (a) per-dataset 20% locked lines only — rejected because unlimited improvement loops would still tune on all datasets; (b) single external dataset — rejected (G.8 asks ≥2 datasets incl. external; five locked plant datasets give a stronger confirmation).
- Reason for choosing wheat/rice/pine as development: they span inbred diversity panel (rice, with known subpopulations), inbred breeding lines (wheat) and an outbred family-structured population (pine, 61 families) — covering the shift types the method must handle — and are small enough for fast iteration.

## 2026-11-30T02:43:09Z — F.1/F.2 Method and pre-registration v1
- Main rule: conformal selection with relationship-matched (group-disjoint) calibration (RM-CS), GBLUP score.
- Alternatives considered (all on development pool, results/exploratory/): PC density-ratio weighting (zero power), relatedness z-score (no gain), anchored offsets (worse validity), local-only calibration (valid, low power; kept for RQ3), 1-D relatedness weights (kept as ablation/alternative).
- Reason: v5 showed group-disjoint calibration achieves nominal marginal FDR under new-group shift with the highest power among valid rules, at equal training/calibration size; justified theoretically by group exchangeability.
- Primary endpoint α=0.2, q=0.2, E2. Confirmatory evidence = locked lines + locked datasets.

## 2026-12-01T21:47:08Z — G.7 Results decision after the confirmatory release (experiments-v1)
- Evidence (results/release/statistics.json, pooled_E1E2.csv, E3_conditional; all read from files):
  - Primary endpoint (E2, α=0.2, q=0.2, 126 units): RM-CS FDR 0.214 (95% CI 0.202–0.227), power 0.350 → **H2 fails** (prereg §7). Reported as a negative result; no claim of FDR control for RM-CS under new-group shift.
  - LGO-CS (Amendment 1, pre-registered before any release run): FDR 0.121 (0.107–0.136), power 0.312, meets the validity criterion; power vs Bayesian FDR +0.276 (mean paired, Holm p < 0.001); vs RM-CS −0.039 (Holm p = 0.03).
  - CS-shared also valid (FDR 0.124, power 0.257); Bayesian FDR and interval rules valid but power 0.036 / 0.028; truncation FDR 0.680.
  - E3 (per new group, 360 groups): every marginal rule with useful power exceeds α in a sizeable share of groups (RM-CS 45%, LGO-CS 20%, CS-shared 19%); local calibration with 10/20 phenotyped lines of the group gives 0%/1.5% groups above α at power 0.08/0.10.
  - E1 release: unit-level violations appear only where the candidate cohort is fixed (locked 20% of wheatG/rice/pine); none on locked whole datasets with re-drawn candidates (post hoc explanatory stratification).
- Decision: G.7 option 2. The honest contribution is (i) a pre-registered multi-species demonstration that standard truncation selection and plug-in rules give FDR far above any useful level, (ii) that group-disjoint split calibration (RM-CS, our pre-registered main rule) does not achieve control under relatedness shift while leave-group-out cross-conformal selection (LGO-CS) does marginally, with ~9× the power of model-based Bayesian FDR, and (iii) that marginal control does not transfer to a particular new family/subpopulation; local phenotyping restores it at a quantified power cost.
- LGO-CS becomes the recommended rule in the paper, with the explicit statement that it was added by Amendment 1 after development results and before the release, and that RM-CS (the original main rule) failed.
- Alternatives rejected: (a) presenting RM-CS as near-nominal (0.214 vs 0.2) — would contradict the pre-registered criterion; (b) re-running release with modified RM-CS — would require a fresh locked set (none left untouched) and violates the stopping rule.
- Next: benchmark gate (E.6) re-run on experiments-v1; tables/figures from release scope.

## 2026-12-01T21:58:27Z — H.2 Title
- 25 candidates scored in manuscript/title_candidates.md. Top 5: (1) "How many genomically selected lines are truly superior? Controlling false discoveries when candidates come from new genetic groups" (34); (2) "How reliable is a list of genomically selected lines? False discovery rate control under genetic shift" (33); (3) "Conformal selection controls false discoveries among genomically selected candidates from new genetic groups, but not within every group" (33); (4) "Do genomic selection rules control false discoveries? Evidence from nine public datasets" (32); (5) "False discovery rates of genomic selection rules in plants and animals under population shift" (32).
- Choice: (1). Question-led, names the decision and the shift, no hype, does not promise per-group control. Running title: "False discoveries in genomic selection". Re-check after every review round.

## 2026-12-01T22:28:11Z — LGO-CS primary verdict after Deviation 6 (2,000 unit bootstrap resamples)
- Finding: with the pre-registered 2,000 resamples, LGO-CS at α = 0.2 (E2, all groupings, release) has 7/126 units (5.6%) whose interval lies entirely above α, against the 5% allowance, so it fails the unit-level part of the validity criterion; pooled FDR 0.121 (upper limit 0.136) still meets the other two parts. At α = 0.1 it meets all parts (4.0%). Under the earlier 500 resamples the share was 4.8% (pass). Verdicts near the 5% threshold are sensitive to resampling noise of the unit intervals; the pre-registered (2,000) version is the one reported.
- Development RM-CS at α = 0.2 moved from fail (6.4%) to pass (4.5%) on the unit part; at α = 0.1 it still fails clearly (pooled FDR 0.125 > 0.1), so the motivation for Amendment 1 stands.
- Action: Results, Discussion and Abstract rewritten to state the narrow unit-level failure; S1 sensitivity re-run (LGO-CS α = 0.2 valid_s1 now False for the same reason). Title still question-led ("How many ... truly superior? Controlling false discoveries ..."); re-check at R13.
- Alternatives considered: keeping the 500-resample verdict (rejected: contradicts the pre-registration); changing the 5% allowance (rejected: post hoc).

## 2026-12-01T23:16:59Z — Deviation 8: plant-only primary pool (restoring LOCK.md roles)
- R00-08/R00-17: pig and oyster were "external, supplementary" in the lock but pooled in primary estimates. Restore the lock. Alternatives: keep all-dataset pool and record a deviation (rejected: the lock is the pre-registered document); report both as co-primary (rejected: no pre-registered basis).
- Integrity safeguard: the change makes the LGO-CS unit-level verdict at alpha 0.2 pass with the primary seed (6/124) although seed stability gives 6-7 (median 7); we report the verdict as borderline / not met regardless. Both pools reported.

## 2026-12-03T10:28:43Z — Amendment 4: trait direction (review R01-01, FATAL)
- Finding verified: code uses the upper phenotypic tail for every trait (as pre-registered); disease scores (FHB, SEP, DTR, gall, rust, wilt, straighthead) therefore count susceptible lines as "superior".
- Options: (a) relabel only ("upper tail") — rejected alone: the reviewer asked for evidence that conclusions hold in the agronomically relevant direction; (b) replace the primary analysis by direction-corrected one — rejected: changes a pre-registered endpoint after seeing results; (c) keep pre-registered analysis as primary, relabel it, and add a post hoc desirable-direction rerun (E9) on traits with a documented direction, with the direction table committed before running — CHOSEN.
- Direction table: conservative; undocumented codes and traits with intermediate or environment-dependent optima get 0. Consequence: only 3 directed traits in the independent locked datasets (bean Yd, X100SdW; soybean Wilt); stated as a limitation.

## 2026-12-03T19:09:13Z — R2 novelty concern -> E.6.5 novelty-improvement iteration 3
- R2 found (all verified via Crossref/arXiv): Kumar et al. 2026 Front Plant Sci (conformal p-values + BH in GS, FDR 0.2, often empty; simulated sesame); Lee & Ren 2025 (arXiv 2501.02514) valid FDR for new unlabelled groups in hierarchical data, and shows pooled held-out-group calibration (our RM-CS) is invalid; Song/Jin/Candès 2026 (2605.20726) everywhere-valid FDP bounds for the returned list; Srivastava & Kassetty 2026 (2611.01512) and Malekpouri & Lotfi 2026 (2611.15555) similar abstention/granularity conclusions in other domains; Choi 2026 (2606.22336) prevalence shift.
- Options: (a) reword claims only (rejected: R2 asked for comparison with valid methods; novelty would be weak); (b) abandon topic (rejected: real-data breeding evaluation under relatedness shift with returned-list error is still not done by any of these); (c) CHOSEN: correct all claims and cite; add, as post hoc Amendment 7 (E12, release, same partitions/seeds as E2), Lee & Ren hierarchical conformal e-value selection as a rule and simultaneous post hoc FDP bounds for the returned lists (Song/Jin/Candès or Gazin et al.), so the paper becomes the first real-data breeding comparison of valid group-shift conformal selection and list-level error bounds against breeders' rules.

## 2026-12-03T21:51:22Z — Novelty iteration 4: pilot-matched calibration (user instruction: stop reviews, improve novelty)
- Diagnosis from the release results: under new-group shift all FDR-controlling rules (LGO-CS, hCe, OptCS, local calibration, Choi pooling) reach control by abstaining; failures are driven by the new group's phenotypic mean offset, which the model cannot see (within-group PA 0.31).
- Idea: a breeder can phenotype a small pilot of m lines of a new group. Use the pilot for TRAINING/anchoring (not only as calibration), and apply the identical pilot protocol to every historical calibration group in a leave-group-out cross-conformal design, so calibration and candidate lines stay exchangeable at the group level while the group offset is largely removed. Variants: pilot in training (PM-LGO), plus fixed group intercepts (PM-LGO-FE), offset-only (OFF-LGO). Compared on identical candidates with truncation, LGO-CS, local calibration (pilot as calibration).
- Development pool only (exploratory, results/exploratory/pilot_*.csv). If promising: Amendment 8 written and committed before any locked-data run.

## 2026-12-04T00:27:35Z — E15 (Amendment 10) locked-data result
- 214 jobs; 31 units (dataset x trait x grouping) in 5 datasets with eligible target groups (barley, bean, lentil, soybean, pine locked lines); wheat/rice locked lines give no group with >= m + 15 locked lines (stated in the amendment as possible).
- H10 (alpha 0.2, m 10): PPA-PM power 0.358 vs LGO-CS 0.273 (ratio 1.31; +0.085, dataset-cluster 95% CI -0.005 to 0.238) -> H10 NOT supported by its pre-specified criterion (interval includes 0), although the FDR criterion holds (0.171, CI 0.133-0.213). Gains by dataset: barley 0.095->0.270 (truncation 0.273 at FDR 0.73), lentil 0.474->0.688 (truncation 0.277), soybean 0.000->0.290, bean 0.149->0.187, pine 0.340->0.319.
- Confirmed secondary: pilot-matched calibration PM-LGO +0.051 power (0.019-0.090), FDR unchanged (-0.001); PM-LGO-FE +0.069 (0.022-0.132), better in 77% of units. Oracle ceiling on E15 partitions: 0.403 at FDR 0.200; PPA-PM 0.315 at 0.185 (78% of ceiling), LGO-CS 0.223 at 0.132.
- Reporting decision: H10 reported as not met (narrowly; 5 datasets); PM-LGO reported as the confirmed improvement; PPA-PM as the most powerful rule with dataset heterogeneity. No re-run (locked data used once).
