"""Per-dataset cached bundle: line IDs, phenotypes, VanRaden GRM (all analysed lines; genotype-only),
top principal components, genetic clusters, near-duplicate atoms, and optional real group labels."""
from __future__ import annotations
import os
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
from . import data
from .shift import genetic_clusters

CACHE = data.ROOT / "data" / "cache"


def _read_X(ds, ids):
    """Streaming read of <ds>X.csv into int8: one line at a time, numeric parse with numpy.
    Missing calls (empty/NA) are replaced by the rounded column mean over the selected lines
    (EasyGeSe files are already imputed, so this is a guard only)."""
    fn = data.RAW / f"{ds}X.csv"
    want = {k: i for i, k in enumerate(ids)}; out = None; seen = 0; miss = []
    with open(fn) as f:
        header = f.readline().rstrip("\n").split(","); p = len(header) - 1
        for line in f:
            k, rest = line.split(",", 1)
            k = k.strip('"')
            if k not in want:
                continue
            if out is None:
                out = np.zeros((len(ids), p), np.int8)
            vals = np.array([v if v not in ("", "NA", "nan") else "nan" for v in rest.rstrip("\n").split(",")], dtype=np.float32)
            if np.isnan(vals).any():
                miss.append(want[k])
            out[want[k]] = np.nan_to_num(np.rint(vals), nan=-1).astype(np.int8); seen += 1
    if seen != len(ids):
        raise ValueError(f"{ds}: found {seen} of {len(ids)} lines")
    if miss:
        X = out.astype(np.float32); X[X < 0] = np.nan
        X = np.where(np.isnan(X), np.rint(np.nanmean(X, 0)), X); return X.astype(np.int8)
    return out


def _read_X_pandas(ds, ids):
    """Previous chunked pandas reader (kept for the equivalence test)."""
    fn = data.RAW / f"{ds}X.csv"
    want = set(ids); rows, idx = [], []
    for ch in pd.read_csv(fn, index_col=0, chunksize=200, dtype={0: str}):
        ch.index = ch.index.astype(str)
        ch = ch[ch.index.isin(want)]
        if len(ch):
            rows.append(ch.fillna(ch.mean()).round().astype(np.int8).values); idx += list(ch.index)
    X = np.vstack(rows); order = {k: i for i, k in enumerate(idx)}
    return X[[order[i] for i in ids]]


def _atoms(X, K, thresh=0.99):
    """Union-find over near-duplicate pairs (>= thresh identical calls); candidates pre-screened via GRM distance."""
    n = K.shape[0]; d2 = np.diag(K)[:, None] + np.diag(K)[None, :] - 2 * K
    np.fill_diagonal(d2, np.inf)
    cand = np.argwhere(d2 < np.quantile(d2[np.isfinite(d2)], 0.001))
    parent = list(range(n))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    pairs = []
    for i, j in cand:
        if i < j and (X[i] == X[j]).mean() >= thresh:
            parent[find(i)] = find(j); pairs.append((int(i), int(j)))
    return np.array([find(i) for i in range(n)]), pairs


def build(ds, part="dev", release=False, reason="", method_version="", k_list=(5, 10, 20)):
    """part: 'dev' (dev pool of DEV datasets), 'full' (all lines; release only). Returns dict."""
    key = f"{ds}_{part}"
    CACHE.mkdir(parents=True, exist_ok=True)
    fn = CACHE / f"{key}.npz"
    lpart = "dev" if part == "dev" else "all"
    if ds in data.LOCKED + data.EXTERNAL or lpart != "dev":
        if not release or not reason:
            raise data.LockError(f"{ds}/{part} requires --release and a reason")
        data.log_access(ds, part, reason, method_version)
    Y = pd.read_csv(data.RAW / f"{ds}Y.csv", index_col=0); Y.index = Y.index.astype(str)
    if fn.exists():
        z = np.load(fn, allow_pickle=True)
        ids = list(z["ids"]); b = {k: z[k] for k in z.files}
        b["ids"] = ids; b["Y"] = Y.loc[ids]
        b["clusters"] = {k: np.array(v) for k, v in json.loads(str(z["clusters"])).items()}
        return b
    Xhead = pd.read_csv(data.RAW / f"{ds}X.csv", index_col=0, usecols=[0], dtype={0: str}); xid = Xhead.index.astype(str)
    ids = [i for i in xid if i in set(Y.index)]
    if ds in data.DEV:
        lock = data.locked_lines(ds, ids)
        if part == "dev":
            ids = [i for i in ids if i not in lock]
    X = _read_X(ds, ids)
    p = X.mean(0) / 2.0; keep = np.minimum(p, 1 - p) >= 0.05
    X = X[:, keep]; p = p[keep]
    Z = (X - 2 * p).astype(np.float32); K = (Z @ Z.T / (2 * np.sum(p * (1 - p)))).astype(np.float64)
    U, s, _ = np.linalg.svd(Z, full_matrices=False); P = (U[:, :10] * s[:10]).astype(np.float64)
    from sklearn.cluster import KMeans
    clusters = {f"km{k}": KMeans(n_clusters=k, n_init=20, random_state=0).fit_predict(P).tolist() for k in k_list}
    atoms, pairs = _atoms(X, K)
    # atomic write: parallel workers may build the same cache; never expose a half-written file
    tmp = fn.with_name(f"{key}.{os.getpid()}.tmp.npz")
    np.savez_compressed(tmp, ids=np.array(ids), K=K, P=P, atoms=atoms, clusters=json.dumps(clusters),
                        n_markers=X.shape[1], near_dup_pairs=np.array(pairs).reshape(-1, 2))
    os.replace(tmp, fn)
    return {"ids": ids, "Y": Y.loc[ids], "K": K, "P": P, "atoms": atoms,
            "clusters": {k: np.array(v) for k, v in clusters.items()}, "n_markers": X.shape[1],
            "near_dup_pairs": np.array(pairs).reshape(-1, 2)}


def real_groups(ds, ids):
    out = {}
    g = data.ROOT / "data" / "groups"
    if ds == "pine":
        s = pd.read_csv(g / "pine_family.csv", dtype=str).set_index("line")["group"]
        out["family"] = pd.factorize(s.reindex(ids).fillna("NA").values)[0]
    if ds == "rice":
        s = pd.read_csv(g / "rice_subpopulation.csv", dtype=str).set_index("line")["group"]
        out["subpop"] = pd.factorize(s.reindex(ids).fillna("NA").values)[0]
    return out


def X_for(ds, ids):
    """Marker matrix (float32, MAF-filtered as in build) for models needing markers (RKHS, LightGBM, simulation)."""
    X = _read_X(ds, ids); p = X.mean(0) / 2.0
    return X[:, np.minimum(p, 1 - p) >= 0.05].astype(np.float32)
