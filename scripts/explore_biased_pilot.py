#!/usr/bin/env python3
"""Experiment D (exploratory, DEVELOPMENT POOL ONLY): biased pilots and design matching.

A breeder phenotypes the m MOST PROMISING lines of the new group (top GBLUP prediction from a model trained on
the other groups) instead of a random pilot. Two calibration designs for the pilot-matched rules:
  top-matched    every calibration group's pilot is chosen by the same rule (its own top-m leave-group-out
                 predictions, model trained on all labelled groups except it and the target);
  top-unmatched  calibration groups get random pilots (the naive design).
Everything else is scripts/explore_pilot.one_partition unchanged (choose_pilot is replaced per partition).
Output results/exploratory/bias_v1.csv."""
from __future__ import annotations
import argparse, sys, time, zlib
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from gscs import bundle, data              # noqa: E402
import explore_pilot as ep                 # noqa: E402


def lgo_scores(K, y, grp, T, N):
    """Leave-group-out prediction for every line in T (model on N) and in each group of N (model on N minus it)."""
    s = np.full(len(y), np.nan); s[T] = ep.fit_pred(K, y, N, [T])[0]
    for g in np.unique(grp[N]):
        idx = N[grp[N] == g]; s[idx] = ep.fit_pred(K, y, np.setdiff1d(N, idx), [idx])[0]
    return s


def job(args):
    ds, ti, gname, m, R = args
    b = bundle.build(ds, part="dev"); t = data.trait_list(b["Y"])[ti]
    y = b["Y"][t].values.astype(float); ok = ~np.isnan(y)
    grp = np.asarray(b["clusters"]["km10"] if gname == "km10" else bundle.real_groups(ds, b["ids"])[gname]).astype(str)
    K = b["K"]; idx = np.nonzero(ok)[0]; out = []
    for g in np.unique(grp[idx]):
        T = idx[grp[idx] == g]
        if len(T) < m + 15:
            continue
        N = idx[grp[idx] != g]; s = lgo_scores(K, y, grp, T, N); Tset = set(T.tolist())
        for design in ("top-matched", "top-unmatched"):
            def choose(K_, ix, m_, rng_, d_, design=design):
                if design == "top-matched" or set(ix.tolist()) == Tset:
                    return ix[np.argsort(-s[ix])[:m_]]
                return rng_.choice(ix, m_, replace=False)
            ep.choose_pilot = choose
            for r in range(R):
                rng = np.random.default_rng(zlib.crc32(f"BIAS|{ds}|{ti}|{gname}|{g}|{m}|{r}".encode()))
                for row in ep.one_partition(K, y, grp, T, N, m, rng):
                    row.update(dataset=ds, trait=t, grouping=gname, target=str(g), m=m, rep=r, design=design); out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--R", type=int, default=5); ap.add_argument("--m", type=int, default=10)
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default="results/exploratory/bias_v1.csv")
    a = ap.parse_args(); jobs = []
    for ds in ("wheatG", "rice", "pine"):
        b = bundle.build(ds, part="dev")
        gl = ["km10"] + [g for g in bundle.real_groups(ds, b["ids"]) if g != "family"]
        jobs += [(ds, ti, gn, a.m, a.R) for ti in range(len(data.trait_list(b["Y"]))) for gn in gl]
    t0 = time.time(); rows = []
    with Pool(a.workers) as p:
        for i, res in enumerate(p.imap_unordered(job, jobs)):
            rows += res; print(f"{i + 1}/{len(jobs)} jobs, {time.time() - t0:.0f}s", flush=True)
    pd.DataFrame(rows).to_csv(a.out, index=False); print(f"wrote {a.out}: {len(rows)} rows")


if __name__ == "__main__":
    main()
