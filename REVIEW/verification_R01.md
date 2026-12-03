# Verification R01

## Verification R01

Independent verifier, HEAD c408876, 2026-12-03. Scope: FATAL, MAJOR and MODERATE issues of round R01 (R01-01 to R01-17); MINOR issues were not checked. Sources read: REVIEW/review_R01.md, REVIEW/response_R01.md, manuscript/build/Manuscript.md, supplementary/Supplementary_Material.md (Amendments 4–6, Tables S2, S11–S15), tables/release/Table1_datasets.md, figures/release/Fig7_returned_lists.png, data/trait_direction.csv, results/release/{amendment4_reanalysis, r01_*, pooled_E9, pooled_E10, pooled_E1E2, e10_*, e9_reproduction_check}, results/dev/pooled_E11.csv. STATE/ and DECISIONS.md were not read.

Every number quoted below was compared with the result file. Unless a mismatch is listed, the manuscript value matches the file to the reported precision.

| Issue | Severity | Verdict |
|---|---|---|
| R01-01 | FATAL | partial |
| R01-02 | MAJOR | partial |
| R01-03 | MAJOR | closed |
| R01-04 | MAJOR | closed |
| R01-05 | MAJOR | closed |
| R01-06 | MAJOR | partial |
| R01-07 | MAJOR | partial |
| R01-08 | MAJOR | partial |
| R01-09 | MODERATE | closed |
| R01-10 | MODERATE | closed |
| R01-11 | MODERATE | partial |
| R01-12 | MODERATE | partial |
| R01-13 | MODERATE | closed |
| R01-14 | MODERATE | closed |
| R01-15 | MODERATE | partial |
| R01-16 | MODERATE | closed |
| R01-17 | MODERATE | closed |

### R01-01 (FATAL): trait direction. Verdict: partial

**Checked.**
- data/trait_direction.csv holds 25 directed traits (18 with +1, 7 with −1), and Table 1 sums to the same. Amendment 4 has an erratum for the earlier count of 26.
- e9_reproduction_check.json: 466,800 rows, exact.
- pooled_E9.csv, new group, α = 0.2: truncation 0.724 (0.689–0.759), RM-CS 0.217, LGO-CS 0.113 (0.089–0.140) with 5.3% of units above α (2/38, criterion no), returned lists 0.459. Lower-is-better: LGO-CS 0.124, truncation 0.712. All match the Results and Table S13.
- "Superior" is relabelled as "upper phenotypic tail" in the Methods and Results.

**Remaining.**
- (a) Fix 2 of the review asked for E3 and E7 to be re-run in the desirable direction; only E1 and E2 were re-run. The size-matched comparison (E7) carries the title and the Discussion claim that returned lists are as accurate as truncation of equally many lines. It and the group-level analysis (E3) have not been shown in the desirable direction.
- (b) Fix 1 asked for directions taken from the original publications. The table was written "from trait names and standard trait meanings only", so several traits stay at 0 that the reviewer named as directed or as disease scores: barley BaMMV and BaYMV, both "scoring direction not documented"; bean PHI, "code not documented". As a result, the four independent datasets add only 3 traits (bean Yd and X100SdW, soybean Wilt) to E9, and the desirable-direction evidence is again mostly wheat, rice and pine.
- (c) The primary endpoint is still the upper tail, not the directed traits (fix 3). Keeping the planned analysis primary is defensible, but the abstract states "Results were unchanged in the desirable trait direction" without saying that this covers only 25 of 79 traits, which are mostly from the development datasets.

**To close.** Run E7 (size-matched) on the directed traits, or explicitly restrict the size-matched claim to the upper tail. Document the barley virus-score direction from Gonzalez et al. (2021), or state why that is impossible. Add "25 of 79 traits" to the abstract sentence.

### R01-02 (MAJOR): candidate-set sizes. Verdict: partial

**Checked.**
- r01_sizes.csv, new group: m median 11 (p10–p90 6–34); median 2 lines above c; 26.5% of partitions have none (reported as 27%); random-split median 74.
- Table 1 per-dataset medians match the file: wheat 9, rice 8, pine 12, independent datasets 38–160.
- r01_strata.csv and Table S15(a): LGO-CS return rates 33/27/28/28% and FDR 0.147/0.087/0.097/0.124 by m stratum. These match.
- Fig. 7A/B is now plotted against the absolute list size k = 1 … 10+.

**Remaining.**
- (a) n_cal and n_train are computed in r01_sizes.csv but are not reported in the manuscript, Table 1 or the supplement (fix 1).
- (b) No realistic-size scenario was added (fix 4). The response declines it, and the Limitations section states the gap. The > 50 stratum is only 453 partitions from barley, bean and soybean, so it does not replace that scenario.

**Minor point.** The Results text on truncation fractions (0.363 top 5%, 0.294 top 1%) still cites "Figures 7A and 7B", which no longer show fractions; the values are in Table S8.

### R01-03 (MAJOR): predictive ability and random baseline. Verdict: closed

**Checked.**
- amendment4_reanalysis.csv: random-selection FDR 0.807 (0.796–0.818) and 0.790 (0.779–0.801).
- e10_predictive_ability.csv: Pearson 0.61 (0.56–0.65) random and 0.31 (0.28–0.35) new group. Spearman and per-dataset values are also stored.
- The "definitional" explanation is removed; the Results and Discussion attribute the error to within-group predictive ability.

**Remaining (non-blocking).**
- The bivariate-normal expected FDR at the observed r is described qualitatively, not tabulated.
- Per-dataset predictive ability is in the CSV but not in a table.
- The random baseline is pooled only.

### R01-04 (MAJOR): abstention as information. Verdict: closed

**Checked.** r01_abstention.csv, LGO-CS, k = 1:
- sensitivity 0.384, specificity 0.929, PPV 0.937, base rate 0.735;
- Youden 0.313 (0.262–0.362); at k = 3, Youden 0.306.

Plug-in (max ŷ > c) baseline: Youden 0.276 (0.237–0.316), and 0.319 at k = 3. All match the Results and Table S14. The Abstract, Discussion and the section "What a breeder can take from this" are revised accordingly.

**Remaining (non-blocking).** The predicted-group-mean baseline was not computed (per-line predictions were not stored). No ROC curve is given, only the Youden index.

### R01-05 (MAJOR): selection differential. Verdict: closed

**Checked.**
- amendment4_reanalysis.csv, under shift: truncation 0.420 (0.368–0.470); LGO-CS 0.172 (0.139–0.207) with empty lists counted as zero, and 0.532 (0.448–0.626) for returned lists; Bayesian 0.047.
- pooled_E1E2.csv, random split: truncation 0.849, LGO-CS 0.529.
- The Methods name the selection differential as a pre-registered secondary endpoint.

**Remaining (non-blocking).** The genetic-value analogue for E5/E8 and the oracle/regret comparison are not reported.

### R01-06 (MAJOR): representativeness and temporal validation. Verdict: partial

**Checked.**
- The pine half-sib structure is stated in the Methods and Limitations ("each of the 71 families shares at least one of its 43 parents").
- The title and Conclusion are restricted to "public plant panels".
- The Limitations section names forward-in-time validation as the main gap.

**Remaining.** No dataset with a cycle or year structure was added (fix 1). This needs a new study and cannot be closed by text.

### R01-07 (MAJOR): post hoc message versus "pre-registered" branding. Verdict: partial

**Checked.**
- "Pre-registered" is removed from the title.
- The Methods disclose the repository-only commit about 2 h before the release and the exploratory runs on the same development lines.
- The Introduction and Limitations state that the confirmatory results are negative; post hoc labels appear in the abstract and Results.

**Remaining.** No independent registry entry (OSF or similar) has been lodged and no identifier is given (fix 3). This is a human action, listed in AUTHOR_VERIFICATION_CHECKLIST.md.

### R01-08 (MAJOR): novelty and practical yield. Verdict: partial

**Checked.**
- The Discussion concedes that the top-k equivalence follows from the p-value formula and that pFDR ≈ FDR / P(R > 0) is Storey's result.
- New constructive content: predictive ability with a random baseline, the abstention triage test, the selection-differential cost, and the section "What a breeder can take from this".

**Remaining.**
- No new usable tool (list-level error estimate, validated go/no-go rule, capacity-aware procedure) is offered. The triage test is shown to be no better than max ŷ > c.
- The article type is unchanged. The sufficiency of novelty is an editorial judgement, deferred to the next reviewer.
- The claim in "What a breeder can take from this" that within-group predictive ability "can be estimated from a few phenotyped lines" is unsupported. At m ≈ 10 such an estimate is very noisy, and no analysis is shown.

### R01-09 (MODERATE): pseudo-replication. Verdict: closed

**Checked.** r01_dataset_weighted.csv and Table S15(c):
- dataset-weighted new-group FDR: LGO-CS 0.102 (0.067–0.127), RM-CS 0.207 (0.190–0.220), truncation 0.694;
- LGO-CS units above α by dataset: rice 4/60 and wheat 2/16, none elsewhere.

All match. Trait collapsing was declined with a reason (no pre-stated rule); the evidence answers whether the verdicts depend on unit weighting.

### R01-10 (MODERATE): RM-CS calibration groups. Verdict: closed

**Checked.** r01_calibration_groups.csv and Table S15(b): rice subpopulations use 1 calibration group (RM-CS FDR 0.249); k = 10 clusters use 3 (0.162–0.228 across datasets); pine families use 20 (0.188). The Results state the rice caveat explicitly.

**Minor point.** The Results give the k = 10 range as "0.207" (pooled), while the response says "0.201–0.228". Both are consistent with the file.

### R01-11 (MODERATE): structure-adjusted GBLUP. Verdict: partial

**Checked.**
- e10_reproduction_check.json: 2,064,000 rows, exact.
- pooled_E10.csv, GBLUP-PC, new group, α = 0.2: truncation 0.686; RM-CS 0.232 (invalid); LGO-CS 0.129 (4.0% of units, valid), returned lists 0.476; shared calibration 0.188 with 9.7% of units (invalid); Bayesian returned lists 0.457.
- Predictive ability 0.30 against 0.31.
- RM-CS shift dependence 0.26 against 0.26.

All match the Results and Table S12. The Results sentence is correctly qualified, and so is the Discussion section "Comparison with model-based uncertainty".

**Remaining.**
- (a) The Abstract says "Results were unchanged … with principal-component covariates". With GBLUP-PC, shared calibration and plug-in lose validity (plug-in FDR 0.184, 15.3% of units, also unreported in the text), and the Bayesian returned-list error rises from 0.188 to 0.457. The abstract sentence should say "main conclusions" and name the exception.
- (b) "What a breeder can take from this", second point, still says "for the lists actually returned the Bayesian posterior expected error was the closer guide here". This is a practical recommendation that E10 shows to be GBLUP-specific; it needs the same qualification.
- (c) Amendment 5 pre-specified the shift dependence for both LGO-CS and RM-CS, but only RM-CS is reported. In e10_shift_dependence.csv, LGO-CS is 0.38 with GBLUP and 0.40 with GBLUP-PC, which also does not weaken.
- (d) E3 (group-conditional) was not re-run with GBLUP-PC, although the review asked for E2 and E3. Acceptable if stated.

### R01-12 (MODERATE): heritability and phenotype type. Verdict: partial

**Checked.**
- Table 1 GBLUP h² medians and ranges match r01_h2_by_dataset.csv (for example pine 0.86, 0.71–0.95).
- The pine caveat appears in the Methods and Limitations, and the phenotype-type uncertainty is stated.

**Remaining.**
- No per-trait h², predictive ability or number of environments is given (r01_h2_by_trait.csv exists but is not tabulated).
- The pine phenotype definition was not checked against Resende et al. (2012); "suggests" remains (fix 3).
- Unit-level FDR was not related to h² and r. This was declined with a confounding argument, which is acceptable.

### R01-13 (MODERATE): fixed cohort in E1. Verdict: closed

**Checked.** results/dev/pooled_E11.csv, α = 0.2, 63 units per design:
- units above α, fixed cohort: 17/63 for LGO-CS (0.270) and 11/63 for RM-CS (0.175); re-drawn cohort: 0 and 0;
- LGO-CS pooled FDR 0.117 (0.083–0.156) against 0.094 (0.080–0.107);
- Bayesian: 15.9% against 6.3%.

All match. The explanation is removed from the Abstract, and the Results label the release E1 estimand as conditional on one cohort.

### R01-14 (MODERATE): local calibration arithmetic. Verdict: closed

**Checked.** The Methods (E3) and Discussion state the 1/(m + 1) bound and say that the design "does not measure what group-level control would cost a breeder". The cost conclusion is gone. A combined local-plus-historical design is left as an open problem, which is allowed by fix 1 ("either drop … or evaluate").

### R01-15 (MODERATE): threshold and α. Verdict: partial

**Checked.**
- Supplementary Table S2 now has q = 0.3, as pre-registered.
- The Methods explain why c cannot be a within-candidate percentile and that checks are not identified.

**Remaining.**
- No within-cohort threshold sensitivity was run, even as an evaluation-only definition (fix 1).
- The operating α is not actually discussed in breeding terms. The response claims this is done through the selection-differential cost, but the Discussion has no statement about what α a breeder could accept, or what to do with an empty list beyond triage (fix 3).

### R01-16 (MODERATE): relatedness of calibration lines. Verdict: closed

**Checked.**
- Supplementary Table S11 (from results/dev/r01_relatedness.csv) gives medians, IQRs and SMDs per design and grouping.
- RM-CS and LGO-CS SMDs are −0.08 to 0.10, except wheat (0.41 and 0.23). Shared calibration SMDs are 0.35–3.75; the response says 0.36, the table says 0.35.
- The table is cited in the Methods.
- It covers development genotypes only.

### R01-17 (MODERATE): breeding-cycles reading and early-generation recommendation. Verdict: closed

**Checked.** The manuscript no longer contains "early-generation" or "long run"; a grep finds those words only in reference titles. The Methods and Discussion say the FDR is over random partitions of fixed panels and that real cycles are dependent.

### New problems found during verification

- **MODERATE**, Manuscript.md line 19 (Abstract) and line 193 ("What a breeder can take from this", second point). See R01-11 (a) and (b). The robustness claim and the Bayesian returned-list recommendation contradict E10 (Table S12): shared calibration and plug-in fail and the Bayesian returned-list error is 0.457 with GBLUP-PC.
- **MINOR**, Manuscript.md line 193: "within-group predictive ability … can be estimated from a few phenotyped lines" has no supporting analysis.
- **MINOR**: Supplementary Table S12 (the GBLUP row reproduces the planned analysis) reports LGO-CS with 0.056 of units above α, criterion "no". The Results report "4.8% with the pre-registered bootstrap" (range 6–7 across seeds). The two are consistent with the reported seed variability, but the table should say which bootstrap seed it uses.
- No new FATAL or MAJOR problem was found.

## Pass 2 (session 18)

Independent verifier, HEAD 3e21a87 (fixes in 3cbfc85), 2026-12-03. Scope: the eight issues left partial by pass 1 (R01-01, -02, -06, -07, -08, -11, -12, -15). Checked against manuscript/build/Manuscript.md (line numbers below), supplementary/Supplementary_Material.md, data/trait_direction.csv and results/release/{r01_sizes, r01_strata, e10_shift_dependence, pooled_E10, r01_h2_by_trait, e10_predictive_ability}.csv. Rule applied: an issue that needs new data or an author action is closed only if it is stated as a limitation and the claims are scoped; where the reviewer asked for an analysis that the existing data allow, rewording does not close it.

New numbers spot-checked, all match:
- "25 of 77 traits" (Abstract, l.19): trait_direction.csv has 79 rows, of which 77 are plant traits (pig and oyster have 1 each, both 0), and 25 are ±1.
- Set sizes (Methods, l.83): r01_sizes.csv rows `random,all` (n_tr 198, n_cal 99, m 74) and `newgroup,all` (n_tr 116, p10–p90 59–279; n_cal 95, 57–223; m 11, 6–34; n_sup median 2).
- LGO-CS shift association 0.38 / 0.40 (l.159): e10_shift_dependence.csv, LGO-CS spearman_fdp_shift_all 0.380 (GBLUP) and 0.397 (GBLUP-PC). RM-CS 0.261 / 0.256.
- Bayesian returned lists with GBLUP-PC 0.457 (0.406–0.513): pooled_E10.csv `newgroup,GBLUP-PC,bayesFDR,0.2,0.2`, cfdr 0.4567 (0.4057–0.5126).

| Issue | Pass 1 | Pass 2 |
|---|---|---|
| R01-01 | partial | partial |
| R01-02 | partial | partial |
| R01-06 | partial | closed |
| R01-07 | partial | closed |
| R01-08 | partial | partial |
| R01-11 | partial | partial |
| R01-12 | partial | partial |
| R01-15 | partial | partial |

### R01-01: partial
- Done: the Abstract (l.19) now scopes the claim to "25 of 77 traits with a documented direction". This is correct.
- Still open: E3 and E7 were not repeated in the desirable direction (response addendum), but Results l.135 still ends "The direction in which 'superior' is defined therefore does not change any conclusion of this paper". The size-matched claim (E7) and the group-level results (E3) were tested only on the upper tail. The barley BaMMV/BaYMV and bean PHI directions are still 0, "not documented in EasyGeSe" (trait_direction.csv rows 65, 66, 71); the original publications were not consulted.
- **To close:** (a) run E7 (matched list size) on the E9 partitions, or rewrite l.135 to "does not change the conclusions of E1 and E2; E3 and the size-matched comparison (E7) were evaluated in the upper tail only"; and (b) take the barley virus-score and bean PHI directions from the source publications, or state in the Methods that they were not determinable and why.

### R01-02: partial
- Done: the Methods (l.83) now report n_train, n_cal and m with 10th–90th percentiles, and the median number of superior candidates. All values match r01_sizes.csv.
- Still open: no realistic-size scenario was added. This could be built from existing data (barley new-group m has a median of 160), but it was declined. The Limitations (l.201) say nothing about candidate-set size, contrary to what the response states. Results l.129, "results did not depend on candidate-set size", is general, but it holds only for LGO-CS: in r01_strata.csv the plug-in FDR rises from 0.067 (m ≤ 10) to 0.256 (m > 50). The > 50 stratum is 14 units and 453 partitions from three datasets, so it is confounded with dataset.
- **To close:** add to the Limitations that new-group candidate sets were small (median 11, 6–34) compared with breeding cohorts of hundreds, and that the only larger-m evidence is the > 50 stratum (453 partitions, 14 units, three datasets). Change l.129 to "LGO-CS return rate and FDR did not depend on candidate-set size within the range studied". (Non-blocking: l.117 still cites "Figures 7A and 7B" for truncation fractions that are tabulated in Table S8(a).)

### R01-06: closed
The fix needs new data: a dataset with cycle or year structure. The gap is stated honestly:
- Limitations (l.201): the populations are panels, not breeding programmes; the new groups are k-means clusters, rice subpopulations and pine family sets; the pine families share parents with training families; forward-in-time validation "was not possible with these data and is the main shift breeders face"; and "our conclusions are limited to the panels studied".
- Methods (l.45): the pine half-sib structure is stated.
- Claims are scoped: the title says "public plant panels", and the Discussion and Conclusion say "In these panels" and "In public plant panels". No claim about breeding cycles remains.

### R01-07: closed
- Done: "pre-registered" is gone from the title (l.1). The Abstract labels the returned-list, direction and structure analyses post hoc (l.17, l.19). The Limitations (l.201) state that the plan was committed to the project's own repository about 2 h before the release run, "not lodged with an independent registry", and that the confirmatory results are negative.
- The independent registry deposit is an author action (AUTHOR_VERIFICATION_CHECKLIST.md); filing one now would not make the study pre-registered in any case. Fixes 1 and 2 of the review are met.
- Non-blocking: the Conclusion (l.205) restates the returned-list result (0.439) without "(post hoc)"; adding it would align it with the Abstract.

### R01-08: partial
- Done: the unsupported claim "can be estimated from a few phenotyped lines" was removed. The text (l.193) now says within-group predictive ability "can be estimated from historical data by validating the model across groups (leave-group-out cross-validation)".
- This replacement is also unsupported here. The response says that E10 reports it, but E10 reports the realised predictive ability among the new-group candidates (e10_predictive_ability.csv), not a leave-group-out CV estimate from the training groups, and no analysis shows that such an estimate predicts the realised r or the truncation FDR of the new group.
- No constructive tool (list-level error estimate, validated go/no-go rule, capacity-aware rule) was added, and the article was not reframed or shortened: the word count is 10,575 (l.11).
- **To close:** either (a) add an analysis showing that the leave-group-out CV predictive ability on the training groups, or the implied bivariate-normal truncation FDR, tracks the realised new-group r or FDR per unit (this is a list-level error estimate the reviewer would accept); or (b) cite literature for the l.193 claim and leave the novelty and article-type question to the editor, stating this explicitly in the response.

### R01-11: partial
- Done: the Abstract (l.19) now says "main results" were unchanged and names shared calibration and the Bayesian returned lists as exceptions. The breeder section (l.193) qualifies the Bayesian guide. LGO-CS shift dependence is reported (0.38 vs 0.40, l.159). Scoping E10 to E1/E2 is stated in Amendment A5.2 (Supplement l.192).
- Still open: three secondary results changed, not two. The plug-in rule under shift was valid with GBLUP (FDR 0.094, 3.2% of units, criterion yes) but not with GBLUP-PC (0.184, 0.168–0.202; 15.3% of units; criterion no). See pooled_E10.csv rows `newgroup,GBLUP,plugin,0.2,0.2` and `newgroup,GBLUP-PC,plugin,0.2,0.2`, and Table S12. Results l.159 says "altered two secondary ones" and the Abstract names two. Results l.115 attributes the low plug-in FDR under shift to GBLUP shrinkage, and E10 directly confirms this, but the manuscript never says so.
- **To close:** in l.159 change "two" to "three" and add the plug-in result (0.094 → 0.184, 15.3% of units, criterion no). In the Abstract, name the plug-in rule as well; alternatively, if "these covariates changed the validity of the shrinkage-dependent rules (shared calibration, plug-in)" is used, keep it within the word limit. (Non-blocking: Table S12's header has two "α" columns, and the second should be "q".)

### R01-12: partial
- Unchanged since pass 1; the addendum lists it as not addressed.
- r01_h2_by_trait.csv (154 rows) exists, and per-unit predictive ability is stored in the E10 outputs, but neither is tabulated. The number of environments and the phenotype type per dataset need source metadata.
- The pine phenotype is still described as "suggest[ing] family- or clone-level values" (l.201), without a check against Resende et al. (2012).
- The Limitations do state phenotype-type uncertainty and that genotype × environment interaction was not modelled.
- **To close:** (a) add a supplementary table of per-trait GBLUP h² (from r01_h2_by_trait.csv) and per-trait predictive ability (E10, GBLUP, by design), with n. This needs no new data. (b) State the pine phenotype definition from Resende et al. (2012), or state explicitly that the source does not specify it. (c) Report the number of environments where the source gives it, otherwise "not reported in source".

### R01-15: partial
- Done: q = 0.3 is in Table S2. The Methods (l.53) and Limitations (l.201) explain why c is set on the training phenotypes and that checks are not identified in these data; the check-based threshold therefore cannot be done and is honestly stated. The Discussion (l.189) has one breeding-terms remark on the empty-list case ("attractive when advancing an inferior line is costly and advancing nothing is acceptable"; a fixed-capacity breeder gains nothing over truncation).
- Still open: there is no within-cohort threshold sensitivity, even as an evaluation-only definition, and no statement that the FDR magnitudes are conditional on this choice of c. The operating α (0.1–0.2) is still not discussed in terms of what error a breeder can accept, given the power of 0.08–0.17.
- **To close:** (a) either run an evaluation-only sensitivity with "superior" defined as the top q of the candidate cohort (truncation and LGO-CS at least), or add to the Limitations that all FDR magnitudes are conditional on a training-population threshold and that a cohort-relative or check-based definition was not evaluated. (b) Add one or two sentences in "What a breeder can take from this" on choosing α, relating the tolerated share of inferior advanced lines to the power cost (Table 2) and the empty-list action (advance nothing, or fall back to truncation, or to the max ŷ > c triage).

### Summary of pass 2
- Closed: R01-06 and R01-07.
- Partial, each with a text-level or re-analysis-level fix that needs no new data: R01-01, R01-02, R01-08, R01-11, R01-12, R01-15.
- No new FATAL or MAJOR problem was found.
- New MINOR problems: the response addendum wrongly states that E10 reports leave-group-out CV predictive ability (R01-08), and Table S12 has a duplicated "α" column header.

## Pass 3 (session 18)

Independent verifier, HEAD 7bac289, 2026-12-03. Scope: the six issues left partial by pass 2 (R01-01, -02, -08, -11, -12, -15). Checked against manuscript/build/Manuscript.md (line numbers below), supplementary/Supplementary_Material.md (Table S16) and results/release/{r01_strata, pooled_E10, r01_h2_by_trait}.csv, plus results/runs/E10/*/release/*/*/metrics.csv.gz for the S16 predictive abilities.

New numbers spot-checked, all match:
- LGO-CS by set size (l.129): r01_strata.csv `newgroup,LGO-CS,m_bin`: p_list 0.328/0.271/0.281/0.276 and FDR 0.147/0.087/0.097/0.124; > 50 stratum 453 partitions, 14 units. Plug-in FDR 0.067 (m ≤ 10) to 0.256 (m > 50).
- Plug-in under shift (l.159, Abstract l.19): pooled_E10.csv `newgroup,GBLUP,plugin,0.2,0.2` FDR 0.094, 3.2% of units, criterion True; `newgroup,GBLUP-PC,plugin,0.2,0.2` FDR 0.184, 15.3% of units, criterion False.
- Table S16 h² = mean of r01_h2_by_trait.csv `random` rows (pine density 0.949 → 0.95; wheat EW 0.117 → 0.12). Predictive ability recomputed from the E10 GBLUP truncation rows: pine density 0.95 (100) / 0.74 (196), wheat EW 0.55 (100) / 0.17 (81), lentil DTF 0.76 / 0.15 (89), rice Flowering_time_at_Aberdeen −0.00 / −0.09 (127). All match S16; S16 has the 77 plant traits.

| Issue | Pass 2 | Pass 3 |
|---|---|---|
| R01-01 | partial | closed |
| R01-02 | partial | closed |
| R01-08 | partial | closed |
| R01-11 | partial | closed |
| R01-12 | partial | partial |
| R01-15 | partial | closed |

### R01-01: closed
- (a) l.135 now ends "does not change the conclusions drawn from E1 and E2 (E3, E5 and E7 were run in the upper tail only)". Met.
- (b) Methods l.99 states that the barley BaMMV/BaYMV and bean PHI directions were not assigned because the EasyGeSe documentation gives neither the scoring direction nor, for PHI, the code meaning, and that they were not inferred. This is the "state why not determinable" option. Met.

### R01-02: closed
- The Limitations ("Fifth", l.201) state the median new group of 11 candidates (6–34) against breeding cohorts of hundreds, and that evidence for > 50 candidates comes only from 453 partitions of the independent datasets. Results l.129 is now scoped to LGO-CS and reports that the plug-in FDR rises with set size (0.067 to 0.256). Met.
- Non-blocking: l.129 still opens "Two features of the design could drive these verdicts, and neither did" right before reporting that the plug-in rule did depend on set size; "within the range studied" was not added. l.117 still cites "Figures 7A and 7B" for values tabulated in Table S8.

### R01-08: closed (literature-citation option)
- l.193 now says within-group predictive ability "can be approximated from historical data by validating the model across groups (leave-group-out cross-validation; Pszczola et al., 2012; Clark et al., 2012)" and adds "(we did not test how well such an estimate tracks the realised ability in a new group)". Both references are in the reference list. The claim is cited and hedged.
- The response addendum states that novelty and article type are left to the editor. This meets option (b) of pass 2. The novelty concern itself is an editorial judgement and is not resolved by the authors.

### R01-11: closed
- l.159 now says "altered three secondary ones" and adds the plug-in result (GBLUP FDR 0.094, criterion met; GBLUP-PC 0.184, 15.3% of units above α). The Abstract (l.19) names shared calibration, the plug-in rule and the Bayesian returned lists. Numbers match pooled_E10.csv. Met.
- Non-blocking: Table S12's duplicated "α" header (second should be "q") was not checked as part of this pass's demand.

### R01-12: partial
- Done: (a) Table S16 gives per-trait GBLUP h² and predictive ability (random split and new group) with partition counts; values verified above. (c) The Limitations (l.201) and the S16 caption state that EasyGeSe does not report the number of environments. Accepted as "not reported in source".
- Still open: (b) the pine phenotype unit is still attributed only to EasyGeSe, and l.201 still infers it from the h² ("suggest family- or clone-level values"). Pass 2 asked for a check against the original publication, Resende et al. (2012), which is already in the reference list.
- **To close:** read Resende et al. (2012, Genetics) and state in l.201 and the S16 caption how the pine phenotypes were defined there (the verifier's recollection is that they were de-regressed breeding values from clonally replicated trials, but this must be confirmed from the paper, not taken from here). If the paper does not specify it, say "neither EasyGeSe nor Resende et al. (2012) specify…". Remove the h²-based inference or keep it only as supporting.

### R01-15: closed
- (a) Limitations "Third" (l.201): "every FDR reported here is relative to that reference population, not to the candidate cohort or to check cultivars", and checks are not identified in these data. This is the limitation option. Met.
- (b) l.193 adds that a lower α buys fewer false entries only at the cost of fewer returned lists and lower power (Table 2), that α should be set to the share of advanced lines the programme can afford to lose, and what to do when no list is returned. Together with the "Third" point (compare the best prediction with the threshold), this meets the demand.
- Non-blocking: l.193 opens "Three practical points follow" but now has a fourth ("Finally").

### Summary of pass 3
- Closed: R01-01, R01-02, R01-08, R01-11, R01-15. Together with R01-06 and R01-07 from pass 2, every R01 issue is closed except R01-12.
- Partial: R01-12, a text-level fix that needs only the cited source paper (pine phenotype definition from Resende et al., 2012).
- No new FATAL, MAJOR or MODERATE problem was found. Non-blocking wording items: l.129 opening sentence, l.193 "Three practical points" (now four), l.117 figure reference, Table S12 header. A side observation outside the R01 scope: commit 7bac289 dropped the `cand.E*` and `units.E2.*` keys from results/manuscript_numbers.json; no manuscript or supplement source references them, so no text is affected.

### R01-12 closure note (author side, session 18)
Pass 3's single remaining fix applied: Limitations "Fourth" and the S16 caption now give the pine phenotype definition from the source paper (Resende et al., 2012: "the estimated breeding values were deregressed into phenotypes (DP) following ... Garrick et al. (2009)", checked in the Europe PMC full text of PMC3316659) and no longer infer it from h². Also "Three practical points" -> "Four". Status set to closed per pass 3 ("Remaining fix" was the only open item).
