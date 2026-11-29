#!/usr/bin/env python3
"""F.4 leakage audit (genotype-level, no phenotypes needed beyond IDs).
Checks: (1) exact duplicate genotype rows; (2) near-duplicates (proportion of identical marker calls >= 0.99)
and how many cross the development/locked boundary; (3) group labels crossing the boundary.
Writes data/leakage_audit_<dataset>.json."""
import json, sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd
from gscs import data
ROOT = Path(__file__).resolve().parents[1]

def audit(ds, release=False, reason=""):
    X = pd.read_csv(data.RAW / f"{ds}X.csv", index_col=0); X.index = X.index.astype(str)
    Y = pd.read_csv(data.RAW / f"{ds}Y.csv", index_col=0, usecols=[0]); Y.index = Y.index.astype(str)
    ids = [i for i in X.index if i in set(Y.index)]; G = X.loc[ids].values.astype(np.int8)
    lock = data.locked_lines(ds, ids) if ds in data.DEV else set()
    inlock = np.array([i in lock for i in ids])
    n = len(ids); near = []
    for i in range(n):
        same = (G[i + 1:] == G[i]).mean(1)
        for j in np.nonzero(same >= 0.99)[0]:
            near.append((ids[i], ids[i + 1 + j], float(same[j])))
    exact = sum(1 for _, _, s in near if s == 1.0)
    cross = sum(1 for a, b, _ in near if (a in lock) != (b in lock))
    out = dict(dataset=ds, n_lines=n, n_markers=G.shape[1], near_duplicate_pairs_ge_0_99=len(near), exact_duplicate_pairs=exact,
               near_duplicate_pairs_crossing_dev_locked=cross, examples=near[:10])
    for grp in ("rice_subpopulation", "pine_family"):
        if grp.startswith(ds):
            g = pd.read_csv(ROOT / "data" / "groups" / f"{grp}.csv", dtype=str).set_index("line")["group"]
            out["groups_in_both_dev_and_locked"] = int(len(set(g[[i for i in ids if i in lock]]) & set(g[[i for i in ids if i not in lock]])))
            out["n_groups"] = int(g.nunique())
    (ROOT / "data" / f"leakage_audit_{ds}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "examples"}))

if __name__ == "__main__":
    for ds in sys.argv[1:] or data.DEV:
        audit(ds)
