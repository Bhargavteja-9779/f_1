#!/usr/bin/env python3
"""Experiment B (exploratory): semi-synthetic simulation with known truth on DEVELOPMENT genotypes only
(no phenotypes are used; locked lines are never touched).

y = sqrt(h2) * g + sqrt(1 - h2) * e + d_group, with g ~ N(0, K) standardised to unit variance, e ~ N(0, 1) and a
group offset d_group ~ N(0, tau2) that is independent of the genotypes (a new-environment / management shift that
genomic relationships cannot predict). Groups are the km10 genotype clusters. For every simulated data set every
group with >= m + 15 lines is the target in turn and scripts/explore_pilot.one_partition (unchanged) is applied.
Grid: dataset x h2 x tau2 x R replicates. Output results/exploratory/sim_v1.csv."""
from __future__ import annotations
import argparse, sys, time, zlib
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from gscs import bundle                     # noqa: E402
from explore_pilot import one_partition     # noqa: E402

_CACHE = {}


def geno(ds):
    if ds not in _CACHE:
        b = bundle.build(ds, part="dev"); K = b["K"]; K = K / np.mean(np.diag(K))
        w, U = np.linalg.eigh(K); w = np.clip(w, 0, None)
        _CACHE[ds] = (K, U * np.sqrt(w), np.asarray(b["clusters"]["km10"]).astype(str))
    return _CACHE[ds]


def job(args):
    ds, h2, tau2, r, m = args[:5]; noise = args[5] if len(args) > 5 else "normal"
    K, L, grp = geno(ds)
    key = f"SIM|{ds}|{h2}|{tau2}|{r}|{m}" + ("" if noise == "normal" else f"|{noise}")
    rng = np.random.default_rng(zlib.crc32(key.encode()))
    g = L @ rng.standard_normal(L.shape[1]); g = (g - g.mean()) / g.std()
    ug = np.unique(grp); d = dict(zip(ug, rng.normal(0, np.sqrt(tau2), len(ug))))
    if noise == "normal":
        e = rng.standard_normal(len(g))
    elif noise == "skew":                     # centred, scaled chi-square(2): right-skewed (skewness 2)
        e = (rng.chisquare(2, len(g)) - 2) / 2
    else:                                     # t with 3 df scaled to unit variance: heavy tails
        e = rng.standard_t(3, len(g)) / np.sqrt(3)
    y = np.sqrt(h2) * g + np.sqrt(1 - h2) * e + np.array([d[x] for x in grp])
    out = []
    for t in ug:
        T = np.nonzero(grp == t)[0]
        if len(T) < m + 15:
            continue
        N = np.nonzero(grp != t)[0]
        for row in one_partition(K, y, grp, T, N, m, rng):
            row.update(dataset=ds, h2=h2, tau2=tau2, rep=r, target=t, m=m, offset=d[t], noise=noise); out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--R", type=int, default=25); ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--m", type=int, default=10); ap.add_argument("--noise", nargs="*", default=["normal"]); ap.add_argument("--out", default="results/exploratory/sim_v1.csv")
    a = ap.parse_args()
    if a.noise == ["normal"]:
        jobs = [(ds, h2, t2, r, a.m) for ds in ("wheatG", "rice", "pine") for h2 in (0.2, 0.5, 0.8)
                for t2 in (0.0, 0.1, 0.25, 0.5) for r in range(a.R)]
    else:                                     # robustness: non-normal residuals, h2 = 0.5
        jobs = [(ds, 0.5, t2, r, a.m, nz) for nz in a.noise for ds in ("wheatG", "rice", "pine")
                for t2 in (0.0, 0.25) for r in range(a.R)]
    t0 = time.time(); rows = []
    with Pool(a.workers) as p:
        for i, res in enumerate(p.imap_unordered(job, jobs)):
            rows += res
            if (i + 1) % 20 == 0:
                print(f"{i + 1}/{len(jobs)} jobs, {time.time() - t0:.0f}s", flush=True)
    pd.DataFrame(rows).to_csv(a.out, index=False); print(f"wrote {a.out}: {len(rows)} rows, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
