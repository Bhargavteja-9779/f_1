# Response to the desk assessment R00 (Chief Editor, Frontiers in Plant Science, Plant Breeding)

We thank the editor for a detailed and checkable assessment. Every number below is quoted from the rendered manuscript (manuscript/build/), which reads all numbers from result files. Analyses added in response to this assessment are post hoc, are recorded as Amendments 2–3 and Deviation 8 in the deviation log (experiments/PREREGISTRATION.md; reproduced in Supplementary Methods S2), and are labelled as post hoc wherever they appear. None of them changed a pre-registered verdict.

Status keys: **Changed** (research or text changed, location given); **Pending** (work in progress, what remains); **Authors** (only the human authors can complete it).

---

## R00-01 (FATAL). FDR control is reached through empty lists

> "For LGO-CS it is 0.405 at α = 0.2 (unit-weighted 0.444; 90% of units above α). … A breeder who receives a list from this rule should expect about 40% of it to be wrong."

**Response.** We agree, and this is now the central finding of the paper rather than a caveat. We re-analysed every unit (Amendment 3, A3.1): the share of partitions with a non-empty list, the mean false discovery proportion of returned lists (an estimate of the positive FDR) and the median list size, for every rule and scenario. We also ran the size-matched truncation comparison the editor suggested (E7, see R00-07), which showed that the returned lists of the α-controlled rules are nearly as error-prone as truncation of the same number of top-ranked lines.

**Changed.**
- Title: "Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift".
- Abstract (structured): reports P(list returned) (29% for LGO-CS under shift), the error of returned lists (0.439, 0.397–0.479; 0.308 under random splits) and the Bayesian rule's near-target returned-list error (0.188) with its 5% return rate.
- Results, new section "Lists that are returned carry much more error than the target" (Table 2 columns for P(R > 0) and conditional FDR; Figure 7C).
- Discussion, new section "Average control and the error of a returned list", with the positive FDR (Storey, 2002, 2003) and the explicit withdrawal of our earlier advice to report "the FDR level at which the list was produced"; section "Comparison with model-based uncertainty" now says the Bayesian rule targets a conditional quantity and gives the most reliable returned lists.
- Conclusion rewritten: the nominal FDR is a long-run property of a selection policy, not the error of the list in hand.
- E3 group level: share of non-empty evaluations above α (48%) and share never selecting (58%) reported in Results "Error within a particular new group".

## R00-02 (FATAL). E4 unfinished, R = 20, no LGO-CS

**Response.** Amendment 2 (dated before the re-run) adds LGO-CS for GBLUP, RKHS and LightGBM in both designs, re-runs all 18 units from scratch with the original seeds, and records R = 20 with its compute justification (R = 50 for all units with inner-CV models would take several days on the available 4-core CPU). Because the RKHS and LightGBM hyperparameters are tuned once on all non-candidate lines, their LGO-CS fold models are not fully independent of their calibration fold; this is stated in Methods (E4) and as a limitation.

**Pending.** The E4 re-run is in progress (18 units). When it completes: Results "Score model" paragraph, the Discussion sentence on why shared calibration works under GBLUP, Supplementary Table S1, and the Limitations item are rendered from the new result files. If validity of LGO-CS turns out to depend on the score model, this will be stated in the abstract.

## R00-03 (MAJOR). Title and abstract overstate success; H2b validity also failed

**Changed.**
- Title no longer claims control (see R00-01) and is declarative (R00-20).
- Abstract: "the pre-registered relationship-matched split did not control the FDR … [LGO-CS] kept the pooled FDR at 0.120 … but did not robustly meet the pre-registered limit on individual units".
- Results "Under new-group shift, average control depends on the calibration design": "H2b … is therefore rejected in both parts at α = 0.2"; the unit-level verdict for LGO-CS at α = 0.2 is reported as not met (see R00-15 for its seed sensitivity); RM-CS at α = 0.05 is reported (0.074, 0.066–0.083).
- "Met the pooled criterion" removed throughout; the text names the pooled part as one of three parts (Introduction last paragraph, Discussion first paragraph).

## R00-04 (MAJOR). Abstract omits the E1 validity failure

**Changed.** Abstract: "Conformal rules also failed the unit-level limit for random candidates, plausibly because candidate cohorts were fixed." Results "Average FDR control under random splits" gives the failure first (11.7% and 14.3% of units against 5%) and presents the fixed-cohort breakdown as "an explanation to be tested, not … a reason to set the pre-registered verdict aside".

## R00-05 (MAJOR). Confirmation rests mostly on development datasets

**Changed.**
- Supplementary Table S7 (post hoc, A3.2) reports the primary endpoints separately for (a) locked lines of the development datasets and (b) the four independent plant datasets, with dataset-level intervals.
- Methods "Test-set lock and development data" states what is new in each stratum ("only the candidates are new" for the development datasets).
- Results give the independent-dataset result (LGO-CS 0.094, 0.039–0.126, 14 units; returned-list error 0.409); Limitations item four states that the independent datasets contributed 14 units.
- "Confirmed on locked lines and datasets" removed from the abstract.

**Not done.** An additional independent confirmation on new plant datasets was not run: the EasyGeSe plant sets not used here are the maize set, excluded to avoid overlap with a related project (R00-09), and adding datasets now would be a post hoc choice after the results were known. This is stated as a limitation.

## R00-06 (MAJOR). "360 individual new groups" are 64 groups × traits

**Changed.** With pig and oyster now outside the primary pool (R00-17), E3 comprises 50 distinct plant target groups and 346 group × trait evaluations. Results "Error within a particular new group" reports group-level summaries with traits averaged (LGO-CS above α in 20% of groups, shared calibration 12%, RM-CS 42%), the share never selecting (58%) and the share above α among evaluations that selected (48%). Abstract and Figure 5 caption use "group × trait evaluations". The development mechanism analysis is described as "698 group × trait evaluations", and its intervals are stated to be too narrow (R00-26).

## R00-07 (MAJOR). Truncation compared at unmatched selection intensity

**Changed.** Post hoc run E7 (Amendment 3; one logged access, same partitions and seeds):
- FDR–power frontier for truncation at 1, 2, 5, 10 and 20% and every α-controlled rule (Figures 7A and 7B; Supplementary Table S8a);
- truncation of exactly as many lines as each rule selected in the same partition (Supplementary Table S8b). With GBLUP scores, split conformal selection returns the top-ranked candidates, so its lists equal size-matched truncation; LGO-CS lists had slightly less error (−0.030 under shift, dataset-level interval −0.061 to −0.010).
- Results first section: under shift truncation error stays between 0.654 and 0.680 at every fraction, so a smaller list does not help; the abstract's truncation sentence is now context.

## R00-08 (MAJOR). Pre-registration not verifiable; pig/oyster role changed

**Changed.** The study plan is reproduced verbatim in Supplementary Methods S2 ("Study plan (as committed)") followed by the complete dated deviation log. Deviation 8 records that pooling pig and oyster contradicted the lock (data/LOCK.md), restores the plant-only primary pool, and discloses that the effect of the correction was known before it was made. Supplementary Table S9 gives the all-dataset pool for comparison.

**Authors.** Depositing the pre-registration, lock file, split identifiers and access log in a timestamped archive (OSF or Zenodo DOI) must be done by the authors; the placeholder is in the Data availability statement and in AUTHOR_VERIFICATION_CHECKLIST.md. The Git commit hashes of the study plan and of each deviation are available for the deposit.

## R00-09 (MAJOR). Sibling project in the same journal

**Changed.** Cover letter, paragraph "Originality and related work", discloses the related project, states that the maize set was excluded before analysis to avoid shared data, and that the manuscripts share no text, figures or analyses. Supplementary Methods S2 (Deviation 2) is rewritten in neutral terms.

**Authors.** Title, status and target journal of the related manuscript, and confirmation of no shared text, must be completed by the authors (placeholders in the cover letter and checklist).

## R00-10 (MODERATE). Internal artefacts in the supplement

**Changed.** scripts/build_supplementary.py now removes "(none yet)", internal workflow codes and repository jargon from the reproduced deviation log; "independent benchmark scorer" is replaced by "an internal pre-submission assessment by an AI agent". The Generative AI statement now states that the AI tool carried out internal pre-submission assessments and simulated peer reviews, and that several post hoc analyses and two code corrections were prompted by them. A search of the built supplement and manuscript for these strings returns no hits.

## R00-11 (MODERATE). E5 tested only RM-CS; wrong wording

**Changed.** Post hoc run E8 (Amendment 3) adds LGO-CS to the semi-synthetic experiment. Results "Phenotype versus genetic value": genetic FDR of LGO-CS 0.010–0.077 (random) and 0.078–0.137 (shift), always below phenotypic FDR; RM-CS on the genetic scale 0.170–0.205, "exceeding α in one setting". Discussion corrected accordingly ("exceeded it on the genetic scale in one of six settings").

## R00-12 (MODERATE). Local calibration and p-value granularity

**Changed.** Results "Error within a particular new group" states the granularity bound (smallest p-value 1/(m + 1)), reports that lists were returned in 9% of partitions with m = 10 at α = 0.2, and compares local calibration with LGO-CS on the same group × trait evaluations (power 0.084 and 0.109 against 0.228). Hybrid designs are discussed as an open problem in the Discussion, with a pointer to the failed development offsets (Supplementary Results S1).

## R00-13 (MODERATE). Reference list defects

**Changed.** scripts/build_references.py rebuilt the list (81 references, all verified against Crossref/arXiv; manuscript/references/verification.csv): full author lists up to ten followed by "et al.", author–year disambiguation, published versions preferred, species-name spacing fixed, Jin and Candès (2026) *Biometrika* 113 with matching year. The ambiguous Bai and Montesinos-López keys no longer collide.

## R00-14 (MODERATE). Missing methodological literature

**Changed.** Introduction (conformal paragraph) and Discussion ("Why the calibration design matters", "Marginal versus group-level error") now cite and discuss cross-conformal prediction (Vovk, 2015), Mondrian conformal prediction (Vovk et al., 2005), hierarchical conformal prediction (Dunn et al., 2023), conformal e-values for grouped data (Lee and Ren, 2025), the positive FDR (Storey, 2002, 2003) and the PRDS property of conformal p-values (Bates et al., 2023). LGO-CS is placed explicitly as cross-conformal calibration with groups as the exchangeable units.

## R00-15 (MODERATE). Correlated units, single-unit verdict, CI/p mismatch

**Changed.** (post hoc, A3.2)
- Two-stage bootstrap (datasets, then units) applied to pooled estimates and to the paired power differences (Results; Table 3).
- Unit-level count stability across 20 bootstrap seeds: 6–7 of 124 units for LGO-CS at α = 0.2 (median 7) against an allowance of 6; the verdict is reported as not met (Results; Supplementary Table S9).
- Hodges–Lehmann estimates with intervals now accompany the Wilcoxon tests (Table 3), removing the median-CI/p mismatch; the dataset-level interval for LGO-CS − RM-CS (−0.083 to 0.001) is reported next to the Holm-adjusted p.
- Deviation 6 (500 → 2,000 resamples) is stated in the deviation log as a correction of the analysis code to the pre-registered value.

## R00-16 (MODERATE). Journal elements

**Changed.** scripts/assemble_manuscript.py builds the manuscript in Frontiers order with a title-page block (placeholders), page-1 word/figure/table counts, keywords directly after the abstract, a structured abstract (Introduction, Methods, Results, Discussion), a Supplementary Material section, and "Table n." single-paragraph captions with tables at the end.

## R00-17 (MODERATE). Animal datasets in the primary pool

**Changed.** Primary pooled estimates use the seven plant datasets (Deviation 8); pig and oyster are external checks reported by dataset (Table 4) and in a supplementary all-dataset pool (Supplementary Table S9). Abstract counts updated.

## R00-18 (MINOR). Table and figure citations

**Changed.** Table 4 and Figure 3 are cited in Results; Supplementary Tables S1–S10 are each cited where their content is discussed. Duplicate files TableS_summary_E3/E5 removed from tables/release/.

## R00-19 (MINOR). Threshold definition; admixed group

**Changed.** Methods "Breeding decision and error rates" defines c as the (1 − q) quantile of the training lines of each partition. Sensitivity with c from all non-candidate lines (E7, post hoc) changed no verdict (LGO-CS 0.115, RM-CS 0.206 at α = 0.2; Supplementary Table S8c). Methods "Data" justifies keeping admixed rice accessions as a group.

## R00-20 (MINOR). Question-form title

**Changed.** See R00-01 and R00-03.

## R00-21 (MINOR). Pine family count

**Changed.** Methods "Data" explains that the published pedigree lists 71 maternal × paternal pairs without reciprocals, that the reason for the difference from the 61 families in the original study could not be determined from the released files, and how pairs with fewer than three trees enter E2 and E3.

## R00-22 (MINOR). Software versions; AI-written code

**Changed.** Methods "Statistical analysis" gives Python 3.13.18, NumPy 2.5.3, pandas 3.0.5, SciPy 1.18.1, scikit-learn 1.9.1 and LightGBM 4.7.0, and states that the analysis code was written with a generative AI tool and how it was checked (unit tests, quick mode, automated leakage audit, scripted numbers).

## R00-23 (MINOR). Interval reporting

**Changed.** α-independent rules are bootstrapped once; datasets with fewer than three units print "n/a" for intervals in Table 4; every estimate quoted in the text has an interval or is quoted as a point value from a table that gives it.

## R00-24 (MINOR). Wording and labels

**Changed.** The reference to section numbers was removed; "dataset × trait × grouping" units are named correctly; species names replace code names in figures and tables; Figure 4 panel A is labelled as the pre-registered E6 on development data and panel B as exploratory.

## R00-25 (MINOR). Access-log description

**Changed.** New Supplementary Table S10, generated from results/test_access_log.csv by scripts/build_supplementary.py, maps all 87 entries to five jobs (cache construction, aborted attempt 1, confirmatory run, E5 re-run, post hoc E7/E8) and checks with git diff that the analysis code (src/, run_all.py) at every recorded repository HEAD is identical to the code the job ran. Methods cite it.

## R00-26 (MINOR). Figure 4B intervals; relatedness sign

**Changed.** Results state that the Figure 4B intervals treat group × trait evaluations as independent and are too narrow, and discuss the positive conditional coefficient of relatedness (0.027 per SD) with a possible mechanism. Limitations list the mechanism analysis as exploratory.

## R00-27 (MINOR). Human-only placeholders

**Authors.** Repository URL and DOI, CRediT contributions, funding, AI model and version, author names and affiliations are placeholders listed in manuscript/AUTHOR_VERIFICATION_CHECKLIST.md. Page-1 counts are now generated automatically (R00-16).
