# HANDOFF (updated 2026-11-29T21:55:54Z)

## Done
- C.1; D.1–D.6 (Frontiers in Plant Science, section Plant Breeding); E.1–E.3 (topic C1: conformal FDR-controlled selection of breeding candidates under relatedness shift).
- Test-set lock defined (data/LOCK.md) BEFORE modelling; locked line IDs in data/splits/.
- Data: EasyGeSe (10 datasets) downloaded + checksums; real group labels rice subpopulations + pine families (scripts/get_groups.py).
- Code: src/gscs/{conformal,models,selection,shift,data}.py; tests pass (10).
- Literature matrix: literature/matrix.csv (64 verified papers). Benchmark reference set: benchmark/reference_set.csv (22 Plant Breeding GP papers).
- Leakage audit for dev datasets: data/leakage_audit_*.json.

## Running (may be lost if session ends — just re-run)
- scripts/dev_explore2.py and dev_explore3.py (EXPLORATORY, dev pool only) → results/exploratory/.
- Agents: rubric scoring of reference papers (→ /tmp, will need re-run if lost), real-review patterns (→ /tmp).

## Exploratory findings so far (dev pool only, NOT final results)
- Truncation (top 20%) FDP ≈ 0.53–0.60; plug-in ≈ 0.16–0.31; conformal selection (CS) average FDR ≤ α incl. leave-cluster-out; density-ratio weighted CS → zero power under cluster shift; power of CS low (≈0.05–0.15).

## Next three actions
1. Read v2 (cluster-conditional FDR, local calibration) and v3 (relatedness-aware z-score) → decide method.
2. Write literature/gap_statement.md, literature/novelty_map.md; benchmark gate on planned study (E.6, needs rubric_scores.csv).
3. Write experiments/PREREGISTRATION.md (primary α, q, scenarios, seeds, metrics, tests) → commit → milestone prereg-v1.

## Known problems
- Git tag pushes refused (403) → STATE/milestones.md.
- Crossref 429 under load.

## HUMAN BLOCKERS
- None.
