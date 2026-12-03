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
