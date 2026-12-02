# Response to the R0 desk check (REVIEW/review_R00.md)

**Round:** R00 (Chief Editor desk check, 2026-12-01)
**Revision checked:** working tree at commit 6148dcd (R0 revision commits tagged `[P6.J R0]`, abcd308 to 6148dcd)
**Draft status:** author-side draft (MASTER_PROMPT J.3). Statuses below are *proposals*; only the independent verifier (J.3b) may set `closed` in REVIEW/issues.csv.

**Files checked.** manuscript/build/00–07 and 09 (rendered from manuscript/source by scripts/render_manuscript.py at 6089b4f; all numbers below are copied from these rendered files, from tables/release/*.md, from supplementary/Supplementary_Material.md or from results/release/*.csv), experiments/PREREGISTRATION.md (Amendments 2–3, Deviations 7–8, reproduced in Supplementary Methods S2), manuscript/AUTHOR_VERIFICATION_CHECKLIST.md, manuscript/references/.

**Problems found while checking that affect several items (must be fixed before the verifier pass):**

1. **manuscript/build/Manuscript.md is stale.** It was last assembled at 407f4d5 and still carries the old question title, the old unstructured abstract ("did so in the pooled analysis (0.121 …) with 5.6% of dataset-trait units"), "Section numbers below refer to these questions", "Figures: 6", "Supplementary Tables S1–S6" and the old Table 2/3 captions ("**Table2_main.**"). The per-section build files are current. scripts/assemble_manuscript.py must be re-run after E4 and its hard-coded sentence "Supplementary Tables S1–S6" changed to S1–S9.
2. **Table 2 contradicts the text on the primary verdict.** tables/release/Table2_main.md, row "New genetic group | 0.2 | LGO-CS": "Meets validity criterion: **yes**", whereas Results say "We therefore do not regard the criterion as met at α = 0.2" and Deviation 8 says the verdict "is reported as not met, whichever count the primary bootstrap seed gives". The flag must be changed (e.g. "borderline, not met; see text") or footnoted.
3. **The E1 stratum count includes the animal datasets.** Results: "0.0% and 0.0% of 16 units with re-drawn candidates". With the plant-only pool (Deviation 8) the independent E1 stratum has 14 units (results/release/strata_E1E2.csv, E1 independent: units 14). scripts/manuscript_numbers.py `e1_strat()` classifies every non-development dataset, including pig and oyster, as "redrawn"; it should drop the external datasets.

---

## R00-01 (FATAL). FDR control is reached through empty lists; the error of a returned list is about twice α

**Reviewer.** The pooled FDR of 0.121 for LGO-CS under new-group shift is reached because about 70% of runs return nothing; the mean FDP of returned lists is 0.405 at α = 0.2; median group-level power in E3 is 0. Asked for: P(R > 0), conditional FDP and list-size distributions in Tables 2, 4 and S4; a panel of conditional FDP against α; rewritten abstract ending, Practical use and Conclusion; discussion of pFDR and of the Bayesian rule as targeting a conditional quantity; optionally a fixed-k comparison.

**Response and changes.** We agree; this became the central finding of the revised paper.
- *Re-analysis (Amendment 3, A3.1)*: share of partitions with a list, mean FDP over non-empty partitions and list size per unit (results/release/unit_summary_E1E2.csv columns `cfdp`, `nsel_nonempty`).
- *Table 2* (tables/release/Table2_main.md) now has columns "Lists returned" and "FDR of returned lists [95% CI]": e.g. LGO-CS, new group, α = 0.2: "0.120 [0.104, 0.135] | 29% | 0.439 [0.397, 0.479]". *Table 4* has the same two columns by dataset; *Supplementary Table S4* has "Evaluations never selecting", "Of evaluations selecting: FDR > α" and "Of evaluations selecting: FDR of returned lists > α".
- *Figure 7C* (new): "the pale part of the bar is the average FDR … and the full bar is the FDR of returned lists"; Supplementary Table S8(a) gives returned-list FDR and mean list size for every rule at α = 0.05, 0.1, 0.2 and 0.3.
- *Results*, new section "Lists that are returned carry much more error than the target": "LGO-CS returned a list in 29% of partitions, and the mean false discovery proportion of those lists was 0.439 (0.397–0.479); for shared calibration the figures were 25% and 0.516, and for RM-CS 37% and 0.586 … The lists were short (median 4.5 lines for LGO-CS under shift)."
- *Title*: "Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift". *Abstract, Discussion*: "Their nominal level describes a long-run selection policy, not the error of the list in hand". The Practical use section was removed; the Discussion section "Average control and the error of a returned list" now says: "Reporting 'the FDR level at which the list was produced', as we had intended to recommend, would mislead." *Conclusion*: "Breeders should treat the nominal FDR of such rules as a long-run property of a selection policy, not as the error of the list in hand".
- *pFDR*: Introduction ("The error of a list that is actually returned, the positive FDR (Storey, 2002, 2003), can be much larger …"), Methods ("which estimates the positive FDR (Storey, 2003) … We call it the FDR of returned lists"), Discussion ("approaches FDR / P(list returned) (Storey, 2003): here 0.120 / 29% for LGO-CS under shift").
- *Fixed-k*: E7 truncation of exactly as many lines as each rule selected (Results: "Truncating exactly as many lines as a rule had selected in the same partition reproduced their error exactly").

**Proposed status: partially addressed.** Missing: (i) the *distribution* of list sizes requested for Tables 2, 4 and S4 is reported only as one median in the text and a mean in S8 — add median and IQR of list size (from `nsel_nonempty`) to Table 2 (scripts/make_tables.py) or to S7/S8; (ii) the Discussion does not yet "say plainly that the Bayesian rule targets a conditional quantity" — it attributes the Bayesian rule's reliable lists "only" to returning a list in 5% of partitions. Add one sentence in 04_discussion.md, "Comparison with model-based uncertainty": the Bayesian FDR rule bounds the posterior expected FDP of the list in hand, so its target is conditional, and it is calibrated only insofar as the GBLUP posterior is.

## R00-02 (FATAL). E4 unfinished, R = 20 vs 50, LGO-CS not tested beyond GBLUP

**Reviewer.** E4 reported on 11/18 units, with R = 20 against the pre-registered 50 and without LGO-CS; RKHS RM-CS FDR 0.355. Complete E4 (or record a dated amendment with justification), include LGO-CS as post hoc, report completely; or remove E4 and say all validity results are GBLUP-specific.

**Response and changes (pending E4 completion).**
- *Amendment 2* (experiments/PREREGISTRATION.md; Supplementary Methods S2, "Amendment 2 — 2026-12-01T22:42:35Z (post hoc …; development data only)"): E4 adds LGO-CS for GBLUP, RKHS and LightGBM in both designs; "For RKHS and LightGBM, hyperparameters are tuned once by the model's own inner CV … on all non-candidate lines, and the K fold models are refitted with these fixed hyperparameters … this is disclosed as a limitation"; all 18 units "are re-run from scratch with the original seeds"; R = 20 is kept with the justification "RKHS and LightGBM with inner CV take 12–80 min per unit at R = 20 on 4 CPU cores; R = 50 for all 18 units would take several days"; Deviation 5 records the original R = 20 change retrospectively.
- *Methods*, E4 paragraph, already describes the amendment: "After the release, LGO-CS was added for every score model (Amendment 2) … so the fold models are not fully independent of the labels of their own calibration fold." Limitations, "Sixth": "the score-model comparison was run on development data only and with 20 rather than the pre-registered 50 partitions."
- The re-run (`run_all.py --mode full --exp E4 --split-traits --workers 4`, launched at 6148dcd) is in progress.

**Proposed status: not addressed — pending E4 completion.** To do when the run finishes: analyse (`scripts/analyze.py --scope dev`); replace `{{e4.text}}` (03_results.md, "Score model") and `{{e4.cs_shared_sentence}}` (04_discussion.md, "Why the calibration design matters for average control") with text that reports all 18 units, all three models and LGO-CS (FDR, returned-list FDR, power, criterion), labelled post hoc for LGO-CS; regenerate Supplementary Table S1, which still shows the superseded 11-unit table ("Units 11", RKHS RM-CS "0.355 (0.272–0.450)", returned-list column "–"); if LGO-CS loses validity with RKHS or LightGBM, say so in the abstract and Conclusion and state that the shift results are GBLUP-specific.

## R00-03 (MAJOR). Title/abstract overstate success; H2b also failed in its validity part; RM-CS excess at α = 0.05 unreported

**Reviewer.** Retitle declaratively without claiming control; state in the abstract that neither rule met the criterion at α = 0.2 and that H2b failed in both parts; report the RM-CS excess at α = 0.05; replace "met the pooled criterion" by "pooled FDR ≤ α", one of three parts.

**Response and changes.**
- *Title* (00_abstract.md): "Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift" — declarative, no control claim.
- *Abstract*: "the pre-registered relationship-matched split did not control the FDR (0.215, 95% CI 0.203–0.227). Leave-group-out cross-conformal selection, added by amendment before the confirmatory run, kept the pooled FDR at 0.120 (0.104–0.135) but did not robustly meet the pre-registered limit on individual units."
- *Results*: "The amendment hypothesis H2b, which predicted that LGO-CS would meet the criterion at α = 0.1 and 0.2 and have more power than RM-CS, is therefore rejected in both parts at α = 0.2." RM-CS at α = 0.05: "0.074 (0.066–0.083) at α = 0.05".
- "pooled criterion" no longer occurs in the text; Discussion: "the rule added by amendment met the pooled part of the criterion but not, robustly, its unit-level part."

**Proposed status: partially addressed.** Missing: (i) Table 2 flags LGO-CS (new group, α = 0.2) as meeting the criterion ("yes"), contradicting the text (see general problem 2) — change the flag or add a footnote in scripts/make_tables.py; (ii) the abstract does not state that H2b was rejected, nor its power part (LGO-CS had less power than RM-CS) — add a clause to the Results paragraph of 00_abstract.md, e.g. "and had less power than the split rule, so the amendment hypothesis was rejected"; (iii) the α = 0.05 RM-CS value is given but not identified as an excess over α (0.074 > 0.05) — add "also above α".

## R00-04 (MAJOR). Abstract omits the E1 validity failure; explanation is post hoc

**Reviewer.** Add one abstract sentence reporting the E1 failure and that the explanation is post hoc; present the explanation as a hypothesis.

**Response and changes.**
- *Abstract*: "Conformal rules also failed the unit-level limit for random candidates, plausibly because candidate cohorts were fixed."
- *Results*, "Average FDR control under random splits": "Every conformal rule nevertheless failed the pre-registered unit-level part of the validity criterion: 11.7% of units for RM-CS and 14.3% for LGO-CS … A breakdown that was not pre-registered … we offer this as an explanation to be tested, not as a reason to set the pre-registered verdict aside."

**Proposed status: partially addressed.** The failure is now in the abstract and the Results frame the explanation as a hypothesis. Missing: the abstract does not say that the explanation is post hoc — change "plausibly because candidate cohorts were fixed" to e.g. "possibly, by a post hoc analysis, because candidate cohorts were fixed". Also fix the stratum count in the same Results paragraph ("16 units" should be the plant-only 14; general problem 3).

## R00-05 (MAJOR). Confirmation mostly from development datasets; only 16 independent units

**Reviewer.** Report the primary endpoints separately for locked lines of development datasets and for independent locked datasets, with dataset-level intervals; rephrase "confirmed"; preferably add new independent plant datasets.

**Response and changes.**
- *Supplementary Table S7* (new, "Primary endpoints by data stratum … (post hoc, Amendment 3)") gives FDR with unit and dataset-level CIs, lists returned, returned-list FDR and power for "locked lines of wheat, rice, pine" and "barley, bean, lentil, soybean", at α = 0.1 and 0.2, in both designs.
- *Methods*, "Test-set lock and development data": "For the locked 20% of wheat, rice and pine, only the candidates are new: training and calibration lines, traits and groups are those on which the rules were developed. Barley, common bean, lentil and soybean were never used for any decision, and we report them separately".
- *Results*: "On the four plant datasets never used for any decision (Supplementary Table S7), LGO-CS had an FDR of 0.094 (0.039–0.126, 14 units) and RM-CS 0.194 (0.166–0.229)"; returned lists "on the independent locked datasets 0.409 under shift".
- "confirmed" removed from the abstract ("locked lines and datasets were evaluated once"). Limitations, "Fourth": "the four independent plant datasets contributed 14 units, two of them with only two traits".

**Proposed status: partially addressed.** The required stratified re-analysis is done. Missing: (i) the Results intervals for the independent stratum (0.039–0.126; 0.166–0.229) are the two-stage dataset-level intervals (strata_E1E2.csv `fdr_lo2/fdr_hi2`; the unit intervals are 0.063–0.122 and 0.172–0.221) but are not labelled — add "dataset-level interval"; (ii) the recommended confirmation on new independent plant datasets was not done. Either run it (new pre-registered criteria and access log) or state in this response, and in Limitations "Fourth", why not (e.g. no further EasyGeSe plant set with group structure outside the maize set excluded for overlap).

## R00-06 (MAJOR). "360 individual new groups" are 64 groups × traits

**Reviewer.** Describe the unit as group × trait evaluations; report group-level summaries with traits nested; report the share above α among evaluations that selected; use group-clustered intervals in Figures 4B and 5.

**Response and changes.**
- *Results*, "Error within a particular new group": "E3 evaluated 50 distinct target groups, each with several traits (346 group × trait evaluations). Averaged over traits, the FDR of LGO-CS exceeded α = 0.2 in 20% of groups … LGO-CS never selected a line in 58% of evaluations; among the 145 evaluations in which it did, the group-level FDR exceeded α in 48% and the error of returned lists in 70%." (The group count is 50, not 64, because pig and oyster are no longer pooled; Deviation 8.)
- *Supplementary Table S4* reports "Groups", "Group × trait evaluations", "Groups with trait-averaged FDR > α" and the shares among selecting evaluations. "360" and "19.7%" no longer appear.
- *Figure 4B* caption and Results now state the intervals "treat the group × trait evaluations as independent and are therefore too narrow".

**Proposed status: partially addressed.** Missing: the requested group-clustered intervals for Figure 4B (and for any interval derived from E3) were not computed; the text only concedes they are too narrow. Compute a cluster bootstrap over distinct groups (scripts/mechanism_x1.py; fig4 in scripts/make_figures.py) and quote it. Also the Figure 5 caption says "dots are individual groups" while each value is a group × trait evaluation — correct to "dots are individual group × trait evaluations".

## R00-07 (MAJOR). Truncation and α-controlled rules compared at unmatched selection intensity

**Reviewer.** Add an FDR–power frontier (truncation at several fractions, plug-in at shifted thresholds, each rule across α); compare at matched FDR or matched list size; make truncation context, not the comparator.

**Response and changes.**
- *E7* (Amendment 3, logged locked access, same partitions and seeds): truncation at 1, 2, 5, 10 and 20%, and truncation of exactly as many lines as each rule selected (Methods, "E7 and E8, post hoc analyses on the locked data").
- *Figure 7A/B* (frontier) and *Supplementary Table S8(a)–(b)*.
- *Results*: "Under random splits the FDR of truncation fell from 0.510 for the top 20% to 0.363 for the top 5% and 0.294 for the top 1% … at the cost of power (0.510, 0.177 and 0.049). Under new-group shift it stayed between 0.654 and 0.680 at every fraction"; "Truncating exactly as many lines as a rule had selected in the same partition reproduced their error exactly, and nearly reproduced that of the Bayesian FDR rule (0.188 against 0.189 for returned lists) and of LGO-CS … lower than that of size-matched truncation by -0.030 under shift (dataset-level interval -0.061 to -0.010)".
- *Abstract*: returned lists had "nearly the same [error] as truncation of the same number of lines".

**Proposed status: addressed.** Note for the verifier: plug-in at shifted thresholds was not added to the frontier; the matched-size comparison answers the reviewer's question more directly, but the response should say so explicitly.

## R00-08 (MAJOR). Pre-registration not deposited; pig/oyster role changed without a deviation

**Reviewer.** Deposit the pre-registration, amendments, lock, split IDs and access log in a timestamped archive (OSF/Zenodo) and cite it; reproduce the pre-registration verbatim with its commit hash; record pig/oyster pooling as a deviation and give plant-only results.

**Response and changes.**
- *Supplementary Methods S2* now reproduces the study plan: "The study plan was committed to the project repository at 2026-11-30T02:43:09+00:00 (commit f6a78d3) … references to internal project files and workflow steps have been reworded for readability, and the verbatim file is experiments/PREREGISTRATION.md in the repository."
- *Deviation 8* (2026-12-01T23:16:59Z): "The release analysis nevertheless pooled them with the plant datasets in every primary estimate; no deviation recorded this. Pooled (primary) estimates are now computed on the seven plant datasets, as pre-registered", with disclosure that the effect on the LGO-CS count was known beforehand. Methods: "Pooled estimates use the seven plant datasets, as fixed in the test-set lock".

**Proposed status: partially addressed.** Missing: (i) deposit is not done (human action) — the Data availability statement still reads "[REPOSITORY URL AND ARCHIVED DOI — to be completed by the authors before submission]", and the checklist item covers the code repository but not a separate timestamped registration of the plan, lock and access log; add that item to manuscript/AUTHOR_VERIFICATION_CHECKLIST.md and cite the DOI in Methods; (ii) Methods says the plan "was committed to the public repository before the release run", which is not yet true — change to "the project's Git repository (made public with this article; archived at [DOI])"; (iii) S2 is "reworded", not verbatim as requested — either state that S2 is an edited copy and the verbatim file is in the archive with its DOI (once deposited), or reproduce it verbatim.

## R00-09 (MAJOR). Related conformal project in the same journal

**Reviewer.** Disclose the related manuscript in the cover letter (title, status, differences), cite it if relevant, confirm no shared text/figures/analyses.

**Response and changes.**
- *Cover letter* (09_cover_letter.md), "Originality and related work": "A related project by the same authors applies conformal methods to Genomes-to-Fields maize data [title, status and target journal to be completed by the authors]; to avoid any overlap, the maize set of the data collection used here was excluded before analysis. The two manuscripts address different questions, use disjoint data and share no text, figures or analyses [to be confirmed by the authors]."
- Methods keeps the disclosure of the maize exclusion; Supplementary Methods S2, Deviation 2 explains it.

**Proposed status: partially addressed.** Missing: (i) the title, status and target journal of the related manuscript and the confirmation of no shared text are placeholders, and they are not in manuscript/AUTHOR_VERIFICATION_CHECKLIST.md — add a checklist item; (ii) no text-similarity check against the related manuscript exists (MASTER_PROMPT I.2c; REVIEW/similarity_report.md is absent) — run scripts/similarity_check.py (or equivalent) against the sibling manuscript and record the result.

## R00-10 (MODERATE). Internal artefacts in the Supplementary Material

**Reviewer.** Remove "(none yet)", MASTER_PROMPT/novelty-iteration codes, the unnamed "benchmark scorer"; say who/what the scorer was and add it to the AI statement.

**Response and changes.**
- "(none yet)", "MASTER_PROMPT", "novelty iteration", "benchmark scorer" and "review-driven fixes" no longer occur in supplementary/Supplementary_Material.md (checked by search).
- The internal reviews are named: Deviation 4/6 "an internal pre-submission assessment by an AI agent"; Amendments 2–3 "response to an internal pre-submission review by an AI agent".
- *Generative AI statement*: Claude Code was used to "carry out internal pre-submission assessments and simulated peer reviews of the draft; several post hoc analyses and two corrections to the analysis code listed in the deviation log (Supplementary Methods S2) were prompted by these assessments."

**Proposed status: partially addressed.** Missing (minor): repository paths and code identifiers remain (e.g. "data/splits/", "`run_all.py` refuses to load …", "results/test_access_log.csv does not yet exist", "`gscs.data.trait_list`", "results/exploratory/dev_explore_v1–v5", "results/quick", "src/gscs/bundle.py"), and Supplementary Results S1 still prints raw internal labels ("EXPLORATORY v2 —", column codes "scen", "lco", "CS_hist+local", "mean_FDP"). Rewrite these in scripts/build_supplementary.py (plain descriptions; "the code repository" for paths; readable rule and column names).

## R00-11 (MODERATE). E5 tests only RM-CS; "just below α" includes 0.206

**Reviewer.** Re-run E5 with LGO-CS (post hoc) or restrict the conclusion; correct the wording.

**Response and changes.**
- *E8* (Amendment 3, A3.4) adds LGO-CS to E5 on the same partitions and simulated traits; Supplementary Table S5 has the LGO-CS rows.
- *Results*, "Phenotype versus genetic value": "LGO-CS at α = 0.2 had genetic FDRs of 0.010 to 0.077 and phenotypic FDRs of 0.037 to 0.134 … under new-group shift the ranges were 0.078 to 0.137 and 0.117 to 0.170 … RM-CS … on the genetic scale ranged over 0.170–0.205, exceeding α in one setting".
- *Discussion*: "exceeded it on the genetic scale in one of six settings"; Figure 6 caption: "Results for LGO-CS, added after the release, are in Supplementary Table S5."

**Proposed status: addressed.**

## R00-12 (MODERATE). Local calibration driven by p-value granularity; unmatched comparison

**Reviewer.** State the granularity bound; report P(R > 0) and conditional FDP for the local designs; compare with LGO-CS on the same groups and candidate lines; hybrid designs as future work.

**Response and changes.**
- *Results*: "With m calibration lines the smallest conformal p-value is 1/(m + 1), so with m = 10 no candidate can be selected at α = 0.1 unless nearly all candidates are, and lists were returned in only 9% of partitions at α = 0.2"; "at mean powers of 0.084 and 0.109, against 0.228 for LGO-CS on the same group × trait evaluations."
- *Supplementary Table S4*: local designs with "Evaluations never selecting" (m = 10, α = 0.2: 22%) and "Of evaluations selecting: FDR of returned lists > α" (96%). results/release/e3_groups.csv has the matched rows ("LGO-CS on local10 evaluations").
- *Discussion*: hybrid designs left "as an open problem", with a pointer to development runs (Supplementary Results S1). The abstract no longer claims that local calibration "restored per-group control".

**Proposed status: partially addressed.** Missing: the comparison is matched on group × trait evaluations but not on candidate lines (local designs use the remaining lines of the group; LGO-CS uses the whole group). Either say so explicitly in Results, or evaluate LGO-CS on the local designs' candidate lines (a re-run on locked data, post hoc and logged).

## R00-13 (MODERATE). Reference list defects

**Reviewer.** Full author lists or ten + et al.; disambiguate Bai 2025 and Montesinos-López 2025; fix species-name spacing, journal names, initials, the Biometrika year/volume.

**Response and changes (commit 78d565f; manuscript/build/06_references.md).**
- Author lists now run to ten names then "et al." (e.g. "Crossa, J., Pérez-Rodríguez, P., … Beyene, Y., et al. (2017)"; "Zhao, K., Tung, C. W., … Mezey, J., et al. (2011)").
- Only one Bai et al. 2025 (JCIM) and one Montesinos-López et al. 2025 (*Plants*) remain; the uncited ICML entry and the A. Montesinos-López entry were removed, so citations are unambiguous.
- "(Pinus taeda L.)", "(Zea mays L.)", "(Mangifera indica L.)" are correctly spaced; all G3 entries read "*G3: Genes, Genomes, Genetics*"; Jin and Candès is now "(2026) … *Biometrika* 113, asaf066", cited as "Jin and Candès, 2026".

**Proposed status: partially addressed.** One residual: initials are still inconsistent — Bates et al. (2023) lists "Candès, E." whereas every other entry has "Candès, E. J." Fix in manuscript/references/published_versions.csv or the override table in scripts/build_references.py.

## R00-14 (MODERATE). Missing methodological literature

**Reviewer.** Cite cross-conformal (Vovk 2015), Mondrian (Vovk et al. 2005), hierarchical conformal (Dunn et al. 2023), pFDR (Storey 2002, 2003), Bates et al. 2023, and relate LGO-CS to them.

**Response and changes.**
- *Introduction*: "the procedure is valid because conformal p-values satisfy the positive dependence condition under which the Benjamini–Hochberg procedure controls the FDR (Bates et al., 2023)"; "the positive FDR (Storey, 2002, 2003)"; "Mondrian conformal prediction calibrates within each category (Vovk et al., 2005) … prediction sets for two-layer hierarchical data treat groups as the exchangeable units (Dunn et al., 2023) … cross-conformal prediction (Vovk, 2015) and the jackknife+ (Barber et al., 2021) reuse every labelled unit".
- *Discussion*: LGO-CS "is the same idea as cross-conformal prediction (Vovk, 2015) and the jackknife+ (Barber et al., 2021) applied with groups as the exchangeable units, as in prediction sets for hierarchical data (Dunn et al., 2023). Like those methods it loses the exact finite-sample guarantee".
- All six references are in manuscript/references/verification.csv (Crossref, verified; Vovk 2005 via Crossref book DOI plus publisher page).

**Proposed status: addressed.**

## R00-15 (MODERATE). Correlated units treated as independent; verdict hinges on one unit; Table 3 CI vs p

**Reviewer.** Add a hierarchical analysis as co-primary (mixed model or dataset-level summaries); apply dataset-level resampling to the Table 3 tests; report units allowed and observed and stability across bootstrap seeds; reconcile median CI with the Wilcoxon p or report Hodges–Lehmann.

**Response and changes.**
- *Two-stage bootstrap* (datasets, then units) for pooled estimates (Results, e.g. LGO-CS "0.120 (0.104–0.135; dataset-level interval 0.099–0.137)"; Supplementary Table S7) and for the paired LGO-CS comparisons (results/release/paired_E2_twostage.csv; Results: "with resampling of datasets the interval for the mean difference was -0.083 to 0.001").
- *Seed stability*: "across 20 bootstrap seeds the count ranged from 6 to 7 of 124 units (median 7) against an allowance of 6 … We therefore do not regard the criterion as met at α = 0.2" (results/release/unit_count_stability.csv).
- *Table 3* now reports the Hodges–Lehmann estimate with a bootstrap CI and the mean difference; LGO-CS vs RM-CS, new group, α = 0.2: "-0.037 [-0.059, -0.015] | -0.04 | 0.0025 | 0.025", so CI and p agree. Caption: "Units are treated as independent; intervals with resampling of datasets are given in the text for the comparisons involving LGO-CS."
- Deviation 6 (500 → 2,000 resamples) is disclosed in S2.

**Proposed status: partially addressed.** Missing: (i) the hierarchical analysis is reported as a sensitivity analysis, not as co-primary, and no mixed model with a dataset random effect was fitted; (ii) dataset-level resampling covers only the three LGO-CS comparisons, not the whole Holm family in Table 3, and the Wilcoxon/Holm p-values remain unit-level; (iii) Table 2 still marks LGO-CS α = 0.2 as "yes" (general problem 2). Fix: extend scripts/revision_r00.py to the full family (add a dataset-level column to Table 3) or state in Methods why unit-level tests remain primary; fix the Table 2 flag.

## R00-16 (MODERATE). Missing or misplaced journal elements

**Reviewer.** Page-1 counts, title-page block, keywords after abstract, structured abstract if required, Supplementary Material section, proper "Table 1." captions at the end.

**Response and changes.**
- scripts/assemble_manuscript.py (commit 407f4d5) builds Manuscript.md with an author/affiliation/correspondence placeholder block, "Word count (Introduction to Discussion): … Figures: … Tables: …", keywords directly after the abstract, a "Supplementary material" section, figure captions and tables at the end.
- *Structured abstract* (00_abstract.md): "**Introduction:** … **Methods:** … **Results:** … **Discussion:** …" (342 words by my count, within the 350-word working limit).
- *Table captions* in tables/release now read "**Table 1.** Datasets analysed …", "**Table 2.** False discovery rate (FDR), share of partitions …", etc.

**Proposed status: partially addressed.** Missing: manuscript/build/Manuscript.md has not been re-assembled since 407f4d5 and still shows the old title, abstract, "Figures: 6" and "**Table2_main.**" captions; scripts/assemble_manuscript.py hard-codes "Supplementary Tables S1–S6" (there are now S1–S9). Change that string (or derive it from the supplement) and re-run render → make_tables → assemble after E4.

## R00-17 (MODERATE). Animal datasets in the primary estimates

**Reviewer.** Make the primary analysis plant-only; show pig and oyster as external checks; update abstract counts.

**Response and changes.**
- Deviation 8; Methods: "Pooled estimates use the seven plant datasets … pig and oyster are external checks reported by dataset".
- *Abstract*: "On seven public plant datasets (77 traits), with two animal datasets as external checks". Table 2: "77 units with random splits, 124 with a new genetic group". Table 4 rows "Pig (external)", "Eastern oyster (external)"; Figure 3 caption: "pig and oyster (asterisks) are external non-plant checks that are not part of the pooled estimates"; Supplementary Table S9 gives the all-dataset pool.

**Proposed status: partially addressed.** One residual: the E1 stratum in Results ("0.0% and 0.0% of 16 units with re-drawn candidates") still counts pig and oyster (general problem 3). Fix `e1_strat()` in scripts/manuscript_numbers.py to exclude external datasets and re-render.

## R00-18 (MINOR). Table/figure citations; duplicate TableS files

**Reviewer.** Cite Table 4 and Figure 3 in Results; cite S4–S6; remove duplicate TableS files.

**Response and changes.** Results now cite "Results varied between datasets (Figure 3, Table 4)", "Supplementary Table S4" (E3), "Supplementary Table S5" (E5), "Supplementary Table S6" (E6), and S3, S7, S8, S9.

**Proposed status: partially addressed.** Missing: tables/release/TableS_summary_E3.md/.csv and TableS_summary_E5.md/.csv still exist alongside Supplementary Tables S4–S5. Delete them or stop scripts/make_tables.py from writing them. (Supplementary Table S1 will be cited in the E4 paragraph once written.)

## R00-19 (MINOR). Threshold definition; admixed rice group

**Reviewer.** State the threshold exactly; sensitivity with c from all non-target lines; justify the admixed group.

**Response and changes.**
- *Methods*, "Breeding decision and error rates": "In the new-group scenario the training lines are those of the training groups of the relationship-matched split, and the same threshold is used for every rule in a partition; a sensitivity analysis computed c from all non-candidate lines instead."
- *E7(iii)* and Results: "Defining the threshold c on all non-candidate lines instead of the training lines changed no verdict (post hoc, Supplementary Table S8; LGO-CS 0.115, RM-CS 0.206 at α = 0.2)."
- *Methods*, "Data": "We kept the admixed accessions as a group of their own because they are a recognisable class of breeding material, lines of mixed ancestry, and a selection rule should be judged on them as well."

**Proposed status: addressed.**

## R00-20 (MINOR). Question title

**Response and changes.** New declarative title (see R00-03): "Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift".

**Proposed status: addressed** (Manuscript.md must be re-assembled to carry it; see R00-16).

## R00-21 (MINOR). Pine family count

**Reviewer.** Explain 71/63 vs 61; state which families entered E2 and E3.

**Response and changes.** *Methods*, "Data": "The original study describes 61 families; the published pedigree contains no reciprocal crosses, and we could not determine from the released files why it lists more parent pairs, so we used every listed pair as a family (pairs with one or two trees can only be drawn as part of a four-family candidate set)."

**Proposed status: partially addressed.** The discrepancy is explained honestly and E2 eligibility is clear. Missing: which families entered E3 is not stated in Methods (the plan, S2 §3, uses "pine: each of 10 fixed random 4-family sets" and an eligibility of ≥ 30 lines). Add one sentence to the E3 paragraph of 02_methods.md.

## R00-22 (MINOR). Software versions; AI disclosure in Methods

**Response and changes.** *Methods*, "Statistical analysis": "All analyses used Python 3.13.18 with NumPy 2.5.3, pandas 3.0.5, SciPy 1.18.1, scikit-learn 1.9.1 and LightGBM 4.7.0 … The analysis code was written with the assistance of a generative AI tool (see the Generative AI statement). It was checked by unit tests of the data partitions …, of the selection rules and of determinism, by a quick mode that runs every code path, and by an automated leakage audit".

**Proposed status: addressed.**

## R00-23 (MINOR). Inconsistent or degenerate intervals

**Reviewer.** Bootstrap α-independent rules once; "n/a" for datasets with < 3 units; an interval for every estimate in the text.

**Response and changes.**
- Table 2 shows truncation and plug-in once per scenario (α column "–"); caption: "do not depend on α and are shown once".
- Table 4: "confidence intervals … are given only for datasets with at least three units", e.g. "Barley … 0.098 [n/a]".
- Plug-in E2 FDR now has an interval: "0.094 (0.081–0.109)".

**Proposed status: partially addressed.** Remaining inconsistencies: (i) the same truncation estimate still carries two intervals in one Table 2 row ("0.510 [0.470, 0.553]" as FDR and "0.510 [0.467, 0.551]" as FDR of returned lists) and a third in S8(a) ("0.510 (0.468–0.554)"); likewise LGO-CS power 0.312 is "(0.274–0.353)" in Table 2 and "(0.272–0.352)" in S8 — reuse one bootstrap per estimate; (ii) Figure 3 still draws bootstrap error bars for two-unit datasets (barley, soybean); scripts/make_figures.py `fig3_power` should suppress bars for < 3 units, matching Table 4, and the caption should say so.

## R00-24 (MINOR). Wording and labels

**Response and changes.** "Section numbers below refer to these questions" removed (contribution paragraph now points to figures and tables); "dataset-trait units" no longer occurs; species names replace code names in Table 1 ("Wheat", "Common bean", "Loblolly pine"), Table 4 and Figure 3 (scripts/make_figures.py `names` map).

**Proposed status: partially addressed.** Missing: Figure 4 caption still opens "**Figure 4.** Development data (exploratory)." although panel A is the pre-registered E6 sensitivity analysis. Change to e.g. "Development data. (A) Pre-registered sensitivity analysis E6 … (B) Exploratory analysis …" in 05_figure_captions.md.

## R00-25 (MINOR). Access-log description vs log

**Reviewer.** Add a table mapping log entries to jobs (cache build, E1, E2, E3, E5, E5 re-run); state that intervening commits changed no analysis code and that the streaming reader gave identical output.

**Response and changes.**
- *Supplementary Methods S1*: a table grouping the 87 entries by run, with first/last access, entries, datasets, commits recorded and "Analysis-code changes during the run": "confirmatory release v1 … 49 entries … 9 commits … streaming genotype reader (15x faster, identical output; test); lock-safe access log; abort+restart release attempt 1 (unsafe concurrent cache build)"; "E5 re-run … 9 … none"; "Amendment 3 (post hoc, internal review) … 29 … none".
- *Methods*: "every access to locked data was logged automatically (87 log entries, including cache construction) … a first attempt was aborted after six units for a technical reason and its outputs were discarded unread".

**Proposed status: partially addressed.** Missing: the mapping is per run, not per job. Within "confirmatory release v1" the 49 entries (barley alone appears 7 times, at five commits) are not broken down into cache builds, E1, E2, E3 and E5, and the three barley cache builds the reviewer noted are not explained. Add a per-job breakdown (or a "job" column derived from the log's `what`/`note` fields) in scripts/build_supplementary.py.

## R00-26 (MINOR). Figure 4B intervals; relatedness coefficient sign

**Reviewer.** Use group-clustered intervals; discuss the positive relatedness coefficient conditional on mean shift.

**Response and changes.**
- *Results*: "Relatedness to the remaining lines had almost no marginal association (ρ = -0.02), but in a regression on both quantities its coefficient was positive (0.027 per standard deviation, 0.010–0.043, against 0.067 for the shift): among groups with the same mean shift, those more closely related to the training lines had a higher error, possibly because the model then ranks their non-superior lines confidently high. These intervals treat group × trait evaluations as independent and are therefore too narrow."
- Figure 4 caption states the same; Limitations: "treats group × trait evaluations as independent".

**Proposed status: partially addressed.** The sign is now discussed. The clustered intervals were not computed (same fix as R00-06: cluster bootstrap over distinct groups in scripts/mechanism_x1.py and fig4 in scripts/make_figures.py).

## R00-27 (MINOR, informational). Placeholders only humans can fill

**Reviewer.** Repository URL and DOI; CRediT; funding; AI model and version; author names, affiliations, corresponding author; page-1 counts.

**Response and changes.**
- manuscript/AUTHOR_VERIFICATION_CHECKLIST.md lists: "Generative AI statement …: fill in the exact model name and version"; "Fill in author names, affiliations, CRediT contributions, funding and corresponding author"; "Make the code repository public and archive a release on Zenodo; insert URL and DOI in the Data Availability Statement".
- Page-1 counts are generated automatically by scripts/assemble_manuscript.py (no human input needed once re-assembled).
- Placeholders remain, clearly bracketed, in 07_backmatter.md and the title-page block.

**Proposed status: partially addressed (routed to humans; stays open until filled).** Not yet routed: the cover-letter placeholders (related-manuscript title/status/journal and the no-overlap confirmation, suggested reviewers, date, signatories) and the separate timestamped registration of the pre-registration, lock and access log (R00-08). Add these items to the checklist.

---

## Summary table

| id | severity | proposed status | remaining work |
|---|---|---|---|
| R00-01 | FATAL | partially addressed | List-size distribution (median/IQR) in Table 2 or S7/S8; one Discussion sentence that the Bayesian rule targets a conditional (posterior) FDP |
| R00-02 | FATAL | not addressed (pending E4 completion) | Finish Amendment 2 run (18 units, LGO-CS all models); fill {{e4.text}}, {{e4.cs_shared_sentence}}; regenerate Supp. Table S1; update abstract/Conclusion if LGO-CS fails with RKHS/LightGBM |
| R00-03 | MAJOR | partially addressed | Fix Table 2 "yes" flag for LGO-CS α = 0.2 (new group); add H2b rejection (incl. power part) to abstract; flag RM-CS 0.074 at α = 0.05 as above α |
| R00-04 | MAJOR | partially addressed | Abstract: say the fixed-cohort explanation is post hoc; correct "16 units" to plant-only count |
| R00-05 | MAJOR | partially addressed | Label independent-stratum intervals as dataset-level; add new independent plant datasets or justify not doing so |
| R00-06 | MAJOR | partially addressed | Group-clustered intervals for Fig 4B/E3; Fig 5 caption "dots are … evaluations" |
| R00-07 | MAJOR | addressed | (Response should note plug-in at shifted thresholds was replaced by matched-size truncation) |
| R00-08 | MAJOR | partially addressed | Deposit plan/lock/access log with DOI (human; add to checklist); fix "public repository" wording; S2 verbatim or labelled as edited copy |
| R00-09 | MAJOR | partially addressed | Fill related-manuscript details (human; add to checklist); run similarity check vs sibling manuscript |
| R00-10 | MODERATE | partially addressed | Remove repository paths/code identifiers and raw column codes from Supp. S1, S2, Results S1 |
| R00-11 | MODERATE | addressed | – |
| R00-12 | MODERATE | partially addressed | State that local and LGO-CS candidate lines differ, or re-evaluate on identical candidates |
| R00-13 | MODERATE | partially addressed | Bates et al. 2023: "Candès, E." → "Candès, E. J." |
| R00-14 | MODERATE | addressed | – |
| R00-15 | MODERATE | partially addressed | Dataset-level resampling for full Table 3 family (or justify unit-level primary); mixed model or explicit reason; Table 2 flag |
| R00-16 | MODERATE | partially addressed | Fix "S1–S6" in assemble_manuscript.py; re-run render/tables/assemble after E4 |
| R00-17 | MODERATE | partially addressed | Exclude pig/oyster in `e1_strat()` (manuscript_numbers.py) |
| R00-18 | MINOR | partially addressed | Delete duplicate TableS_summary_E3/E5 files |
| R00-19 | MINOR | addressed | – |
| R00-20 | MINOR | addressed | (Carried into Manuscript.md on re-assembly) |
| R00-21 | MINOR | partially addressed | State E3 pine family sets and eligibility in Methods |
| R00-22 | MINOR | addressed | – |
| R00-23 | MINOR | partially addressed | One bootstrap per estimate (Table 2 vs S8); suppress Fig 3 bars for < 3 units |
| R00-24 | MINOR | partially addressed | Fig 4 caption: A pre-registered E6, B exploratory |
| R00-25 | MINOR | partially addressed | Per-job breakdown of the 49 release-v1 log entries; explain repeated barley cache builds |
| R00-26 | MINOR | partially addressed | Group-clustered intervals (same fix as R00-06) |
| R00-27 | MINOR | partially addressed (human) | Add cover-letter placeholders and pre-registration deposit to the checklist; humans fill all placeholders |
