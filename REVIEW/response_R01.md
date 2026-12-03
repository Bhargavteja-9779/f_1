# Response to review R01 (domain expert)

We thank the reviewer for a detailed and constructive report. We made the changes below by changing the analysis, not only the wording, wherever the data allowed. Every new analysis is post hoc. Each was specified in a dated amendment before it was run (experiments/PREREGISTRATION.md, Amendments 4–6) or uses only stored outputs, and none changes a planned verdict. Section names refer to the revised manuscript; numbers are filled from result files by scripts/manuscript_numbers.py.

---

## R01-01 (FATAL): all traits treated as higher-is-better

> "All traits treated as higher-is-better: disease scores … and phenology … selection direction is undocumented."

**Response.** Agreed. We kept the planned analysis but relabelled it throughout as the *upper phenotypic tail* (Methods "Breeding decision and error rates"; Results opening paragraph). We also added a full repetition in the desirable direction of each trait:
- **Direction table.** data/trait_direction.csv gives each of 79 traits a direction: +1 (higher is better), −1 (lower is better) or 0 (no single direction, or scoring undocumented), each with a one-line reason. It was written and committed (2ba437a) before any run in that direction. It holds 25 directed traits, 18 with +1 and 7 with −1; the amendment text said 26, and an erratum records the correction.
- **E9 (Amendment 4).** E1 and E2 were re-run on the locked data for the directed traits, with the phenotype multiplied by the direction. Partitions and seeds are those of the planned analysis. For +1 traits the rows reproduce E1/E2 exactly: 466,800 rows, maximum difference 0 (results/release/e9_reproduction_check.json).
- **Results.** In the new Results section "The same picture in the desirable direction of each trait" and Supplementary Table S13, every conclusion is unchanged. Under shift at α = 0.2: truncation 0.724, RM-CS 0.217, LGO-CS 0.113 (2 of 38 units above α, criterion not met), Bayesian FDR 0.006. Returned lists of LGO-CS had an error of 0.459.
- **Table 1** now lists the number of directed traits per dataset.

**Where:** Methods; Results (new section); Table 1; Supplementary Table S13; Supplementary Methods S2 (Amendment 4 and erratum).

## R01-02 (MAJOR): tiny, undisclosed candidate cohorts

**Response.** Agreed.
- **Sizes are now reported.** Table 1 gives the median number of candidates per partition (random / new group) and, for each dataset, the median number of new-group candidates above c with the share of partitions that have none. A new opening Results section, "Candidate sets were small…", gives the pooled distributions: new-group m median 11 (10th–90th percentile 6–34), median 2 lines above c, and 27% of partitions with none.
- **Stratification.** Results by m and by the number of candidates above c are in Supplementary Table S15(a) and the Results (scripts/r01_reanalysis.py). The return rate and FDR of LGO-CS did not depend on m: 33%, 27%, 28% and 28% of partitions returned a list for m ≤ 10, 11–20, 21–50 and > 50.
- **Figure 7B** is now plotted by absolute list size (see R01-18).
- **Realistic-size scenario.** We did not add one. The > 50 stratum comes from barley, soybean and bean new groups (median 160 candidates in barley) and behaves like the small strata. The Limitations section states that programme-scale candidate sets were not studied.

## R01-03 (MAJOR): truncation FDR is predictive ability in disguise; no random baseline

**Response.** Agreed.
- **Random baseline.** The FDR of random selection, 1 − (share of candidates above c), is now reported: 0.807 under random splits and 0.790 under shift (amendment4_reanalysis.csv; Results).
- **Predictive ability.** It was not stored for the planned runs. E10 (Amendment 5) re-ran E1/E2 on the locked data with identical partitions, and its GBLUP rows reproduce the planned rows exactly. It records the Pearson and Spearman correlations of predictions with phenotypes among the candidates, reported in the Results ("Candidate sets were small…") and Supplementary Table S12.
- **Interpretation.** The "definitional" explanation is removed. The Results now state that new groups contained about as many lines above c as the reference population, and that truncation error under shift mainly reflects low within-group predictive ability (Habier et al., 2007; Riedelsheimer et al., 2013), as expected for a bivariate normal pair. The Abstract and Discussion say the same.

## R01-04 (MAJOR): abstention is informative

**Response.** Agreed, and evaluated (scripts/r01_abstention.py; new Results section "Abstention separates groups…"; Supplementary Table S14).
- Read as a go/no-go test for "the group contains ≥ 1 candidate above c", LGO-CS had a sensitivity of 38%, a specificity of 93%, a PPV of 94% (base rate 73%) and a Youden index of 0.31 (0.26–0.36).
- The baseline the reviewer proposed, "largest prediction above c" (exactly when the plug-in rule returns a list), had a Youden index of 0.28 (0.24–0.32) for ≥ 1 and 0.32 for ≥ 3 lines, against LGO-CS 0.31.
- The Abstract, Discussion and the new section "What a breeder can take from this" now say that abstention is useful triage information, but that the calibration step adds little beyond the predictions themselves.
- We did not compute the predicted-group-mean baseline, because per-line predictions were not stored; the max-prediction baseline needs none.

## R01-05 (MAJOR): pre-registered selection differential not reported

**Response.** Agreed; this was an omission.
- The Methods now name the selection differential as a pre-registered secondary endpoint.
- The Results report it with empty lists counted as zero gain and, separately, for returned lists (amendment4_reanalysis.csv). Under shift: truncation 0.42 SD; LGO-CS 0.17 SD (0.53 SD for the lists it returned); Bayesian FDR 0.05 SD. Under random splits: truncation 0.85 SD; LGO-CS 0.53 SD.
- The Discussion states that the α-controlled rules give up much of the expected gain of truncation.
- A regret analysis against an oracle was not added; the selection differential and power already bound it.

## R01-06 (MAJOR): diversity panels, k-means clusters, half-sib pine families, no temporal validation

**Response.** Partly addressed.
- **Pine.** The Methods now state that every one of the 71 pine families shares at least one of its 43 parents with another family, so a set of four families is "new crosses among largely known parents" with half-sib relatives in training.
- **Scope.** The title, Abstract, Discussion and Conclusion now restrict the claims to "public plant panels".
- **Temporal validation.** None of the EasyGeSe datasets has a cycle structure. Adding a programme dataset now would mean choosing data with knowledge of the outcome, and running a new registered study, which is beyond this revision. The Limitations section (first item) states this as the main open gap.

## R01-07 (MAJOR): title and message rest on post hoc analyses; "pre-registered" overstated

**Response.** Agreed.
- **Title.** The new title is "False discoveries among genomically selected lines from new genetic groups: conformal selection evaluated in public plant panels"; "pre-registered" is removed.
- **Methods** now state that the plan was committed to the project's own repository about two hours before the release run, was not lodged with an independent registry, and was shaped by exploratory runs on the same development lines. Analyses are called "planned" and "post hoc".
- **Labels.** The Abstract and Results label each returned-list and later analysis as post hoc. The Introduction states that the confirmatory results are negative and that the explanation comes from post hoc analyses.
- **Independent registry (R01-07 fix 3).** Lodging the plan with OSF needs the authors' account. This is listed for the authors in AUTHOR_VERIFICATION_CHECKLIST.md (human action).

## R01-08 (MAJOR): limited novelty and practical yield

**Response.** Partly addressed.
- **Known results acknowledged.** The Discussion now says that the top-k equivalence follows directly from the p-value formula, and that pFDR ≈ FDR / P(R > 0) is Storey's result.
- **Constructive content added:**
  1. the within-group predictive ability as the quantity that sets the error of a truncation list, with a random baseline;
  2. abstention evaluated as a group-level triage test, against a simple baseline;
  3. the selection-differential cost of FDR control;
  4. a practical section, "What a breeder can take from this".
- **Related work.** Recent conformal-selection methods that try to recover power lost to abstention are now discussed (Bai and Jin 2026; Gui et al. 2026; Qin et al. 2025; Gazin et al. 2025).
- **Article type.** We have not reframed the article as a Brief Research Report. Whether the remaining novelty suffices is left to the next reviewers (R2).

## R01-09 (MODERATE): pseudo-replication; rice dominates

**Response.** Addressed by re-analysis (Supplementary Table S15(c); Results).
- With the seven datasets weighted equally, the new-group FDR was 0.102 (0.067–0.127) for LGO-CS, 0.207 (0.190–0.220) for RM-CS and 0.694 for truncation. The verdicts are unchanged.
- The unit-level criterion is now given per dataset: the LGO-CS units above α were in rice (4/60) and wheat (2/16) only.
- We did not collapse redundant traits: no genetic-correlation rule was pre-stated, and choosing one now would be post hoc. The Limitations section states the weighting issue.

## R01-10 (MODERATE): RM-CS calibrates on one rice subpopulation

**Response.** Agreed and reported (Supplementary Table S15(b); Methods; Results).
- The 70:30 split leaves 1 calibration group for rice subpopulations, 3 for k = 10 clusters and 20 for pine family sets. RM-CS FDR was 0.249, 0.201–0.228 and 0.188 respectively.
- The Results now say that in rice RM-CS tested calibration on one group, not relationship-matched calibration in general.

## R01-11 (MODERATE): GBLUP ignores population structure

**Response.** Addressed by a new experiment.
- **E10 (Amendment 5)** fitted GBLUP with the first five principal components as fixed covariates (GBLUP-PC; REML with the fixed effects in the criterion; unit-tested) and re-ran E1/E2 on the locked data.
- The Results ("Score model") and Supplementary Table S12 report its predictive ability, the FDR and validity of all rules, and the association of FDP with the target group's relative mean, for both models.
- Results (locked data, plant pool, α = 0.2, q = 0.2, new-group shift): predictive ability within new groups 0.30 with GBLUP-PC vs 0.31 with GBLUP. Truncation FDR 0.686 (GBLUP 0.680); RM-CS 0.232, criterion no; LGO-CS 0.129 (4.0% of units above α, criterion yes), returned lists 0.476. Two secondary results changed: shared calibration failed the criterion with GBLUP-PC (FDR 0.188, 9.7% of units above α), and the Bayesian rule's returned lists had an error of 0.457 instead of 0.188. The Results sentence was corrected from 'did not change these conclusions' to state which conclusions held and which changed, and the Discussion now qualifies the reliability of the Bayesian rule's returned lists as GBLUP-specific. Reproduction check: E10's GBLUP rows equal the original E1/E2 rows exactly (results/release/e10_reproduction_check.json).

## R01-12 (MODERATE): h², phenotype type, accuracy not reported; pine h² implausible

**Response.** Addressed.
- Table 1 now gives GBLUP h² (median and range over traits) per dataset, and Supplementary Table S12 gives predictive ability.
- The Methods state that the EasyGeSe files do not specify the phenotype type uniformly. They also state that pine h² (median 0.86, range 0.71–0.95) suggests family- or clone-level values, so pine results are not directly comparable with the others. The Limitations section repeats this and notes that G × E was not modelled.
- Relating the unit-level FDR to h² and r is not reported separately; with 7 datasets it would be confounded by dataset.

## R01-13 (MODERATE): E1 fixed cohort; untested explanation in the abstract

**Response.** Tested and removed from the Abstract.
- **E11 (Amendment 6, development data only, no locked data)** compares a fixed 20% candidate cohort with a cohort re-drawn in every partition, using identical training and calibration draws.
- The Results ("Average FDR control under random splits") report the unit-level counts for both designs and conclude that the release E1 FDR on the development datasets is conditional on one cohort. The planned verdict is kept.
- The explanation is no longer in the Abstract.
- Result (results/dev/pooled_E11.csv, α = 0.2, q = 0.2, 63 units per design): units with an FDR interval entirely above α were 11 (RM-CS) and 17 (LGO-CS) of 63 with a fixed cohort, against 0 and 0 with a re-drawn cohort; the pooled FDR was similar (LGO-CS 0.117 [0.083, 0.156] vs 0.094 [0.080, 0.107]; RM-CS 0.125 vs 0.113). The pre-stated hypothesis of Amendment 6 is supported. The Bayesian FDR rule also failed the unit criterion with a fixed cohort (15.9% of units) and narrowly with a re-drawn one (6.3%).

## R01-14 (MODERATE): local calibration arithmetically crippled

**Response.** Agreed.
- The cost conclusion is removed.
- The Methods (E3) and Discussion now state that, with m local lines, the smallest p-value is 1/(m + 1). The design therefore tests exact local exchangeability, not a practical use of a few phenotyped lines, which a breeder would add to training.
- A combined local-plus-historical design was not run and is left as an open problem.

## R01-15 (MODERATE): threshold and α not justified

**Response.**
- **Threshold.** The Methods now explain that c must be known at selection time, so a within-candidate percentile cannot serve as a selection threshold, and that check cultivars are not identified in these datasets.
- **q = 0.3.** The pre-registered q = 0.3 analysis is now reported with q = 0.1 in Supplementary Table S2.
- **Operating α.** The Discussion now discusses the operating α in breeding terms through the selection-differential cost of abstention.

## R01-16 (MODERATE): relationship matching asserted, not measured

**Response.** Measured (scripts/r01_relatedness.py; Supplementary Table S11, cited in the Methods). On the development genotypes:
- RM-CS and LGO-CS calibration lines were about as related to their training lines as the candidates were: standardised mean difference −0.08 to 0.10, except in wheat (0.41 and 0.23).
- Shared calibration lines were far more related (SMD 0.36–3.75).

## R01-17 (MODERATE): "long run over breeding cycles" and the early-generation recommendation

**Response.** Agreed.
- The early-generation recommendation is deleted.
- The Methods and Discussion now say that the FDR is an expectation over random partitions of fixed panels, and that real cycles are dependent.

## R01-18 (MINOR): Fig. 7B collapses truncation fractions

**Response.** Figures 7A and 7B now plot the error against the absolute list size k = 1, …, 10+ (scripts/e7_by_size.py). They show truncation lists and the returned lists of each α-controlled rule, and the caption explains the change.

## R01-19 (MINOR): ordinal traits and ties

**Response.** The Methods now state three things:
- the trait rule does not remove coarse ordinal scores (example: rice blast resistance);
- a value equal to c counts as not exceeding it, and p-values use no random tie-breaking;
- barley's 1,438 accessions form 1,272 groups at ≥ 99% identity, which the partitions keep together.

No traits were excluded post hoc.

## R01-20 (MINOR): readability and supplement clutter

**Response.** Partly addressed.
- A plain-language section, "What a breeder can take from this", was added.
- Table 2 and the engineering logs in Supplementary Methods are unchanged in this revision. This is open for the writing review (R9).

## R01-21 (MINOR): placeholders

**Response.** These need the authors: names, affiliations, repository DOI, AI model version, CRediT and funding. They are listed in manuscript/AUTHOR_VERIFICATION_CHECKLIST.md (human action).

## R01-22 (MINOR): missing related work

**Response.** Added, with all references verified via Crossref or arXiv:
- selection index (Hazel 1943);
- optimal contribution selection (Meuwissen 1997; Woolliams et al. 2015);
- usefulness criterion (Lehermeier et al. 2017);
- adaptive and optimised conformal selection (Gui et al. 2026; Bai and Jin 2026; Qin et al. 2025);
- InfoSCOP (Gazin et al. 2025).

They are cited in the Introduction and Discussion.

## Addendum (session 17): fixes after verification R01

- **R01-11.** The Abstract now says only the main results were unchanged with principal-component covariates and names the two that changed (shared calibration lost validity; the Bayesian rule's returned lists became unreliable). The breeder section qualifies the Bayesian posterior error as a guide "with GBLUP, but not once population-structure covariates were added". The LGO-CS shift association pre-specified in Amendment 5 is now reported next to RM-CS. E3 was not re-run with GBLUP-PC (stated as not done).
- **R01-01.** The Abstract states that the desirable-direction repetition covers the traits with a documented direction (25 of 77). E7 and E3 were not repeated in the desirable direction; this remains partial.
- **R01-02.** Methods now report training, calibration and candidate set sizes and the number of truly superior candidates per partition on the locked data (median 2 under new-group shift), from results/release/r01_sizes.csv. No realistic-size scenario was added; remains partial.
- **R01-08.** The unsupported claim that within-group predictive ability "can be estimated from a few phenotyped lines" was replaced by estimation through leave-group-out cross-validation on historical data, which E10 reports.
- Not addressed (need new data, analyses or author decisions): R01-06 (no cycle-structured dataset), R01-07 (independent registry deposit — authors), R01-12 (per-trait h²/environments; pine phenotype check), R01-15 (within-cohort threshold sensitivity; acceptable α).

## Addendum (session 18, after verifier pass 2)
- R01-01: Results sentence on direction limited to E1/E2 (E3, E5, E7 upper tail only); Methods states why barley BaMMV/BaYMV and bean PHI have no direction (undocumented scoring/code; not inferred).
- R01-02: Limitations "Fifth" now states the small candidate sets (median, 10th–90th percentile) and that evidence for >50 candidates comes from one stratum of the independent datasets; Results narrowed to LGO-CS and reports that the plug-in FDR rises with set size (0.067 to 0.256).
- R01-08: the leave-group-out cross-validation recommendation now cites literature and states that we did not test how well it tracks realised ability in a new group. Novelty and article type are left to the editor.
- R01-11: Results "three secondary" conclusions, adding plug-in (valid with GBLUP, FDR 0.094; fails with GBLUP-PC, 0.184, 15.3% of units); Abstract names it.
- R01-12: new Supplementary Table S16 (per-trait h² and predictive ability with partitions); Limitations state that EasyGeSe reports neither environments nor the pine phenotype unit.
- R01-15: Limitations state that all FDRs are relative to the training-population threshold; breeder section adds how to choose α against its power cost and what to do when no list is returned.
