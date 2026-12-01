# Novelty map (E.5) — v1 (2026-11-29)

Prior-art searches: `literature/search_log.csv` (Europe PMC, arXiv, Crossref, web search), plus the three literature-agent slices (`literature/matrix.csv`). Patents: one general web search (2026-11-29, "patent conformal prediction genomic selection breeding candidates false discovery rate") returned only academic papers, no patents. A dedicated Google Patents/USPTO full-text search was NOT performed (listed in manuscript/AUTHOR_VERIFICATION_CHECKLIST.md). Additional related academic work surfaced: selective conformal inference with false coverage-statement rate control (arXiv 2301.00584) and Neyman–Pearson conformal selection (arXiv 2502.16513).

| Work | Its contribution | What it does not do (relative to this study) |
|---|---|---|
| Jin & Candès 2023 (JMLR) | Conformal selection: conformal p-values + BH, finite-sample FDR under exchangeability | No genetics; no relatedness shift; observed-label target only |
| Jin & Candès 2025 (Biometrika) | Weighted conformal selection under covariate shift (density-ratio weights, pruning) | Requires estimable density ratio; not studied for near-separable genetic groups |
| Bai & Jin 2026 (JRSSB) | Optimised conformal selection with data-dependent scores | Exchangeable setting; no breeding |
| Choi 2026 (arXiv) | FDR bounds under prevalence shift | Preprint; no genomic data |
| Yu et al. 2026 (arXiv) | Robust conformal selection with noisy/contaminated responses | Asymptotic; not heritability-based noise; not genetic value target |
| JCIM 2025; TxConformal 2026; Nat Commun 2025 | Conformal selection in compound/therapeutic/protein screening | Not plant/animal breeding; no relatedness structure |
| Hou et al. 2024; Xu et al. 2025 (Nat Genet) | Calibrated prediction intervals for polygenic scores across contexts | Intervals, not FDR-controlled selection; human biobanks |
| Front. Plant Sci. 2026 (10.3389/fpls.2026.1951182) | Decision-level metrics (top-k overlap) vs Pearson r in GP | Explicitly no selection rule; no error control |
| Montesinos-López et al. 2023, 2025 | Threshold/classification post-processing for top-line selection | Tunes sensitivity=specificity; no finite-sample error guarantee |
| Sun et al. 2026 (TAG) | Bayesian NN with credible intervals for GP | Intervals not checked for calibration; no multiplicity control |
| Rincent 2012; Rio 2022 | PEV/reliability to design training sets | Not used as a selection score with guarantees |
| Werner 2020; Michel 2016; Jarquín 2017; Habier 2007/2010 | Accuracy optimism under structure/relatedness/cycles | Correlation only; no decision error rates |
| EasyGeSe 2025 | Curated multi-species GP benchmark | Random CV + Pearson r only |

**Proposed (elements no listed work has, to be confirmed by results):**
1. Measured false-discovery proportion and power of breeding selection rules (truncation, plug-in, interval, Bayesian-FDR) against the true superior set, across ≥ 8 plant datasets and family/subpopulation-out shift. *Evidence of absence:* no hit for GP + FDR-of-selection (search_log rows "E1 landscape", "E1/E5 prior art").
2. Conformal selection for GP with a relatedness-aware score (prediction-error-variance–standardised margin), keeping the finite-sample guarantee. *Absence:* no conformal + genomic selection application found (Europe PMC, arXiv, web, 2026-11-29).
3. Evidence on whether density-ratio weighting is usable under genetic-group shift, and a local-calibration design (m phenotyped lines of a new group) with exact guarantees, with the phenotyping-cost/power trade-off. *Absence:* weighted conformal literature does not study near-separable genetic groups.
4. Heritability-based link between phenotype-level and genetic-value-level FDR (semi-synthetic, real genotypes). *Absence:* Yu et al. 2026 handles generic noisy labels only.

Status: items 2–3 depend on exploratory/final results; claims of "first" will only be made for items whose absence is documented above and re-checked at R2.

## Prior-art update 2026-12-01 (novelty iteration 2; prompted by independent benchmark scorer)
- **Lee & Ren (2025), arXiv:2501.02514** — conformal e-values for selection from hierarchical (grouped) data with e-BH; selects individuals and/or groups under within-group exchangeability and groups exchangeable. → Closest methodological work to our group-shift setting. Differences: (i) assumes *labelled data from the same groups* or exchangeable groups with hierarchical sampling, does not study a genomic score model whose shrinkage depends on relatedness; (ii) no breeding application or multi-species empirical evaluation; (iii) our LGO-CS is a cross-conformal p-value construction, not e-values. Not run as a baseline (no public implementation checked in this session); cited and discussed; candidate baseline for a later iteration.
- **"Conformal Selection for Hierarchical Streaming Data", arXiv:2611.26328 (2026)** — online extension of Lee & Ren; authors not confirmed (only partial text reachable). Streaming setting; not a breeding application. Cite only after full verification.
- **Villar-Hernández et al. (2018), G3 8:3019–3037, doi:10.1534/g3.118.200430** — Bayesian decision theory with loss functions to choose candidates in GS. → Decision-theoretic selection, but model-based and without frequentist error control; supports our framing of selection as a decision. Cite in Introduction.
- Verdict: the claim "first application of conformal selection to breeding candidates" still holds (web searches 2026-12-01 returned no such application). Claims of methodological novelty for group-aware conformal selection must be restricted: hierarchical conformal selection exists (Lee & Ren 2025); our contribution is the breeding-specific evaluation, the LGO-CS cross-conformal rule and its empirical validity under relatedness shift.
