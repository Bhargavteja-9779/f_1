# Review R02: novelty and prior art

Manuscript: "False discoveries among genomically selected lines from new genetic groups: conformal selection evaluated in public plant panels" (Frontiers in Plant Science, Plant Breeding section)

Reviewer: R2 (novelty and prior art). Starting position: reject unless the manuscript shows otherwise.

Files read: `manuscript/build/Manuscript.md`, `supplementary/Supplementary_Material.md` and `REVIEW/real_reviewer_patterns.md`. I also read `src/gscs/conformal.py` and the RM-CS call in `src/gscs/experiments.py` to check how the methods are described.

Literature search, 2026-12-03, run by me:
- arXiv API queries: "conformal selection" (150 hits screened); conformal AND genomic/breeding/polygenic/crop; "cross-conformal" AND selection; jackknife+ AND conformal AND FDR; conformal AND scaffold/cluster AND selection AND FDR.
- Crossref queries: conformal prediction genomic prediction; conformal genomic selection plant breeding; conformal selection FDR; conformal p-values under distribution shift; FDR in genomic selection candidates; prediction intervals in genomic prediction; conformal prediction in plant breeding; conformal prediction for polygenic scores; coincidence index; Bayesian posterior selection in genomic selection; conformal GBLUP; conformal methods for animal breeding values.
- Every DOI and arXiv id below was fetched from Crossref or the arXiv API, and I read the abstract. For Lee and Ren I also read the full text, pp. 1–10.

## Summary of the submission

The authors analyse seven EasyGeSe plant panels and use two animal sets as external checks. They compare truncation, a plug-in threshold, Gaussian intervals, a Bayesian FDR rule and conformal selection (Jin and Candès 2023). Conformal selection is run with three calibration designs: shared random, a relationship-matched group split (RM-CS, the pre-registered rule) and leave-group-out cross-conformal (LGO-CS, added by amendment). Candidates are random lines or a whole new genetic group.

The headline results are:
- Truncation has an FDR of 0.51 for random candidates and 0.68 under shift.
- RM-CS fails under shift (0.215 at α = 0.2).
- LGO-CS holds the pooled FDR at 0.120 but returns a list in only 29% of partitions. Its returned lists have an error of 0.439, about the same as truncating the same number of lines.
- Group-level error increases with the phenotypic mean of the new group.

The pre-registration and the honest reporting of negative results deserve credit.

The Introduction makes these novelty claims:
- (a) "We found no application of conformal selection to breeding candidates".
- (b) "no study measuring the false discovery proportion of the selection rules breeders use".
- (c) the hierarchical, Mondrian and cross-conformal approaches have not been "examined with genomic prediction models".

The Discussion adds:
- (d) RM-CS failed because there were too few calibration groups. This is presented as an empirical finding.
- (e) Recent conformal selection methods "keep the same marginal guarantee, so the distinction between the average error and the error of a returned list applies to them as well". A breeder therefore cannot use α as the error of the list in hand, and choosing a relaxed level after the fact is invalid.
- (f) Hierarchical conformal methods "require labelled lines of the group in question".
- (g) The open problem of combining a few local phenotypes with historical calibration lines.

My search finds that claim (a) is false. Claims (b), (e) and (f) are false or mischaracterise the cited work. Claim (d) was predicted and solved, with a valid method, in a paper the authors cite (Lee and Ren). The two conclusions that frame the paper had already been reported in another domain a month before submission: conformal selection under group shift is a data-driven list size, not a better ranking, and its average control comes from abstention. What remains new is the breeding-domain evidence: real panels, a pre-registered plan, and a direct look at returned lists. That can still be publishable. In its current form, however, the paper claims more novelty than it has, and it omits the two baselines that address exactly its scenario and its practical question.

## Issues

### R02-01 [MAJOR] A conformal-selection study of genomic selection candidates was published in this journal three days before the date of this review and is not cited

- **Location:** Introduction, paragraph 4 ("We found no application of conformal selection to breeding candidates"; "None of these has been examined with genomic prediction models"); contribution paragraph; Discussion.
- **Evidence:** Kumar, P., Bharteey, P. K., Swami, P. (2026). Calibrated genomic selection: split-conformal prediction intervals for deep and linear genomic prediction in simulated sesame (*Sesamum indicum* L.) panels. *Frontiers in Plant Science* 17, 2021142. doi: 10.3389/fpls.2026.2021142 (issued 2026-11-30). The abstract reports the following:
  - GBLUP and deep models, with split-conformal calibration.
  - "conformal p-values allowed lines to be advanced with the false discovery rate controlled on average at 0.20 (realised 0.06–0.12) … although the rule often advanced no lines".
  - Coverage evaluated for "an unseen, weakly differentiated subpopulation" and for an unseen environment, where coverage "was restored by calibrating on lines phenotyped there".
  - Coverage measured against phenotypes and against true breeding values.
- **Why it matters:** The study overlaps with contributions (ii), (iv) and (v): conformal p-values plus BH on GBLUP, frequent abstention, an unseen subpopulation, local calibration, and phenotype versus breeding value. It appeared in the target journal and section. Novelty claim (a) is now factually wrong, and the editor will see the overlap at once.
- **Fix:**
  - Cite Kumar et al. (2026).
  - Delete "We found no application …" and "None of these has been examined with genomic prediction models".
  - State the actual differences: real public panels rather than simulation; candidates that form a whole new genetic group; a comparison of calibration designs; the error of returned lists; size-matched truncation; pre-registration.
  - In the Discussion, compare the two studies' findings on abstention and on local calibration.
- **New experiment:** No.

### R02-02 [MAJOR] Lee and Ren (2025) is mischaracterised. It already explains why the pre-registered RM-CS design fails, and it gives finite-sample-valid selection for new groups that was not run as a baseline

- **Location:**
  - Methods, RM-CS paragraph: "when groups are exchangeable, calibration and candidate scores are then exchangeable in distribution over the random assignment of groups".
  - Introduction, paragraph 4.
  - Discussion, "Marginal versus group-level error": "Mondrian and hierarchical conformal methods give group-level guarantees but require labelled lines of the group in question (Vovk et al., 2005; Dunn et al., 2023; Lee and Ren, 2025)".
  - Results and Discussion on why RM-CS failed (H2).
- **Evidence:** Lee, Y., Ren, Z. Selection from Hierarchical Data with Conformal e-values. arXiv:2501.02514 (v2, 23 Oct 2026). I read pp. 1–10.
  - Their setting (Section 2) is "new inputs from M groups … without their corresponding outcomes", under hierarchical exchangeability: groups are exchangeable, and lines within a group are exchangeable. This is exactly E2, where a whole new genetic group has no phenotyped lines.
  - Section 3.2, "Failure of direct generalization of CS", shows the following. Pooling every calibration unit from held-out groups does not give unit-level exchangeability with a candidate unit. Only a subsample of one unit per calibration group is exchangeable with it, and even then p-value BH "results in a substantial FDR violation" (counterexample in their Appendix C).
  - They then construct subsampling and hierarchical conformal e-values with e-BH, which have finite-sample FDR control for units in new groups and need no labelled data from those groups.
  - Lee and Ren (p. 5) also describe Dunn et al. (2023, doi: 10.1080/01621459.2022.2060112) as constructing prediction sets "for a test input in a new cluster". The Discussion's statement that these methods need labelled lines of the target group is therefore wrong for both papers. Their guarantee is marginal over groups, not group-conditional.
  - The code (`src/gscs/experiments.py`, `"RM-CS": S.cs(y_cal, mu_ca, mu_te, c, alpha)`) pools every line of the calibration groups. This is the construction that Lee and Ren show to be invalid.
- **Why it matters:**
  - The confirmatory negative result (H2 rejected) is presented as an empirical discovery whose cause the authors worked out after the fact ("too few groups for their group effects to average out"). It follows from known theory in a paper the authors cite.
  - The Methods sentence that justifies RM-CS is incorrect as stated.
  - The one published method designed for this exact scenario, with a finite-sample guarantee, is absent from the comparison. Instead the paper's best rule (LGO-CS) is an ad hoc heuristic without a guarantee. This is the baseline gap that reviewers raise most often (patterns T1, T4, T16).
- **Fix:**
  - Correct the Methods sentence: lines are exchangeable within groups and groups across groups, not lines across groups.
  - Correct the Discussion's description of Dunn et al. and Lee and Ren.
  - Reframe the RM-CS failure as expected from Lee and Ren, Section 3.2.
  - Add Lee and Ren's subsampling and hierarchical conformal e-values (e-BH) as rules in E2 and E3, using the same partitions and GBLUP scores. Report FDR, the share of partitions with a returned list, the FDR of returned lists and power alongside LGO-CS. Label the comparison post hoc.
- **New experiment:** Yes. It reuses the E2/E3 partitions and is computationally trivial.

### R02-03 [MODERATE] LGO-CS is presented as an amendment-added design without a guarantee, although finite-sample-valid ways to train on all labelled data exist and are mischaracterised in the manuscript

- **Location:** Methods, LGO-CS ("cross-conformal p-values lack the exact finite-sample guarantee … so we evaluated validity empirically"); Discussion, "Average control and the error of a returned list" (Bai and Jin, 2026, and Gui et al., 2026 are cited only as ways to recover power).
- **Evidence:**
  - Bai, T., Jin, Y. (2026). Optimized conformal selection: powerful selective inference after data-dependent score construction. *JRSSB*, qkag139. doi: 10.1093/jrsssb/qkag139; arXiv:2411.17983. The abstract proposes procedures for "(ii) training the score with all labeled data without sample splitting" with "finite-sample FDR control".
  - Gui, Y., Jin, Y., Nair, Y., Ren, Z. (2026). ACS: An interactive framework for conformal selection. *JASA*. doi: 10.1080/01621459.2026.2757634. The abstract says ACS can "partially reuse the data … while maintaining rigorous control of the FDR".
  - Together with Lee and Ren (R02-02), these cover the two needs that motivated LGO-CS: reusing every labelled line, and treating groups as the units.
- **Why it matters:** The manuscript describes these papers as power-boosting refinements that "keep the same marginal guarantee". In fact they give valid alternatives to the heuristic the paper recommends. A statistics-literate reviewer will ask why a method without a guarantee was built when guaranteed ones exist. The borderline unit-level result for LGO-CS (6–7 of 124 units above α) is the kind of failure that a guaranteed method would avoid.
- **Fix:**
  - Describe OptCS and ACS accurately.
  - State plainly that LGO-CS is a heuristic, a cross-fitted version of CS with groups as folds, and add a citation for that idea.
  - Either compare it with OptCS full-sample training combined with group-level folds, or explain why OptCS's exchangeability conditions fail under group shift. If they fail, Lee and Ren's method is the valid comparator (R02-02).
- **New experiment:** Recommended. It can be combined with R02-02.

### R02-04 [MAJOR] The central "list in hand" message ignores conformal methods that bound the false discovery proportion of the returned list itself

- **Location:**
  - Abstract, Discussion: "Their nominal level is an average over selections, not the error of the list in hand".
  - Discussion, "Average control and the error of a returned list": "they keep the same marginal guarantee, so the distinction … applies to them as well".
  - "What a breeder can take from this": "rather than selected at a relaxed level chosen after the fact".
  - Conclusion.
- **Evidence:**
  - Song, Z., Jin, Y., Candès, E. J. (2026). Everywhere Valid Bounds on False Discovery Proportions in Conformal Inference. arXiv:2605.20726. From the abstract: they give "finite-sample, distribution-free upper bounds on the FDP that hold simultaneously over all possible rejection thresholds, enabling arbitrary post hoc selection of the threshold", including for conformal selection.
  - Gazin, U., Blanchard, G., Roquain, E. Transductive conformal inference with adaptive scores. arXiv:2310.18108. They derive the joint (Pólya urn) distribution of conformal p-values and "uniform, in-probability guarantees".
  - Zhu, M., Simeone, O. (2026). Beyond Fixed False Discovery Rates: Post-Hoc Conformal Selection With E-Variables. *IEEE TPAMI* 48, 17017–17028. doi: 10.1109/TPAMI.2026.3728067; arXiv:2604.11305. Their method provides a path of selection sets "each paired with a data-driven false discovery proportion (FDP) estimate", with a post hoc guarantee.
- **Why it matters:**
  - The paper's main practical conclusion is that FDR is an average and a breeder cannot use α as the error of the list in hand. This is textbook (Storey 2002/2003, which the authors cite).
  - More importantly, the conformal literature already provides what the breeder needs: a high-probability bound on the FDP of the list actually returned, valid even when the list size is chosen after looking at the data.
  - The Discussion's general statement about "recent conformal selection methods" is false for these papers.
  - The advice against choosing a level after the fact is too broad: simultaneous FDP bounds make that choice valid.
  - Without these methods the paper criticises one specific guarantee (FDR) and presents the criticism as a limitation of conformal selection in general.
- **Fix:**
  - Cite and discuss the three papers.
  - Add a post hoc analysis on the existing E1/E2 partitions: compute the Song et al. simultaneous FDP upper bound, at confidence 0.8 or 0.9, for truncation lists of every size and for the lists returned by the α-controlled rules. Report how often the bound covers the realised FDP and how tight it is with a median of 11 candidates.
  - Revise the Abstract, Discussion and Conclusion to read roughly: "FDR-controlling rules do not describe the list in hand; FDP-bounding conformal methods do, at the cost of …".
- **New experiment:** Yes, a post hoc analysis that reuses the partitions; per-line predictions are needed for E2.

### R02-05 [MAJOR] The conclusions that frame the paper were published for an analogous group shift (molecular scaffolds) a month earlier, and the size-matched truncation identity follows from the definition of the method

- **Location:** Contribution (iii); Results, "Lists that are returned …" and "Which lines a rule chose mattered little; how many it chose mattered a great deal"; Figure 7; Discussion, "The matched comparison shows where the value of calibration lies"; Abstract, Discussion ("chose how many top-ranked lines to advance, not which").
- **Evidence:**
  - Srivastava, A., Kassetty, K. (2026). Abstention Spends Its Budget on Local Label Variance More Than on Novelty: Auditing Conformal Calibration and Selective Prediction under Molecular Scaffold Shift. arXiv:2611.01512 (2026-11-01). The abstract reports the following:
    - Under a Bemis–Murcko scaffold split, the analogue of a new genetic group, "exact conformal selection exceeds its false discovery rate target under training-scaffold calibration (0.303 at q=0.2) and is consistent with it under novel-scaffold calibration, contributing a data-driven batch size rather than a better ranking".
    - Gating "never improves hit precision over ranking by point prediction".
    - Calibration "provenance" decides validity, which is the paper's shared-versus-group-held-out calibration contrast.
  - Malekpouri, M., Lotfi, S. (2026). What Conformal Selection Can Certify in CRISPR Off-Target Design: Benchmark Leakage, Free Baselines, and a Finite-Sample Cohort Requirement. arXiv:2611.15555. From the abstract: "a conformal p-value cannot fall below one divided by the calibration cohort size plus one … the accepted set is consequently empty in over ninety-six percent of splits", and trained models are "not beaten" by free baselines. This is the same arithmetic the manuscript uses for local calibration (1/(m + 1)) and for frequent abstention.
  - Jin and Candès (2023, arXiv:2210.01408) already note that with a score monotone in μ̂ the selection set is {μ̂ above a data-dependent threshold}. The manuscript concedes that the size-matched result "follows directly from the p-value formula".
- **Why it matters:**
  - "CS is a stopping rule for the list, not a better ranking", "average control comes from abstention" and "in-distribution calibration fails under group shift whereas group-held-out calibration works" are the three messages the Abstract and Discussion rely on. All three have been reported, in nearly the same words.
  - For split conformal selection, the exact reproduction of the error by size-matched truncation is an algebraic identity, not an empirical finding. Only the LGO-CS comparison (a difference of −0.030) is empirical.
  - The novelty therefore reduces to confirming these points in breeding data (pattern T4: "just an application").
- **Fix:**
  - Cite both papers.
  - Rewrite contribution (iii) as a confirmation in breeding data.
  - State in Results that for RM-CS and CS-shared the size-matched equality holds by construction, and keep the empirical claim to LGO-CS and the Bayesian rule.
  - Shorten the section and Figure 7 accordingly.
  - Move the main novelty claim to what is new: real panels, genetic-group shift, a pre-registered confirmatory design, and the comparison with Bayesian and Gaussian-interval rules.
- **New experiment:** No.

### R02-06 [MAJOR] The claim that nobody has measured the false discovery proportion of breeders' selection rules is false, including for papers the authors cite, and the framing of correlation contradicts the paper's own results

- **Location:** Introduction, paragraphs 2 and 4 ("none of them tells the breeder what fraction of an advanced list is likely to be wrong"; "no study measuring the false discovery proportion of the selection rules breeders use"); contribution (i); Results, "Truncation advances many lines …".
- **Evidence:**
  - Montesinos-López, O. A., Kismiantini, Montesinos-López, A. (2023). *BMC Genomics* 24, 220. doi: 10.1186/s12864-023-09294-5. The abstract says the threshold "can be decided in terms of a quantile (for example 80%, 90%, etc.) or as the average (or maximum) of the performance of the checks", and lines are classified as top or not top by a threshold on predictions. This is the manuscript's plug-in rule with the same training-quantile threshold.
  - Montesinos-López, O. A., et al. (2025). *Plants* 14, 308. doi: 10.3390/plants14030308. It benchmarks threshold rules for "select[ing] the top (or bottom) lines with more Precision", using F1 and Kappa. Precision is exactly 1 − FDP of the advanced list.
  - The coincidence index, the share of selected entries that are truly in the top set (Hamblin, J., Zimmermann, M. J. de O. (1986). Breeding Common Bean for Yield in Mixtures. *Plant Breeding Reviews*, 245–272. doi: 10.1002/9781118061015.ch8), has long been the breeders' measure of 1 − FDP for truncation.
  - The manuscript's own result: truncation FDR "restates within-group predictive ability in selection terms", and it matches a bivariate normal with r ≈ 0.31. This contradicts the Introduction's statement that "Correlation is a poor guide to the selection decision".
  - Wang and Yan (2026; doi: 10.3389/fpls.2026.1951182), cited for that statement, conclude that "Pearson's r remains informative for broad model comparison" and that large differences among models with similar r "were uncommon".
- **Why it matters:** Contribution (i) is presented as filling a gap that does not exist. The only new element is the guarantee, and the paper's own results show the guarantee is met mainly by abstaining. The same group's tuned-threshold rule (RO), which the authors cite, is a natural baseline that is missing (T1).
- **Fix:**
  - Delete "no study measuring …".
  - Acknowledge that precision, F1 and the coincidence index measure 1 − FDP, and that what is new here is a threshold fixed in advance relative to a reference population, together with the comparison against α-controlled rules.
  - Describe Wang and Yan accurately, and remove "Correlation is a poor guide", or reconcile it with the bivariate-normal result.
  - Either add the Montesinos-López RO rule (threshold tuned for sensitivity equal to specificity) as a baseline, or explain why it is equivalent to plug-in with a different threshold.
- **New experiment:** Optional (the RO baseline).

### R02-07 [MODERATE] The mechanism analysis and the stated "open problem" have existing theory that is not cited

- **Location:** Results, "Error within a particular new group" (group-level FDR rises with the new group's phenotypic mean; Spearman ρ = 0.50); Discussion, "Marginal versus group-level error" (combining a few local phenotypes with historical calibration lines is left "as an open problem").
- **Evidence:** Choi, S. (2026). Conformal Selection under Prevalence Shift: FDR Bounds and Finite Calibration. arXiv:2606.22336. From the abstract:
  - It derives the worst-case FDR of clipped cfBH when the test and source populations differ in the share of non-targets, or in how non-target scores are distributed. For example, "a nominal level of 10% can yield FDR approaching 40%".
  - It shows that calibrating against labelled non-targets only imposes "a minimum number of candidates" in every nonempty selection.
  - It gives "a correction for pooling" a random labelled sample from the test population with source non-targets, a correction that controls FDR.
- **Why it matters:**
  - A new group with a higher mean has non-targets lying just below c, whose predictions are shifted relative to calibration non-targets. That is the non-target score shift Choi bounds.
  - The "open problem" of pooling local and historical calibration lines has a published, FDR-controlling solution.
  - The exploratory finding is therefore a special case of known theory, and the manuscript does not state this.
- **Fix:**
  - Cite Choi (2026) and interpret Figure 4B through it, separating the prevalence effect from the shift in non-target scores.
  - Either drop the "open problem" sentence or test the pooled correction in E3 with m = 10 or 20 local lines.
- **New experiment:** Optional (the pooled-correction variant of local calibration in E3).

### R02-08 [MINOR] The comparison of phenotype and genetic value omits conformal selection with noisy responses

- **Location:** Results and Discussion, "Phenotype versus genetic value".
- **Evidence:** Yu, C., Wei, H., Jing, B. (2026). Robust Conformalized Selection with Noisy Responses. arXiv:2607.22985. The abstract shows that existing conformal selection methods "fail to control the false discovery rate (FDR) or suffer from severe power loss under contaminated calibration data", and proposes Robust Conformalized Selection (RCS). The phenotype as a noisy measurement of genetic value is this setting. Kumar et al. (2026; R02-01) also report calibration against true breeding values.
- **Why it matters:** E5 is presented as new evidence that a bound on phenotypes is conservative for genetic merit. The relationship between the two is a known noisy-label problem with its own theory.
- **Fix:** Cite both papers, and frame E5 as an empirical check of a known noisy-response setting.
- **New experiment:** No.

### R02-09 [MINOR] Directly relevant breeding work on what cross-validation accuracy implies is missing

- **Location:** Introduction, paragraph 3; Discussion, "What a breeder can take from this", first point (within-group predictive ability estimated by leave-group-out CV).
- **Evidence:** Runcie, D. E. (2026). The use of cross-validation has overestimated the value of genomic selection in plant breeding. Preprint, doi: 10.64898/2026.01.05.697784. The abstract argues that "cross-validation-based estimates can be dramatically inaccurate" for selection among a fixed set of candidates, and that analytical expressions are more informative.
- **Why it matters:** This preprint supports the paper's main explanation, that the error is set by within-group accuracy. It also calls into question the recommendation to rely on leave-group-out CV estimates, which the authors admit they did not test.
- **Fix:** Cite Runcie (2026), and qualify the recommendation.
- **New experiment:** No.

### R02-10 [MINOR] The validity of conformal selection is attributed imprecisely, and the identity between pFDR and FDR is stated as an approximation

- **Location:** Introduction, paragraph 4 ("the procedure is valid because conformal p-values satisfy the positive dependence condition … (Bates et al., 2023)"); Discussion ("the positive FDR … approaches FDR / P(list returned) (Storey, 2003): here 0.120 / 29%").
- **Evidence:**
  - Bates et al. (2023, doi: 10.1214/22-AOS2244) prove that p-values sharing one calibration set are PRDS in outlier detection.
  - The FDR result for selection with an unknown test label is Jin and Candès's theorem (arXiv:2210.01408). It requires a score that is monotone in y, a condition the manuscript never states. Lee and Ren (Section 3.1) summarise it in the same way.
  - FDR = pFDR · P(R > 0) is an identity, not a limit. The numbers quoted give 0.120 / 0.29 = 0.41, against 0.439 reported. The difference comes from averaging unit means rather than from any approximation.
- **Fix:**
  - Attribute the FDR result to Jin and Candès (2023) and state the monotonicity condition (the clipped score satisfies it).
  - Write FDR = pFDR · P(R > 0), and explain the discrepancy as an artefact of unit averaging.
- **New experiment:** No.

### R02-11 [MINOR] Two cited works are characterised incorrectly

- **Location:** Introduction, paragraphs 2 and 3.
- **Evidence:**
  - Alagarasan et al. (2026; doi: 10.1093/g3journal/jkag124) is cited for "prediction across families or heterotic pools can fail". Its abstract is about prediction accuracy across traits in mango being determined by phylogenetic signal (r ≈ 0.71). It does not test across-family or across-pool prediction.
  - The summary of Wang and Yan (2026) omits their main conclusion (see R02-06).
- **Fix:** Cite Alagarasan et al. for trait-level structure dependence, or replace the citation. Summarise Wang and Yan accurately.
- **New experiment:** No.

### R02-12 [MINOR] The count of supplementary tables is inconsistent

- **Location:** Main text, "Supplementary material" section ("Supplementary Tables S1–S10").
- **Evidence:** The supplement contains Tables S1–S16. The main text cites S11–S16 in Results, Methods and Limitations.
- **Fix:** Correct the range.
- **New experiment:** No.

## Check against `REVIEW/real_reviewer_patterns.md`

- **T4, novelty: fails.** See R02-01, R02-02, R02-03, R02-05 and R02-06. Reviewers of #2 and #7 objected to "just an application", and that objection fits this paper unless the reframing is done.
- **T16, missing related work: fails.**
  - Kumar 2026, Lee & Ren (as a method), Song/Jin/Candès 2026, Srivastava & Kassetty 2026, Choi 2026, Malekpouri & Lotfi 2026, Zhu & Simeone 2026, Yu/Wei/Jing 2026, Runcie 2026 and the coincidence index are all missing or mischaracterised.
  - ACS is cited. InfoSCOP is covered by Gazin et al. 2025.
- **T1, baselines: partly fails.** Lee & Ren hierarchical e-values, OptCS full-sample training, FDP-bound methods and the Montesinos-López RO threshold are absent. Truncation, plug-in, the Gaussian interval, Bayesian FDR and weighted rules are present. Plain BH on weighted p-values is present, and Bonferroni is not.
- **T6, exchangeability: partly fails.** The argument for RM-CS is incorrect at unit level (R02-02). Otherwise the paper handles shift carefully and labels it clearly.
- **T9, theory:**
  - The guarantee status of LGO-CS is stated honestly.
  - The monotonicity condition is not stated (R02-10).
  - The pFDR identity is misstated.
- **T7, practical relevance: largely addressed.** Empty selections, α and selection differential are discussed. However, the recommendations depend on the incomplete premise in R02-04.
- **T11, overclaiming:** The novelty sentences overclaim (R02-01, R02-06). The empirical claims are generally careful and labelled post hoc.
- **T2, T3, T8, T10, T12, T13, T15:**
  - Adequately handled for a novelty review: multiple datasets, a sensitivity analysis on k, runtimes, heritability tables, grouped validation, FDR together with power, returned-list rate and selection differential, and bootstrap CIs with Holm adjustment.
  - Genotype × environment interaction and forward validation in time remain acknowledged limitations.
  - Clusters and PCs are computed transductively on all genotypes, which is disclosed and genotype-only.
- **T14, reproducibility:** The repository URL and DOI are still placeholders, so a reviewer cannot check the code-level claims from the submission itself.
- **T17, calibration cost:** Addressed through local calibration and the calibration-fraction sensitivity analysis.

## Number of MAJOR and MODERATE issues

There are seven: five MAJOR and two MODERATE.

## Scores (1–10)

| Criterion | Score | Comment |
|---|---|---|
| Novelty | 3 | Claim (a) is false (Kumar 2026). The framing conclusions were already published (Srivastava & Kassetty 2026). Contribution (i) has precedent (Montesinos-López precision/F1, coincidence index). The new-group methods problem has a valid published solution (Lee & Ren) that is not used. What remains new is the breeding-domain evidence and the pre-registered design. |
| Rigour | 6 | Pre-registration, a locked test set, an access log and labelling of post hoc analyses are well above the norm. The RM-CS justification is incorrect, and the best rule is a heuristic. |
| Statistics | 6 | Bootstrap over units and datasets, paired tests with Holm adjustment, and attention to unit-level criteria. The pFDR misstatement and the attribution of validity need fixing. The FDP-bound analysis is missing. |
| Reproducibility | 6 | Detailed supplement, seeds and deviation log. The repository URL and DOI are placeholders at submission. |
| Clarity | 5 | Dense. Results are framed as discoveries when they are identities (size-matched truncation). The count of supplementary tables is inconsistent. |
| Journal fit | 7 | Appropriate for Frontiers in Plant Science, Plant Breeding. A closely related paper appeared in the same journal three days ago. |

## Recommendation

**Reject in the current form. I would reconsider a substantially reframed resubmission as a major revision.**

A resubmission must do the following:
1. Cite and differentiate from Kumar et al. (2026) and Srivastava and Kassetty (2026), and remove the false priority claims (R02-01, R02-05, R02-06).
2. Correct the description of Lee and Ren and of Dunn et al., and add Lee and Ren's hierarchical conformal e-values as a baseline in E2 and E3 (R02-02).
3. Engage with conformal FDP-bounding methods and test one of them on the existing partitions before concluding that conformal selection cannot describe the list in hand (R02-04).

Without items 2 and 3, the main methodological and practical conclusions rest on an incomplete reading of the literature.
