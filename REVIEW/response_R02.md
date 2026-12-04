# Response to review R02 (novelty)

We thank the reviewer. The review identified prior and concurrent work that we had missed or mischaracterised. We corrected every claim it challenged. We also implemented and ran on the locked data the four methods it named as missing comparisons. Each was specified in a dated amendment before it was run (Amendments 7–9, experiments/PREREGISTRATION.md). These are post hoc analyses. The verdicts of the planned analysis are unchanged. Numbers are read from result files by scripts/manuscript_numbers.py and are given here at α = q = 0.2.

## R02-01 (MAJOR): Kumar et al. (2026) not cited
**Response.** It is now cited in the Introduction, and the claim of no prior application is removed.
- Kumar et al. apply conformal intervals and conformal p-values with BH in simulated sesame panels.
- What remains new here is a pre-registered evaluation on real plant panels. It covers breeders' rules and conformal designs under new-group shift, the error of returned lists, and comparisons with methods that carry guarantees for new groups (below).

## R02-02 (MAJOR): Lee & Ren (2025) mischaracterised; no hierarchical conformal e-value baseline
**Response.** Both the characterisation and the experiment are corrected.
- **Text.** The Introduction and Discussion now say that Lee & Ren give finite-sample FDR control for unlabelled new groups. They also say that Lee & Ren show why pooled held-out-group calibration (our RM-CS) can fail.
- **E12 (Amendment 7).** hCe (Lee & Ren, Algorithm 2) and its U-eBH variant were run on the E2 partitions of the locked data (src/gscs/hierarchical.py, unit-tested). RM-CS and truncation rows reproduce E2 exactly (431,760 rows).
- **hCe.** FDR 0.000 under shift. It returned a list in 0.1% of partitions: with one new group per selection it selects the whole group or nothing.
- **hCe-U.** Like hCe it selects all of the group or none (one uniform draw per partition). FDR 0.171, meeting the unit criterion with 2 of 124 units above α, where RM-CS had 20 of 124. It returned a list in 22% of partitions, and its returned lists had an error of 0.743, above that of truncation (0.680).
- **Where:** Methods E12; new Results section "A rule with a guarantee for new groups abstains almost always…"; Abstract.

## R02-03 (MODERATE): LGO-CS has no guarantee; OptCS-Full and ACS offer valid data reuse
**Response.**
- **Text.** The Discussion now states that LGO-CS has no finite-sample guarantee, and that optimized conformal selection with full-sample training (Bai and Jin, 2026) reuses all labelled data with one.
- **E14 (Amendment 9).** OptCS-Full (Algorithm 2; src/gscs/optcs.py, with unit tests that include an exact leave-one-out identity against refits) was run on the same lines and partitions as LGO-CS. Under shift it was valid (FDR 0.062, 0 of 124 units above α), returned a list in 17.1% of partitions, and its returned lists had an error of 0.368 against 0.439 for LGO-CS: its returned lists had lower error than those of LGO-CS (CIs overlap) but were returned less often; the Bayesian rule and the interval had lower returned-list error still. The Methods disclose that the variance ratio is estimated once by REML on the augmented set, an extension of Algorithm 2. Under random splits on the fixed locked cohort it failed the unit criterion (20 of 77 units), like the other conformal rules there. Where: Methods E14, Results, Discussion, Abstract.

## R02-04 (MAJOR): FDP bounds for the list in hand ignored
**Response.** We cite Gazin et al. (2024), Song et al. (2026) and Zhu & Simeone (2026), and we removed the claim that these methods keep only a marginal guarantee.
- In E12 we computed a simultaneous 90% upper bound on the FDP of every returned list: a DKW envelope on the conformal p-values (src/gscs/hierarchical.py).
- Under random splits the bound held for all lists but was uninformative (median bound 1.00).
- Under shift it held for only 73% of RM-CS lists (95% CI 70–76%) and 80% of hCe-U lists (unit-weighted). The bound needs the same exchangeability that a new group breaks.
- The Results and Discussion now report this. The DKW bound we computed did not hold under shift; tighter bounds (Song et al., 2026) rest on the same exchangeability assumption.

## R02-05 (MAJOR): framing conclusions pre-empted; size-matched truncation equality is an identity
**Response.**
- **Prior work.** Srivastava & Kassetty (2026) and Malekpouri & Lotfi (2026) are cited where their conclusions match ours: conformal selection acting as a data-driven batch size, the 1/(n + 1) floor, and frequent empty sets.
- **Size-matched identity.** The Discussion already stated that the size-matched equality follows from the p-value formula. It now attributes the empirical point to how much error the stopping rule removes.
- **Contribution claim.** We claim the breeding evidence, not the mechanism.

## R02-06 (MAJOR): FDP of breeders' rules has been measured; correlation framing
**Response.**
- The Introduction now cites the precision of threshold rules (Montesinos-López et al., 2023, 2025) and the coincidence index as earlier empirical measures of the same quantity.
- "Correlation is a poor guide" is replaced by a statement of what correlation does and does not report.

## R02-07 (MODERATE): Choi (2026) covers the mechanism and the "open problem"
**Response.** Choi (2026) is cited, and the "open problem" is replaced by an experiment.
- **E13 (Amendment 8; src/gscs/pooling.py, unit-tested).** In each E2 partition a random pilot of 10 or 20 lines of the new group was phenotyped and removed from the candidates.
- With a 10-line pilot:
  - pilot-only calibration was valid (FDR 0.041, 0 of 123 units above α) and returned a list in 9.8% of partitions;
  - Choi's corrected pooling was valid (0.004) but returned a list in 1.6%;
  - uncorrected pooling behaved like RM-CS (0.175 vs 0.185).
- **Where:** Methods, Results ("Error within a particular new group"), Discussion.

## Minor issues (R02-08 to R02-12)
Not addressed in this revision; they remain open, by the authors' instruction to address major issues only.

## Addendum 1 (after independent verification, REVIEW/verification_R02.md)
All 15 required fixes were applied:
- Introduction: removed "None of these has been examined…"; hedged the novelty statement; reworded contribution (iii) as a confirmation of Srivastava & Kassetty (2026); described Wang & Yan accurately; cited Hamblin & Zimmermann (1986, verified) for the coincidence index.
- Methods: corrected the RM-CS exchangeability sentence (no finite-sample guarantee; Lee & Ren 2025, Section 3.2); explained why the tuned plug-in rule of Montesinos-López et al. was not added; disclosed the REML extension in E14.
- Results:
  - hCe-U selects all or nothing, and fails the unit criterion under random splits (6 of 77 units);
  - the bound is trivial for truncation lists and is the DKW bound only;
  - OptCS-Full: "most favourable" removed, guarantee caveat added, CIs and list rates added;
  - uncorrected pooling met the criterion (3 vs 10 units, list in 34%);
  - the ρ = 0.50 mechanism is linked to Choi's non-target score shift.
- Discussion: removed "best of the valid ones"; replaced "applies to them as well"; qualified the post hoc level; fixed the comma splice.
- Abstract: hCe all-or-none; OptCS exchangeability caveat; "controlled the FDR but returned lists in"; "relationship-matched lists".
- Trimmed to stay within limits: main text 11,961 words; abstract within the 350-word working limit, excluding section labels.
