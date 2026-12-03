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

---

## Verification pass 2 (session 7)

**Date:** 2026-12-02. **Tree checked:** HEAD b2f7d27 (rendered manuscript/build/Manuscript.md, which contains every paragraph of 00–05 and 07 verbatim; checked by script). **Scope:** R00-01, R00-03, R00-10, R00-12 and R00-23 only, after the authors' addendum in REVIEW/response_R00.md. The placeholders `{{e4.text}}` and `{{e4.cs_shared_sentence}}` belong to R00-02 and were ignored. STATE/ and DECISIONS.md were not read.
**Inputs:** review_R00.md, response_R00.md (with addendum), pass 1 above, Manuscript.md, Supplementary_Material.md, tables/release/Table2_main.md and Table4_by_dataset.md, figures/release/Fig3, Fig4 and Fig7 (PNG), results/release/pooled_E1E2_allgroupings.csv, list_sizes.csv, e3_groups.csv, e3_returned_lists.csv, e7_threshold.csv and unit_count_stability.csv.

Verdicts: R00-01 closed; R00-03 partial; R00-10 partial; R00-12 partial; R00-23 partial.

### R00-01 (FATAL): closed
Both items left open by pass 1 are now fixed, and every quoted number matches the result files.
- **List-size distribution for every rule.** Supplementary Table S10 covers every rule, both scenarios, at α = 0.1 and 0.2. Its new-group, α 0.2 rows read: LGO-CS "2986 | 5 [2–8] | 17 | 17% | 38%"; RM-CS "3717 | 5 [3–9] | 19 | 10% | 30%". These match list_sizes.csv (E2,LGO-CS,0.2: lists 2986, q25 2, median 5, q75 8, q90 17, share_size1 0.169, share_le3 0.376; E2,RM-CS,0.2: 3717, 3/5/9, 19, 0.104, 0.299).
- **Conditional FDP against α.** Results cites Supplementary Table S8(a) as the α = 0.05–0.3 display. The claim that "for every conformal calibration design the FDR of returned lists exceeded α at every level" holds in S8(a) and in pooled_E1E2_allgroupings.csv (cfdr):
  - E1 LGO-CS: 0.221, 0.230, 0.308, 0.343 at α 0.05, 0.1, 0.2, 0.3.
  - E1 RM-CS: 0.173, 0.372, 0.409, 0.449.
  - E2 CS-shared: 0.391, 0.444, 0.516, 0.569.
  - E2 LGO-CS: 0.208, 0.293, 0.439, 0.529.
  - E2 RM-CS: 0.543, 0.551, 0.586, 0.615.
- **Table 2** gives "Lists returned" and "FDR of returned lists [95% CI]" for every rule. LGO-CS, new group, α 0.2: "0.120 [0.104, 0.135] | 29% | 0.439 [0.397, 0.479]". The file gives fdr 0.1196 [0.1044, 0.1347], prop_empty 0.709 and cfdr 0.4387 [0.3969, 0.4794].
  - Text values match: CS-shared 25% and 0.516 (file 0.253 and 0.5163); RM-CS 37% and 0.586 (0.374 and 0.5859); Bayesian 5% and 0.188 [0.130, 0.257] (0.051 and 0.1879 [0.1304, 0.2571]); random-split LGO-CS 0.308 [0.246, 0.377].
- **Table 4 and S4.** Table 4 carries the same two columns by dataset. S4 has "Evaluations never selecting" (LGO-CS, α 0.2: 58%; e3_groups.csv 0.581) and "Median power" 0.
- **Text.** The abstract states the conditional error next to the marginal one. Practical use has been removed. The Conclusion reads: "kept the false discovery rate averaged over breeding cycles at or near the nominal level … the lists it does return … carry error rates well above the nominal level". The pFDR discussion (Storey 2002, 2003) is present, the Bayesian rule is described as a statement about "the list in hand", and E7 provides the fixed-k / size-matched comparison.
- **Small residual, not blocking.** The S10 caption says S8(a) gives the returned-list FDR "for every rule", but S8(a) omits CS-z, the two weighted rules and plug-in. Those rules have values at α 0.1 and 0.2 only, in Table 2. Change the caption to "for the main rules".

### R00-03 (MAJOR): partial
**Fixed since pass 1:** The Conclusion (Manuscript.md line 181) no longer says the rule "controls" the FDR. It now reads: "kept the false discovery rate averaged over breeding cycles at or near the nominal level, although under shift the cross-conformal rule did not robustly meet the unit-level part of our validity criterion".

**Still in place from pass 1:**
- Declarative title.
- The abstract says the amendment hypothesis was rejected and the pre-registered split "did not control the FDR (0.215; 0.203–0.227)".
- Table 2 marks LGO-CS α 0.2 "no (borderline)".
- Results: "rejected in both parts at α = 0.2".
- The RM-CS excess at α 0.05, "0.074 (0.066–0.083)", matches pooled_E1E2_allgroupings.csv (0.0742 [0.0662, 0.0828]).

**Still missing.** The review asked that pooled FDR ≤ α be described "throughout" as one of three parts, not as control. Two places still equate the pooled part with control:
1. Figure 2 caption (Manuscript.md line 333 / 05_figure_captions.md): "a rule controls the FDR where its points lie on or below the line". This contradicts the Methods definition of control (line 101: three parts). It would let a reader conclude that LGO-CS "controls" the FDR at α = 0.2 in Figure 2B. Reword, for example: "points on or below the line have a pooled FDR ≤ α, one of the three parts of the validity criterion".
2. Introduction, last paragraph (line 37): "a rule added by a pre-release amendment controlled the average error but not robustly the error of individual dataset and trait combinations". Reword to "kept the pooled FDR below α but did not robustly meet the unit-level part of the criterion".

These are wording-only fixes; no new analysis is needed.

### R00-10 (MODERATE): partial
**Fixed since pass 1:**
- Deviation 5 now reads "because the run was interrupted".
- The access-log run label now reads "E5 re-run after h2-tag bug fix (Deviation 3, Supplementary Methods S2)".
- The leakage-audit table uses "wheat". "wheatG" survives only where the code is defined (line 8, inside the verbatim lock).
- The "Exploratory vN —" labels are gone from runs v2–v4.
- Deviation 9 is written without workflow language.

**Still missing:**
1. Supplementary Results S1, run v5 (line 259): "k = 10 (all dev datasets)" and "(as in v2-v4)" are still there. Pass 1 listed both.
2. Run v1 (line 182): "Exploratory (pre-registration design check) — development pool only, never locked lines/datasets." This is the same raw run-label form that the addendum says was removed.
3. Supplementary Methods S1, "Other leakage channels" (lines 30 and 32): "tests/ check no overlap" and "(src/gscs/bundle.py)". This audit text is not the verbatim lock: the S1 header says only the lock is reproduced verbatim. Pass 1 asked that these be rephrased or identified as repository paths. Neither was done. For example: "unit tests in the code repository check …", "(module src/gscs/bundle.py of the code repository)".

All three are text edits in scripts/build_supplementary.py.

### R00-12 (MODERATE): partial
**Fixed since pass 1:**
- **Conditional FDP for the local designs**, with intervals: Results line 135 and the new S4 column. The values match e3_returned_lists.csv:
  - m = 10, α 0.2: 0.387 (0.329–0.475); file cfdr 0.3872 [0.3294, 0.4754].
  - m = 20: 0.388 (0.327–0.502); file 0.3879 [0.3272, 0.5021].
- **Candidate-line mismatch.** Results and the S4 caption now state it, and Results gives the reason a line-matched comparison would need a re-run: "per-line predictions were not stored". I accept this as the alternative offered in pass 1.
- **Already present:** the granularity bound 1/(m + 1); P(R > 0) of 9% (e3_groups.csv p_nonempty 0.0942); LGO-CS power on the matched evaluations, 0.228 (0.2279).

**Still missing.** Both items are pure re-analyses of existing E3 outputs; no new run is needed.
1. **The new returned-list comparison is not matched, even on evaluations.** The local designs cover 204 (m = 10) and 122 (m = 20) group × trait evaluations. Their returned-list FDR is compared with "0.346 (0.306–0.396) for LGO-CS on all new-group evaluations", which are the 346 evaluations in e3_returned_lists.csv (newgroup,LGO-CS,0.2). e3_groups.csv already holds "LGO-CS on local10 evaluations" and "LGO-CS on local20 evaluations" subsets for power. The pooled returned-list FDR, and P(R > 0), of LGO-CS on those same subsets should be computed with the existing script (scripts/e3_returned_lists.py) and used as the comparator. This is the "unmatched comparison" the issue names, and the matched evaluation sets already exist.
2. **One power comparator serves two different evaluation sets.** Results line 135 gives "mean powers of 0.084 and 0.109, against 0.228 for LGO-CS on the same group × trait evaluations". 0.228 is the m = 10 subset. On the m = 20 subset LGO-CS power is 0.202 (e3_groups.csv, "LGO-CS on local20 evaluations", 0.2022). Report both. Also report LGO-CS P(R > 0) on the same subsets (0.323 and 0.314) next to the local 9% and 15%.

### R00-23 (MINOR): partial
**Fixed since pass 1:**
- The abstract now gives an interval for every rate: 0.510 (0.470–0.553), 0.680 (0.661–0.701), 0.215 (0.203–0.227), 0.120 (0.104–0.135), 0.439 (0.397–0.479), 0.308 (0.246–0.377), 0.188 (0.130–0.257). All match pooled_E1E2_allgroupings.csv.
- Methods (line 101) adds: "where the text quotes an estimate without one … the interval is given in the table or figure cited in the same paragraph".
- Already fixed: Table 4 "[n/a]" for datasets with fewer than 3 units, and no Figure 3 error bars for barley or soybean (checked on the PNG).

**Still missing.** The blanket statement in Methods is not true as written:
1. **No interval exists anywhere for the E3 powers** quoted in Results line 135 ("0.084 and 0.109, against 0.228"). S4 and e3_groups.csv carry no power CI. Methods says "Every pooled estimate has a 95% interval". Add cluster-bootstrap CIs, as already done for the S4 returned-list FDR, or exempt E3 group-level summaries explicitly.
2. **Cited-table rule not followed in two paragraphs:**
   - Results line 119 quotes the per-grouping RM-CS FDRs "0.249 … 0.207 … 0.188". Their intervals are in Supplementary Table S3, but the paragraph cites Table 2, Figure 2B, Figure 4A and S6, not S3.
   - Results line 127 quotes "on the independent locked datasets 0.409 under shift". The interval (0.278–0.609) is in S7, which that paragraph does not cite.
3. **"Bootstrap α-independent rules once" is still not done in Supplementary Tables S2 and S3.** Those two tables also lack the note that S7–S9 carry. For example, S2 truncation, random split: "0.622 (0.576–0.666)" in the α 0.1 block against "0.622 (0.575–0.669)" in the α 0.2 block.
4. **New error introduced by printing α-free rules once in Table 2.** The new-group plug-in row is shown with α "–" and "Meets validity criterion: yes". In pooled_E1E2_allgroupings.csv, plug-in E2 is valid only at α ≥ 0.2:
   - α 0.05: valid False, share of units above α 0.387, pooled FDR 0.094 > α.
   - α 0.1: valid False, share 0.161.
   - α 0.2: valid True, share 0.024.

   The FDR is α-free, but the validity verdict is not. Print the verdict per α, for example "yes at α = 0.2; no at α = 0.1".

### Other problems found in this pass (outside the five issues' fix lists)
- **One quantity, two values.** For the unit-level share of LGO-CS (new group, α 0.2, c from training lines):
  - Results line 121 says "With the pre-registered bootstrap, 4.8% of units" (pooled_E1E2_allgroupings.csv 0.0484 = 6/124).
  - Supplementary Table S8(c), row "LGO-CS, c from training lines | 0.2", prints 0.056, from e7_threshold.csv (0.0565 = 7/124).

  These are the same estimate from different bootstrap streams. Similarly, RM-CS α 0.2 is 0.161 in the pooled file and 0.169 in S8(c). Add a note to S8(c), or use the primary-seed values.
- **Mislabelled rule.** S4, and the Figure 5 caption, label the local-calibration rule "RM-CS" ("calibrate RM-CS on m randomly chosen phenotyped lines"). Local calibration is split conformal selection with calibration lines from the target group, not a relationship-matched split. A single rule label would avoid confusion.
- **Double negative.** Results line 129: "lower than that of size-matched truncation by -0.030". Write "by 0.030".

## Pass 3 (session 8)

**Date:** 2026-12-02. **Tree checked:** working tree at HEAD d956797; the authors' fixes are in commit 13b7e95. The working tree changes only STATE/LOG.md and an E4 log. **Scope:** the items listed under R00-03, R00-10, R00-12, R00-23 and "Other problems found in this pass" in pass 2. R00-02 (E4 not finished) and R00-08/09/27 (human-only) were not assessed. STATE/ and DECISIONS.md were not read.
**Method:**
- manuscript/build/Manuscript.md was checked against manuscript/source/*.md by script. Every source paragraph appears in the build, with placeholders rendered; the only unrendered placeholders are `{{e4.text}}` and `{{e4.cs_shared_sentence}}` (R00-02).
- Table 2 was compared cell by cell with results/release/pooled_E1E2_allgroupings.csv (q = 0.2) by script: FDR, CI, lists returned, returned-list FDR, power and verdict, for 38 rows. All match. The one difference is LGO-CS new group α 0.2, "no (borderline)" against valid = True in the file, which is the documented seed-stability override.
- Every number in Results lines 109–135 and in the abstract was compared with the CSV it comes from: pooled_E1E2_allgroupings.csv, strata_E1E2.csv, e7_matched.csv, e7_threshold.csv, e3_groups.csv, e3_returned_lists.csv and results/dev/pooled_E1E2.csv / pooled_E6.csv. Results lines 143–147 (E5/E8) were not rechecked.
- Figure 5 was checked on the PNG.

Verdicts: R00-03 closed; R00-10 closed; R00-12 partial; R00-23 partial. All five "other problems" are closed.

### R00-03 (MAJOR): closed
- **Figure 2 caption** (Manuscript.md line 333; 05_figure_captions.md): "points on or below it satisfy the first of the three parts of the pre-registered validity criterion (pooled FDR ≤ α; the other two parts … are reported in Table 2)". The text that equated the line with control is gone.
- **Introduction, last paragraph** (line 37): "a rule added by a pre-release amendment kept the pooled error at the target but did not robustly meet the pre-registered limit for individual dataset and trait combinations".
- **Still correct from earlier passes:**
  - Title: "Controlling the average false discovery rate does not make genomic selection lists reliable …". It is no longer a claim of control.
  - Abstract (line 19): RM-CS "did not control the FDR (0.215; 0.203–0.227)". File: 0.2146 [0.2027, 0.2272].
  - Abstract (line 19): LGO-CS "did not robustly meet the pre-registered unit-level limit …, rejecting the amendment hypothesis".
  - Results line 119: α 0.05 excess "0.074 (0.066–0.083)". File: 0.0742 [0.0662, 0.0828].
  - Results line 123: "rejected in both parts at α = 0.2".
  - Conclusion (line 181): "kept the false discovery rate averaged over breeding cycles at or near the nominal level, although … did not robustly meet the unit-level part".
  - Table 2: LGO-CS new group α 0.2 "no (borderline)".
- A grep for "control" finds no other place that equates pooled FDR ≤ α with control. The remaining uses are "average control" (lines 21, 113, 117, 151, 153, 159), statements of what the BH/conformal guarantee is, and the conditional "when the calibration design controls the phenotypic error" (lines 143, 173). None states that LGO-CS controls the FDR.

### R00-10 (MODERATE): closed
All three items left open in pass 2 are fixed in supplementary/Supplementary_Material.md:
1. **Run v5** (line 259): now "k = 10 (all three development datasets)" and "(as in runs v2–v4)". "(as in runs v2–v4)" now refers to the runs headed "Run v2"–"Run v4" in the same section, which is acceptable.
2. **Run v1** (lines 180–182): the raw label "Exploratory (pre-registration design check) — …" is gone. The run is now described in plain words: "Estimates FDR/power of selection rules under random and leave-cluster-out scenarios with GBLUP scores."
3. **Other leakage channels:**
   - Line 30: "unit tests in the repository check that the parts do not overlap".
   - Line 32: "(repository module src/gscs/bundle.py)".
- A grep for "(none yet)", MASTER_PROMPT, novelty, "benchmark scorer", wheatG, session, PREREG, "v2-v4" and "all dev" finds hits only inside the verbatim lock: "(wheatG)" on line 8 and `run_all.py` on line 17.
- **Optional polish, not blocking:** the heading on line 19, "### Leakage audit (generated by scripts/leakage_audit.py)", still gives a bare script path. For consistency with line 32, it could read "(generated by the script scripts/leakage_audit.py of the code repository)".

### R00-12 (MODERATE): partial
**Fixed:**
- **Matched evaluations.** Results line 135 now compares each local design with LGO-CS on the same group × trait evaluations: 204 evaluations in 36 groups for m = 10 and 122 in 31 for m = 20.
  - e3_groups.csv rows "LGO-CS on local10/local20 evaluations": evaluations 204/122, groups 36/31.
  - e3_returned_lists.csv: replicates 9378/5870, identical for the local rows and the matched LGO-CS rows.
- **Power, with cluster-bootstrap CIs.** All four values match e3_returned_lists.csv:
  - m = 10: 0.084 (0.056–0.112). File: 0.0836 [0.0563, 0.1120].
  - LGO-CS on the m = 10 evaluations: 0.228 (0.172–0.280). File: 0.2279 [0.1716, 0.2797].
  - m = 20: 0.109 (0.056–0.164). File: 0.1089 [0.0556, 0.1635].
  - LGO-CS on the m = 20 evaluations: 0.202 (0.121–0.288). File: 0.2022 [0.1206, 0.2880].
- **Returned-list FDR, matched.**
  - m = 10: 0.387 (0.329–0.475) against 0.357 (0.302–0.430). File: 0.3872 [0.3294, 0.4754] against 0.3572 [0.3015, 0.4301].
  - m = 20: 0.388 (0.327–0.502) against 0.372 (0.292–0.475). File: 0.3879 [0.3272, 0.5021] against 0.3723 [0.2921, 0.4752].
- **Other values in the same paragraph:**
  - "0% … 2%" of evaluations above α. File share_eval_fdr_above_alpha: 0 and 0.0164.
  - Granularity bound 1/(m + 1) is stated.
  - Candidate-line mismatch is stated with its reason.
- **Label.**
  - Results line 135, the Figure 5 caption (line 339) and S4 (lines 437–440, "Split CS calibrated on the m target-group lines") no longer call local calibration RM-CS.
  - The Figure 5 PNG axis labels read "Local m = 10" and "Local m = 20".

**Still missing** (pass 2, R00-12 item 2, second half): P(R > 0) is still not reported for local m = 20, and is not reported for LGO-CS on the matched evaluations.
- The text gives only "lists were returned in only 9% of partitions at α = 0.2" (m = 10; e3_groups.csv p_nonempty 0.0942).
- Missing values from e3_groups.csv: local m = 20, 0.1451; LGO-CS on the local10 evaluations, 0.3232; LGO-CS on the local20 evaluations, 0.3140.
- The review asked for P(R > 0) for the local designs. Without the matched LGO-CS value, "much of this control is again obtained by abstaining" has no comparator.
- **Exact fix** (Results line 135, 03_results.md): replace "and lists were returned in only 9% of partitions at α = 0.2" with "and at α = 0.2 lists were returned in 9% of partitions with m = 10 and 15% with m = 20, against 32% and 31% for LGO-CS on the same evaluations". This is text only. The numbers are already in results/release/e3_groups.csv (p_nonempty).

### R00-23 (MINOR): partial
**Fixed:**
1. **E3 powers have intervals** (Results line 135; see R00-12).
2. **Paragraph citations.**
   - Line 119 now reads "(0.188; intervals in Supplementary Table S3)". S3 rows: rice RM-CS 0.249 (0.217–0.280), clusters 0.207 (0.194–0.222), pine 0.188 (0.169–0.209).
   - Line 127 now reads "0.409 (dataset-level interval 0.278–0.609; Supplementary Table S7)". strata_E1E2.csv E2 LGO-CS independent: cfdr 0.409, cfdr_lo2 0.278, cfdr_hi2 0.609.
3. **S2 and S3 captions** (lines 321 and 366) now say that truncation and plug-in are "bootstrapped separately for each α, so their intervals may differ slightly between rows (Table 2 reports one interval)".
4. **Table 2 verdicts for the α-free rules are now given per α**, and all match pooled_E1E2_allgroupings.csv `valid`:
   - Plug-in, new group: "no" at α 0.1 (share 0.161) and "yes" at α 0.2 (share 0.024).
   - Plug-in, random split: "no" at both α.
   - Truncation: "no" throughout.
   - The estimates are identical in both α blocks.
   - The caption says the verdict "is judged against each α".
- **Spot checks of other numbers quoted in the text, all matching:**
  - Line 111: 0.363/0.294 and power 0.177/0.049 (S8(a) with CIs); 0.654–0.680.
  - Line 119:
    - Development values 0.253/0.191/0.152 and 0.119/0.125/0.106: results/dev/pooled_E6.csv for k = 5 and 20; results/dev/pooled_E1E2.csv km10 for k = 10; CIs in Figure 4A.
    - Weighted rules 0.185/0.206: Table 2.
  - Line 121:
    - 0.099–0.137, 0.094 (0.039–0.126) and RM-CS 0.194 (0.166–0.229): strata_E1E2.csv lo2/hi2.
    - 0.115/0.206: e7_threshold.csv `_cN` rows.
  - Line 129: −0.030 (−0.061 to −0.010) and −0.015 (−0.041 to 0.023): e7_matched.csv d_cfdp_lo2/hi2. 0.188 vs 0.189: cfdp_rule/cfdp_trunc.

**Still missing.** The blanket statement in Methods (Manuscript.md line 101) is still not true as written: "Every pooled estimate has a 95% interval; where the text quotes an estimate without one, … the interval is given in the table or figure cited in the same paragraph".
- **Pooled estimates printed without any interval:**
  - "FDR of returned lists": Table 4, and Supplementary Tables S2, S3, S8(a) and S9.
  - "Power": Table 4 and S8(c).
  - "Mean power": S4, every row.
- **Discussion paragraphs that quote estimates without an interval and cite no table or figure:**
  - Line 151: 0.510, 0.680, 0.308, 0.439.
  - Line 155: 0.120 / 29%.
  - Line 161: 0.253 to 0.152.
- **Exact fix (text only, 02_methods.md):** replace the last sentence of the statistical-analysis paragraph with: "Every estimate quoted in the Results has a 95% interval, given in the text or in the table or figure cited in the same paragraph (Tables 2–4, Supplementary Tables S2–S10); the Discussion repeats estimates from the Results without intervals. Columns without intervals in the tables (the FDR of returned lists and power by dataset in Table 4 and in Supplementary Tables S2–S4, S8 and S9) are descriptive." The alternative is to add CIs to those columns. The CSVs already hold them for Table 4/S7 (strata_E1E2.csv cfdr_lo/hi, power_lo/hi) and for the pooled S8(a) rows (pooled_E1E2_allgroupings.csv cfdr_lo/hi).

### Other problems from pass 2: all closed
- **One quantity, two values.**
  - The S8 caption (line 689) now reads: "the rows with c from the training lines repeat the main analysis with an independent bootstrap of the unit intervals, so their share of units above α can differ by one unit from Table 2 (for LGO-CS at α = 0.2, 7 instead of 6 of 124 units …)".
  - The same note covers RM-CS α 0.2: 0.169 (21/124) in e7_threshold.csv against 0.161 (20/124) in the pooled file.
- **Mislabelled local-calibration rule:** closed (see R00-12).
- **Double negative.** Line 129 now reads "the difference in the error of returned lists, LGO-CS minus size-matched truncation, was -0.030".
- **S10 caption** (line 833) now limits S8(a) to "the conformal designs (LGO-CS, RM-CS, shared calibration), the Bayesian FDR rule and the one-sided interval". S8(a) rows confirm this. The remaining rules are referred to Table 2 and S3.
- **Table 2 plug-in verdict:** closed (see R00-23, item 4).

### New observations in this pass (non-blocking)
- results/release/e3_groups.csv and e3_returned_lists.csv still label local calibration as rule "RM-CS" and "local10 RM-CS"/"local20 RM-CS". If these files are released as data, relabel the rule, for example "local split CS".
- Results line 119: "relatedness weights reduced it without removing it (0.185 and 0.206)". The weighted CS pooled FDR (0.185) is below α = 0.2; only its unit-level part fails (share 0.089). Suggested wording: "reduced it (0.185 and 0.206) without meeting the criterion".
- Figure 5 boxes for LGO-CS, RM-CS, shared calibration and Bayesian use all 346 evaluations, while the local designs use 204/122. The caption does not claim a matched comparison, and Results supplies the matched values, so no change is required. Optionally say in the caption that the local boxes cover fewer evaluations.

## Pass 4 (session 9)

**Date:** 2026-12-03. **Tree checked:** working tree at HEAD 742fec2 (the only uncommitted change is an E4 log). **Scope:** R00-12 and R00-23 only, after Addendum 3 in REVIEW/response_R00.md. R00-02 (E4 pending) was not assessed. STATE/ and DECISIONS.md were not read.
**Method:**
- scripts/manuscript_numbers.py was re-run into a scratch directory, and manuscript/source/*.md was rendered from it. Every rendered file is identical to manuscript/build/ (00–09). The regenerated numbers differ from results/manuscript_numbers.json only in the `cand.*` and `units.E2.*` keys, which need the raw data and are not used in the passages checked here.
- The values quoted below were compared with results/release/e3_groups.csv, e3_returned_lists.csv and pooled_E1E2_allgroupings.csv, with tables/release/Table2_main.md, Table3_paired.md and Table4_by_dataset.md, and with Supplementary Tables S4, S5 and S8.

Verdicts: R00-12 closed; R00-23 partial.

### R00-12 (MODERATE): closed (fix commit a447c24)
The one item left open in pass 3 (P(R > 0) for local m = 20 and for LGO-CS on the matched evaluations) is fixed, with the wording pass 3 prescribed.
- **03_results.md line 33** (Manuscript.md line 135) now reads: "at α = 0.2 lists were returned in 9% of partitions with m = 10 and 15% with m = 20, against 32% and 31% for LGO-CS on the same evaluations".
  - Placeholders: `e3g.local10.local10_RM-CS.a0.2.p_nonempty`, `e3g.local20.local20_RM-CS.a0.2.p_nonempty`, `e3g.local10.LGO-CS_on_local10_evaluations.a0.2.p_nonempty`, `e3g.local20.LGO-CS_on_local20_evaluations.a0.2.p_nonempty`.
  - e3_groups.csv, scope "matched evaluations", α 0.2, p_nonempty: local10 RM-CS 0.0942, local20 RM-CS 0.1451, LGO-CS on local10 evaluations 0.3232, LGO-CS on local20 evaluations 0.3140. All four match.
- **Still correct from earlier passes** (re-checked in the rendered text):
  - Granularity bound 1/(m + 1).
  - Matched evaluations: 204 in 36 groups and 122 in 31 groups.
  - Power at α 0.2: 0.084 (0.056–0.112) against 0.228 (0.172–0.280) for m = 10, and 0.109 (0.056–0.164) against 0.202 (0.121–0.288) for m = 20. e3_returned_lists.csv: 0.0836 [0.0563, 0.1120], 0.2279 [0.1716, 0.2797], 0.1089 [0.0556, 0.1635] and 0.2022 [0.1206, 0.2880].
  - Returned-list FDR: 0.387 (0.329–0.475) against 0.357 (0.302–0.430), and 0.388 (0.327–0.502) against 0.372 (0.292–0.475). File: 0.3872 [0.3294, 0.4754], 0.3572 [0.3015, 0.4301], 0.3879 [0.3272, 0.5021] and 0.3723 [0.2921, 0.4752].
  - The candidate-line mismatch is stated, with the reason that a line-matched comparison needs a re-run.
  - Hybrid designs are left as an open problem (04_discussion.md line 17).
  - The abstract no longer makes a local-calibration claim.
- **Note, not blocking.** p_nonempty is the mean over evaluations of the share of non-empty partitions. The ratio of pooled replicates (e3_returned_lists.csv nonempty_replicates / replicates) gives slightly different values: 901/9378 = 9.6%, 861/5870 = 14.7%, 3130/9378 = 33.4% and 1885/5870 = 32.1%. The text uses the evaluation-averaged definition, consistently with the mean power in the same paragraph. No change is required.

### R00-23 (MINOR): partial
**Fixed:** The Methods sentence is now the wording prescribed in pass 3, verbatim. It appears at 02_methods.md line 63 (Manuscript.md line 101): "Every estimate quoted in the Results has a 95% interval, given in the text or in the table or figure cited in the same paragraph (Tables 2–4, Supplementary Tables S2–S10); the Discussion repeats estimates from the Results without intervals. Columns without intervals in the tables (the FDR of returned lists and power by dataset in Table 4 and in Supplementary Tables S2–S4, S8 and S9) are descriptive."
- The Discussion numbers were checked against the Results: 0.510, 0.680, 0.308, 0.439, 0.120/29%, 0.188/5%, 0.253/0.152, 20%, 0.199–0.228 and 0.439 all appear in the Results. The single exception is "0.167" (04_discussion.md line 21; one-sided interval, returned lists). It is in Table 2 (cfdr 0.1672 [0.1082, 0.2396]), which that sentence cites, so it is acceptable.
- Everything already fixed in passes 2 and 3 is unchanged:
  - Table 2 prints α-free rules with one interval, and its verdicts are given per α.
  - Table 4 prints "[n/a]" for datasets with fewer than 3 units.
  - The S2 and S3 captions are in place.
  - The E3 powers have intervals.

**Still missing.** The Methods sentence is still not true as written for the following Results estimates. Pass 3's list of interval-free columns overlooked them, and some were added by the R00-12 fix.
1. **Share of partitions in which a list was returned** (an estimate of P(R > 0)), with no interval:
   - Results line 25 (Manuscript.md line 127) gives "29% of partitions", "25%", "37%" and "5%". They are cited to Table 2, whose "Lists returned" column has no interval. pooled_E1E2_allgroupings.csv has prop_empty but no CI for it. The Methods list of descriptive columns does not include "Lists returned".
   - Results line 33 (Manuscript.md line 135) gives "9% … 15% … 32% and 31%". These appear in no table: S4 has no P(R > 0) column and no matched LGO-CS rows. The paragraph cites no table. e3_groups.csv has no CI for p_nonempty.
2. **Interval exists, but not in the table or figure cited in the paragraph:**
   - Results line 21 (Manuscript.md line 123): Bayesian FDR power "0.036". The paragraph cites Table 3, which gives only paired differences. The interval 0.036 (0.025–0.050) is in Table 2 and S8(a); pooled file 0.0364 [0.0246, 0.0498].
   - Results line 27 (Manuscript.md line 129): "0.188 against 0.189 for returned lists". The paragraph cites only Figures 7A/7B, which have no error bars. The interval of the difference, -0.001 (-0.003–0.000), is in Supplementary Table S8(b), row "new genetic group | Bayesian FDR | 0.2".

**Exact remaining fix (text only; no new analysis):**
- (a) **02_methods.md line 63.** After "… are descriptive." add: "Shares of units, groups, evaluations or partitions, including the share of partitions in which a list was returned (Table 2, Supplementary Tables S4 and S8, and the E3 comparison in the Results), are reported without intervals." This also covers the unit, group and evaluation shares in Results lines 13, 19, 31 and 33.
  - Alternative: compute intervals for prop_empty and p_nonempty. The cluster-bootstrap code for e3_returned_lists.csv and the unit bootstrap for pooled_E1E2_allgroupings.csv can produce them.
- (b) **03_results.md line 21.** Change "(0.036; Hodges–Lehmann …; Table 3)" so that the paragraph also cites Table 2, for example "(0.036, 0.025–0.050; …)" or "…; Tables 2 and 3)".
- (c) **03_results.md line 27.** Add "Supplementary Table S8(b)" to the citation "(Figures 7A and 7B)".

## Verifier pass 5 (R00-23)

**Date:** 2026-12-03. **Tree checked:** working tree at HEAD c4b8e54 (uncommitted: two E4 logs only). The authors' pass-4 fixes are in commit a80dc28. **Scope:** R00-23 only, after Addendum 4 in REVIEW/response_R00.md. `{{e4.*}}` placeholders (R00-02) ignored. STATE/ and DECISIONS.md not read.
**Method:**
- manuscript/source/*.md was rendered into a scratch directory from results/manuscript_numbers.json, using the same substitution as scripts/render_manuscript.py.
  - manuscript/build/02_methods.md and 03_results.md are **stale**: they predate a80dc28 and lack the pass-4 edits. All other build files are identical to the fresh render. Re-run `python scripts/render_manuscript.py` before the next build. This is not an R00-23 defect.
- Rendered values were compared with tables/release/Table2_main.md and Table4_by_dataset.md, and with supplementary/Supplementary_Material.md (S3, S7, S8(a–c), S9). That file was rebuilt at the same time as manuscript_numbers.json.

**Verdict: partial.** The main text is clean, and all three pass-4 items are fixed. Several supplementary tables still give different unit-bootstrap intervals for the same estimate, and only some of these differences are disclosed. This is the same pattern as the first evidence bullet of R00-23.

### Confirmed fixed
1. **Pass-4 item (a), shares without intervals.** manuscript/source/02_methods.md line 63, last sentence: "Shares of units, groups, evaluations or partitions, including the share of partitions in which a list was returned (Table 2, Supplementary Tables S4 and S8, and the E3 comparison in the Results), are reported without intervals." This is the wording pass 4 prescribed, verbatim.
2. **Pass-4 item (b), Bayesian FDR power under shift.** 03_results.md line 21 renders "(0.036, 0.025–0.050; Hodges–Lehmann … Table 3)".
   - This matches Table 2 line 39 (0.036 [0.025, 0.050]) and S8(a) line 719 (0.036 (0.025–0.050)).
3. **Pass-4 item (c), size-matched truncation comparison.**
   - 03_results.md line 27 now ends "(Figures 7A and 7B; Supplementary Table S8(b))".
   - S8(b) contains every interval for that paragraph. Line 757 has "new genetic group | Bayesian FDR | 0.2 | 60 | 0.188 | 0.189 | -0.001 (-0.003–0.000)". Line 747 has LGO-CS under shift at -0.030 (-0.061–-0.010) and line 749 has LGO-CS under random splits at -0.015 (-0.041–0.023). These agree with the rendered text ("-0.030 … -0.061 to -0.010", "-0.015 … -0.041 to 0.023").
4. **Degenerate single-unit intervals.**
   - tables/release/Table4_by_dataset.md prints "[n/a]" for every dataset with fewer than 3 units (barley, soybean, pig, oyster), and its caption states the rule.
   - The Figure 3 caption (05_figure_captions.md line 7) and scripts/make_figures.py line 101 apply the same rule to the error bars.
5. **Plug-in FDR under new-group shift.** 03_results.md line 7 renders "0.094 (0.081–0.109) in E2", which matches Table 2 lines 31 and 41.
   - The plug-in power "0.133" in the same paragraph has its interval in Table 2 (cited), as the Methods rule allows.
6. **Main-text consistency.** Table 2 prints each α-free rule with one interval in both α blocks (caption says "one bootstrap").
   - The abstract intervals (0.680 (0.661–0.701), 0.120 (0.104–0.135), 0.439 (0.397–0.479), 0.308 (0.246–0.377), 0.188 (0.130–0.257)) and every interval in 03_results.md that I checked match Table 2 or the table cited in the same paragraph.
   - The Discussion repeats estimates without intervals, as the Methods state.

### Still open: one estimate, several unit-level intervals in the Supplement
The main text and Table 2 agree. The Supplement, however, re-bootstraps the same unit-level estimates for **α-controlled rules too**, and its captions disclose only the α-free rules (S7, S9) or only the top-20% truncation row (S8(a)). Examples (unit bootstrap, same units, same estimate):

| Estimate | Table 2 | S7 (seven plant, unit CI) | S8(a) | S8(c) training-c row |
|---|---|---|---|---|
| LGO-CS, new group, α 0.2, FDR 0.120 | [0.104, 0.135] (line 33) | 0.105–0.134 (line 659) | 0.105–0.135 (line 711) | 0.105–0.135 (disclosed) |
| LGO-CS, new group, α 0.2, power 0.312 | [0.274, 0.353] | n/a (dataset-level only) | 0.272–0.352 (line 711) | – |
| Bayesian FDR, random, α 0.2, FDR 0.087 | [0.063, 0.114] (line 19) | 0.063–0.115 | 0.063–0.113 (line 735) | – |
| Bayesian FDR, random, α 0.2, power 0.142 | [0.094, 0.196] | – | 0.094–0.194 (line 735) | – |
| LGO-CS, random, α 0.1, FDR 0.047 | [0.026, 0.071] | 0.027–0.072 | 0.025–0.071 | 0.025–0.071 (disclosed) |

- **Nine-dataset estimates.** The same happens between S7 "all nine datasets" and S9. For example, LGO-CS under random splits at α 0.1 is 0.045 (0.025–0.070) at S7 line 614 and 0.045 (0.024–0.069) at S9 line 793.
- **What the captions say:**
  - S7 caption (line 610) and S9 caption (line 788) disclose re-bootstrapping only for "Rules without α (truncation, plug-in)".
  - The S8(a) caption (line 689) says that only "the top-20% truncation row repeats the estimate of Table 2". That is wrong: the α = 0.1 and 0.2 rows for LGO-CS, RM-CS, shared calibration, Bayesian FDR and the Gaussian interval also repeat Table 2 estimates, with different intervals.
  - The S8(c) training-c rows are disclosed correctly.
- **Size of the problem.** Every difference is in the third decimal and no verdict depends on it. Still, requirement (1) ("the same estimate carries the same CI everywhere") is not met, and two captions misdescribe what was re-drawn.

### Smallest concrete fix (either option closes R00-23)
- **Preferred (data reuse; no new analysis).** In scripts/build_supplementary.py, rows that repeat an estimate should print the stored interval of that estimate, not a fresh draw:
  - S7 "seven plant datasets" unit CIs (built from strata_E1E2.csv, line 251): join fdr_lo/fdr_hi from results/release/pooled_E1E2_allgroupings.csv, the source of Table 2.
  - S8(a) rows at α ∈ {0.1, 0.2} and the top-20% truncation row (e7_frontier.csv, line 264): fdr_lo/hi and power_lo/hi from the same file.
  - S7 "all nine datasets" rows: take the S9 source (pooled_E1E2_allgroupings_with_external.csv), so that S7 and S9 agree.
  - Then drop the "can differ in the third decimal" notes in S3, S7, S8(a) and S9 where they no longer apply. S3 (by grouping) and S2 (q = 0.1) have no Table 2 counterpart; their own note on α-free rules may stay.
- **Minimal (caption only).** Make the three captions true. Two caveats: this keeps several intervals per estimate, which matches the letter of the reviewer's complaint only through disclosure; and pass 2 and pass 3 accepted this kind of disclosure for α-free rules.
  - S7 (line 261 of build_supplementary.py) and S9 (line 290): replace "Rules without α (truncation, plug-in) are bootstrapped separately within each α block, so their intervals can differ from Table 2 and between blocks in the third decimal" with: "Unit intervals in this table come from a separate bootstrap draw for every rule (and, for rules without α, for each α block), so they can differ from Table 2 [S9: and from Supplementary Table S7] in the third decimal; the point estimates are identical."
  - S8(a) (line 283): replace "the top-20% truncation row repeats the estimate of Table 2, but its interval comes from a separate bootstrap draw" with "rows that repeat an estimate of Table 2 (the top-20% truncation row and every rule at α = 0.1 and 0.2) have intervals from a separate bootstrap draw".
- **After either fix:** rebuild the Supplement, and re-render manuscript/build (stale for 02 and 03).

## Verifier pass 6 (R00-23)

**Date:** 2026-12-03. **Tree checked:** HEAD bfbeea3 (authors' Addendum 5). Uncommitted: E4 run files only. **Scope:** R00-23 only. `{{e4.*}}` ignored. STATE/ and DECISIONS.md not read.
**Method:**
- manuscript/source/*.md was rendered into a scratch directory from results/manuscript_numbers.json. All nine files are identical to manuscript/build/, so the build is no longer stale. The only unknown keys are `e4.text` and `e4.cs_shared_sentence`.
- results/manuscript_numbers.json changed in bfbeea3 only in formatting: no key added, removed or changed.
- A parser read every table row that carries an interval in tables/release/Table2–4 and in supplementary/Supplementary_Material.md: 1,187 estimate–interval records. It keyed each record by scenario, data stratum, rule, α (pooled for α-free rules), units, metric and interval type (unit or dataset-level), and listed every key with more than one distinct interval.
  - False positives were discarded after inspection: different score models in S1, different settings in S5, and the "c from all non-candidate lines" rows in S8(c).
- Every "estimate (lo–hi)" in the rendered abstract, Results and figure captions was looked up in the tables.

**Verdict: partial.** Addendum 5 fixed everything pass 5 listed. One family of duplicates is left, in Supplementary Table S7, and that table's caption now claims the opposite.

### Confirmed fixed
- **Supplementary Table S8(a).** Every α-controlled row and the top-20% truncation row now print the Table 2 interval.
  - Line 711: LGO-CS, new group, α 0.2, FDR 0.120 (0.104–0.135). Table 2 line 33: [0.104, 0.135].
  - Line 699: truncation 0.680 (0.661–0.701) and power 0.326 (0.303–0.348), as in Table 2.
  - Caption (line 689) is accurate.
- **Supplementary Table S7, seven-plant and all-nine rows, unit CI column.** These equal Table 2 and Supplementary Table S9.
  - Line 639/643: truncation 0.510 (0.470–0.553) in both α blocks.
  - Line 679/683: 0.680 (0.661–0.701).
  - Line 638/642 (all nine): 0.513 (0.470–0.552), the same as S9.
- **Supplementary Tables S2, S3, S6 and S9.** Truncation and plug-in carry one interval in every α block; the parser found no conflict in these tables. Example: S2 plug-in, lines 332 and 341, 0.228 (0.176–0.279).
- **Main text.** Every interval quoted in the abstract, Results and captions matches its table. Where an estimate (the matched E3 comparison) has its interval only in the text, it has one interval and appears in no table with another.
- **Earlier items still hold:**
  - Table 4 prints "[n/a]" for datasets with fewer than 3 units, and Figure 3 drops bars for them.
  - Plug-in E2 FDR is 0.094 (0.081–0.109).
  - Methods line 63 states which shares and columns are reported without intervals.
  - Results line 21 gives the Bayesian FDR power interval (0.025–0.050).
  - Results line 27 cites S8(b), which holds -0.001 (-0.003–0.000), -0.030 (-0.061–-0.010) and -0.015 (-0.041–0.023).

### Still open: truncation in Supplementary Table S7
The S7 caption (line 610) now says "rules without α (truncation, plug-in) carry one interval for all α". That is true only for the unit CI of the seven-plant and all-nine rows. In the α = 0.1 and α = 0.2 blocks, the same truncation estimate still has different intervals:
- **Unit CI, the two development-data and independent-data strata:**
  - "locked lines of wheat, rice, pine": random split 0.516 (0.468–0.566) at line 640 against (0.472–0.563) at line 644; new group 0.679 (0.657–0.702) at line 680 against (0.657–0.700) at line 684.
  - "barley, bean, lentil, soybean": 0.482 (0.413–0.551) at line 641 against (0.415–0.550) at line 645; 0.689 (0.642–0.726) at line 681 against (0.644–0.725) at line 685.
- **Dataset-level CIs (FDR, FDR of returned lists, power), all four strata:**
  - Seven plant, random split: FDR 0.510 (0.397–0.587) at line 639 against (0.399–0.584) at line 643.
  - Seven plant, new group: power 0.326 (0.259–0.435) at line 679 against (0.258–0.432) at line 683.
- **Cause.** scripts/build_supplementary.py lines 275–283 copy canonical intervals only into `fdr_lo/fdr_hi` of the "plant" and "all" strata. `unify_alpha_free` is not applied to strata_E1E2.csv, and CI_COLS (line 66) has no `*_lo2/*_hi2` columns.
- **Effect.** No text cites these rows and every difference is ≤ 0.005, but requirement (1) fails and the caption is incorrect.

**Smallest fix (code only; no new analysis):**
1. In scripts/build_supplementary.py, add the two-stage columns to CI_COLS: `"fdr_lo2", "fdr_hi2", "power_lo2", "power_hi2", "cfdr_lo2", "cfdr_hi2"`.
2. Add `"stratum"` to the keys tuple in `unify_alpha_free` (line 71).
3. Call `st = unify_alpha_free(st)` right after line 276, before the canonical-interval loop.
4. Rebuild the Supplement.

The caption then becomes true as written. Alternative (caption only): "…rules without α carry one unit interval for all α in the seven-plant and all-nine rows; their other intervals are drawn separately in each α block and can differ in the third decimal." This keeps duplicates, so it is weaker than the code fix.

### S8(c): acceptable as disclosed (not blocking)
The "c from training lines" rows of S8(c) re-draw the main analysis. Examples:
- LGO-CS, new group, α 0.2: 0.120 (0.105–0.135) at line 770, against Table 2 [0.104, 0.135].
- RM-CS, random split, α 0.2: 0.117 (0.096–0.142) at line 782, against [0.094, 0.143].

I accept this re-draw for three reasons:
- The caption (line 689) says so explicitly, and states its consequence (7 instead of 6 of 124 units) with a pointer to the seed-stability analysis.
- The rows serve a paired sensitivity comparison: both threshold definitions go through the same bootstrap, so the "share of units with CI > α" and verdict columns compare like with like.
- Copying Table 2 intervals into these rows while keeping the paired share column would mix two bootstrap draws within one row.

Optional, not required: add the reason to the caption, for example "…with an independent bootstrap, drawn jointly with the rows for c from all non-candidate lines so that the two definitions are compared on the same resamples…".

**R00-23 stays "partial" in REVIEW/issues.csv.** Close it once the S7 fix above is applied and S7 shows identical truncation intervals at lines 640/644, 641/645, 680/684, 681/685 and in the dataset-level columns.

## Verifier pass 7 (R00-23)

**Date:** 2026-12-03. **Tree checked:** HEAD bb42648. Uncommitted: E4 run files only. **Scope:** R00-23 only. `{{e4.*}}` ignored. STATE/ and DECISIONS.md not read.

**What changed since pass 6 (bfbeea3..bb42648):**
- scripts/build_supplementary.py: the pass-6 fix, applied as prescribed.
- supplementary/Supplementary_Material.md: rebuilt.
- REVIEW/response_R00.md and STATE/LOG.md: notes only.
- manuscript/source, manuscript/build, tables/release and results/release are unchanged. The pass-6 checks of the main text, Table 2 and Table 4 therefore still apply: the build is identical to a fresh render, and every interval quoted in the text matches its table.

**Method:** I re-ran the pass-6 duplicate-interval scan over tables/release/Table2–4 and the whole Supplement. It read 1,187 estimate–interval records, keyed by scenario, data stratum, rule, α (pooled for α-free rules), units, metric and interval type. It found 20 keys with more than one interval, down from 47 in pass 6. On inspection:
- **13 are false positives** that the key cannot separate: different score models in S1 (lines 301/305) and different heritability or architecture settings in S5.
- **7 are the "c from training lines" rows of S8(c)** (lines 769–782, e.g. line 770, LGO-CS, new group, α 0.2: 0.120 (0.105–0.135) against Table 2 [0.104, 0.135]).
  - Pass 6 judged these acceptable. Their caption (line 689) now also states the reason: "both threshold definitions are resampled in the same draw, so each row compares like with like".
- **No other duplicates remain.** In S7, the truncation rows of the α = 0.1 and α = 0.2 blocks are now identical in every stratum and every interval column:
  - Unit CI, dataset-level FDR CI, dataset-level CI for the FDR of returned lists, and dataset-level power CI.
  - Random split: lines 638–641 against 642–645, e.g. locked lines of wheat, rice and pine 0.516 (0.472–0.563) | (0.373–0.601).
  - New group: lines 678–681 against 682–685, e.g. 0.689 (0.644–0.725) | (0.618–0.750).
  - The S7 caption (line 610), "rules without α (truncation, plug-in) carry one interval for all α", is now true.

**Verdict: closed.**
1. **One interval per estimate.** Every estimate has one interval of each type, the same wherever it appears. The single exception is the disclosed, justified paired re-draw in S8(c).
2. **Single-unit intervals.** Table 4 prints "[n/a]" for datasets with fewer than 3 units, and Figure 3 drops their bars.
3. **Plug-in E2 FDR** has an interval: 0.094 (0.081–0.109).
4. **Session-9 items:** all in place. Methods line 63 names the shares reported without intervals; Results line 21 gives the Bayesian FDR power interval; Results line 27 cites S8(b), which holds the intervals.

R00-23 is set to "closed" in REVIEW/issues.csv.

## R00-02 verification (session 13)

**Date:** 2026-12-03. **Tree checked:** HEAD 4f370a1 (working tree clean before this entry). **Scope:** R00-02 only. Independent check; no manuscript, script or result file edited.

**Verdict: partial.** The FATAL substance is resolved: E4 is complete, LGO-CS was run with all three score models, every reported number matches the pooled CSV, and the R = 20 deviation, the post hoc LGO-CS rows and the hyperparameter sharing are disclosed. Four small text fixes remain (below). None needs a new run. Close the issue once they are applied.

### 1. E4 completeness: verified
- DONE markers: 18 of 18. results/runs/E4/71ea3619bf/dev/wheatG/{EW,GH,GPE,GY,HAG,HD}__none, f2ea259ced/dev/rice/{Culm_habit,FT_ratio_of_Arkansas_Aberdeen,Flag_leaf_length,Flag_leaf_width,Flowering_time_at_Aberdeen,Flowering_time_at_Arkansas}__none and 5ed034337c/dev/pine/{BA,BD,BLC,CWAC,CWAL,HTLC}__none.
- Every metrics.csv.gz holds GBLUP, RKHS and LightGBM with all 8 rules.
- results/dev/pooled_E4.csv: units = 18 in every one of 396 rows (min = max = 18 for each design × model × rule).
  - LGO-CS rows exist for GBLUP, RKHS and LightGBM in both designs.
  - New-group design: CS-shared, LGO-CS, RM-CS, plug-in and truncation for all models; CS-z, Bayesian FDR and interval for GBLUP only.
  - Random design: the same without CS-shared.
- Reproducibility: recomputing the unit means and then the pooled means from the 18 metrics files reproduces the pooled FDR and power to 4 decimals (e.g. new group, RKHS, CS-shared: 0.1894 / 0.2615).
- Amendment 2 says "pre-existing rules reproduce exactly". I spot-checked this against the deleted 11-unit outputs (git show abcd308~1) for pine/BA, pine/BD and wheatG/GY. All non-LGO rows were identical: 6,480, 6,300 and 6,300 rows, with max |ΔFDP| = 0, max |Δpower| = 0 and 0 nsel differences.
- Replicates: the random design has 20 partitions in every unit. The new-group design has fewer, because infeasible partitions were skipped as in E2: 323 of 360 in total, mean 17.9 per unit, range 15–20. Examples: rice Flag_leaf_length 15; wheatG EW, GPE, HAG and HD 16 each; rice FT_ratio 16. See fix (b).

### 2. Numbers: 0 mismatches
I checked every value in the Results "Score model" paragraph (manuscript/build/03_results.md line 37; source keys at manuscript/source/03_results.md line 37) against pooled_E4.csv at α = 0.2, q = 0.2. All of them match after rounding:
- **Random design, RM-CS:** GBLUP 0.098 (0.066–0.129), RKHS 0.093 (0.069–0.121), LightGBM 0.115 (0.089–0.143). All valid = True.
- **Random design, LGO-CS:** valid = True for all three models. "Met the criterion with every model" is correct.
- **Random design, plug-in:** share of units above α 0.500, 0.444 and 0.722, i.e. 9, 8 and 13 of 18 units. Valid = False for all three. Correct.
- **New group, RM-CS:**
  - GBLUP 0.207 (0.172–0.246)
  - LightGBM 0.174 (0.149–0.197)
  - RKHS 0.386 (0.323–0.455), with share 0.5, i.e. 9 of 18 units. Correct.
- **New group, CS-shared:**
  - GBLUP 0.091 (0.069–0.115), valid True
  - LightGBM 0.072 (0.047–0.099), valid True
  - RKHS 0.189 (0.127–0.257), share 0.167, i.e. 3 units, valid False
  - "met the criterion with GBLUP and LightGBM but not with RKHS" is correct. RKHS fails on the unit-level part of the criterion; its point estimate is below α.
- **New group, LGO-CS:**
  - FDR: 0.109 (0.080–0.141), 0.111 (0.080–0.143) and 0.082 (0.053–0.111). All valid = True, with 0 units above α.
  - Power: 0.185 (0.135–0.232), 0.182 (0.143–0.223) and 0.132 (0.078–0.194).
  - Lists returned, as 1 − prop_empty: 26%, 25% and 21%.
  - FDR of returned lists (cfdr): 0.456 (0.365–0.548), 0.475 (0.390–0.564) and 0.411 (0.341–0.486). All correct.
- **Discussion** (manuscript/build/04_discussion.md line 13): "with RKHS scores, shared calibration failed the criterion … (FDR 0.189, 95% CI 0.127–0.257; 3 of 18 units above α), whereas LGO-CS met it with all three models" matches the CSV.
- **Assembled manuscript:** both paragraphs appear verbatim in manuscript/build/Manuscript.md, and there are 0 `{{` placeholders in manuscript/build.
- **Supplementary Table S1** (supplementary/Supplementary_Material.md lines 285–323): I parsed all 33 rows and compared FDR (CI), lists returned, cfdr, power (CI), share and "Criterion met" with the CSV. There were 0 mismatches. S1 is cited in Results line 37 and Discussion line 13.
- **Robustness of the claims across α** (not claimed in the text, but checked):
  - LGO-CS is valid for all 3 models in both designs at α = 0.05, 0.1, 0.2 and 0.3.
  - Shared calibration with RKHS also fails at α = 0.3 (2 units above α).
  - The text's α = 0.2 statements are therefore not cherry-picked.

### 3. Disclosure
- **R = 20 instead of 50:** disclosed.
  - Methods (manuscript/source/02_methods.md line 53): "20 partitions instead of the pre-registered 50 because of the cost of inner cross-validation".
  - Limitations "Sixth" (04_discussion.md line 29).
  - Deviation 5 (experiments/PREREGISTRATION.md lines 91–94; Supplementary lines 143–145).
  - Amendment 2, "Partitions" (PREREGISTRATION.md line 105; Supplementary line 157).
  - The pre-registered plan text at Supplementary line 87 still says "R = 50". This is acceptable because it is the as-committed plan, and Deviation 5 corrects it.
- **LGO-CS rows post hoc:** disclosed.
  - Methods line 53: "After the release, LGO-CS was added for every score model (Amendment 2)".
  - Results line 37: "The LGO-CS rows were added after the release (Amendment 2)".
  - Limitations "Second": "of LGO-CS in the semi-synthetic and score-model experiments … post hoc".
  - Amendment 2 (PREREGISTRATION.md lines 102–107).
  - Not disclosed in the caption of Supplementary Table S1 (line 287). See fix (a).
- **Hyperparameter sharing:** disclosed.
  - Methods line 53: tuned "on all non-candidate lines … fold models are not fully independent of the labels of their own calibration fold".
  - Results line 37: "share hyperparameters tuned on all calibration folds … not strictly split-conformal".
  - Amendment 2 bullet 2.
  - The code agrees: src/gscs/experiments.py lines 151–171 (`lgo_rows`) tune once on X[N] and refit `fixed_like(tuned)` per fold.
  - Missing from Limitations and from the S1 caption. See fixes (a) and (d).
  - Methods line 19 says "Each model was tuned only on its training lines" without the LGO-CS exception. See fix (d).

### 4. Other manuscript text
- **No stale text about an incomplete E4:**
  - The abstract (00_abstract.md), Introduction, figure captions, back matter and cover letter (09_cover_letter.md) do not mention E4, RKHS or LightGBM.
  - Nothing in them says or implies that E4 is incomplete or that results hold for any score model.
  - "11 of 18" and "11/18" appear only in Deviation 5 and Amendment 2, as historical records, which is correct.
- **No conflict with the conclusions:** the Conclusion and the abstract make no score-model claims, and E4 does not contradict any of their statements.
- **Interpretation, not an error:** Discussion line 13 attributes the success of shared calibration to "GBLUP shrinking weakly related candidates". E4 shows that shared calibration also met the criterion with LightGBM (0.072), which has no such shrinkage. The sentence says only that the explanation "did not hold for every score model". Optional: note that LightGBM also passed, so the mechanism is not GBLUP-specific.
- **Response vs manuscript:** REVIEW/response_R00.md Addendum 5 (line 383) says "RM-CS fails with GBLUP and RKHS". The CSV agrees: valid = False for GBLUP (1 unit above α, FDR 0.207 > 0.2) and for RKHS, and valid = True for LightGBM. The manuscript reports only the three FDRs and never states the RM-CS verdict per model. See fix (c).

### Remaining fixes (text only, no runs)
- **(a) Caption of Supplementary Table S1** (scripts/build_supplementary.py around line 209, then rebuild). Append: "20 partitions per unit (pre-registered 50; Deviation 5); in the new-group design infeasible partitions were skipped as in E2 (mean 17.9, range 15–20 per unit). LGO-CS rows are post hoc (Amendment 2); for RKHS and LightGBM their fold models share hyperparameters tuned on all non-candidate lines."
- **(b) Results line 37 and Methods line 53, "20 partitions".** Make the text accurate for the new-group design, e.g. "20 partitions (new-group design: 15–20 after skipping infeasible partitions, mean 17.9)". Alternatively, extend Methods line 45 ("In E2, partitions … were skipped") to cover E4.
- **(c) Results line 37: state the RM-CS verdict under shift per model.** Add after the RM-CS FDRs: "RM-CS failed the criterion with GBLUP (1 unit above α) and RKHS but met it with LightGBM". This makes the manuscript match Addendum 5 and the valid column.
- **(d) Hyperparameter sharing outside Results.**
  - Methods line 19: change "Each model was tuned only on its training lines" to "… only on its training lines (for LGO-CS in E4, on all non-candidate lines; see E4)".
  - Limitations "Sixth": add "and, for RKHS and LightGBM, LGO-CS fold models shared hyperparameters tuned on all non-candidate lines".
- **Optional:** the Discussion line 13 point about LightGBM in section 4.

### R00-02 closure note (author side, session 13)
Fixes (a)-(d) and the optional Discussion qualification were applied exactly as listed above; the verifier stated "Close R00-02 once (a)-(d) are applied". Status set to closed.
