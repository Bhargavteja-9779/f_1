# Response to the R0 desk check (REVIEW/review_R00.md)

**Round:** R00 (Chief Editor desk check, 2026-12-01)
**Revision checked:** commit bd47113 (clean working tree; R0 revision commits tagged `[P6.J R0]` / `[J.R0]`, abcd308 to bd47113). First drafted at 6148dcd (session 4); every item below was re-checked against the files at bd47113 on 2026-12-02.
**Draft status:** author-side draft (MASTER_PROMPT J.3). Statuses below are *proposals*; only the independent verifier (J.3b) may set `closed` in REVIEW/issues.csv.

**Files checked.** manuscript/build/00–07 and 09 (rendered; all numbers below are copied from these files, from tables/release/*.md, from supplementary/Supplementary_Material.md or from results/release/*.csv and results/dev/mechanism_X1.json), manuscript/build/Manuscript.md, experiments/PREREGISTRATION.md (Amendments 2–3, Deviations 5–8, reproduced in Supplementary Methods S2), manuscript/AUTHOR_VERIFICATION_CHECKLIST.md, manuscript/references/, scripts/ (make_figures.py, manuscript_numbers.py, assemble_manuscript.py, table3_twostage.py, mechanism_x1.py, list_sizes.py).

**Unrendered placeholders.** The only unrendered placeholders in manuscript/build are `{{e4.text}}` (03_results.md, "Score model") and `{{e4.cs_shared_sentence}}` (04_discussion.md, end of "Why the calibration design matters for average control"); both are carried into Manuscript.md. Both wait for E4 (R00-02).

**Problems found while checking (to fix before the verifier pass).** The three general problems listed in the session-4 draft are fixed: Table 2 now flags LGO-CS (new group, α = 0.2) as "no (borderline)"; the E1 independent stratum is plant-only ("0.0% and 0.0% of 14 units with re-drawn candidates"; `e1_strat()` drops `data.EXTERNAL`); and Manuscript.md has been re-assembled (new title, structured abstract, "Figures: 7. Tables: 4.", "Supplementary Tables S1–S9", "**Table 2.**" captions). Remaining or newly found:

1. **Manuscript.md is one commit behind the build files.** It was assembled at af7bb48; the R00-01 paragraph revised at bd47113 (03_results.md, "Lists that are returned …", with "median 5 lines, interquartile range 2–8, 90th percentile 17") is not in it — it still has the old wording. Every other line of 00–07 and all release tables match. Re-run scripts/assemble_manuscript.py (it must be re-run after E4 anyway).
2. **Abstract length.** The structured abstract is now 367 words (four sections, labels excluded), above the 350-word working limit in journal_selection/author_guidelines.md (limit itself UNVERIFIED; checklist item "Confirm the abstract word limit"). Shorten by about 20 words, or confirm the limit.
3. **Figure 3 error bars for two-unit datasets.** scripts/make_figures.py `fig3_power` still draws bootstrap bars wherever `fdr_lo/fdr_hi` exist, so barley and soybean (2 units each) get bars (e.g. barley LGO-CS 0.078–0.156 in pooled_E1E2_by_dataset.csv), while Table 4 prints "[n/a]" for them ("confidence intervals … are given only for datasets with at least three units"). The caption says bars are "absent where a dataset has one unit", which is literally true (zero-width) but inconsistent with Table 4. Suppress bars for < 3 units and say so in the caption (R00-23).
4. **Code names in Table 3.** Table 3 rows use "RM-CS vs WCS-r", "RM-CS vs WBH-r", "RM-CS vs CS-z"; WCS-r and WBH-r are defined nowhere in the manuscript (Table 2 calls them "Relatedness-weighted CS (pruned)" and "Relatedness-weighted BH"). The CS-z variant is also labelled three ways ("CS, standardised-margin score" in Table 2; "CS, studentized score (CS-z)" in Tables S1 and S4; "CS-z" in Table 3 and Results S1). The Table 3 "Mean difference" column drops trailing zeros ("-0.04", "0", "-0.01" beside three-decimal values). Fix in scripts/make_tables.py (R00-24).
5. **α-independent rules still bootstrapped per α in S7 and S9.** Supplementary Table S7 gives truncation, random split, plant pool, as "0.510 (0.469–0.551)" at α = 0.1 and "0.510 (0.466–0.552)" at α = 0.2 (Table 2: "0.510 [0.470, 0.553]"); S9 does the same. S8 now explains its own difference from Table 2, but S7/S9 do not (R00-23).
6. **Internal identifiers left in the Supplement.** Supplementary Results S1, run v3, still uses undefined scenario codes "lco0"–"lco4", and the run descriptions are raw ("Exploratory v2 —", "mu + b_g", "(as in v2-v4)", "all dev datasets"). Supplementary Methods S1 keeps repository paths and code names ("data/splits/", "`run_all.py` refuses to load …", "results/test_access_log.csv", "src/gscs/bundle.py", "tests/", "(PREREGISTRATION Deviation 3)", "wheatG"). S2 says "references to internal project files and workflow steps have been reworded for readability", but it still contains "`data/LOCK.md`, `data/DATASETS.md`", "`python run_all.py --mode full --release --reason "<text>"`" and "results/dev/" — that sentence is therefore inaccurate (R00-08, R00-10).
7. **Abstract scope of the E1 failure.** Abstract: "Conformal rules also failed the unit-level limit for random candidates". This holds at α = 0.2 (Results' context), but Table 2 shows the relatedness-weighted rules meeting the criterion at α = 0.1 under random splits ("yes"). Add "at α = 0.2" (R00-04).
8. **Wording in Limitations "Fourth".** "the four independent plant datasets contributed 14 units, two of them with only two traits" — "them" grammatically refers to the units; it means two of the datasets (barley and soybean). Rephrase.
9. **Supplementary Table S1 is the superseded 11-unit E4 table** and is not cited anywhere in the text; its column "Units with CI > α" holds shares (0.091, 0.364, 1), not counts. Regenerate and cite with the E4 paragraph (R00-02, R00-18).
10. **No similarity report.** REVIEW/similarity_report.md does not exist and there is no scripts/similarity_check.py (MASTER_PROMPT I.2c). The checklist routes an iThenticate check to the authors, but the automated check required by the master prompt has not been run (R00-09).

---

## R00-01 (FATAL). FDR control is reached through empty lists; the error of a returned list is about twice α

**Reviewer.** The pooled FDR of 0.121 for LGO-CS under new-group shift is reached because about 70% of runs return nothing; the mean FDP of returned lists is 0.405 at α = 0.2; median group-level power in E3 is 0. Asked for: P(R > 0), conditional FDP and list-size distributions in Tables 2, 4 and S4; a panel of conditional FDP against α; rewritten abstract ending, Practical use and Conclusion; discussion of pFDR and of the Bayesian rule as targeting a conditional quantity; optionally a fixed-k comparison.

**Response and changes.** We agree; this is now the central finding of the paper.
- *Tables.* Table 2 has "Lists returned" and "FDR of returned lists [95% CI]" (LGO-CS, new group, α = 0.2: "0.120 [0.104, 0.135] | 29% | 0.439 [0.397, 0.479]"); Table 4 has the same two columns by dataset; Supplementary Table S4 has "Evaluations never selecting", "Of evaluations selecting: FDR > α" and "Of evaluations selecting: FDR of returned lists > α", plus "Median power" (0 for LGO-CS at α = 0.2).
- *List sizes.* Results (03_results.md): "The lists were short and their sizes varied widely (LGO-CS under shift at α = 0.2: median 5 lines, interquartile range 2–8, 90th percentile 17; 17% of returned lists held a single line and 38% at most three); in a list of three lines, one wrong line is already a third of the list." Source: results/release/list_sizes.csv (scripts/list_sizes.py; values checked: median 5, q25 2, q75 8, q90 17, share_size1 0.169, share_le3 0.376). Supplementary Table S8(a) gives the mean list size of every rule and truncation fraction.
- *Figure 7C*: "the pale part of the bar is the average FDR … and the full bar is the FDR of returned lists".
- *Results*, "Lists that are returned carry much more error than the target": "LGO-CS returned a list in 29% of partitions, and the mean false discovery proportion of those lists was 0.439 (0.397–0.479); for shared calibration the figures were 25% and 0.516, and for RM-CS 37% and 0.586."
- *Title, abstract, Discussion, Conclusion.* Title: "Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift". Abstract: "Their nominal level describes a long-run selection policy, not the error of the list in hand". Practical-use section removed; Discussion: "Reporting 'the FDR level at which the list was produced', as we had intended to recommend, would mislead." Conclusion: "Breeders should treat the nominal FDR of such rules as a long-run property of a selection policy, not as the error of the list in hand".
- *pFDR*: Introduction ("the positive FDR (Storey, 2002, 2003)"), Methods ("which estimates the positive FDR (Storey, 2003) … We call it the FDR of returned lists"), Discussion ("approaches FDR / P(list returned) (Storey, 2003): here 0.120 / 29% for LGO-CS under shift").
- *Bayesian rule as a conditional target*: Discussion, "Comparison with model-based uncertainty": "the Bayesian rule bounds the posterior expected false discovery proportion of the list actually returned, a statement about the list in hand that holds if the model is correct, whereas conformal selection bounds an expectation over cycles without assuming a model."
- *Fixed-k*: E7 size-matched truncation: "Truncating exactly as many lines as a rule had selected in the same partition reproduced their error exactly".

**Proposed status: addressed.** Residuals for the verifier: (i) the list-size distribution is reported in the text for LGO-CS under shift only; the distribution for the other rules exists in results/release/list_sizes.csv but in no table (Tables 2, 4, S4 do not carry it; S8 has means). Optional: add a list-size panel (median, IQR, share of single-line lists) to S8. (ii) The revised list-size paragraph is not yet in Manuscript.md (general problem 1).

## R00-02 (FATAL). E4 unfinished, R = 20 vs 50, LGO-CS not tested beyond GBLUP

**Reviewer.** E4 reported on 11/18 units, with R = 20 against the pre-registered 50 and without LGO-CS; RKHS RM-CS FDR 0.355. Complete E4 (or record a dated amendment with justification), include LGO-CS as post hoc, report completely; or remove E4 and say all validity results are GBLUP-specific.

**Response and changes (pending E4 completion).**
- *Amendment 2* (Supplementary Methods S2, "Amendment 2 — 2026-12-01T22:42:35Z (post hoc, after the release run; … development data only)"): LGO-CS for GBLUP, RKHS and LightGBM in both designs; all 18 units re-run from scratch with the original seeds; R = 20 kept with a stated run-time justification; Deviation 5 records the R = 20 change retrospectively.
- *Methods*, E4: "After the release, LGO-CS was added for every score model (Amendment 2); for RKHS and LightGBM the hyperparameters were tuned once … so the fold models are not fully independent of the labels of their own calibration fold." Limitations, "Sixth": "the score-model comparison was run on development data only and with 20 rather than the pre-registered 50 partitions."
- The Amendment 2 run was restarted on 2026-12-02 at about 08:56 UTC (commit db14148; 0/18 units at the restart) and is in progress.

**Proposed status: not addressed — pending E4 completion.** To do when the run finishes: analyse (`scripts/analyze.py --scope dev`); fill `{{e4.text}}` and `{{e4.cs_shared_sentence}}` (the only unrendered placeholders) with text that reports all 18 units, all three models and LGO-CS (FDR, returned-list FDR, power, criterion), LGO-CS labelled post hoc; regenerate and cite Supplementary Table S1, which still shows the superseded 11-unit table ("Units 11", RKHS RM-CS "0.355 (0.272–0.450)", returned-list column "–") and is not cited in the text; re-render and re-assemble; if LGO-CS loses validity with RKHS or LightGBM, say so in the abstract and Conclusion and state that the shift results are GBLUP-specific.

## R00-03 (MAJOR). Title/abstract overstate success; H2b also failed in its validity part; RM-CS excess at α = 0.05 unreported

**Reviewer.** Retitle declaratively without claiming control; state in the abstract that neither rule met the criterion at α = 0.2 and that H2b failed in both parts; report the RM-CS excess at α = 0.05; replace "met the pooled criterion" by "pooled FDR ≤ α", one of three parts.

**Response and changes.**
- *Title*: "Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift".
- *Abstract*: "the pre-registered relationship-matched split did not control the FDR (0.215, 95% CI 0.203–0.227). Leave-group-out cross-conformal selection … kept the pooled FDR at 0.120 (0.104–0.135) but did not robustly meet the pre-registered limit on individual units and had less power than the relationship-matched split, so the amendment hypothesis was rejected."
- *Table 2*, new group, α = 0.2, LGO-CS: "Meets validity criterion: no (borderline)"; caption: "'No (borderline)': the number of units above α equals the allowance with the primary bootstrap seed but exceeds it with other seeds (Deviation 8); reported as not met."
- *Results*: "We therefore do not regard the criterion as met at α = 0.2"; "The amendment hypothesis H2b … is therefore rejected in both parts at α = 0.2." RM-CS: "0.074 (0.066–0.083) at α = 0.05, above the target at every level".
- "pooled criterion" no longer occurs; Discussion: "the rule added by amendment met the pooled part of the criterion but not, robustly, its unit-level part."

**Proposed status: addressed.**

## R00-04 (MAJOR). Abstract omits the E1 validity failure; explanation is post hoc

**Reviewer.** Add one abstract sentence reporting the E1 failure and that the explanation is post hoc; present the explanation as a hypothesis.

**Response and changes.**
- *Abstract*: "Conformal rules also failed the unit-level limit for random candidates; a post hoc breakdown places these failures in datasets whose candidate cohort was fixed, an explanation that remains to be tested."
- *Results*: "11.7% of units for RM-CS and 14.3% for LGO-CS had an interval entirely above α, against an allowance of 5% (Table 2). A breakdown that was not pre-registered places all these units in the three development datasets … (14.3% and 17.5% of 63 fixed-cohort units, against 0.0% and 0.0% of 14 units with re-drawn candidates) … we offer this as an explanation to be tested, not as a reason to set the pre-registered verdict aside." The stratum is now plant-only (14 units; results/release/strata_E1E2.csv, E1 `independent`: 14 units, 4 datasets).

**Proposed status: addressed.** Minor wording residual: the abstract sentence should say "at α = 0.2", because Table 2 shows the two relatedness-weighted rules meeting the criterion at α = 0.1 under random splits (general problem 7).

## R00-05 (MAJOR). Confirmation mostly from development datasets; only 16 independent units

**Reviewer.** Report the primary endpoints separately for locked lines of development datasets and for independent locked datasets, with dataset-level intervals; rephrase "confirmed"; preferably add new independent plant datasets.

**Response and changes.**
- *Supplementary Table S7* ("Primary endpoints by data stratum, locked data, q = 0.2 (post hoc, Amendment 3)") gives unit and dataset-level CIs, lists returned, returned-list FDR and power for "locked lines of wheat, rice, pine" and "barley, bean, lentil, soybean".
- *Methods*: "For the locked 20% of wheat, rice and pine, only the candidates are new … Barley, common bean, lentil and soybean were never used for any decision, and we report them separately where the distinction matters."
- *Results* (interval now labelled): "LGO-CS had an FDR of 0.094 (dataset-level interval 0.039–0.126, 14 units from four datasets) and RM-CS 0.194 (0.166–0.229)" (checked against strata_E1E2.csv `fdr_lo2/fdr_hi2`).
- "confirmed" removed; abstract: "locked lines and datasets were evaluated once".
- *Limitations*, "Fourth": "We did not add further public datasets after seeing the results, because any dataset chosen now would be chosen with knowledge of the outcome; an independent test on data from an operating breeding programme, planned before it is opened, is the natural next step."

**Proposed status: addressed.** The optional request (new independent datasets) is declined with a stated reason. Wording residual in the same Limitations sentence (general problem 8).

## R00-06 (MAJOR). "360 individual new groups" are 64 groups × traits

**Reviewer.** Describe the unit as group × trait evaluations; report group-level summaries with traits nested; report the share above α among evaluations that selected; use group-clustered intervals in Figures 4B and 5.

**Response and changes.**
- *Results*: "E3 evaluated 50 distinct target groups, each with several traits (346 group × trait evaluations). Averaged over traits, the FDR of LGO-CS exceeded α = 0.2 in 20% of groups … among the 145 evaluations in which it did, the group-level FDR exceeded α in 48% and the error of returned lists in 70%." (50 rather than 64 because pig and oyster are no longer pooled; Deviation 8.) Supplementary Table S4 has "Groups", "Group × trait evaluations", "Groups with trait-averaged FDR > α" and the shares among selecting evaluations.
- *Clustered intervals*: scripts/mechanism_x1.py now uses a cluster bootstrap over distinct groups (results/dev/mechanism_X1.json: `"n_distinct_groups": 194`, `"ci_method": "cluster bootstrap over distinct groups"`), and scripts/make_figures.py fig4 panel B uses the same. Results: "The intervals come from a bootstrap over the 194 distinct groups, each of which enters once per trait; the Spearman correlations treat the evaluations as independent and are descriptive only." Figure 4B caption: "95% bootstrap confidence intervals over distinct groups (each group enters once per trait)".
- *Figure 5* caption: "dots are individual group × trait evaluations beyond the whiskers; the same group contributes one evaluation per trait" (Figure 5 shows boxplots, so it carries no intervals).

**Proposed status: addressed.**

## R00-07 (MAJOR). Truncation and α-controlled rules compared at unmatched selection intensity

**Reviewer.** Add an FDR–power frontier (truncation at several fractions, plug-in at shifted thresholds, each rule across α); compare at matched FDR or matched list size; make truncation context, not the comparator.

**Response and changes.**
- *E7* (Amendment 3; same partitions and seeds, one logged access): truncation at 1, 2, 5, 10 and 20%, and truncation of exactly as many lines as each rule selected; Figure 7A/B and Supplementary Table S8(a)–(b).
- *Results*: "Under random splits the FDR of truncation fell from 0.510 for the top 20% to 0.363 for the top 5% and 0.294 for the top 1% … Under new-group shift it stayed between 0.654 and 0.680 at every fraction"; "Truncating exactly as many lines as a rule had selected in the same partition reproduced their error exactly, and nearly reproduced that of the Bayesian FDR rule (0.188 against 0.189 for returned lists) and of LGO-CS … lower than that of size-matched truncation by -0.030 under shift (dataset-level interval -0.061 to -0.010)".

**Proposed status: addressed.** We did not add plug-in at shifted thresholds to the frontier; the matched-list-size comparison answers the reviewer's question (what calibration adds at equal selection intensity) more directly, and the response to the reviewer should say so.

## R00-08 (MAJOR). Pre-registration not deposited; pig/oyster role changed without a deviation

**Reviewer.** Deposit the pre-registration, amendments, lock, split IDs and access log in a timestamped archive and cite it; reproduce the pre-registration verbatim with its commit hash; record pig/oyster pooling as a deviation and give plant-only results.

**Response and changes.**
- *Methods* (wording corrected): "The study plan … was committed with a timestamp to the project's version-controlled repository before the release run (the repository, including this history, will be deposited with a DOI on submission), and all later changes are listed with dates in a deviation log (Supplementary Methods S2)."
- *Supplementary Methods S2*: "The study plan was committed to the project repository at 2026-11-30T02:43:09+00:00 (commit f6a78d3) … the verbatim file is experiments/PREREGISTRATION.md in the repository."
- *Deviation 8* records the pig/oyster pooling and its correction, with the disclosure that its effect on the LGO-CS count was known beforehand; primary estimates are plant-only.
- *Checklist* (manuscript/AUTHOR_VERIFICATION_CHECKLIST.md): "Deposit the pre-registration (experiments/PREREGISTRATION.md with its Git history), data/LOCK.md and results/test_access_log.csv with the Zenodo release (or OSF), and cite the DOI in Methods … (R00-08)."

**Proposed status: partially addressed (deposit routed to humans).** Remaining: (i) the deposit and DOI (human action; Data availability still "[REPOSITORY URL AND ARCHIVED DOI — to be completed by the authors before submission]"); (ii) S2 is an edited copy, and its statement that file references "have been reworded for readability" is inaccurate because it still contains `data/LOCK.md`, `python run_all.py …` and results/dev/ (general problem 6) — either finish the rewording or say "lightly edited; the verbatim file is in the archived repository [DOI]".

## R00-09 (MAJOR). Related conformal project in the same journal

**Reviewer.** Disclose the related manuscript in the cover letter (title, status, differences), cite it if relevant, confirm no shared text/figures/analyses.

**Response and changes.**
- *Cover letter*, "Originality and related work": "A related project by the same authors applies conformal methods to Genomes-to-Fields maize data [title, status and target journal to be completed by the authors]; to avoid any overlap, the maize set of the data collection used here was excluded before analysis. The two manuscripts address different questions, use disjoint data and share no text, figures or analyses [to be confirmed by the authors]."
- *Checklist*: "Related manuscript (sibling project f_3 …): fill in its title, authors and submission status in the cover letter … and confirm there is no overlap of data, text or results (R00-09)"; "Run a text-similarity check (e.g. iThenticate) against the related manuscript and published literature before submission (R00-09)".
- Methods discloses the maize exclusion; S2 Deviation 2 explains it.

**Proposed status: partially addressed (routed to humans).** The related-manuscript details and the no-overlap confirmation are placeholders that only the authors can fill. The automated similarity check of MASTER_PROMPT I.2c has not been run (no REVIEW/similarity_report.md; general problem 10).

## R00-10 (MODERATE). Internal artefacts in the Supplementary Material

**Reviewer.** Remove "(none yet)", MASTER_PROMPT/novelty-iteration codes, the unnamed "benchmark scorer"; say who/what the scorer was and add it to the AI statement.

**Response and changes.**
- "(none yet)", "MASTER_PROMPT", "novelty iteration", "benchmark scorer" no longer occur in supplementary/Supplementary_Material.md.
- Internal reviews are named ("response to an internal pre-submission review by an AI agent", Amendments 2–3), and the Generative AI statement covers them ("carry out internal pre-submission assessments and simulated peer reviews of the draft; several post hoc analyses and two corrections to the analysis code … were prompted by these assessments").
- Supplementary Results S1 tables now use readable rule and column names ("CS (split, shared calibration)", "Weighted BH (density-ratio weights)", "Mean FDP", "Mean power", "Local calibration lines (m)") and an introductory paragraph saying the tables are descriptive.

**Proposed status: partially addressed.** Remaining (general problem 6): run v3 still uses the undefined scenario codes "lco0"–"lco4"; run descriptions are raw ("Exploratory v2 —", "mu + b_g", "(as in v2-v4)", "all dev datasets"); Supplementary Methods S1 and S2 still contain repository paths and code identifiers ("data/splits/", "`run_all.py`", "results/test_access_log.csv", "src/gscs/bundle.py", "PREREGISTRATION Deviation 3", "wheatG"). Rewrite in scripts/build_supplementary.py.

## R00-11 (MODERATE). E5 tests only RM-CS; "just below α" includes 0.206

**Reviewer.** Re-run E5 with LGO-CS (post hoc) or restrict the conclusion; correct the wording.

**Response and changes.**
- *E8* (Amendment 3) adds LGO-CS to E5 on the same partitions; Supplementary Table S5 has the LGO-CS rows.
- *Results*: "LGO-CS at α = 0.2 had genetic FDRs of 0.010 to 0.077 and phenotypic FDRs of 0.037 to 0.134 … under new-group shift the ranges were 0.078 to 0.137 and 0.117 to 0.170 (Supplementary Table S5). RM-CS … on the genetic scale ranged over 0.170–0.205, exceeding α in one setting".
- *Discussion*: "exceeded it on the genetic scale in one of six settings"; Figure 6 caption: "Results for LGO-CS, added after the release, are in Supplementary Table S5."

**Proposed status: addressed.**

## R00-12 (MODERATE). Local calibration driven by p-value granularity; unmatched comparison

**Reviewer.** State the granularity bound; report P(R > 0) and conditional FDP for the local designs; compare with LGO-CS on the same groups and candidate lines; hybrid designs as future work.

**Response and changes.**
- *Results*: "With m calibration lines the smallest conformal p-value is 1/(m + 1), so with m = 10 no candidate can be selected at α = 0.1 unless nearly all candidates are, and lists were returned in only 9% of partitions at α = 0.2."
- *Matching stated*: "at mean powers of 0.084 and 0.109, against 0.228 for LGO-CS on the same group × trait evaluations; the comparison is matched on group and trait but not on candidate lines, because local calibration removes m lines from the candidates." Methods, E3: "(they are drawn from, and removed from, the group's candidates, so the remaining candidates differ from those of the other rules)".
- *Supplementary Table S4*: local designs with "Evaluations never selecting" (m = 10, α = 0.2: 22%) and "Of evaluations selecting: FDR of returned lists > α" (96%).
- *Discussion*: hybrid designs left "as an open problem", with a pointer to development runs (Supplementary Results S1).

**Proposed status: addressed.** The comparison on identical candidate lines was not run; the mismatch is stated explicitly instead.

## R00-13 (MODERATE). Reference list defects

**Reviewer.** Full author lists or ten + et al.; disambiguate Bai 2025 and Montesinos-López 2025; fix species-name spacing, journal names, initials, the Biometrika year/volume.

**Response and changes (manuscript/build/06_references.md).**
- Author lists run to ten names then "et al."; one Bai et al. 2025 and one Montesinos-López et al. 2025 remain, so citations are unambiguous; species names spaced; G3 entries read "*G3: Genes, Genomes, Genetics*"; Jin and Candès "(2026) … *Biometrika* 113".
- Initials now consistent: "Bates, S., Candès, E. J., Lei, L., Romano, Y., Sesia, M. (2023)"; every Candès entry reads "Candès, E. J.".

**Proposed status: addressed.**

## R00-14 (MODERATE). Missing methodological literature

**Reviewer.** Cite cross-conformal (Vovk 2015), Mondrian (Vovk et al. 2005), hierarchical conformal (Dunn et al. 2023), pFDR (Storey 2002, 2003), Bates et al. 2023, and relate LGO-CS to them.

**Response and changes.**
- *Introduction*: Bates et al. (2023) for the PRDS validity of BH on conformal p-values; Storey (2002, 2003); Mondrian (Vovk et al., 2005); Dunn et al. (2023); cross-conformal (Vovk, 2015) and jackknife+ (Barber et al., 2021).
- *Discussion*: LGO-CS "is the same idea as cross-conformal prediction (Vovk, 2015) and the jackknife+ (Barber et al., 2021) applied with groups as the exchangeable units, as in prediction sets for hierarchical data (Dunn et al., 2023). Like those methods it loses the exact finite-sample guarantee, and the borderline unit-level result at α = 0.2 shows that the loss is not negligible here."
- All six references are in manuscript/references/verification.csv.

**Proposed status: addressed.**

## R00-15 (MODERATE). Correlated units treated as independent; verdict hinges on one unit; Table 3 CI vs p

**Reviewer.** Add a hierarchical analysis as co-primary (mixed model or dataset-level summaries); apply dataset-level resampling to the Table 3 tests; report units allowed and observed and stability across bootstrap seeds; reconcile median CI with the Wilcoxon p or report Hodges–Lehmann.

**Response and changes.**
- *Two-stage bootstrap* (datasets, then units) for pooled estimates (e.g. LGO-CS "0.120 (0.104–0.135; dataset-level interval 0.099–0.137)"; Supplementary Table S7).
- *Whole Table 3 family*: scripts/table3_twostage.py (output results/release/paired_twostage_all.csv) adds the column "Mean difference, dataset-level 95% CI" for every comparison; caption: "The pre-registered tests are kept as the primary analysis; where the dataset-level interval includes zero, the difference should not be regarded as established." Results: LGO-CS vs RM-CS under shift at α = 0.2, "with resampling of datasets the interval for the mean difference was -0.082 to -0.001" (Table 3: "[-0.082, -0.001]").
- *Seed stability and allowance*: "across 20 bootstrap seeds the count ranged from 6 to 7 of 124 units (median 7) against an allowance of 6 … We therefore do not regard the criterion as met at α = 0.2"; Table 2 "no (borderline)".
- *CI vs p*: Table 3 reports the Hodges–Lehmann estimate with a bootstrap CI, which agrees with the Wilcoxon test (LGO-CS vs RM-CS, new group, α = 0.2: "-0.037 [-0.059, -0.015] … 0.0025 | 0.025").
- Methods lists the two-stage bootstrap among the analyses added after the release; Deviation 6 (500 → 2,000 resamples) is disclosed in S2.

**Proposed status: addressed.** For the verifier: no mixed model was fitted; the dataset-level summaries are the hierarchical analysis the reviewer offered as an alternative. They are labelled post hoc rather than co-primary, but the Table 3 caption gives them a gating role. Three Holm-significant comparisons have dataset-level intervals that include zero (random split α = 0.2: RM-CS vs Bayesian FDR, LGO-CS vs RM-CS; new group α = 0.2: RM-CS vs WBH-r); none is used in the text as an established difference. Table 3 formatting and code names: general problem 4.

## R00-16 (MODERATE). Missing or misplaced journal elements

**Reviewer.** Page-1 counts, title-page block, keywords after abstract, structured abstract if required, Supplementary Material section, proper "Table 1." captions at the end.

**Response and changes.**
- manuscript/build/Manuscript.md (re-assembled at af7bb48) opens with the author/affiliation/correspondence placeholder block and "Word count (Introduction to Discussion): 7240. Figures: 7. Tables: 4."; keywords follow the abstract; a Supplementary material section reads "(Supplementary Methods S1–S2, Supplementary Results S1 and Supplementary Tables S1–S9)" (string fixed in scripts/assemble_manuscript.py); tables at the end have "**Table 1.** …" to "**Table 4.** …" captions.
- *Structured abstract*: "**Introduction:** … **Methods:** … **Results:** … **Discussion:** …".

**Proposed status: partially addressed.** Remaining: (i) the abstract is now 367 words, over the 350-word working limit (general problem 2); (ii) Manuscript.md lacks the bd47113 list-size paragraph (general problem 1) and must be re-assembled after E4 in any case.

## R00-17 (MODERATE). Animal datasets in the primary estimates

**Reviewer.** Make the primary analysis plant-only; show pig and oyster as external checks; update abstract counts.

**Response and changes.**
- Deviation 8; Methods: "Pooled estimates use the seven plant datasets, as fixed in the test-set lock; pig and oyster are external checks reported by dataset".
- *Abstract*: "On seven public plant datasets (77 traits), with two animal datasets as external checks". Table 2: "77 units with random splits, 124 with a new genetic group". Table 4 rows "Pig (external)", "Eastern oyster (external)"; Figure 3 caption: "pig and oyster (asterisks) are external non-plant checks that are not part of the pooled estimates"; Supplementary Table S9 gives the all-dataset pool; E3 counts are plant-only ("50 distinct target groups").
- *E1 strata*: `e1_strat()` in scripts/manuscript_numbers.py now drops `data.EXTERNAL`; Results: "0.0% and 0.0% of 14 units with re-drawn candidates".

**Proposed status: addressed.**

## R00-18 (MINOR). Table/figure citations; duplicate TableS files

**Reviewer.** Cite Table 4 and Figure 3 in Results; cite S4–S6; remove duplicate TableS files.

**Response and changes.** Results cite "Results varied between datasets (Figure 3, Table 4)", and Supplementary Tables S3–S9 are cited in Methods or Results (S2 and S3 in Methods). The duplicate TableS_summary_E3/E5 files are gone from tables/release (it now holds only Tables 1–4); scripts/make_tables.py no longer writes release duplicates (they remain only in tables/dev, which is not part of the submission).

**Proposed status: addressed.** Supplementary Table S1 is currently cited nowhere; it will be cited in the E4 paragraph (R00-02).

## R00-19 (MINOR). Threshold definition; admixed rice group

**Response and changes.**
- *Methods*: "In the new-group scenario the training lines are those of the training groups of the relationship-matched split, and the same threshold is used for every rule in a partition; a sensitivity analysis computed c from all non-candidate lines instead."
- *Results*: "Defining the threshold c on all non-candidate lines instead of the training lines changed no verdict (post hoc, Supplementary Table S8; LGO-CS 0.115, RM-CS 0.206 at α = 0.2)."
- *Methods*: "We kept the admixed accessions as a group of their own because they are a recognisable class of breeding material …".

**Proposed status: addressed.**

## R00-20 (MINOR). Question title

**Response and changes.** Declarative title, also in Manuscript.md: "Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift".

**Proposed status: addressed.**

## R00-21 (MINOR). Pine family count

**Reviewer.** Explain 71/63 vs 61; state which families entered E2 and E3.

**Response and changes.**
- *Methods*, "Data": "The original study describes 61 families; the published pedigree contains no reciprocal crosses, and we could not determine from the released files why it lists more parent pairs, so we used every listed pair as a family (pairs with one or two trees can only be drawn as part of a four-family candidate set)."
- *Methods*, E3: "Eligible groups were genetic clusters and rice subpopulations with at least 30 lines; for pine, ten candidate sets of four randomly drawn families were formed per trait, because single families are too small. On the locked data, a target was evaluated only if at least 15 of its lines were locked."

**Proposed status: addressed.**

## R00-22 (MINOR). Software versions; AI disclosure in Methods

**Response and changes.** *Methods*: "All analyses used Python 3.13.18 with NumPy 2.5.3, pandas 3.0.5, SciPy 1.18.1, scikit-learn 1.9.1 and LightGBM 4.7.0 … The analysis code was written with the assistance of a generative AI tool (see the Generative AI statement). It was checked by unit tests …, by a quick mode that runs every code path, and by an automated leakage audit".

**Proposed status: addressed.**

## R00-23 (MINOR). Inconsistent or degenerate intervals

**Reviewer.** Bootstrap α-independent rules once; "n/a" for datasets with < 3 units; an interval for every estimate in the text.

**Response and changes.**
- *Table 2*: truncation and plug-in shown once per scenario (α "–"); one interval per estimate ("Truncation (top 20%) | 0.510 [0.470, 0.553] | 100% | same as FDR"); caption: "'Same as FDR': the rule returned a list in every partition, so both columns estimate the same quantity."
- *Supplementary Table S8* caption: "the top-20% truncation row repeats the estimate of Table 2, but its interval comes from a separate bootstrap draw and can differ from Table 2 in the third decimal."
- *Table 4*: intervals "only for datasets with at least three units" ("Barley … 0.098 [n/a]").
- Plug-in E2 FDR has an interval: "0.094 (0.081–0.109)".

**Proposed status: partially addressed.** Remaining: (i) Figure 3 still draws bootstrap bars for the two-unit datasets (barley, soybean), against Table 4's rule, and its caption ("absent where a dataset has one unit") states a different threshold (general problem 3); (ii) Supplementary Tables S7 and S9 still bootstrap truncation separately at α = 0.1 and 0.2 ("0.510 (0.469–0.551)" vs "0.510 (0.466–0.552)"), without the note S8 has (general problem 5).

## R00-24 (MINOR). Wording and labels

**Response and changes.**
- "Section numbers below refer to these questions" removed; "dataset-trait units" no longer occurs; species names replace code names in Tables 1 and 4 and Figure 3 ("Wheat", "Common bean", "Loblolly pine").
- *Figure 4* caption: "Development data. **(A)** Pre-registered sensitivity analysis (E6): … **(B)** Exploratory analysis added after the release (not pre-registered): …".

**Proposed status: partially addressed.** Remaining: Table 3 still uses the undefined codes "WCS-r" and "WBH-r", and the CS-z variant has three different labels across tables (general problem 4); "wheatG" and other code names remain in the Supplement (general problem 6).

## R00-25 (MINOR). Access-log description vs log

**Reviewer.** Add a table mapping log entries to jobs (cache build, E1, E2, E3, E5, E5 re-run); state that intervening commits changed no analysis code and that the streaming reader gave identical output.

**Response and changes.**
- *Supplementary Methods S1*: the 87 entries grouped by run, with the analysis-code changes during each run ("streaming genotype reader (15x faster, identical output; test); lock-safe access log; abort+restart release attempt 1 (unsafe concurrent cache build)" for release v1; "none" for the E5 re-run and Amendment 3).
- A second table breaks the 49 release-v1 entries down by job: "aborted attempt 1 (outputs discarded unread) | 6", "locked-data cache construction (genotype caches; no model fitted) | 7 | barley 2, …", "release run (E1, E2, E3, E5; one entry per experiment and dataset) | 36"; "Barley appears twice under cache construction because the first cache-build attempt left no output and was repeated." Barley's seven entries are therefore 1 aborted + 2 cache + 4 experiments.
- *Methods*: "every access to locked data was logged automatically (87 log entries, including cache construction) … a first attempt was aborted after six units for a technical reason and its outputs were discarded unread".

**Proposed status: addressed.** (The run label "(PREREGISTRATION Deviation 3)" in the first table should read "Deviation 3"; general problem 6.)

## R00-26 (MINOR). Figure 4B intervals; relatedness coefficient sign

**Reviewer.** Use group-clustered intervals; discuss the positive relatedness coefficient conditional on mean shift.

**Response and changes.**
- Cluster bootstrap over the 194 distinct development groups in scripts/mechanism_x1.py and Figure 4B (see R00-06).
- *Results*: "Relatedness to the remaining lines had almost no marginal association (ρ = -0.02), and in a regression on both quantities its coefficient (0.027 per standard deviation, -0.003–0.055, against 0.067, 0.049–0.087, for the shift) was small and its interval included zero." (mechanism_X1.json, LGO-CS: `beta_rel_ci` [-0.0033, 0.0548], `beta_shift_ci` [0.0491, 0.0871].) The earlier speculative explanation of a positive sign was dropped because the clustered interval includes zero.
- *Limitations*: "the mechanism analysis of group-level failures is exploratory, used development data only, and its correlations treat group × trait evaluations as independent."

**Proposed status: addressed.**

## R00-27 (MINOR, informational). Placeholders only humans can fill

**Reviewer.** Repository URL and DOI; CRediT; funding; AI model and version; author names, affiliations, corresponding author; page-1 counts.

**Response and changes.**
- manuscript/AUTHOR_VERIFICATION_CHECKLIST.md lists: AI model name and version; author names, affiliations, CRediT, funding, corresponding author; public repository with Zenodo DOI; deposit of the pre-registration, lock and access log with DOI cited in Methods (R00-08); related-manuscript details in the cover letter (R00-09); similarity check; "Fill every placeholder in the cover letter (09_cover_letter.md), including suggested reviewers".
- Page-1 counts are generated by scripts/assemble_manuscript.py ("Word count (Introduction to Discussion): 7240. Figures: 7. Tables: 4.").
- Placeholders remain, bracketed, in 07_backmatter.md, 09_cover_letter.md and the title-page block.

**Proposed status: partially addressed (routed to humans; stays open until the authors fill the placeholders).** Everything that can be routed is now on the checklist.

---

## Summary table

| id | severity | proposed status | remaining work |
|---|---|---|---|
| R00-01 | FATAL | addressed | Optional: list-size distribution for all rules as an S8 panel (now only in results/release/list_sizes.csv and, for LGO-CS, in the text); re-assemble Manuscript.md |
| R00-02 | FATAL | not addressed (pending E4 completion) | Finish Amendment 2 run (restarted 2026-12-02 ~08:56 UTC, 0/18 at restart); fill {{e4.text}}, {{e4.cs_shared_sentence}}; regenerate and cite Supp. Table S1; update abstract/Conclusion if LGO-CS fails with RKHS/LightGBM |
| R00-03 | MAJOR | addressed | – |
| R00-04 | MAJOR | addressed | Optional wording: "at α = 0.2" in the abstract's E1 sentence |
| R00-05 | MAJOR | addressed | Rephrase "two of them with only two traits" (Limitations, Fourth) |
| R00-06 | MAJOR | addressed | – |
| R00-07 | MAJOR | addressed | Response should note plug-in at shifted thresholds was replaced by matched-size truncation |
| R00-08 | MAJOR | partially addressed (human) | Deposit plan/lock/access log with DOI and cite it; correct S2's "reworded" claim or finish the rewording |
| R00-09 | MAJOR | partially addressed (human) | Authors fill related-manuscript details and confirm no overlap; run similarity check (no REVIEW/similarity_report.md) |
| R00-10 | MODERATE | partially addressed | Remove "lco0–lco4", raw run descriptions, repository paths and code names from Supp. Methods S1/S2 and Results S1 |
| R00-11 | MODERATE | addressed | – |
| R00-12 | MODERATE | addressed | – |
| R00-13 | MODERATE | addressed | – |
| R00-14 | MODERATE | addressed | – |
| R00-15 | MODERATE | addressed | (No mixed model; dataset-level analysis labelled post hoc, with gating role in Table 3 caption) |
| R00-16 | MODERATE | partially addressed | Abstract 367 words (> 350 working limit); re-assemble Manuscript.md (missing bd47113 paragraph; again after E4) |
| R00-17 | MODERATE | addressed | – |
| R00-18 | MINOR | addressed | Cite Supp. Table S1 in the E4 paragraph |
| R00-19 | MINOR | addressed | – |
| R00-20 | MINOR | addressed | – |
| R00-21 | MINOR | addressed | – |
| R00-22 | MINOR | addressed | – |
| R00-23 | MINOR | partially addressed | Fig 3: suppress bars for < 3 units and fix caption; S7/S9: one truncation interval per scenario or a note |
| R00-24 | MINOR | partially addressed | Table 3: replace WCS-r/WBH-r with defined names; unify CS-z label across tables |
| R00-25 | MINOR | addressed | ("PREREGISTRATION Deviation 3" label → "Deviation 3") |
| R00-26 | MINOR | addressed | – |
| R00-27 | MINOR | partially addressed (human) | Authors fill all placeholders listed in the checklist |

## Addendum (2026-12-02, after independent verification REVIEW/verification_R00.md: 18 closed, 8 partial)

Changes made in response to the verifier's remaining items (statuses are for the verifier to set):

- **R00-01 (list sizes, α sweep).** New Supplementary Table S10 gives the size distribution of returned lists (median, IQR, 90th percentile, share of one-line and ≤ 3-line lists) for every rule, both scenarios, α = 0.1 and 0.2 (from results/release/list_sizes.csv). Results now cites S10 and Supplementary Table S8(a) as the display of returned-list FDR across α = 0.05–0.3, and states that for every conformal calibration design the returned-list FDR exceeded α at every level, under random splits and under shift (checked against results/release/e7_frontier.csv).
- **R00-03 (Conclusion).** The Conclusion no longer says the cross-conformal rule "controls" the FDR; it says the average FDR was kept at or near the nominal level and that the rule did not robustly meet the unit-level part of the criterion under shift.
- **R00-10 (workflow residue).** Supplement builder now removes the internal run labels ("Exploratory vN — development pool only."), replaces "because the earlier session ended during the run" by "because the run was interrupted", "(PREREGISTRATION Deviation 3)" by "(Deviation 3, Supplementary Methods S2)", and the dataset code "wheatG" by "wheat" except where the code is defined. Deviation 9 is written without workflow language.
- **R00-12 (local calibration).** New post hoc script scripts/e3_returned_lists.py (results/release/e3_returned_lists.csv): pooled FDR of returned lists, weighted by non-empty partitions, with a cluster bootstrap over distinct groups. At α = 0.2: m = 10, 0.387 (0.329–0.475); m = 20, 0.388 (0.327–0.502); LGO-CS on all new-group evaluations, 0.346 (0.306–0.396). Added to Results and as a column of Supplementary Table S4. Results and the S4 caption now state that the local-versus-LGO comparison is matched on group and trait, not on candidate lines, and why a line-matched comparison would need a re-run (per-line predictions were not stored).
- **R00-23 (intervals).** CIs added to every estimate in the abstract (abstract 348 words). Methods (Statistical analysis) now states that every pooled estimate quoted without an interval has it in the table or figure cited in the same paragraph; the four Results paragraphs listed by the verifier each cite such a table.
- **New inconsistencies found by the verifier.** Methods now says CS-z results appear in Tables 2 and 3 and Supplementary Tables S2–S3; CS-z has one label everywhere ("CS, standardised-margin score (CS-z)"). The S7–S9 column is renamed "Share of units with CI > α". Supplementary Table S1 (E4) will be cited in the E4 paragraph once E4 finishes (R00-02).
- **Still with the authors (human):** R00-08 deposit/DOI, R00-09 related-manuscript details, R00-27 placeholders. R00-09 similarity check: to be run as scripts/similarity_check.py before the next cycle.

## Addendum 2 (session 7): fixes after verification pass 2

- **R00-03.** Figure 2 caption now says that points on or below the line satisfy only the first of the three parts of the validity criterion; the Introduction says the amended rule "kept the pooled error at the target but did not robustly meet the pre-registered limit for individual dataset and trait combinations".
- **R00-10.** Remaining internal wording removed from the Supplement (run descriptions in Supplementary Results S1, the repository paths in the leakage audit are now identified as repository files).
- **R00-12.** Local calibration is compared with LGO-CS on exactly the same group × trait evaluations for each m (204 evaluations in 36 groups for m = 10, 122 in 31 groups for m = 20), for power and for the FDR of returned lists, with cluster-bootstrap intervals over groups (scripts/e3_returned_lists.py → results/release/e3_returned_lists.csv). Local calibration is described as split conformal selection calibrated on the target group's lines, not as RM-CS (Results, Figure 5 caption, Supplementary Table S4).
- **R00-23.** Every E3 power quoted in the text now has an interval; the per-grouping RM-CS values cite Supplementary Table S3 and the independent-dataset value has a dataset-level interval and cites Supplementary Table S7; Supplementary Tables S2 and S3 state that α-independent rules are bootstrapped separately per α.
- **New items raised by the verifier.** (1) Table 2 now lists truncation and plug-in in each α block with the same estimate and a verdict judged against that α; plug-in under new-group shift fails at α = 0.1 and meets the criterion at α = 0.2. (2) Supplementary Table S8(c) explains that its training-threshold rows repeat the main analysis with an independent bootstrap of unit intervals, so the LGO-CS count can differ by one unit (7 instead of 6 of 124), consistent with the seed-stability analysis. (3) The Supplementary Table S10 note no longer claims that S8(a) covers every rule. (4) Local-calibration label corrected (see R00-12). (5) The LGO-CS versus size-matched truncation comparison is stated as a signed difference (LGO-CS minus truncation).

## Addendum 3 (session 8, after verifier pass 3)
- R00-12: Results now give the share of partitions returning a list for both local designs (9% with m = 10, 15% with m = 20) next to LGO-CS on the same evaluations (32%, 31%), from results/release/e3_groups.csv.
- R00-23: the Methods sentence on intervals now limits the claim to estimates quoted in the Results, says the Discussion repeats them without intervals, and marks the interval-free table columns (FDR of returned lists, power by dataset in Table 4 and Supplementary Tables S2–S4, S8, S9) as descriptive.
- Also: the relatedness-weighted rules are now described as reducing the FDR "without meeting the criterion" (WCS-r pooled FDR 0.185 is below α; its unit-level part fails).

## Addendum 4 (session 9, after verifier pass 4)
- R00-12: closed by verifier pass 4.
- R00-23: (a) Methods now states that shares of units, groups, evaluations or partitions (including the share of partitions returning a list) are reported without intervals; (b) Results now print the interval for the Bayesian FDR rule's power under shift; (c) the size-matched truncation comparison now also cites Supplementary Table S8(b), which holds its interval.

## Addendum 5 (session 10, after verifier pass 5)
- R00-23: the Supplement no longer re-draws intervals for estimates that appear elsewhere. scripts/build_supplementary.py now prints, for every repeated estimate, the interval stored with the source of Table 2 (results/release/pooled_E1E2_allgroupings.csv): seven-plant unit intervals in Supplementary Table S7, all α-controlled rows and the top-20% truncation row of Supplementary Table S8(a). The all-nine-dataset rows of S7 print the S9 intervals. Truncation and plug-in carry one interval (the α = 0.2 draw, as in Table 2) in every α block of S2, S3, S6 and S9; the captions were corrected accordingly. The build checks that each point estimate matches its source before copying the interval. Only S8(c) still shows an independent re-draw of the main analysis; its caption states this and the consequence (7 vs 6 of 124 units). Manuscript build re-rendered (it pre-dated the session-9 edits).
- R00-23 (after verifier pass 6): Supplementary Table S7 now applies the same single-interval rule to truncation in every data stratum, for unit-level and dataset-level intervals (FDR, FDR of returned lists, power); the caption statement is therefore accurate. S8(c) caption now explains why its rows keep their own bootstrap draw (both threshold definitions resampled together).

## Addendum 5 (session 13): R00-02, score-model experiment E4 completed
- E4 (Amendment 2) is now complete: all 18 development units (wheat, rice, pine; six traits each), three score models (GBLUP, RKHS, LightGBM), random and new-group designs, LGO-CS added for every model. R = 20 instead of the pre-registered 50 remains disclosed (Deviation 5); resumable per-replicate checkpoints did not change any output (Deviation 9).
- Results ("Score model") now report E4 with 95% intervals: under random splits RM-CS and LGO-CS meet the criterion with every model and plug-in fails with every model; under new-group shift RM-CS fails with GBLUP and RKHS (RKHS 9 of 18 units above α), shared calibration fails with RKHS (3 of 18 units), and LGO-CS meets the criterion with all three models (FDR 0.109, 0.111, 0.082), again largely through abstention (returned-list FDR 0.41–0.48). Supplementary Table S1 rebuilt from the complete run (18 units, LGO-CS rows, FDR of returned lists).
- Discussion: the explanation of why shared calibration worked with GBLUP is now qualified by the RKHS failure, and LGO-CS is the only training-calibrated rule that met the criterion with every score model.
- The LGO-CS rows are post hoc (Amendment 2) and, for RKHS/LightGBM, fold models share hyperparameters tuned on all calibration folds; stated in Results and Methods.
- Verifier (session 13) fixes applied: S1 caption states 20 partitions (Deviation 5), skipped new-group partitions and post hoc/shared-hyperparameter LGO-CS rows; Methods and Results state that infeasible new-group E4 partitions were skipped (323 of 360; mean 17.9 per unit); Results states the RM-CS verdict per model (fails with GBLUP and RKHS, meets with LightGBM); Methods tuning sentence and Limitations "Sixth" mention hyperparameter sharing; Discussion notes that LightGBM also met the criterion with shared calibration.
