# Data

All data come from the **EasyGeSe** collection (Quesada-Traver et al., BMC Genomics 2025, doi:10.1186/s12864-025-12129-0),
Zenodo record 15348871, licence **CC-BY-4.0**. Raw files are not committed (`data/raw/` is git-ignored).

- Download + verify: `python scripts/get_data.py` (md5 from Zenodo metadata; SHA-256 recorded in `data/checksums.sha256`).
- Files per dataset: `<ds>X.csv` (lines × markers, 0/1/2), `<ds>Y.csv` (lines × traits), `<ds>Z.json` (EasyGeSe CV splits; unused).
- Datasets: wheatG, rice, pine (development); barley, bean, lentil, maize, soybean (locked confirmation); pig, oyster (external non-plant).
- Locked line IDs inside development datasets: `data/splits/<ds>_locked_lines.txt` (see `data/LOCK.md`).

HUMAN BLOCKER fallback: if Zenodo is unreachable, download the 30 files of record 15348871 manually into `data/raw/`.
