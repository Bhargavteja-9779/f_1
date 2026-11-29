# Candidate research directions (E.2) — target: Frontiers in Plant Science

Date: 2026-11-29. Constraints: computational only, public reusable data, 4 CPU / 15 GB RAM / no GPU.
Evidence for "closest work" comes from queries logged in `literature/search_log.csv`.

Scores 1–5 (5 = best): **Imp** importance to plant-science readers; **Nov** novelty opportunity after prior-art probes; **Feas** feasibility (data + CPU); **Fit** journal/section fit; **Inc** resistance to "incremental" criticism; **Leak** low leakage risk / clean evaluation possible. Total = mean.

| ID | Direction | Imp | Nov | Feas | Fit | Inc | Leak | Total |
|---|---|---|---|---|---|---|---|---|
| C1 | Conformal selection of breeding candidates with false-discovery-rate (FDR) control under relatedness shift (new families / subpopulations), multi-species | 5 | 5 | 5 | 5 | 4 | 4 | **4.67** |
| C2 | Relatedness-stratified evaluation: how genomic-prediction (GP) accuracy and model rankings collapse for candidates unrelated to the training set, 10 species | 4 | 2 | 5 | 5 | 2 | 5 | 3.83 |
| C3 | Quantifying optimism from GWAS marker pre-selection outside CV (feature-selection leakage) in GP, with literature audit | 4 | 3 | 5 | 4 | 3 | 5 | 4.00 |
| C4 | Calibrated prediction intervals for GP: conformal regression vs Bayesian credible intervals, coverage under shift | 4 | 3 | 5 | 5 | 3 | 4 | 4.00 |
| C5 | Cross-dataset generalisation of plant-disease image classifiers with leakage audit | 4 | 2 | 2 | 5 | 2 | 3 | 3.00 |
| C6 | Transferability of hyperspectral leaf-trait models across sites/species (EcoSIS) | 4 | 2 | 4 | 4 | 2 | 4 | 3.33 |
| C7 | Protein-language-model embeddings for plant NLR/resistance-protein classification with homology-aware splits | 3 | 2 | 3 | 4 | 2 | 4 | 3.00 |
| C8 | County-level crop-yield prediction under out-of-year climate extrapolation | 4 | 2 | 4 | 3 | 2 | 3 | 3.00 |
| C9 | G×E prediction with Genomes-to-Fields data | 4 | 2 | 3 | 4 | 2 | 3 | 3.00 |
| C10 | Sparse-testing allocation in multi-environment trials | 4 | 2 | 3 | 4 | 3 | 4 | 3.33 |
| C11 | Training-population optimisation under distribution shift | 4 | 2 | 4 | 5 | 2 | 4 | 3.50 |
| C12 | Deep sequence models of plant cis-regulatory activity | 4 | 3 | 1 | 4 | 3 | 3 | 3.00 |
| C13 | Climate-niche ML for crop wild relatives | 3 | 2 | 4 | 3 | 2 | 3 | 2.83 |
| C14 | Decision-level (top-k) metrics vs Pearson r in GP | 3 | 1 | 5 | 5 | 1 | 5 | 3.33 |
| C15 | Multi-trait conformal selection (selection indices with error control) | 4 | 4 | 4 | 5 | 4 | 4 | 4.17 |
| C16 | Robustness of GP to genotype imputation error / low-coverage sequencing | 3 | 2 | 4 | 4 | 2 | 4 | 3.17 |
| C17 | Phenology forecasting from PhenoCam imagery time series | 3 | 2 | 3 | 3 | 2 | 3 | 2.67 |
| C18 | Kinship-nearest-neighbour baselines: is GP accuracy just relatedness? | 3 | 1 | 5 | 4 | 1 | 5 | 3.17 |

## Per-direction notes

**C1 Conformal FDR-controlled candidate selection.** *Importance:* breeders advance the top-ranked lines; the decision that matters is "which candidates truly exceed the target (e.g., the check-variety value or the population's top-q quantile)", but GP papers report correlation only. A selection rule with a finite-sample guarantee on the share of advanced lines that are false positives would change how GP output is used. *Closest work:* conformal selection (Jin & Candès 2023, JMLR; weighted version under covariate shift, arXiv 2307.09291); applications in drug screening (JCIM 2025, 10.1021/acs.jcim.5c01633; TxConformal preprint 2026); decision-level metrics in GP (Front. Plant Sci. 2026, 10.3389/fpls.2026.1951182, which explicitly does *not* propose a selection rule); Bayesian credible intervals for GP (TAG 2026, 10.1007/s00122-025-05127-z). *Datasets:* EasyGeSe (Zenodo 15348871, CC-BY-4.0; 10 species incl. loblolly pine 61 families, rice diversity panel, maize hybrids, bean MAGIC, wheat, barley, lentil, soybean). *Baselines:* naive top-k truncation on GBLUP/rrBLUP, Bayesian posterior-probability selection (BayesB/BayesC/GBLUP posterior P(g>c)), plug-in Gaussian-interval rule, split-conformal intervals + selection, random forest / LightGBM / XGBoost as score models. *Gap:* no GP study offers selection with controlled error; exchangeability fails when candidates come from new families/subpopulations — a breeding-specific shift. *Novelty opportunity:* relatedness-aware weighting / group-conditional calibration for conformal selection; empirical demonstration across species of when model-based posterior selection does or does not control FDR. *Compute:* ridge/GBLUP closed form, trees on CPU: low. *Leakage:* calibration/test separation must be by group; genotype QC fitted on train only. *Objections:* "conformal is not new" (answer: breeding-specific shift + relatedness weighting + empirical evidence), "FDR guarantee holds only marginally", "thresholds arbitrary". *Incremental risk:* moderate if only applying an existing method — must add the shift-aware component and genuine findings.

**C2.** Known result: accuracy drops for unrelated candidates (e.g., G3 2026 mango, 10.1093/g3journal/jkag124; long literature on relationship and accuracy). Mostly confirmatory.

**C3.** Pitfall is known; mango GWAS-preselection paper (Front. Plant Sci. 2025, 10.3389/fpls.2025.1664012) and pulpwood (BMC Plant Biol 2026) show the practice is common. A quantification would be useful but risks being seen as a methodological note.

**C4.** UQ for GP exists (BNN TAG 2026; Bayesian credible intervals long-standing; conformal intervals for polygenic scores, Nat Genet 2025). Becomes a component of C1 rather than a stand-alone paper.

**C5/C6/C7/C8/C9/C12/C17.** Crowded and/or GPU-bound; recent preprints already perform leakage-audited cross-dataset evaluation for plant disease (Research Square 2026, 10.21203/rs.3.rs-11242039/v1).

**C10/C11.** Active CIMMYT/ public-programme literature (TSOpt preprint 2026; Plant Genome 2026 "Designed phenotyping"); hard to beat with public data only.

**C14/C18.** Already published (Front. Plant Sci. 2026 decision-level metrics; G3 2026 mango).

**C15.** Natural extension of C1 (multivariate conformal selection exists in statistics, arXiv 2505.00917); can be an extension experiment of C1 if time allows.

**C16.** Moderate interest, mostly confirmatory.

## Shortlist for the kill test (E.3)
C1 (4.67), C15 (4.17), C3 (4.00) and C4 (4.00). C4 overlaps C1 and is folded into it; kill test runs on C1, C15, C3.

## Sibling separation (E.2b)
Siblings f_2–f_4 had no journal or topic at the time of writing (`STATE/siblings.md`, check 2). f_1 has N=1 and therefore priority on overlap.
