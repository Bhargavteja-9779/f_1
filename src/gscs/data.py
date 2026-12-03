"""Data access for EasyGeSe datasets with test-set lock enforcement (MASTER_PROMPT F.2b, data/LOCK.md)."""
from __future__ import annotations
import csv, datetime as dt, subprocess
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
SPLITS = ROOT / "data" / "splits"
ACCESS_LOG = ROOT / "results" / "test_access_log.csv"
DEV = ("wheatG", "rice", "pine")
LOCKED = ("barley", "bean", "lentil", "soybean")
EXCLUDED = ("maize",)   # removed: sibling-project dataset overlap (PREREGISTRATION Deviation 2)
EXTERNAL = ("pig", "oyster")
LOCK_SEED = 20261129
LOCK_FRAC = 0.20


class LockError(RuntimeError):
    pass


def _commit():
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def log_access(dataset: str, what: str, reason: str, method_version: str):
    import fcntl
    ACCESS_LOG.parent.mkdir(parents=True, exist_ok=True)
    with ACCESS_LOG.open("a", newline="") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        new = f.tell() == 0
        w = csv.writer(f)
        if new:
            w.writerow(["timestamp_utc", "commit", "method_version", "dataset", "what", "reason"])
        w.writerow([dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), _commit(), method_version, dataset, what, reason])


def locked_lines(dataset: str, ids) -> set:
    """Seeded 20% of line IDs of a development dataset that are locked (written once, then read)."""
    fn = SPLITS / f"{dataset}_locked_lines.txt"
    if fn.exists():
        return set(fn.read_text().split())
    ids = sorted(map(str, ids))
    rng = np.random.default_rng(LOCK_SEED)
    k = int(round(LOCK_FRAC * len(ids)))
    lock = sorted(rng.choice(ids, size=k, replace=False).tolist())
    SPLITS.mkdir(parents=True, exist_ok=True)
    fn.write_text("\n".join(lock) + "\n")
    return set(lock)


def trait_list(Y: pd.DataFrame, min_distinct: int = 10, max_missing: float = 0.20):
    """Pre-registered trait inclusion rule: quantitative traits with >= 10 distinct values and <= 20% missing."""
    return [t for t in Y.columns if Y[t].nunique(dropna=True) >= min_distinct and Y[t].isna().mean() <= max_missing]


def load(dataset: str, part: str = "dev", release: bool = False, reason: str = "", method_version: str = "",
         maf: float = 0.05):
    """Return (ids, X float32 lines x markers, Y DataFrame).

    part: 'dev'    -> development pool of a DEV dataset (locked lines removed)
          'locked' -> locked lines of a DEV dataset (release only)
          'all'    -> all lines (release only for LOCKED/EXTERNAL datasets; dev datasets 'all' also release only)
    Marker QC (MAF filter, monomorphic removal) uses genotypes only (no phenotypes).
    """
    if dataset not in DEV + LOCKED + EXTERNAL or dataset in EXCLUDED:
        raise ValueError(dataset)
    needs_release = dataset in LOCKED + EXTERNAL or part in ("locked", "all")
    if needs_release:
        if not release or not reason:
            raise LockError(f"{dataset}/{part} is locked: call with release=True and a reason (run_all.py --release --reason ...)")
        log_access(dataset, part, reason, method_version)
    Y = pd.read_csv(RAW / f"{dataset}Y.csv", index_col=0)
    Y.index = Y.index.astype(str)
    X = pd.read_csv(RAW / f"{dataset}X.csv", index_col=0, dtype={0: str}).astype(np.float32)
    X.index = X.index.astype(str)
    ids = [i for i in X.index if i in set(Y.index)]
    if dataset in DEV:
        lock = locked_lines(dataset, ids)
        if part == "dev":
            ids = [i for i in ids if i not in lock]
        elif part == "locked":
            ids = [i for i in ids if i in lock]
    X = X.loc[ids]; Y = Y.loc[ids]
    if X.isna().any().any():
        X = X.fillna(X.mean())
    p = X.values.mean(0) / 2.0
    keep = (np.minimum(p, 1 - p) >= maf)
    return ids, X.values[:, keep], Y


def trait_directions(ds):
    """Amendment 4: desirable direction per trait (+1 higher better, -1 lower better, 0 none/undocumented)."""
    import pandas as _pd
    from pathlib import Path as _P
    d = _pd.read_csv(_P(__file__).resolve().parents[2] / "data" / "trait_direction.csv")
    d = d[d.dataset == ds]
    return dict(zip(d.trait, d.direction.astype(int)))
