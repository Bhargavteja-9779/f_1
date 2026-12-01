# Desk check R0: Chief Editor, Frontiers in Plant Science (Plant Breeding)

**Manuscript:** "How many genomically selected lines are truly superior? Controlling false discoveries when candidates come from new genetic groups" (Original Research)
**Round:** R00 (desk check)
**Date:** 2026-12-01
**Material read:** manuscript/build/00–07, figures/release/Fig1–Fig6 (PNG), tables/release/Table1–Table4 (+ TableS_summary_E3), supplementary/Supplementary_Material.md, journal_selection/author_guidelines.md, run_all.py, src/gscs/experiments.py, results/release/*.csv(.gz), results/test_access_log.csv, and the git metadata of the commits named in the access log. I did not open STATE/, REVIEW/ (other than writing this file), benchmark/, literature/, manuscript/source/ or experiments/.

## 0. Summary of the desk assessment

The topic fits the section. The question it asks, what share of a genomic selection list is truly superior, is relevant to breeders, and the authors report failed hypotheses more openly than most submissions do. The submission is still not ready for review, for two reasons that cannot be fixed with wording alone.

1. **The headline practical claim does not hold when checked against the authors' own result files.** The FDR of 0.121 for LGO-CS under new-group shift is reached mainly because 70% of runs return an empty list. I recomputed the mean false discovery proportion over the runs that did return a list, using results/release/raw_results_E1E2.csv.gz. For LGO-CS it is **0.405 at α = 0.2** (unit-weighted 0.444; 90% of units above α). The median group-level power in E3 is 0. A breeder who receives a list from this rule should expect about 40% of it to be wrong, not "the error he chose".
2. **One secondary experiment is unfinished.** Score models (E4) are reported on 11 of 18 units "at the time of writing", with fewer partitions than pre-registered and without the recommended rule. That experiment is also the only evidence that the recommended rule's validity does not depend on GBLUP shrinkage. The kernel model in it already more than doubles the FDR of the split rule (0.355).

Several MAJOR problems add to these. The title and abstract frame the amended rule as "controlling" the FDR, although it failed the pre-registered three-part criterion at the primary α. The abstract leaves out the E1 validity failure. The "confirmatory" evidence comes mostly from the lines of the development datasets. The "360 individual new groups" are in fact 64 groups crossed with traits. The truncation comparator is not matched in selection intensity. The pre-registration cannot be verified because it is not deposited anywhere. Finally, the supplement discloses a related project from the same pipeline that also targets this journal.

**Recommendation: Desk reject. A resubmission is encouraged once the FATAL and MAJOR issues below are fixed.**

### Word and format checks performed by the editor
- Main text (Introduction through Discussion, excluding headings, captions, tables, references and back matter): **6,185 words**, within the 12,000-word limit for Original Research.
- Abstract: **303 words** (working limit 350), single paragraph, unstructured, no references. Abbreviations used: FDR, CI.
- Keywords: 8, within the 5–8 range, but placed in the back matter instead of after the abstract.
- Section order: Abstract, Introduction (no subheadings, as required), Materials and methods, Results, Discussion (with a Conclusion subsection), Keywords, Data availability, Ethics, Author contributions, Funding, Conflict of interest, Generative AI statement, Acknowledgements, References. A "Supplementary Material" statement section and the page-1 word, figure and table counts are missing.
- Citation cross-check: every author–year citation in the text matches an entry in the list. One list entry (Bai et al. 2025, *Multivariate Conformal Selection*) cannot be told apart from Bai et al. 2025 (JCIM), and the two Montesinos-López et al. 2025 entries collide in the same way (see R00-13).

---

## 1. Issues

### R00-01: FATAL. FDR control is reached through empty lists; the error of a list a breeder actually receives is about twice α
- **Location:** Abstract (last two sentences); Results "Under new-group shift the calibration design decides validity"; Discussion "Practical use" and "Conclusion"; Table 2; Figures 2, 3 and 5.
- **Evidence:** Table 2 reports 71% empty selections for LGO-CS (E2, α = 0.2) and 82% at α = 0.1. I recomputed from results/release/raw_results_E1E2.csv.gz (E2, q = 0.2, α = 0.2):

  | Rule | P(list non-empty) | Mean FDP when the list is non-empty | Unit-mean FDP when non-empty | Units above α |
  |---|---|---|---|---|
  | LGO-CS | 0.302 | 0.405 | 0.444 | 90% of 113 |
  | CS-shared | 0.255 | 0.479 | 0.518 | 99% |
  | RM-CS | 0.374 | 0.561 | 0.587 | 100% |
  | Bayesian FDR | 0.058 | 0.151 | 0.188 | 25% |

  At α = 0.1 the LGO-CS figure is 0.296. Under random splits (E1, α = 0.2) it is 0.314. The median list size, when a list is returned, is 5 lines.

  In E3 (results/release/unit_summary_E3.csv, LGO-CS, α = 0.2, q = 0.2), 59% of the 360 group × trait evaluations returned an empty list in all 50 partitions, and the median group-level power is 0 (the Figure 5B box for LGO-CS has its median at 0). Among the 147 evaluations that ever selected a line, **48%** had a group-level FDR above α.
- **Why it matters:** BH-type FDR averages over runs, and a run that returns nothing counts as FDP = 0. That is a correct definition, but it does not support the abstract's closing claim that "conformal selection lets breeders state and choose the error of an advanced list", nor the Practical use advice to report "the FDR level at which the list was produced". Once a list exists, its expected error is the positive FDR (pFDR ≈ FDR / P(R > 0)), and here that is about 0.4 at a nominal 0.2. The Bayesian FDR rule, which the paper dismisses, is the only rule whose conditional error stays near α. Its guarantee is a posterior expectation for the list in hand.
- **Fix:**
  - Add P(R > 0), FDP conditional on R > 0, and the distribution of list sizes to Table 2, Table 4 and Supplementary Table S4, for every rule.
  - Add a panel or figure showing conditional FDP against α.
  - Rewrite the abstract's final sentence, the Practical use section and the Conclusion so that the guarantee is described as marginal over cycles, including empty ones, with the conditional error stated next to it.
  - Discuss pFDR (Storey, 2002; 2003) and say plainly that the Bayesian rule targets a conditional quantity.
  - If the authors want to keep a breeder-facing claim, evaluate a rule with conditional control or a fixed list size (for example, top-k by conformal p-value together with the estimated FDP of that list).
- **New experiment needed:** No. This is a re-analysis of existing raw results. A fixed-k variant would need a re-run, labelled as post hoc.

### R00-02: FATAL. Score-model experiment E4 is unfinished, deviates from the pre-registration and omits the recommended rule
- **Location:** Results "Score model"; Methods "E4"; Supplementary Table S1; Supplementary Methods S2, Deviation 5; Discussion, Limitations "Fifth".
- **Evidence:**
  - Results: "11 of 18 planned dataset × trait units completed at the time of writing". Coverage by dataset is pine 6/6, wheatG 4/6 and rice 1/6.
  - Partitions: R = 20 against the pre-registered 50. Deviation 5 records this "retrospectively", a day after the release run.
  - "This experiment was run before the amendment and did not include LGO-CS."
  - With RKHS, RM-CS reaches FDR 0.355 (0.272–0.450) and shared calibration rises from 0.077 to 0.144.
- **Why it matters:** A submitted manuscript cannot report an experiment that is still running. E4 is also the only test of whether validity depends on the score model, which is the premise of conformal methods ("error control that does not depend on the prediction model being correct", Introduction). The available units already show that validity under shift depends strongly on the model. The rule the paper recommends (LGO-CS) has never been tested with any model other than GBLUP. The Discussion's explanation that shared calibration is valid because of GBLUP shrinkage applies with equal force to LGO-CS.
- **Fix:** Complete all 18 units with the pre-registered R = 50, or record a dated amendment with a justification. Include LGO-CS, labelled as post hoc. Report E4 completely. Alternatively, remove E4 and state in the abstract and Discussion that every validity result is specific to GBLUP.
- **New experiment needed:** Yes.

### R00-03: MAJOR. Title and abstract overstate success; the validity part of H2b also failed at the primary α
- **Location:** Title; Abstract ("Leave-group-out cross-conformal selection … did so in the pooled analysis"); Introduction, last paragraph ("a rule added by a pre-release amendment met the pooled criterion"); Conclusion; Table 2; Supplementary Methods S2, Amendment 1.
- **Evidence:**
  - Table 2 (new genetic group, α = 0.2): LGO-CS, "Meets validity criterion: **no**". The criterion has three parts, and "pooled criterion" is not one of them.
  - Amendment 1 defines H2b as "LGO-CS meets the validity criterion in E2 at α = 0.1 **and 0.2** and has higher power than RM-CS". At α = 0.2 both parts of H2b failed. The Results say only that "the power part of … H2b … is rejected".
  - Under shift at α = 0.2, the only conformal rule that met the pre-registered criterion was CS-shared, which the paper says "has no theoretical basis". The Bayesian, interval and plug-in rules also met it.
  - Figure 2B shows RM-CS above α at α = 0.05 (about 0.075), a relative excess of 50% that the text never reports.
- **Why it matters:** The title "Controlling false discoveries when candidates come from new genetic groups" asserts something the pre-registered analysis did not show for either the pre-registered rule or the amended one. Reviewers and readers will take the title and abstract as the finding.
- **Fix:**
  - Retitle with a declarative, non-question title that does not claim control. For example: "Selection error of genomic selection rules under new-group shift: truncation, Bayesian and conformal selection on nine public datasets".
  - In the abstract, state that neither the pre-registered rule nor the amended rule met the pre-registered criterion at the primary α = 0.2, and that H2b was rejected in both its validity and power parts at α = 0.2.
  - Report the RM-CS excess at α = 0.05.
  - Replace "met the pooled criterion" throughout with "pooled FDR ≤ α", and describe it as one of three parts.
- **New experiment needed:** No.

### R00-04: MAJOR. The abstract leaves out the E1 (random-split) validity failure of every conformal rule
- **Location:** Abstract; Results "Conformal selection under random splits"; Table 2.
- **Evidence:** "The release evaluation nevertheless failed the pre-registered unit-level part of the validity criterion in E1 for every conformal rule: … 11.4% for RM-CS and 13.9% for LGO-CS, against an allowance of 5%." The explanation that the violations are confined to fixed-cohort units is labelled "not pre-registered".
- **Why it matters:** Failing under exchangeable random splits is a confirmatory result about the method's basic premise. Reporting the failure in the Results but not in the abstract is selective reporting. A post hoc explanation, however plausible, does not change a pre-registered verdict.
- **Fix:** Add one sentence to the abstract reporting the E1 failure and saying that the explanation offered is post hoc. In the Results, give the theoretical argument (the guarantee averages over the draw of candidates) as a hypothesis for future testing, not as a confirmed explanation.
- **New experiment needed:** No.

### R00-05: MAJOR. The "confirmatory" evidence comes mostly from the development datasets, so the independent confirmation rests on 16 units
- **Location:** Methods "Test-set lock and development data" and "Experiments"; Results "Under new-group shift…"; Limitations "Third"; Table 1; Table 4; Supplementary Methods S1 (leakage audit, "groups in both dev and locked 62/71").
- **Evidence:**
  - 110 of 126 E2 units and 63 of 79 E1 units come from the locked 20% of lines of wheat, rice and pine.
  - In those units, all training and calibration lines are the same development-pool lines on which the rules were designed and the amendment was chosen (src/gscs/experiments.py `e2_split` and `e1_split` with `locked_mask`). The traits and the groups are also the same.
  - Candidate sets are small (median 9 lines, range 5–35) and, in E1, the same in every partition.
  - Only 16 units come from datasets never used for design: barley 2, bean 5, lentil 5, soybean 2, pig 1, oyster 1. On soybean, LGO-CS selected nothing (FDR 0.000, power 0); on oyster its FDR was 0.269.
- **Why it matters:** A lock at the line level inside the development populations does not test whether design decisions generalise. It mainly tests the fresh draw of a handful of candidates. The abstract's phrase "confirmed on locked lines and datasets" suggests more independence than the design gives, and pooled intervals that treat these units as independent are too narrow (see R00-15).
- **Fix:**
  - Report the primary endpoint (FDR, conditional FDP and power at α = 0.1 and 0.2) separately for (a) the locked lines of the development datasets and (b) the independent locked datasets, with dataset-level intervals.
  - Rephrase "confirmed" accordingly.
  - Preferably, add an independent confirmation on plant datasets not used so far (for example, further EasyGeSe or G2P plant sets), with its own pre-registered criteria and access log.
- **New experiment needed:** Yes (recommended for the independent confirmation; the stratified re-analysis needs none).

### R00-06: MAJOR. "360 individual new groups" are 64 distinct groups crossed with traits and groupings
- **Location:** Abstract ("the FDR exceeded the target in 19.7% of individual new groups"); Results "Error within a particular new group" and the first section ("91.9% of the 360 individual new groups"); Discussion "Marginal versus group-level error"; Figure 5; Supplementary Table S4.
- **Evidence:** results/release/unit_summary_E3.csv (LGO-CS, α = 0.2, q = 0.2) has 360 rows but only **64** distinct (dataset, grouping, target) groups. Each group is repeated across traits: rice subpopulations contribute 261 rows across both groupings. The same applies to "698 group-specific evaluations" on development data (Figure 4B).
- **Why it matters:** The unit is misdescribed, which inflates the apparent number of independent groups and makes the percentages and normal-approximation intervals in Figure 4B look more precise than they are. As noted in R00-01, 59% of these evaluations never selected anything, so "19.7%" is a share of a denominator dominated by empty lists.
- **Fix:**
  - Describe the unit correctly as "group × trait evaluations (64 groups)".
  - Report group-level summaries with traits nested, for example the share of groups whose trait-averaged FDR is above α (I obtain 18.8% of 64).
  - Report the share above α among evaluations with at least one selection (48%).
  - Use intervals clustered by group for Figures 4B and 5.
- **New experiment needed:** No.

### R00-07: MAJOR. Truncation and the α-controlled rules are compared at very different selection intensities
- **Location:** Abstract (0.513 and 0.680 against 0.121); Results first section; Table 2; Table 3; Figure 2.
- **Evidence:** Truncation always advances 20% of candidates (power 0.507 in E1). LGO-CS advances nothing in 71% of runs (E2) and 62% (E1), with power 0.157 in E1. In E1 the FDR of truncation (0.513) is simply 1 − precision at the top 20%, a restatement of predictive accuracy. Power comparisons such as "LGO-CS against Bayesian FDR, median difference 0.271" set a rule with FDR 0.121 against one with FDR 0.008, so a difference in power is guaranteed.
- **Why it matters:** The contrast that runs through the abstract ("half of a truncation-selected list … wrong") does not distinguish a better decision rule from a smaller selection. A breeder could cut errors by truncating at 5% instead of 20%. The value added by conformal selection is the calibration, not the lower intensity, and that has to be shown at matched intensity or matched realised FDR.
- **Fix:**
  - Add an FDR–power (precision–recall) frontier: truncation at several fractions (for example 1, 2, 5, 10 and 20%), plug-in at shifted thresholds, and each α-controlled rule across α.
  - Compare power at matched realised FDR or at a matched number selected.
  - Rephrase the abstract's truncation sentence as context, not as the comparator.
- **New experiment needed:** Yes. This is a cheap re-run because predictions are not stored in the raw results. Any new access to locked data must be logged and labelled post hoc.

### R00-08: MAJOR. The pre-registration cannot be verified, and the role of the non-plant datasets changed without a recorded deviation
- **Location:** Methods ("The study plan … was committed to the public repository before the release run"); Data availability ("[REPOSITORY URL AND ARCHIVED DOI — to be completed …]"); Supplementary Methods S1 and S2.
- **Evidence:**
  - The pre-registration document (experiments/PREREGISTRATION.md) is not in the Supplementary Material, and no public URL or third-party registry entry is given. Every timestamp is a self-generated Git commit.
  - Timeline: pre-registration about 02:43 Z, Deviation 1 at 02:48 Z, Amendment 1 at 03:05 Z, release run from 04:37 Z, all on 2026-11-30.
  - The lock in Supplementary Methods S1 lists pig and oyster as "External non-plant checks (release only, **supplementary**)". They are nonetheless pooled into every primary estimate ("nine species", "79 traits", the 126-unit E2 pool), and no deviation records the change.
- **Why it matters:** The paper's main selling point is its validity design (pre-registration, test-set lock, honest reporting of failures). Reviewers cannot check any of it, and one apparent change in the analysis population is undocumented.
- **Fix:**
  - Before review, deposit the pre-registration, the amendment, the lock file, the split identifiers and the access log in a timestamped archive (OSF registration or Zenodo DOI), and cite it.
  - Reproduce the pre-registration verbatim as a Supplementary Methods section, with its commit hash.
  - Either state that pooling pig and oyster was pre-registered, quoting the text, or record it as a deviation and give the plant-only primary result (see R00-17).
- **New experiment needed:** No.

### R00-09: MAJOR. Risk of self-overlap or redundant publication with a concurrent sibling project in the same journal
- **Location:** Methods ("which we excluded before analysis to avoid overlap with a related project"); Supplementary Methods S2, Deviation 2 ("sibling project f_3 (same journal) uses Genomes-to-Fields maize with conformal methods").
- **Evidence:** The quotations above. The related project is not cited or described, and its status (submitted, in preparation) is not given.
- **Why it matters:** Two manuscripts from the same pipeline, both applying conformal methods to genomic prediction and aimed at the same journal, raise salami-slicing and text-recycling concerns. These are mandatory checks for the editorial office under COPE guidance. Generative-AI drafting of both manuscripts makes recycled phrasing more likely.
- **Fix:**
  - Disclose the related manuscript in the cover letter: title, status and how its question, data and claims differ.
  - Cite it as "submitted" if relevant.
  - Confirm that no text, figures or analyses are shared.
  - The editorial office will run a similarity check against both manuscripts.
- **New experiment needed:** No.

### R00-10: MODERATE. Supplementary Material contains internal workflow artefacts and a leftover placeholder
- **Location:** supplementary/Supplementary_Material.md, Supplementary Methods S1 and S2.
- **Evidence:** "(none yet)" (line 43, directly above Deviation 1); "MASTER_PROMPT E.2b"; "novelty-improvement iteration 1, E.6.5"; "novelty iteration 2"; "independent benchmark scorer (benchmark/benchmark_report_v2.md) flagged …"; "review-driven fixes"; repository paths such as data/splits/ and experiments/PREREGISTRATION.md.
- **Why it matters:** These lines are unprofessional and unintelligible to readers. They also show that two post-release analyses were motivated by an unnamed "benchmark scorer" whose nature (human or AI) is not disclosed in the Generative AI statement.
- **Fix:** Rewrite S2 as a scholarly deviation log. Remove "(none yet)" and the internal codes. Say who or what the "independent benchmark scorer" was; if it was an AI agent, add it to the Generative AI statement.
- **New experiment needed:** No.

### R00-11: MODERATE. The heritability experiment (E5) tests only the rejected rule, and one statement is wrong
- **Location:** Results "Phenotype versus genetic value"; Discussion "Phenotype, genetic value and heritability"; Figure 6; Introduction aim (iv).
- **Evidence:**
  - E5 applies only RM-CS ("This experiment did not include LGO-CS").
  - The text says the genetic FDR was "mostly just below" α, and the Discussion says "just below it (0.171–0.206)". The upper value 0.206 (polygenic, h² = 0.8, Figure 6B) is **above** α = 0.2.
- **Why it matters:** Aim (iv) is answered only for a rule the paper rejects, so the conclusion that "a phenotype-level FDR bound … also bounds … the error on genetic merit" is untested for the recommended rule. The wording misstates the figure.
- **Fix:** Re-run E5 with LGO-CS, labelled post hoc, or restrict the conclusion explicitly to RM-CS. Correct the wording to "below α in five of six settings".
- **New experiment needed:** Yes (or narrow the claim).

### R00-12: MODERATE. The local-calibration result is largely a consequence of p-value granularity and is not matched to the comparison
- **Location:** Abstract ("calibrating on 10 phenotyped lines … restored per-group control at a power of 0.079"); Results "Error within a particular new group"; Discussion; Figure 5; Supplementary Table S4.
- **Evidence:**
  - With n = 10 calibration lines, the smallest conformal p-value is 1/11 ≈ 0.091. BH at α = 0.1 can therefore almost never reject (power 0.010), and at α = 0.2 it can reject only small candidate sets.
  - Local calibration was evaluated on 218 (m = 10) and 136 (m = 20) group × trait evaluations, not the 360 used for LGO-CS (power 0.217), and its candidates were the remaining lines of each group.
- **Why it matters:** Near-empty selection guarantees group-level control and says little about the value of local phenotypes. The power comparison is unmatched.
- **Fix:** State the granularity bound. Report P(R > 0) and conditional FDP for the local designs. Compare against LGO-CS on the same groups and the same candidate lines. Pre-specify and evaluate hybrid designs (historical plus local) as future work, or add them as an exploratory analysis.
- **New experiment needed:** No for the matched re-analysis; yes for hybrid designs, which are optional.

### R00-13: MODERATE. Defects in the reference list (Harvard style)
- **Location:** manuscript/build/06_references.md; in-text citations in the Introduction.
- **Evidence:**
  - Author lists are cut at six names with no "et al.", which misstates authorship (for example Crossa et al. 2017, Zhao et al. 2011, Boger et al. 2025, Jin et al. 2026). Frontiers style lists all authors, or the first ten followed by "et al.".
  - Two entries share the key "Bai et al., 2025" (JCIM; ICML/PMLR). The in-text "(Bai et al., 2025 …)" is ambiguous, and the ICML entry is effectively uncited.
  - Two different first authors share the key "Montesinos-López et al., 2025" (A. Montesinos-López, *Front. Genet.*; O. Montesinos-López, *Plants*), so "Montesinos-López et al. (2023, 2025)" is ambiguous.
  - Formatting errors: "Pinus taedaL.", "Zea maysL.", "( Mangifera indica L.)", "( Zea mays L.)". Journal names are inconsistent ("G3: Genes, Genomes, Genetics" against "G3 Genes|Genomes|Genetics"). Initials are inconsistent ("Candès, E. J." against "Candès, E."). Jin and Candès is given as "(2025) … *Biometrika* 113", a year–volume mismatch to check.
- **Why it matters:** Citations must be unambiguous and attribute authorship correctly. The generative-AI policy requires authors to verify citations.
- **Fix:**
  - List all authors, or the first ten plus "et al.".
  - Use 2025a and 2025b for Bai and for Montesinos-López, and cite the multivariate paper where it applies or remove it.
  - Fix species-name spacing, journal names and the Biometrika year and volume.
- **New experiment needed:** No.

### R00-14: MODERATE. Key methodological literature is missing
- **Location:** Introduction (paragraph on conformal inference); Methods (LGO-CS); Discussion.
- **Evidence:** No citation of:
  - cross-conformal prediction (Vovk, 2015), which is the direct ancestor of LGO-CS;
  - Mondrian / group-conditional conformal prediction (Vovk et al., 2005);
  - conformal prediction for two-layer hierarchical or grouped data (Dunn, Wasserman and Ramdas, 2023), which deals with exchangeability at the group level, the core of E2 and E3;
  - the positive FDR (Storey, 2002; 2003), needed for R00-01;
  - conformal p-values and their PRDS property for BH (Bates et al., 2023).
- **Why it matters:** The novelty claim ("We found no application of conformal selection to breeding candidates") may stand, but the methodological contribution (LGO-CS) has to be placed in the cross-conformal and hierarchical-conformal literature.
- **Fix:** Add these references and discuss how LGO-CS relates to cross-conformal and hierarchical conformal methods.
- **New experiment needed:** No.

### R00-15: MODERATE. Inference treats correlated units as independent, and the unit-level verdict rests on one unit
- **Location:** Methods "Statistical analysis"; Results; Table 3; Supplementary Methods S2, Deviations 4 and 6.
- **Evidence:**
  - Unit bootstraps and Wilcoxon tests treat dataset × trait × grouping units as independent, although three datasets supply 87% of the E2 units and traits within a dataset are correlated.
  - The two-stage bootstrap was added after the release and applied only to pooled means, not to the unit-level criterion or the Wilcoxon/Holm tests.
  - The LGO-CS verdict at α = 0.2 rests on 7 units against an allowance of 6.3 out of 126 (5.6% against 5%).
  - The within-unit intervals were changed from 500 to 2,000 bootstrap resamples after the release (Deviation 6).
  - In Table 3, the LGO-CS against RM-CS comparison (α = 0.2) has a median CI of −0.062 to 0.004, crossing 0, while Holm-adjusted p = 0.028.
- **Why it matters:** The precision of every pooled claim is overstated, and a validity verdict decided by one unit is Monte-Carlo-sensitive.
- **Fix:** Add a hierarchical analysis as co-primary: a mixed model with a dataset random effect, or dataset-level summaries. Apply the dataset-level resampling to the Table 3 tests. Report the number of units allowed and observed, and how stable the unit-level count is across bootstrap seeds. Reconcile the median CI with the Wilcoxon p-value, or report the Hodges–Lehmann estimate.
- **New experiment needed:** No.

### R00-16: MODERATE. Required journal elements are missing or misplaced
- **Location:** 00_abstract.md, 07_backmatter.md, tables/release/*.md.
- **Evidence:**
  - Word, figure and table counts are not stated on page 1 (required by [AT] and [G]).
  - There is no author, affiliation or corresponding-author block, not even as placeholders.
  - Keywords are in the back matter instead of directly after the abstract.
  - The abstract is unstructured, whereas recent Plant Science articles use structured sections (Introduction/Methods/Results/Discussion); the template needs to be checked.
  - There is no "Supplementary Material" statement section.
  - Table captions use file names ("**Table1_datasets.**", "**Table2_main.**"), are not single-paragraph captions in Frontiers style, and are not collected at the end of the manuscript.
- **Why it matters:** These items are checked administratively before review.
- **Fix:** Add the page-1 counts, a title-page block (placeholders are acceptable), keywords after the abstract, a structured abstract if the template requires it, a Supplementary Material section, and proper "Table 1." captions at the end of the manuscript.
- **New experiment needed:** No.

### R00-17: MODERATE. Animal datasets sit inside the primary estimates of a Plant Breeding submission
- **Location:** Abstract ("nine public datasets (… pig, oyster; 79 traits)"); Introduction; Results; Table 1; Table 4; Figure 3.
- **Evidence:** Pig and oyster are pooled into every primary E1 and E2 estimate. The lock described them as supplementary external checks (see R00-08). Each contributes one unit, and those units are the extreme ones (oyster LGO-CS FDR 0.269; pig conditional FDP 0.875).
- **Why it matters:** This affects scope fit and keeps the plant-only result from being read directly.
- **Fix:** Make the primary analysis plant-only, show pig and oyster as an external check in the Supplement, and update the abstract counts.
- **New experiment needed:** No.

### R00-18: MINOR. Table and figure citations are incomplete or out of place
- **Location:** 01–04 text; tables/release; Supplementary Material.
- **Evidence:**
  - Table 4 is never cited in the text.
  - Figure 3 is cited in the Introduction and Discussion but not in the Results, which describe its content ("individual datasets").
  - Supplementary Tables S4, S5 and S6 are not cited in the main text.
  - tables/release also holds TableS_summary_E3.md and TableS_summary_E5.md, which duplicate S4 and S5 under different names.
- **Fix:** Cite Table 4 and Figure 3 in the Results. Cite S4–S6 where their content is discussed (E3, E5, E6). Remove or rename the duplicate files.
- **New experiment needed:** No.

### R00-19: MINOR. The superiority threshold and group definitions are described imprecisely
- **Location:** Methods "Breeding decision and error rates"; Supplementary Methods S2, Amendment 1; Methods "Data".
- **Evidence:**
  - c is defined as "the (1 − q) quantile of the training population". In code (run_all.py `_lgo`, `c_by_q = quantile(y[tr])`) and in Amendment 1, c is the quantile of the RM-CS training subset: about 40% of the non-target lines, re-drawn in every partition. LGO-CS uses this threshold although it trains on all non-target lines.
  - The rice "admixed" class is treated as a genetic group.
- **Fix:** State the threshold definition exactly. Add a sensitivity analysis with c computed from all non-target lines. Justify including "admixed" as a group, or exclude it.
- **New experiment needed:** No (the sensitivity analysis needs a re-run; optional).

### R00-20: MINOR. The title is a question
- **Location:** 00_abstract.md.
- **Evidence:** "How many genomically selected lines are truly superior? …". The author guidelines say to avoid pure-question titles and to state the main result.
- **Fix:** See R00-03.
- **New experiment needed:** No.

### R00-21: MINOR. The pine family count does not match the original study
- **Location:** Methods "Data".
- **Evidence:** "71 maternal × paternal combinations, 63 of them with at least three trees (the original study describes 61 families)".
- **Fix:** Explain the difference: reciprocal crosses, pedigree errors, or a different definition. State which families entered E2 and E3.
- **New experiment needed:** No.

### R00-22: MINOR. Software versions and the methods-level AI disclosure are missing
- **Location:** Methods "Statistical analysis"; Generative AI statement.
- **Evidence:** "NumPy, SciPy, scikit-learn and LightGBM" are named without versions (requirements.txt pins numpy 2.5.3, scipy 1.18.1, scikit-learn 1.9.1, lightgbm 4.7.0). The guidelines ask for AI use to be acknowledged in Methods where applicable, and the AI statement says the AI wrote and ran the analysis code.
- **Fix:** Give the versions. Add one sentence to Methods on AI-written analysis code and how it was verified (tests, leakage audit).
- **New experiment needed:** No.

### R00-23: MINOR. Interval reporting is inconsistent or degenerate
- **Location:** Abstract; Table 2; Table 4; Figure 3.
- **Evidence:**
  - The same truncation estimate has two CIs: 0.471–0.551 (α = 0.2 row) and 0.472–0.553 (α = 0.1 row), because each row was bootstrapped separately.
  - Table 4 shows "0.156 [0.156, 0.156]" for single-unit datasets.
  - Two-unit bootstraps (barley, soybean) are shown as if informative.
  - The plug-in E2 FDR (0.094) is given in the text without an interval.
- **Fix:** Bootstrap α-independent rules once. Print "n/a" for datasets with fewer than 3 units. Give an interval for every estimate in the text.
- **New experiment needed:** No.

### R00-24: MINOR. Wording and labels
- **Location:** Introduction (last sentence); abstract; figures and tables.
- **Evidence:**
  - "Section numbers below refer to these questions", but the manuscript has no numbered sections.
  - The abstract says "dataset-trait units" where the unit is dataset × trait × grouping.
  - Code names ("wheatG", "bean") are used instead of species names in Figure 3 and Tables 1 and 4.
  - "Development data (exploratory)" heads Figure 4 although panel A is the pre-registered E6.
- **Fix:** Correct each item.
- **New experiment needed:** No.

### R00-25: MINOR. The description of locked-data access does not match the log in detail
- **Location:** Methods "Test-set lock and development data"; results/test_access_log.csv.
- **Evidence:**
  - The Methods state that E1–E3 were evaluated once and give 58 entries.
  - The log shows that the barley cache was built three times (04:41, 08:39 and 09:21 Z), that release jobs ran at five different HEAD commits (caf03ea, 91c8f77, ea81425, 4142635, 30f8172), and that each locked dataset was accessed four times by the release jobs.
  - My check of `git diff 30f7fa3 30f8172 -- src run_all.py` shows only the genotype reader and access-log locking changed. The paper should say so.
- **Fix:** Add a table mapping log entries to jobs (cache build, E1, E2, E3, E5, the E5 re-run). State that the intervening commits changed no analysis code, and that the streaming reader was shown to give identical output before the release.
- **New experiment needed:** No.

### R00-26: MINOR. Mechanism analysis (Figure 4B) intervals and the definition of "exploratory"
- **Location:** Figure 4 caption; Results.
- **Evidence:** The normal-approximation 95% CIs "over groups" in Figure 4B treat 698 group × trait evaluations as independent groups (see R00-06). The text also calls relatedness a "much weaker correlate" (ρ = −0.02) while reporting a significant positive joint-regression coefficient (0.027 per SD, CI 0.010–0.043), which is not discussed.
- **Fix:** Use intervals clustered by group, and discuss the sign of the relatedness coefficient conditional on mean shift.
- **New experiment needed:** No.

### R00-27: MINOR (informational). Placeholders that only humans can fill
These are acceptable at this stage but must be completed before formal submission:
- the repository URL and archived DOI (Data availability);
- author contributions (CRediT);
- the funding statement;
- the AI model and version (Generative AI statement);
- author names, affiliations and corresponding author (absent);
- page-1 word, figure and table counts (see R00-16).
- **New experiment needed:** No.

---

## 2. Scores (1 = poor, 10 = excellent)

| Criterion | Score | Comment |
|---|---|---|
| Novelty | 5 | First application of conformal selection to breeding candidates that I am aware of. LGO-CS is a direct cross-conformal adaptation. The truncation FDR findings largely restate known accuracy losses under relatedness shift. |
| Rigour | 4 | The validity scaffolding (lock, access log, deviation log, honest reporting of the H2 failure) is unusually good. The confirmation is mostly not independent (R00-05), E4 is unfinished (R00-02), and the main practical quantity was never examined (R00-01). |
| Statistics | 4 | The unit of analysis is mis-described (R00-06), correlated units are treated as independent (R00-15), comparisons are unmatched (R00-07), and pFDR is ignored (R00-01). |
| Reproducibility | 6 | Public data, scripted numbers, fixed seeds and a logged lock. The repository and DOI are missing and the pre-registration is not deposited (R00-08). |
| Clarity | 6 | Generally well written and precise. The abstract is dense and overclaims; the supplement contains internal artefacts. |
| Journal fit | 6 | Plant-breeding decision problem with plant data, but two animal datasets in the primary pool and a statistics-led framing. Fits Plant Breeding with the fixes. |

## 3. Recommendation

**Desk reject. Resubmission is encouraged.**

A resubmission would need to:
1. Fix R00-01 by re-analysing the existing results (conditional FDP and P(R > 0)) and rewriting the claims.
2. Complete or remove E4 (R00-02).
3. Correct the title and abstract against the pre-registered verdicts (R00-03, R00-04).
4. Report confirmation on independent datasets separately, preferably adding new independent plant datasets (R00-05).
5. Correct the group-level unit (R00-06).
6. Add a matched-intensity comparison (R00-07).
7. Deposit the pre-registration (R00-08).
8. Disclose the related manuscript (R00-09).

The MODERATE and MINOR items should also be addressed.

**Counts:** FATAL 2, MAJOR 7, MODERATE 8, MINOR 10 (27 issues in total). Fewer than 5 MAJOR + MODERATE issues would have needed justification; 15 were found, so none is required.
