# Test-set lock (F.2b) — fixed 2026-11-29T21:42:40Z, before any model was fitted

## Dataset-level lock
- **Development datasets** (all method development, tuning, novelty iterations, review-driven fixes): EasyGeSe **wheat** (wheatG), **rice**, **loblolly pine** — restricted to their *development pool* (below).
- **Locked confirmation datasets** (never used for any decision; evaluated only in pre-registered release runs): EasyGeSe **barley, common bean, lentil, maize, soybean**.
- **External non-plant checks** (release only, supplementary): EasyGeSe **pig, oyster**.
- At the time of this lock, only the phenotype files of wheat, rice and pine had been downloaded (to inspect file format); split-assignment files (*Z.json, no phenotypes) of all datasets had been downloaded. No phenotype of a locked dataset has been opened.

## Line-level lock inside development datasets
- For wheat, rice and pine, 20% of lines (seeded, seed 20261129, IDs in data/splits/<dataset>_locked_lines.txt) are locked test lines. Development uses only the remaining 80% (the development pool). Release runs draw selection candidates from the locked lines.

## Enforcement
- `run_all.py` refuses to load locked datasets/lines unless called with `--release --reason "<text>"`; every such access is appended to results/test_access_log.csv (timestamp, commit, method version, reason).
