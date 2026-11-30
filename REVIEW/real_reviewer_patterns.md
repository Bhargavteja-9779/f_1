# Real peer-review patterns for work similar to "Conformal selection of breeding candidates from genomic predictions"

Compiled 2026-11-29. Every source below was retrieved, and actual reviewer text was read. No review, quote or paper here is invented. Criticisms are paraphrased. Quotes are verbatim and 25 words or fewer.

**How the sources were retrieved and checked**
- **OpenReview (#1–22).** The forum pages and `api2.openreview.net/notes?forum=` return a bot challenge (HTTP 403) to scripted clients. The reviews were instead retrieved as `Official_Review`, `Meta_Review` and `Decision` notes from the public endpoint `https://api2.openreview.net/notes/search?term=...&source=reply`, matched on `forum` id. The URL listed for each is the public forum page, which shows the same reviews in a browser.
- **eLife (#24–30).** Reviewer text was taken from the `<sub-article>` decision letters and public reviews in Europe PMC full text (`https://www.ebi.ac.uk/europepmc/webservices/rest/<PMCID>/fullTextXML`). The eLife API (`api.elifesciences.org/articles/<id>`) confirms that each article has a `decisionLetter` or `publicReviews` field.
- **F1000Research (#23).** Retrieved from the same Europe PMC source. The article page also loads (HTTP 200) and shows "Approved with Reservations".
- **Not reachable:** PeerJ review-history pages (Cloudflare 403). BMC, Nature Communications and Communications Biology peer-review files were not used.
- **Leaning of the source set:** the 30 sources lean towards ML-venue reviews (22 of 30, all from OpenReview). Genomic prediction (GP) and breeding sources come from eLife and F1000Research.

## 1. Sources

| # | Paper | Venue / year | Review URL | Type |
|---|---|---|---|---|
| 1 | Multivariate Conformal Selection | ICML 2025 | https://openreview.net/forum?id=g2tr7nA4pS | conformal (selection) |
| 2 | Multi-Condition Conformal Selection | ICLR 2026 (submission) | https://openreview.net/forum?id=giL8Q1V26J | conformal (selection) |
| 3 | Derandomized novelty detection with FDR control via conformal e-values | NeurIPS 2023 | https://openreview.net/forum?id=toYvRJ7Zmy | conformal (FDR) |
| 4 | Conformalized Multiple Testing after Data-dependent Selection | NeurIPS 2024 | https://openreview.net/forum?id=8wvH0RZPsG | conformal (FDR/selection) |
| 5 | Conditional Testing based on Localized Conformal p-values | ICLR 2025 | https://openreview.net/forum?id=Ip6UwB35uT | conformal (p-values) |
| 6 | Novelty Detection with Augmented Localized Conformal p-values | ICLR 2026 (submission) | https://openreview.net/forum?id=s8Ch842XtS | conformal (p-values/FDR) |
| 7 | Conformal Alignment: Knowing When to Trust Foundation Models with Guarantees | NeurIPS 2024 | https://openreview.net/forum?id=YzyCEJlV9Z | conformal (selection, application) |
| 8 | Conformal Mirror Statistics for Model Alignment: UQ with FDR Control | ICLR 2026 (submission) | https://openreview.net/forum?id=lLc9WlOr19 | conformal (selection/FDR) |
| 9 | CoDrug: Conformal Drug Property Prediction with Density Estimation under Covariate Shift | NeurIPS 2023 | https://openreview.net/forum?id=GgdFLb94Ld | conformal (shift, application) |
| 10 | Robust Conformal Prediction under Joint Distribution Shift | NeurIPS 2024 | https://openreview.net/forum?id=TKbGTj0YCZ | conformal (shift) |
| 11 | Weight Clipping for Robust Conformal Inference under Unbounded Covariate Shifts | ICLR 2026 (submission) | https://openreview.net/forum?id=OPZ2f3MnrQ | conformal (shift) |
| 12 | ConfHit: Conformal Generative Design with Oracle-Free Guarantees | ICLR 2026 (submission) | https://openreview.net/forum?id=IruPup3KnX | conformal (candidate selection, shift) |
| 13 | False Coverage Proportion Control for Conformal Prediction | ICML 2025 | https://openreview.net/forum?id=H9vSxIhsuh | conformal (regression, benchmarking) |
| 14 | Utility-Directed Conformal Prediction | ICLR 2025 (submission) | https://openreview.net/forum?id=iOMnn1hSBO | conformal / UQ |
| 15 | Wasserstein-Regularized Conformal Prediction under General Distribution Shift | ICLR 2025 | https://openreview.net/forum?id=aJ3tiX1Tu4 | conformal (shift) |
| 16 | Intrinsic Explainability of Multimodal Learning for Crop Yield Prediction | ICLR 2025 (submission) | https://openreview.net/forum?id=dQpZolwXiH | plant/ag ML |
| 17 | CropNet: Multi-modal dataset for crop yield prediction | ICLR 2024 (rejected) | https://openreview.net/forum?id=lzpHNyhIbr | plant/ag ML benchmark |
| 18 | CY-Bench: benchmark for subnational crop yield forecasting | NeurIPS 2024 Datasets & Benchmarks | https://openreview.net/forum?id=jkJDNG468g | plant/ag ML benchmark |
| 19 | INVITA-WheatFieldState: benchmark for crop-state estimation in wheat field trials | NeurIPS 2026 Evaluations & Datasets | https://openreview.net/forum?id=txMdBW2sk9 | plant phenotyping ML benchmark |
| 20 | Genomic Foundationless Models: Pretraining Does Not Promise Performance | ICLR 2025 (submission) | https://openreview.net/forum?id=kDZKEtDnT1 | genomic ML benchmarking |
| 21 | Diverse Genomic Embedding Benchmark (DGEB) | ICLR 2025 (submission) | https://openreview.net/forum?id=fopjVghcE2 | genomic ML benchmarking |
| 22 | GENEB: Why Genomic Models Are Hard to Compare | ICML 2026 | https://openreview.net/forum?id=uZerXmyozE | genomic ML benchmarking |
| 23 | Genomic prediction in plants: opportunities for ensemble machine learning based approaches | F1000Research 2022 (v1+v2 reports) | https://f1000research.com/articles/11-802/v2 (reports: doi 10.5256/f1000research.134423.r153250, .r145166, 10.5256/f1000research.142631.r167303) | GP (plants, ML vs GBLUP) |
| 24 | Landscape genomic prediction for restoration of a Eucalyptus foundation species | eLife 2018 | https://elifesciences.org/articles/31835 (decision letter; Europe PMC PMC5951681) | GP (plants) |
| 25 | Variable prediction accuracy of polygenic scores within an ancestry group | eLife 2020 | https://elifesciences.org/articles/48376 (decision letter; PMC7067566) | GP (PGS accuracy under stratum shift) |
| 26 | Utility of polygenic embryo screening for disease depends on the selection strategy | eLife 2021 | https://elifesciences.org/articles/64716 (decision letter; PMC8510582) | GP-based selection |
| 27 | Trade-offs in modeling context dependency in complex trait genetics | eLife 2024 | https://elifesciences.org/articles/99210 (public review; PMC11984953) | GP / GxE |
| 28 | Haplotype function score improves ... cross-ancestry polygenic prediction | eLife 2024 | https://elifesciences.org/articles/92574 (assessment + public reviews; PMC11031082) | GP (cross-ancestry) |
| 29 | Data-driven, participatory characterization of farmer varieties discloses teff breeding potential | eLife 2022 | https://elifesciences.org/articles/80009 (decision letters; PMC9439699) | plant breeding / genomics |
| 30 | Uncovering natural variation in root system architecture ... robotics-assisted phenomics platform | eLife 2022 | https://elifesciences.org/articles/76968 (decision letter; PMC9499532) | plant phenotyping |

Counts by type: conformal/UQ = 15 (#1–15); plant/ag ML and phenotyping = 6 (#16–19, 29, 30); GP and genomic ML benchmarking = 9 (#20–28).

## 2. Recurring criticisms by theme

The themes are ordered by how many sources raised them. A source counts towards a theme if at least one reviewer or the editor raised that point.

### T1. Missing, weak or untuned baselines (20 sources)
Reviewers named concrete baselines that were absent: other FDR or selection procedures, simple or naive models, classical methods, and group-conditional split conformal prediction treating each environment as a group. They also objected when a baseline was handicapped, for example a single threshold, no SNP pre-screening, GBLUP without dominance or epistasis, or linear probing that caps the models. Some comparisons were judged unfair: SCP was included in interval-length comparisons even though it does not control the target error. #17: "in case of the yield prediction sometimes models like RF perform better". #23: "GBLUP can also include dominance and epistasis".
Sources: 2, 3, 4, 6, 7, 9, 10, 11, 12, 13, 14, 16, 17, 18, 20, 21, 22, 23, 25, 28.

### T2. Experiments too simple, synthetic, small or narrow; real or diverse data needed (14)
Reviewers objected to several patterns:
- Main results only on simulation, with real data relegated to the supplement.
- Gaussian toy data, or "best-case" simulations.
- Unrealistic simulation of allele frequencies, with no link between simulated and real phenotypes.
- Too few datasets: 4 datasets, a single country, a single archive or a single gene.
- Small per-task sample sizes, or no domain-specific real datasets.
#9: "a split leading to covariate shift is simulated by the authors rather than based on some real world application".
Sources: 1, 3, 4, 6, 8, 10, 13, 14, 16, 18, 20, 21, 23, 27.

### T3. Hyperparameters and design choices unjustified; no sensitivity or ablation analysis (14)
This covers tuning parameters that were not chosen in a principled way: kernel bandwidth, soft-sort regularization, the clipping bound B, σ, the number of clusters K, and the LD threshold. It also covers score and loss choices without justification, ablations that were missing, and model forms that fit the data poorly. #29: "the authors have inappropriately selected the optimal number of clusters (K)", choosing K against their own cross-validation and BIC results.
Sources: 1, 5, 6, 7, 10, 11, 12, 13, 14, 17, 21, 25, 29, 30.

### T4. Limited novelty: "just an application" or an incremental extension (13)
The work was seen as applying an existing method to a new domain, or as a small generalization of an existing method (cfBH / Jin & Candès 2023 in particular), with theory that follows directly from earlier proofs. #7: "at the end of the day it is just an application of conformal risk control to foundation models." #2: the problem "seems to have already been solved by existing works in full generality."
Sources: 2, 3, 4, 5, 6, 7, 9, 11, 12, 15, 16, 17, 20.

### T5. Clarity and presentation (12)
Complaints covered dense or hard-to-read text, undefined notation, results tables that cannot be read without the appendix, misleading framing or terminology, figures too small to read, and missing discussion or limitations sections.
Sources: 1, 3, 5, 8, 9, 10, 13, 14, 17, 22, 24, 29.

### T6. Exchangeability and distributional assumptions unchecked or unrealistic; behaviour under shift (11)
Reviewers made several related points:
- Guarantees are only marginal or iid, and covariate shift can inflate the error rate.
- It is unclear why, or whether, exchangeability is violated in the real use case.
- Assumptions cannot be verified in practice.
- Guarantees fail if the density ratio is misspecified, or depend on labelled test-domain data.
- An estimated score can break the iid assumption.
- Reviewers asked for extensions to domain shift.
#8: "In practice, how would we know if this assumption is satisfied?"
Sources: 1, 2, 5, 6, 7, 8, 9, 10, 11, 12, 15.

### T7. Practical relevance to end users unclear (9)
Reviewers asked what target FDR a practitioner would actually use, given that power is low at strict FDR levels. They also asked:
- whether a coverage guarantee is useful in practice;
- what happens with empty selection sets ("May return an empty shortlist under tight α or small N", #12);
- whether results are actionable for farmers or breeders;
- whether metrics are interpretable for decisions (AUC, PPV) rather than only R²;
- whether "select none" is an option, and what downstream risks follow;
- whether results carry over from the lab to field or soil conditions.
Sources: 5, 7, 9, 12, 14, 16, 25, 26, 30.

### T8. Computational cost and scalability not reported (9)
Reviewers asked for runtimes and complexity: quadratic scaling in the number of test points, m×K sorting, permutation and KDE costs, bandwidth grid searches, RKHS or ensemble training time, and deep-model inference time.
Sources: 2, 6, 12, 13, 14, 15, 16, 23, 28.

### T9. Gaps in theoretical guarantees (9)
This covers proof errors or unclear proofs (tie-breaking, typos), guarantees that are only asymptotic rather than finite-sample, theory that ignores estimation error in learned components, realizability assumptions, an unclear meaning of the controlled FDR, and no formal guarantee for the final procedure.
Sources: 1, 2, 3, 5, 6, 8, 10, 11, 15.

### T10. Heritability, genetic architecture, population structure, GxE and noise not considered (8)
Reviewers wanted differences in accuracy across strata or groups explained by sample size, heritability and phenotypic variance. #25: "might be due to differences in power, sample size, heritability, phenotypic variance". They also asked for:
- variance components (G, E, GxE) to be shown;
- residual population structure and co-ancestry to be handled;
- non-additive architecture and trait-dependence of the "best" method to be addressed;
- multi-environment GxE scenarios to be covered;
- heterogeneity such as irrigated versus rainfed systems to be distinguished;
- estimation error in the predictor, and genetic correlation with other traits when selecting on one trait, to be considered.
Sources: 18, 23, 24, 25, 26, 27, 29, 30.

### T11. Overclaiming: conclusions broader than the evidence (8)
Examples include an over-broad title or claims, "eliminates reliance on calibration data" when the method only reduces it, generalizing that one method is best when performance depends on trait and scenario (#23: "they overinterpret"), and conclusions on sensitive topics that could lead to over-optimistic readings.
Sources: 7, 8, 13, 20, 21, 22, 23, 26.

### T12. Validation scheme leaks structure; random or plot-level splits are optimistic; grouped evaluation needed (7)
#19: "The main split is plot-disjoint, but not trial-, site-, or year-disjoint". Reviewers asked for leave-year, leave-trial and leave-site tests. Other points in this theme:
- Splits should account for homology or phylogeny (#21).
- Principal components were computed on train and test together; #23: "calculate principal components with only training dataset".
- A shift split was artificial (#9).
- Data were shared between predictor training and calibration (#12).
- Tasks assumed independence across years (#18).
- Generalization across fields or regions was not shown (#16).
Sources: 9, 12, 16, 18, 19, 21, 23.

### T13. Evaluation metrics incomplete or inappropriate (7)
Reviewers asked for coverage to be reported together with set or interval size, power alongside FDR, ordinal or phase metrics for ordinal traits, AUC or PPV in place of R² only, per-condition breakdowns, and fair comparisons only among methods that control the same error.
Sources: 2, 8, 10, 11, 13, 19, 25.

### T14. Reproducibility: code, data and preprocessing documentation (7)
This covers code not shared or not anonymized, preprocessing or curation steps undocumented, no formal task definition, and an implementation error found in the released code.
Sources: 1, 9, 16, 18, 19, 21, 23.

### T15. Run-to-run variability, standard errors, CIs or significance not reported (6)
#1: "Please also report the standard errors of the metrics across runs in the tables." Reviewers also flagged too few repetitions (30 trials gave unsmooth curves), asked for grouped bootstrap CIs, and noted that variability in selected hyperparameters or in FDP was not shown.
Sources: 1, 5, 6, 11, 16, 19.

### T16. Missing related work (6)
Missing references included ACS and InfoSCOP, Vovk's conformal testing, Barber et al. "beyond exchangeability", non-conformal UQ (Bayesian, quantile regression, ensembles), and earlier crop-yield benchmarks.
Sources: 2, 4, 10, 14, 17, 18.

### T17. Calibration data and data-splitting cost (4)
Extra splits shrink the calibration set and cost power, and labelled calibration data are expensive or scarce. Reviewers asked how large n_cal must be.
Sources: 1, 7, 8, 12.

## 3. Checklist for reviewing our planned paper (conformal selection of breeding candidates)

- [ ] **Novelty:** Is the contribution more than "cfBH applied to GBLUP outputs"? Is the new element stated explicitly (breeding-specific scores, family-shift analysis, decision analysis)? (T4)
- [ ] **Related work:** Are Jin & Candès 2023, its weighted and covariate-shift versions, ACS/adaptive conformal selection, InfoSCOP and selective conformal FCR work cited and positioned? (T4, T16)
- [ ] **Baselines:** Is conformal selection compared with the simple alternatives a breeder would use: top-k by GEBV, a threshold on predicted value, Bayesian posterior-probability selection (GBLUP PEV / BGLR), and Bonferroni or plain BH without conformal p-values? (T1)
- [ ] **Baseline tuning:** Are all predictors (GBLUP, kernel, tree) tuned with nested CV, with variance components estimated in-fold? Is GBLUP given a fair chance (dominance or epistatic kernels where relevant)? (T1, T3)
- [ ] **Leakage:** Is the validation grouped by family, subpopulation, year or environment, and not only random k-fold? Are relatedness, PCs and markers processed with training-fold information only? (T12)
- [ ] **Exchangeability:** Is exchangeability between calibration and candidate sets argued for each scenario? Is it shown how FDR degrades under leave-family/subpopulation-out shift, and is a weighted or robust variant or a diagnostic offered? (T6)
- [ ] **Predictor and calibration independence:** Are the training data for the predictor and the calibration and test data disjoint? Is the effect of the calibration split size on power reported? (T6, T17)
- [ ] **Metrics:** Are realized FDR (with its distribution or exceedance rate, not only the mean), power/TPR, number selected, empty-selection rate and genetic gain of the selected set reported, rather than accuracy (r) alone? (T13, T7)
- [ ] **Uncertainty:** Are there enough repetitions (for example 100 or more splits)? Are SEs or CIs reported for FDR and power? Are there formal comparisons between methods? (T15)
- [ ] **Genetics:** Are differences across datasets explained by heritability, training size, relatedness of training to candidates, and population structure? Are h² and n reported per trait or dataset? (T10)
- [ ] **Trait and environment effects:** Are GxE, multi-environment trials and selection on several correlated traits discussed? Is the risk to correlated traits when selecting on one trait addressed? (T10)
- [ ] **Practical relevance:** Is the threshold c (for example above the check mean or the top x%) justified in breeding terms? Is the α level realistic for a breeding programme? Is it clear what a breeder should do when nothing is selected? Is the operating cost compared with the gain? (T7)
- [ ] **Hyperparameters:** Are the choice of score function, c, α, calibration fraction and kernel or tree hyperparameters justified, with sensitivity analyses? (T3)
- [ ] **Data diversity:** Are the ~10 datasets diverse (crop and animal, small and large n, high and low h²)? Is any simulation calibrated to real architectures rather than toy settings? (T2)
- [ ] **Claims:** Is the guarantee stated as marginal and conditional on exchangeability? Are claims of finite-sample control kept away from the shifted scenarios? Is there no "always better" claim when results vary by trait? (T11, T9)
- [ ] **Theory:** Are the assumptions (exchangeability, ties, monotone score) stated precisely? Is it stated which guarantees hold under shift and which do not? (T9)
- [ ] **Computational cost:** Are runtimes for each predictor and the conformal step reported, along with scalability to large n? (T8)
- [ ] **Reproducibility:** Are code, data versions, preprocessing (imputation, MAF filters, phenotype adjustment) and seeds released and documented? (T14)
- [ ] **Clarity:** Is the paper readable by plant breeders, without unexplained conformal or multiple-testing jargon? Are results readable from the main text, with key settings described there? (T5)
