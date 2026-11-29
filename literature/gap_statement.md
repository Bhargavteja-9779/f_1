# Gap statement (E.4)

Evidence base: `literature/matrix.csv` (64 verified papers; slices: conformal theory/applications, GP methods/UQ, GP under shift/validation).

## WHAT EXISTS
1. **Genomic prediction (GP) is evaluated by correlation.** Benchmarks across species (EasyGeSe 2025; Azodi et al. 2019; Montesinos-López et al. 2025 Front Genet) and recent Frontiers in Plant Science GP papers report Pearson r (sometimes RMSE) from random k-fold CV. Ranking-oriented diagnostics exist (NDCG, Blondel et al. 2015; top-k overlap and selection-aware metrics, Front. Plant Sci. 2026, 10.3389/fpls.2026.1951182), and threshold post-processing to balance sensitivity/specificity (Montesinos-López et al. 2023, 2025).
2. **Accuracy depends on relatedness and structure.** Accuracy falls as training–candidate relatedness falls (Habier et al. 2007, 2010; Clark et al. 2012; Pszczola et al. 2012; Riedelsheimer et al. 2013), random CV is optimistic under family/subpopulation structure (Werner et al. 2020; Guo et al. 2014; Isidro et al. 2015), and across-cycle/forward validation reveals large optimism (Michel et al. 2016; Jarquín et al. 2017; Auinger et al. 2016).
3. **Uncertainty in GP** is expressed as prediction-error variance/reliability (VanRaden 2008; Rincent et al. 2012; Rio et al. 2022) or Bayesian credible intervals (BGLR, Pérez & de los Campos 2014; Bayesian neural networks, Sun et al. 2026 TAG), mostly to design training sets or report intervals; their calibration for selection decisions is rarely checked.
4. **Conformal selection** gives finite-sample FDR control for selecting units whose unobserved outcome exceeds a threshold, for any predictor, under exchangeability (Jin & Candès 2023 JMLR; Bates et al. 2023), with extensions to covariate shift via density-ratio weights (Jin & Candès 2025 Biometrika), prevalence shift (Choi 2026 preprint), noisy responses (Yu et al. 2026 preprint), optimised scores (Bai & Jin 2026 JRSSB) and multivariate outcomes (ICML 2025). Applications: compound screening (JCIM 2025), therapeutic discovery (TxConformal 2026), protein mining (Nat Commun 2025), single-cell annotation (Bioinformatics 2025); calibrated intervals for polygenic scores (Hou et al. 2024; Xu et al. 2025 Nat Genet).

## WHAT IT FAILS TO ADDRESS
- No GP study provides a **selection rule with a guaranteed error rate** among advanced lines; decision-level papers diagnose the problem but explicitly stop short of a rule (Front. Plant Sci. 2026), and a 2026 review in the same journal names "risk-aware selection under uncertainty" as an open need (10.3389/fpls.2026.1870471).
- The error rates of the **rules breeders actually use** (truncation on predicted values, posterior-probability thresholds) have not been measured against the true superior set across species and validation schemes.
- Conformal selection theory assumes exchangeability or a known/estimable density ratio. In breeding, candidates come from **new families or subpopulations**: their genotypes are nearly separable from the calibration population, so density-ratio weights are ill-posed (TxConformal notes high-dimensional ratio estimation is hard); no work handles shift driven by **relatedness**.
- Conformal selection controls errors on the **observed phenotype**, while the breeding target is the **genetic value**; no work relates the two through heritability.

## WHY THAT MATTERS
Advancement decisions consume field-testing capacity and determine genetic gain; a list of advanced lines in which half are not truly superior wastes resources, and correlation-based model comparisons do not reveal this. A guarantee that holds when candidates are less related to the training set is what breeders need for new crosses and introgression material.

## WHAT THIS WORK ADDS (planned; to be confirmed by experiments)
1. A measured account of decision error (false-discovery proportion, power) of common GP selection rules across 10 public datasets and three validation schemes (random, leave-family/subpopulation-out, leave-genetic-cluster-out).
2. Conformal selection for GP, including a relatedness-aware score that uses each candidate's prediction-error variance, and a test of density-ratio weighting under relatedness shift.
3. A design result for new families: how many phenotyped lines of a new family/subpopulation are needed as local calibration to restore exact FDR control, and at what power cost.
4. A semi-synthetic analysis (real genotypes, simulated genetic values) relating FDR on phenotypes to FDR on genetic values as a function of heritability.

## HOW THE ADDITION WILL BE TESTED
Pre-registered experiments (experiments/PREREGISTRATION.md) on development datasets, confirmed once on locked lines and five locked datasets; empirical FDR with Monte-Carlo CIs against α, power and realised selection differential, paired comparisons over shared splits with Holm correction.
