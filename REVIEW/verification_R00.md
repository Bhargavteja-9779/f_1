# Verification of R00 fixes (independent verifier)

**Date:** 2026-12-02
**Tree checked:** HEAD cc9c3aa (working tree clean apart from the untracked E4 log `results/full_dev_run_E4_s6.log`).
**Inputs:** REVIEW/review_R00.md, REVIEW/response_R00.md, manuscript/build/00–07, 09 and Manuscript.md, tables/release/Table1–4, figures/release/Fig3, Fig4 and Fig7 (PNG), supplementary/Supplementary_Material.md, results/release/*.csv, results/dev/mechanism_X1.json, results/test_access_log.csv, results/manuscript_numbers.json, requirements.txt, manuscript/AUTHOR_VERIFICATION_CHECKLIST.md, manuscript/references/, scripts/ and the git log. STATE/DECISIONS.md and STATE/HANDOFF.md were not read.
**Scope:** every issue except R00-02, which stays open and was not assessed because E4 is still running. The placeholders `{{e4.text}}` (03_results.md, line 37) and `{{e4.cs_shared_sentence}}` (04_discussion.md, line 13) belong to R00-02 and are not counted against any other issue.

**General checks**
- Manuscript.md is in sync with the section files: every paragraph of 00, 01, 02, 03, 04, 05 and 07 appears verbatim in Manuscript.md. The response's "general problem 1" is resolved.
- Abstract: 347 words, section labels excluded (computed from 00_abstract.md).
- Number tracing: I spot-checked every headline number against the machine-generated results files, and all of them match to three decimals. Examples:
  - pooled_E1E2_allgroupings.csv (E2, LGO-CS, α 0.2, q 0.2): fdr 0.120 [0.104, 0.135], prop_empty 0.709, cfdr 0.439 [0.397, 0.479].
  - list_sizes.csv (E2, LGO-CS, 0.2): median 5, q25 2, q75 8, q90 17, share_size1 0.169, share_le3 0.376.
  - strata_E1E2.csv; e3_groups.csv; e7_frontier.csv; e7_matched.csv; e7_threshold.csv; e8_summary.csv; paired_twostage_all.csv; unit_count_stability.csv; mechanism_X1.json.

Verdict summary: closed 18, partial 8, open 0 of the 26 issues assessed. R00-02 was not assessed and stays open.

---

## R00-01 (FATAL): partial
**Asked for:** P(R > 0), conditional FDP and the list-size distribution in Tables 2, 4 and S4 for every rule; a panel of conditional FDP against α; rewritten abstract, Practical-use and Conclusion text; a pFDR discussion; the Bayesian rule described as targeting a conditional quantity; optionally a fixed-k comparison.
**Present:**
- Table 2 has the "Lists returned" and "FDR of returned lists [95% CI]" columns. For LGO-CS (new group, α 0.2): "0.120 [0.104, 0.135] | 29% | 0.439 [0.397, 0.479]", matching pooled_E1E2_allgroupings.csv.
- Table 4 has the same two columns by dataset.
- Supplementary Table S4 has "Evaluations never selecting", "Of evaluations selecting: FDR of returned lists > α" and "Median power" (0 for LGO-CS).
- Supplementary Table S8(a) gives the FDR of returned lists for every rule at α 0.05–0.3, so conditional FDP against α exists in tabular form.
- Figure 7C shows average FDR against returned-list FDR at α = 0.2.
- Abstract: "Their nominal level describes a long-run selection policy, not the error of the list in hand."
- The Practical-use section was removed. Discussion line 7: "Reporting 'the FDR level at which the list was produced' … would mislead." Conclusion line 33 states the marginal guarantee.
- pFDR (Storey 2002, 2003) appears in the Introduction (line 9), Methods (line 15) and Discussion (line 7, "0.120 / 29%").
- Discussion line 21 describes the Bayesian rule as bounding the posterior expected FDP "of the list actually returned".
- Matched-size truncation (E7) serves as the fixed-k comparison.
**Missing:**
1. The list-size distribution is reported only for LGO-CS under shift (Results line 25). For the other rules, results/release/list_sizes.csv holds median, IQR, q90 and the share of single-line lists, but no table carries them. S8(a) gives only the *mean* list size, and it includes empty lists. Add these columns for every rule to Table 2 or S8 (or S4).
2. No figure shows conditional FDP across α; Figure 7C covers α = 0.2 only. Either add a panel or cite S8(a) explicitly as the conditional FDP-against-α display.

## R00-02 (FATAL): open, not assessed
Left open and untouched, as instructed. E4 is still running.

## R00-03 (MAJOR): partial
**Present:**
- Declarative title: "Controlling the average false discovery rate does not make genomic selection lists reliable: …".
- Abstract: RM-CS "did not control the FDR (0.215, 95% CI 0.203–0.227)", and LGO-CS "did not robustly meet the pre-registered unit-level limit and had less power …, so the amendment hypothesis was rejected".
- Table 2 marks LGO-CS (new group, α 0.2) "no (borderline)". This matches unit_count_stability.csv (plant pool: 6–7 of 124 units, median 7, allowed 6) and e7_threshold.csv (share 0.056, valid False).
- Results line 21: "H2b … is therefore rejected in both parts at α = 0.2".
- The RM-CS excess at α 0.05 is reported: "0.074 (0.066–0.083) … above the target at every level". pooled_E1E2_allgroupings.csv gives 0.074 [0.066, 0.083].
- The phrase "pooled criterion" no longer occurs. Discussion line 3 says "met the pooled part of the criterion but not, robustly, its unit-level part".
**Missing:** Conclusion, 04_discussion.md line 33, says: "Conformal selection with a calibration design suited to the shift **controls** the false discovery rate averaged over breeding cycles". Methods line 63 defines "control" as all three parts of the criterion. The only design "suited to the shift" (LGO-CS) failed that criterion at the primary α, so the Conclusion reinstates the claim this issue asked to remove. Reword it to "kept the pooled FDR below the target" or equivalent.

## R00-04 (MAJOR): closed (fix commit ce9216b)
- Abstract: "At α = 0.2, conformal rules also failed the unit-level limit for random candidates; a post hoc breakdown places these failures in datasets whose candidate cohort was fixed, an explanation not yet tested." The α scope is now stated.
- Table 2, random split α 0.2: every conformal rule is "no".
- Results line 13 labels the breakdown "not pre-registered" and offers it "as an explanation to be tested, not as a reason to set the pre-registered verdict aside".
- Stratum numbers trace to strata_E1E2.csv:
  - devlines: share 0.175 for LGO-CS and 0.143 for RM-CS, 63 units;
  - independent: 0.000, 14 units, 4 plant datasets.

## R00-05 (MAJOR): closed (fix commit ce9216b; earlier 6cae519, 6bfb1ce)
- Supplementary Table S7 reports both strata ("locked lines of wheat, rice, pine" and "barley, bean, lentil, soybean") at α 0.1 and 0.2. It gives FDR, lists returned, returned-list FDR and power, each with unit and dataset-level CIs.
- Results line 19: "LGO-CS had an FDR of 0.094 (dataset-level interval 0.039–0.126, 14 units from four datasets)". strata_E1E2.csv (E2, LGO-CS, 0.2, independent) gives fdr 0.094, fdr_lo2 0.039, fdr_hi2 0.126.
- "confirmed" no longer occurs in 00–04. Methods line 11 explains that for the development datasets only the candidates are new.
- The optional new independent datasets were declined, with a stated reason in Limitations "Fourth" (04_discussion.md line 29). The review offered this only as a preference, so the decline is acceptable.

## R00-06 (MAJOR): closed (fix commit 8a5cc57)
- Results line 31: "50 distinct target groups … (346 group × trait evaluations)"; trait-averaged FDR > α in 20% of groups; among the 145 evaluations that selected anything, 48% had FDR > α. e3_groups.csv (newgroup, LGO-CS, 0.2): groups 50, evaluations 346, share_groups 0.20, evals_ever_selecting 145, share 0.476. The count is 50 rather than the review's 64 because the pool is now plant-only (Deviation 8).
- S4 adds the columns "Groups" and "Groups with trait-averaged FDR > α".
- Figure 4B uses a cluster bootstrap over 194 distinct groups: mechanism_X1.json gives `"ci_method": "cluster bootstrap over distinct groups"`, and the code is at scripts/make_figures.py line 138.
- Figure 5 is a boxplot with no intervals, and its caption says each group contributes one evaluation per trait.
- The abstract no longer contains the "19.7% of individual new groups" claim.

## R00-07 (MAJOR): closed (fix commit 165b1c2; E7 analysis 31d4cd9, 386f799)
- E7 (Amendment 3) adds truncation at 1, 2, 5, 10 and 20%, plus truncation size-matched to each rule. It appears in Figures 7A/B and S8(a)–(b).
- Numbers trace to e7_frontier.csv: random 0.510 → 0.363 → 0.294; new group 0.654–0.680.
- Size-matched comparison, from e7_matched.csv: LGO-CS d_cfdp −0.030 with lo2 −0.061 and hi2 −0.010 (new group); −0.015 [−0.041, 0.023] (random); Bayesian 0.188 against 0.189.
- In the abstract, truncation is now context ("nearly that of truncating equally many lines").
- Plug-in at shifted thresholds was not added to the frontier. The matched-number comparison that the review asked for is present and answers the question the review posed, so this omission does not keep the issue open. response_R00 states the substitution.

## R00-08 (MAJOR): partial
**Present:**
- S2 reproduces the plan, with commit hash and timestamp: "committed … at 2026-11-30T02:43:09+00:00 (commit f6a78d3)". `git show f6a78d3` confirms this.
- S2 now states accurately that the plan is reproduced "with minor wording changes … file names, scripts and commands are kept as in the repository".
- Deviation 8 records the pig/oyster pooling, its correction and the prior knowledge of its effect. Primary estimates are plant-only.
- Methods line 11 no longer claims a "public repository".
- The checklist (lines 9 and 11) routes the deposit to the authors.
**Missing:** No timestamped deposit (OSF or Zenodo DOI) exists. Data availability (07_backmatter.md line 7) still reads "[REPOSITORY URL AND ARCHIVED DOI — to be completed by the authors before submission]". The review required the deposit and citation before review. This step needs the human authors: archive the pre-registration with its Git history, the lock file, split identifiers and access log, then cite the DOI in Methods and Data availability. S2 is also not verbatim, so the deposited file must be the verbatim reference.

## R00-09 (MAJOR): partial
**Present:**
- The cover letter (09_cover_letter.md line 15) discloses the related project and states disjoint data, no shared text, figures or analyses, and the maize exclusion.
- The checklist (lines 12–13) lists filling in the related-manuscript details and running a similarity check.
**Missing:**
- The related manuscript's title, status and target journal are placeholders ("[title, status and target journal to be completed by the authors]"), and the no-overlap confirmation is marked "[to be confirmed by the authors]".
- The manuscript does not cite the related work as "submitted".
- No similarity check has been run: REVIEW/similarity_report.md and scripts/similarity_check.py do not exist.

## R00-10 (MODERATE): partial
**Present:**
- "(none yet)", "MASTER_PROMPT", "novelty iteration", "benchmark scorer" and "lco0–lco4" no longer occur in the Supplement (grep).
- The scorer is identified as "an internal pre-submission review by an AI agent" (Amendments 2 and 3; Deviations 4 and 6). The Generative AI statement (07_backmatter.md line 27) covers "internal pre-submission assessments and simulated peer reviews".
- Results S1 uses readable rule names.
- The S2 file paths are now explicitly justified for traceability.
**Missing** (workflow residue outside the verbatim lock and plan text):
- S2 Deviation 5 (Supplement line 145): "because the earlier session ended during the run". This is AI-session jargon; reword to describe the interruption of the run.
- Access-log table (line 42): the run label "(PREREGISTRATION Deviation 3)" should read "Deviation 3".
- Leakage-audit table (line 27): the code name "wheatG"; use "Wheat".
- Results S1 run descriptions: "Exploratory v2 —", "Exploratory v3 —", "(all dev datasets)" and "(as in v2-v4)" (lines 200, 212, 256). Reword these as plain descriptions.
- S1 "Enforcement" and "Other leakage channels" (lines 17, 30, 32): "`run_all.py`", "tests/" and "src/gscs/bundle.py". Either rephrase them or state that they are repository paths.

## R00-11 (MODERATE): closed (fix commit 165b1c2; E8 run 386f799)
- E8 adds LGO-CS to E5, with LGO-CS rows in S5.
- Results line 41 gives the new-group LGO-CS genetic FDR as 0.078–0.137 and the phenotypic FDR as 0.117–0.170. e8_summary.csv gives a genetic minimum of 0.0777 (h² 0.2, poly) and maximum of 0.1366 (h² 0.5, qtl), and a phenotypic range of 0.1169–0.1701.
- The wording is corrected: RM-CS "on the genetic scale ranged over 0.170–0.205, exceeding α in one setting", and Discussion line 25 says "exceeded it on the genetic scale in one of six settings". e8_summary.csv gives an RM-CS genetic value of 0.2054 at h² 0.8, poly.

## R00-12 (MODERATE): partial
**Present:**
- Granularity bound, Results line 33: "the smallest conformal p-value is 1/(m + 1) …".
- P(R > 0) of 9% for m = 10 at α 0.2 (e3_groups.csv p_nonempty 0.094).
- LGO-CS on the same group × trait evaluations: power 0.228, against 0.084 (m = 10) and 0.109 (m = 20). e3_groups.csv "LGO-CS on local10 evaluations" gives 0.2279.
- S4 gives "Evaluations never selecting" and "Of evaluations selecting: FDR of returned lists > α" (96%) for the local designs.
- Hybrid designs are left as future work (Discussion line 17).
**Missing:**
1. No mean conditional FDP (FDR of returned lists) is reported for the local designs. S4 gives only the share of evaluations above α. Add the pooled value with a CI.
2. The comparison is matched on group and trait but not on candidate lines. Results line 33 states the mismatch, but the review asked for the matched comparison as a re-analysis without a new experiment. Either evaluate LGO-CS on the same remaining candidate lines, or explain why it cannot be done without a re-run and label the comparison as unmatched in S4 as well.

## R00-13 (MODERATE): closed (fix commit 04d7440; reference rebuild 78d565f)
- No author list in 06_references.md stops at six names without "et al.". Lists run to 10 names and then "et al." (Crossa 2017, Zhao 2011, Montesinos-López 2026). Lists of 6–10 names are complete; for example, Boger et al. 2025 has 6 authors.
- There is a single "Bai, T. … (2025)" entry (JCIM). The ICML entry was removed and the in-text citation is unambiguous.
- There is a single Montesinos-López et al. 2025 entry (*Plants*).
- Species names: no "taedaL", "maysL" or "( X" remains.
- All 5 G3 entries read "*G3: Genes, Genomes, Genetics*".
- Every entry uses "Candès, E. J.".
- Jin and Candès "(2026) … *Biometrika* 113, asaf066".
- manuscript/references/verification.csv records Crossref checks.

## R00-14 (MODERATE): closed (fix commit 1fdde4b)
- Introduction line 9 cites Bates et al. 2023 (PRDS), Storey 2002/2003, Vovk et al. 2005 (Mondrian), Dunn et al. 2023, Lee and Ren 2025, Vovk 2015 and Barber et al. 2021. All are in 06_references.md, lines 13–103.
- Discussion line 13 relates LGO-CS to cross-conformal prediction, the jackknife+ and hierarchical conformal prediction, and states the loss of the finite-sample guarantee.

## R00-15 (MODERATE): closed (fix commit af7bb48; seed stability and two-stage pooled 6bfb1ce, 077b428)
- The two-stage bootstrap (datasets, then units) is applied to pooled estimates (S7; Results "dataset-level interval 0.099–0.137" = strata_E1E2.csv fdr_lo2/hi2) and to every Table 3 comparison. scripts/table3_twostage.py writes results/release/paired_twostage_all.csv, which gives E2 α 0.2 LGO-CS vs RM-CS a mean of −0.040, lo2 −0.082 and hi2 −0.001, as in Table 3.
- The Table 3 caption makes the dataset-level interval gating: "should not be regarded as established".
- Allowance and seed stability: "6 to 7 of 124 units (median 7) against an allowance of 6". unit_count_stability.csv (plant pool) gives min 6, median 7, allowed 6.
- The Hodges–Lehmann estimate with a bootstrap CI replaces the median CI and agrees with the Wilcoxon p (−0.037 [−0.059, −0.015], Holm p 0.025).
- Deviation 6 (500 → 2,000 resamples) is disclosed.
- No mixed model was fitted. The review offered dataset-level summaries as an alternative, so this is acceptable.
- Minor note, not blocking: S9's column "Units with CI > α" holds *shares* (0.076, 0.127), not counts. Rename it or print counts.

## R00-16 (MODERATE): closed (fix commit b6c73f4; title block and counts 407f4d5, 04d7440)
- Manuscript.md has an author, affiliation and correspondence placeholder block.
- Page-1 counts: "Word count (Introduction to Discussion): 7284. Figures: 7. Tables: 4."
- Keywords come directly after the abstract.
- The abstract is structured (Introduction, Methods, Results, Discussion), 347 words.
- There is a "## Supplementary material" section listing S1–S2, Results S1 and Tables S1–S9.
- Table captions at the end read "**Table 1.**" to "**Table 4.**".

## R00-17 (MODERATE): closed (fix commit 407f4d5; Deviation 8)
- Methods line 63: "Pooled estimates use the seven plant datasets …".
- Abstract: "seven public plant datasets (77 traits), with two animal datasets as external checks". Table 2 has 77 and 124 units.
- Table 4 includes "Pig (external)" and "Eastern oyster (external)".
- The Figure 3 caption and figure mark pig and oyster with asterisks.
- S9 gives the all-dataset pool.
- E3 counts are plant-only (50 groups).
- The E1 independent stratum is plant-only (strata_E1E2.csv independent: 4 datasets, 14 units).

## R00-18 (MINOR): closed (fix commit a03ad03; citations 6089b4f, 04d7440)
- Results line 19 cites "(Figure 3, Table 4)".
- S4 is cited in Results line 31, S5 in line 41 and S6 in line 17. S2 and S3 are cited in Methods line 41; S7, S8 and S9 in Results.
- tables/release now holds only Table1–Table4; the TableS_summary_E3/E5 duplicates are gone.
- Supplementary Table S1 is not cited, but it is the E4 table and falls under R00-02.

## R00-19 (MINOR): closed (fix commit df28ef1; threshold text 6bfb1ce)
- Methods line 15 defines the threshold exactly: "In the new-group scenario the training lines are those of the training groups of the relationship-matched split, and the same threshold is used for every rule …".
- Sensitivity analysis, Results line 19: "LGO-CS 0.115, RM-CS 0.206". e7_threshold.csv gives LGO-CS_cN 0.1153 and RM-CS_cN 0.2056, with no verdict change (LGO-CS_cN still valid=False).
- Methods line 7 justifies treating admixed rice as a group.

## R00-20 (MINOR): closed (fix commit 165b1c2)
The title is declarative, in 00_abstract.md and Manuscript.md.

## R00-21 (MINOR): closed (fix commit df28ef1)
- Methods line 7: "the published pedigree contains no reciprocal crosses, and we could not determine from the released files why it lists more parent pairs, so we used every listed pair as a family …". The reciprocal-cross explanation is ruled out, the residual uncertainty is stated, and the family definition is given.
- Methods line 51 states that E3 uses sets of four randomly drawn families.

## R00-22 (MINOR): closed (fix commit df28ef1)
- Methods line 63 gives "Python 3.13.18 with NumPy 2.5.3, pandas 3.0.5, SciPy 1.18.1, scikit-learn 1.9.1 and LightGBM 4.7.0". These match requirements.txt and the run env.json files (python 3.13.18).
- Methods line 63 also contains the AI-written-code sentence, with the verification steps (unit tests, quick mode, leakage audit).

## R00-23 (MINOR): partial
**Present:**
- Table 2 shows truncation and plug-in once per scenario with a single interval ("0.510 [0.470, 0.553]").
- Table 4 prints "[n/a]" for datasets with fewer than 3 units.
- Figure 3 omits error bars for barley and soybean, checked on the PNG, and the caption says so (commit b483e52).
- The plug-in E2 FDR has an interval in the text: "0.094 (0.081–0.109)".
- The S7, S8 and S9 captions explain why intervals for α-free rules repeat with differences in the third decimal (b6c73f4).
**Missing:** "Give an interval for every estimate in the text" is not met. Estimates still printed without an interval include:
- Abstract: "0.510 for random candidates and 0.680 for a new group", "0.308", "0.188".
- Results line 9: "0.363 … 0.294" and "between 0.654 and 0.680".
- Results line 17: "0.249", "0.207", "0.188", "0.185 and 0.206", and the development values "0.253 … 0.191 … 0.152".
- Results line 19: "0.047 at α = 0.1", "0.115, RM-CS 0.206".
- Results line 25: "0.516", "0.586", "RM-CS 0.409".
Add the intervals, all available in the results files above, or state once that every unbracketed estimate has its interval in a named table.

## R00-24 (MINOR): closed (fix commit 04d7440; Table 3 labels ce9216b)
- "Section numbers below refer …" and "dataset-trait units" no longer occur.
- Tables 1 and 4 and Figure 3 use species names (Wheat, Common bean, Loblolly pine).
- Figure 4 caption: "(A) Pre-registered sensitivity analysis (E6) … (B) Exploratory analysis added after the release".
- Table 3 uses readable rule names; WCS-r and WBH-r no longer appear.
- New minor inconsistency, not one of the original items: Methods line 41 says CS-z results are "reported only in Supplementary Tables S2 and S3", but CS-z rows ("CS, standardised-margin score") appear in Tables 2 and 3 and in S1, S4 and S9. The supplement also labels the variant "CS, studentized score (CS-z)". Align the label and the sentence.

## R00-25 (MINOR): closed (fix commit 181bf55)
- Supplementary Methods S1 maps all 87 entries to runs: release v1 49, E5 re-run 9, Amendment 3 29. results/test_access_log.csv has 87 rows with the same reason counts (49, 29, 9).
- A per-job table gives aborted attempt 6, cache construction 7 (barley 2, explained) and release run 36 (4 per dataset).
- The analysis-code changes during each run are stated: "streaming genotype reader (15x faster, identical output; test); lock-safe access log …" for release v1, and "none" for the others.

## R00-26 (MINOR): closed (fix commit 8a5cc57)
- Figure 4B and X1 use a cluster bootstrap over 194 distinct groups (mechanism_X1.json).
- The relatedness coefficient is now 0.027 per SD with CI [−0.003, 0.055], from `beta_rel_ci` [−0.0033, 0.0548]. Results line 31 states that "its interval included zero", which removes the need to explain its sign.
- Limitations notes that the X1 correlations treat evaluations as independent.

## R00-27 (MINOR, informational): partial
**Present:**
- Page-1 counts are generated by scripts/assemble_manuscript.py.
- Every human item is on manuscript/AUTHOR_VERIFICATION_CHECKLIST.md.
**Missing:** All of these placeholders are still unfilled and can only be filled by the authors:
- repository URL and DOI (07_backmatter.md line 7);
- CRediT (line 15);
- funding (line 19);
- AI model and version (line 27);
- author names, affiliations and corresponding author (Manuscript.md lines 5–9);
- cover-letter placeholders.
