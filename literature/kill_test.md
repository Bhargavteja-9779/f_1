# Kill test (E.3) — editor's desk-reject simulation

Date: 2026-11-29. Candidates: C1, C15, C3 (from `candidates.md`).

## C1 — Conformal FDR-controlled selection of genomic-selection candidates under relatedness shift

| Question | Answer |
|---|---|
| Only a combination of known parts? | Partly at risk: conformal selection (Jin & Candès, JMLR 2023) and its weighted/shift variants exist in statistics. What is not known: (i) whether standard GP selection rules (truncation on GBLUP/BayesB predictions, posterior-probability rules) control the share of false positives among advanced lines, (ii) how relatedness shift between training and candidate sets (new families / subpopulations) breaks exchangeability and inflates FDR, and (iii) whether a relatedness-aware calibration restores control at acceptable power. The breeding-specific component (relatedness-aware calibration; selection on genetic merit when only noisy phenotypes are observed) must be a real methodological element, not a relabelling. **Pass, conditional on that component.** |
| Simpler method gets the same result? | Must be tested directly: the simplest competitor is "select top-k by GBLUP" and "select if Bayesian posterior P(g > c) > 1−α". If these already control FDR under shift, that is itself a publishable negative result — and the comparison is the core experiment. **Pass (built into the design).** |
| Gap real or constructed? | Real: breeders make threshold/selection decisions; Front. Plant Sci. 2026 (10.3389/fpls.2026.1951182) shows correlation does not describe decision-level behaviour and stops short of a selection rule; a 2026 review in the same journal (10.3389/fpls.2026.1870471) names "risk-aware selection under uncertainty" as an open need. **Pass.** |
| Dataset too small or leaky? | EasyGeSe: 10 species, n from 324 to 4,421 lines, curated, CC-BY. Small n per dataset is a real limitation for calibration size; mitigated by pooling evaluation over many repeated splits and species and by semi-synthetic phenotypes on real genotypes (known truth). Leakage risk: genotype QC/PCA/kinship must be computed without test phenotypes — controllable. **Pass.** |
| Gain survive proper statistics? | Primary claim is about FDR control (empirical FDR ≤ α within Monte-Carlo error) and power, estimated over ≥ 100 random splits per dataset-trait, with binomial/bootstrap CIs; claims are falsifiable. **Pass.** |
| Generalise beyond one dataset? | 10 species, multiple traits, plus semi-synthetic. **Pass.** |
| Research or engineering? | Research: a question about the validity of breeding decisions under shift, with a method component and falsifiable hypotheses. **Pass.** |
| Enough depth for Original Research? | Yes: method, theory sketch (validity conditions), multi-species benchmark, shift experiments, noise/heritability analysis, ablations. **Pass.** |

Verdict: **SURVIVES**, with the condition that the method contains a breeding-specific component evaluated by ablation.

## C15 — Multi-trait conformal selection
| Question | Answer |
|---|---|
| Combination of known parts? | Multivariate conformal selection exists (arXiv 2505.00917, 2025). Applying it to selection indices is close to a direct application. |
| Simpler method? | A scalar selection index reduces it to C1. |
| Gap real? | Yes but secondary. |
| Depth? | Insufficient alone; better as an extension of C1. |
Verdict: **FAILS as stand-alone** (reduces to C1 with a scalar index). Kept as a possible C1 extension.

## C3 — GWAS marker pre-selection leakage in genomic prediction
| Question | Answer |
|---|---|
| Combination of known parts? | The leakage mechanism is textbook (selection bias in feature selection; Ambroise & McLachlan 2002). |
| Simpler method? | N/A — it is an audit. |
| Gap real? | Practice is common in recent papers, so the audit has value, but reviewers would likely call it a methodological note. |
| Depth/novelty? | Low conceptual novelty; Brief Research Report rather than Original Research. |
Verdict: **FAILS** (insufficient novelty for Original Research in this journal).

## Decision
Proceed with **C1**. Working title area: error-controlled selection of breeding candidates from genomic predictions under relatedness shift.
