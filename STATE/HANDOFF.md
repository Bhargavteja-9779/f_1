# HANDOFF (updated 2026-11-30T03:26:38Z)

## Done
- Journal: Frontiers in Plant Science (Plant Breeding). Topic frozen: FDR-controlled selection of breeding candidates via conformal selection under relatedness shift.
- Pre-registration v1 + Deviation 1 (70/30 group split) + Deviation 2 (maize dropped: sibling f_3 overlap) + Amendment 1 (LGO-CS cross-conformal rule).
- Pipeline: run_all.py (E1–E6), src/gscs/*, scripts/analyze.py; 17 tests pass; quick mode ~1 min.
- Dev results v1 (results/dev/, before amendment): RM-CS valid at α=0.2 in E2 (FDR 0.197, power 0.295) but not at α=0.1 (0.125); validity improves with number of calibration groups (k=5→0.168, k=10→0.125, k=20→0.086 at α=0.1).

## Running
- results/full_dev_run2.log: E1,E2,E3,E6 re-run with LGO-CS (dev pool). results/full_dev_run_E4.log: E4 models (slow, LightGBM).
- If the session dies: just re-run the same commands; DONE markers skip finished units:
  python run_all.py --mode full --exp E1 E2 E3 E6 --workers 3 ; python run_all.py --mode full --exp E4 --workers 3

## Next three actions
1. python scripts/analyze.py --scope dev → check LGO-CS validity/power (H2b).
2. Commit results/runs + results/dev; regenerate benchmark? (after experiments-v1).
3. Release run: python run_all.py --mode full --exp E1 E2 E3 E5 --release --reason "confirmatory release v1 (prereg v1 + amendment 1)"; then analyze --scope release.

## Known problems
- Git tags cannot be pushed (403) → STATE/milestones.md.

## HUMAN BLOCKERS
- None.
