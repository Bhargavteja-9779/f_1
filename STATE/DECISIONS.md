# DECISIONS

(append-only; each entry: date, decision, alternatives, reason)

## 2026-11-29T21:37:54Z — D.5 Target journal: Frontiers in Plant Science
- Alternatives considered: 27 Frontiers JCR-Q1 journals with timelines measured (journal_selection/journal_comparison.md). 15 passed Q1 + median ≤70 d + n≥40. Weighted D.4 scores: Plant Science 4.17, Bioinformatics 3.73, Big Data 3.30, Microbiology 3.19, Toxicology 3.08, others lower.
- Reason: fastest measured median among Q1 survivors (56 d, 43% ≤50 d), highest JIF among fast journals (5.9, SCIE, Q1 Plant Sciences), and a large, established stream of computational papers (genomic prediction, phenotyping ML) in its Plant Breeding / Technical Advances / Plant Bioinformatics sections.
- Rejected: Frontiers in AI (79 d), Digital Health (82.5 d), Comp. Neuroscience (87 d), Nutrition (72 d), Human Neurosci (71.5 d) on speed; Drug Discovery on sample size (n=33).
- Specialty section deferred to topic choice; constraint satisfied at journal level (median 56 d ≤ 70; preferred ≤ 50 not met at median, 43% of papers ≤ 50 d).

## 2026-11-29T21:41:29Z — E.3 Topic: C1 conformal FDR-controlled selection of breeding candidates under relatedness shift
- Alternatives: 18 directions in literature/candidates.md; C15 (multi-trait) and C3 (GWAS pre-selection leakage) failed the kill test (literature/kill_test.md); C2/C14/C18 already published; C5/C12 GPU-bound/crowded.
- Reason: real decision-level gap acknowledged by two 2026 Frontiers in Plant Science papers; no breeding application of conformal selection found (Europe PMC, arXiv, web search 2026-11-29); CPU-feasible; 10 curated public datasets.
- Condition from kill test: method must include a breeding-specific component (relatedness-aware calibration and/or genetic-merit vs noisy-phenotype handling), tested by ablation.
- Specialty section: provisional "Plant Breeding" (median 63 d, n=45) or "Technical Advances in Plant Science" (56.5 d, n=36); decide at manuscript stage based on reference-set fit.

## 2026-11-29T21:42:40Z — F.2b Test-set lock defined before data use
- Development: wheat, rice, pine (80% development pool each). Locked: 20% lines of those; whole datasets barley, bean, lentil, maize, soybean; external non-plant pig, oyster.
- Alternatives: (a) per-dataset 20% locked lines only — rejected because unlimited improvement loops would still tune on all datasets; (b) single external dataset — rejected (G.8 asks ≥2 datasets incl. external; five locked plant datasets give a stronger confirmation).
- Reason for choosing wheat/rice/pine as development: they span inbred diversity panel (rice, with known subpopulations), inbred breeding lines (wheat) and an outbred family-structured population (pine, 61 families) — covering the shift types the method must handle — and are small enough for fast iteration.
