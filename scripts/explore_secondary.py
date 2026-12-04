#!/usr/bin/env python3
"""Novelty iteration 4b (exploratory, DEVELOPMENT POOL ONLY).

Question: candidates often carry cheap EARLY phenotypes (flowering/heading date, plant height) recorded before the
expensive target trait. If the score uses them (GBLUP with the early traits as fixed covariates), does
FDR-controlled selection for a new genetic group become useful? The conformal guarantee is unaffected: the score
may use any feature observed for candidates before selection.

Early traits (pre-specified, phenology and height only): wheatG HD, PH; rice Flowering_time_at_Arkansas,
Plant_height. Targets: every other analysed trait except other flowering-time variants of the early trait.
Rules on identical candidates (new group, all other lines labelled, random m-line pilot as in explore_pilot.py):
  TRUNC, LGO-CS, PM-LGO           genomic score only
  TRUNC-X, LGO-CS-X, PM-LGO-X     genomic + early traits
  X-ONLY-LGO                      early traits only (linear regression), LGO-CS
"""
from __future__ import annotations
import argparse, sys, time, zlib
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from gscs import bundle, data                                   # noqa: E402
from gscs.models import GBLUPK, GBLUPKF                         # noqa: E402
from gscs.conformal import cross_conformal_selection            # noqa: E402

EARLY = {"wheatG": ["HD", "PH"], "rice": ["Flowering_time_at_Arkansas", "Plant_height"]}
EXCLUDE = {"rice": ["Flowering_time_at_Aberdeen", "FT_ratio_of_Arkansas_Aberdeen", "Year07Flowering_time_at_Arkansas",
                    "Year06Flowering_time_at_Arkansas"]}
Q = 0.2; ALPHAS = (0.1, 0.2)


def metrics(sel, y, c):
    ns = int(sel.sum()); sup = y > c
    return (float((~sup[sel]).sum() / ns) if ns else 0.0), (float((sup & sel).sum() / sup.sum()) if sup.any() else np.nan), ns


class LinX:
    def fit(self, K, y, F):
        A = np.column_stack([np.ones(len(y)), F]); self.b = np.linalg.lstsq(A, y, rcond=None)[0]; return self

    def predict(self, Kte, Fte):
        return np.column_stack([np.ones(len(Fte)), Fte]) @ self.b


def fitpred(kind, K, y, X, tr, tes):
    if kind == "G":
        m = GBLUPK().fit(K[np.ix_(tr, tr)], y[tr]); return [m.predict(K[np.ix_(t, tr)]) for t in tes]
    M = GBLUPKF() if kind == "GX" else LinX()
    m = M.fit(K[np.ix_(tr, tr)], y[tr], X[tr]); return [m.predict(K[np.ix_(t, tr)], X[t]) for t in tes]


def lgo(kind, K, y, X, grp, N, C, c, rng, pilots=None, PT=None, kf=10):
    """LGO-CS; with pilots (dict group -> pilot idx) and PT: pilot-matched variant."""
    gN = grp[N]
    if pilots is None:
        ug = rng.permutation(np.unique(gN)); k = min(kf, len(ug)); fog = {g: i % k for i, g in enumerate(ug)}
        fold = np.array([fog[g] for g in gN]); own = np.zeros(len(N)); te = np.zeros((k, len(C)))
        for f in range(k):
            a, b = fitpred(kind, K, y, X, N[fold != f], [N[fold == f], C]); own[fold == f] = a; te[f] = b
        return y[N], own, te, fold
    elig = list(pilots); k = min(kf, len(elig)); fog = {g: i % k for i, g in enumerate(rng.permutation(elig))}
    cy, co, cf = [], [], []; te = np.zeros((k, len(C)))
    for f in range(k):
        Gf = [g for g in elig if fog[g] == f]
        cal = np.concatenate([np.setdiff1d(N[gN == g], pilots[g]) for g in Gf])
        tr = np.r_[N[~np.isin(gN, Gf)], np.concatenate([pilots[g] for g in Gf]), PT]
        a, b = fitpred(kind, K, y, X, tr, [cal, C]); te[f] = b
        cy.append(y[cal]); co.append(a); cf.append(np.full(len(cal), f))
    return np.concatenate(cy), np.concatenate(co), te, np.concatenate(cf)


def one(K, y, X, grp, T, N, m, rng):
    PT = rng.choice(T, m, replace=False); C = np.setdiff1d(T, PT); c = float(np.quantile(y[N], 1 - Q)); yC = y[C]
    gN = grp[N]; pilots = {g: rng.choice(N[gN == g], m, replace=False) for g in np.unique(gN) if (gN == g).sum() >= m + 5}
    rows = []
    kq = max(1, int(round(Q * len(C))))
    for kind, sfx in (("G", ""), ("GX", "-X"), ("X", "-XONLY")):
        mu = fitpred(kind, K, y, X, N, [C])[0]
        pa = float(np.corrcoef(mu, yC)[0, 1]) if np.std(mu) > 0 else np.nan
        sel = np.zeros(len(C), bool); sel[np.argsort(-mu)[:kq]] = True
        for a in ALPHAS:
            f_, p_, n_ = metrics(sel, yC, c); rows.append(dict(rule="TRUNC" + sfx, alpha=a, fdp=f_, power=p_, nsel=n_, pa=pa))
        designs = [("LGO-CS", None)] + ([("PM-LGO", pilots)] if len(pilots) >= 2 else [])
        for name, pil in designs:
            cy, co, te, cf = lgo(kind, K, y, X, grp, N, C, c, rng, pil, PT)
            for a in ALPHAS:
                sel2, _ = cross_conformal_selection(cy, co, te, cf, c, a)
                f_, p_, n_ = metrics(sel2, yC, c); rows.append(dict(rule=name + sfx, alpha=a, fdp=f_, power=p_, nsel=n_, pa=pa))
    for r in rows:
        r.update(n_sup=int((yC > c).sum()), m_cand=len(C))
    return rows


def job(args):
    ds, t, gname, m, R = args
    b = bundle.build(ds, part="dev"); Y = b["Y"]
    y = Y[t].values.astype(float); Xe = Y[EARLY[ds]].values.astype(float)
    ok = ~np.isnan(y) & ~np.isnan(Xe).any(1)
    Xs = (Xe - np.nanmean(Xe[ok], 0)) / np.nanstd(Xe[ok], 0)
    grp = (b["clusters"]["km10"] if gname == "km10" else bundle.real_groups(ds, b["ids"])[gname]).astype(str)
    K = b["K"]; idx = np.nonzero(ok)[0]; out = []
    for g in np.unique(grp[idx]):
        T = idx[grp[idx] == g]
        if len(T) < m + 15:
            continue
        N = idx[grp[idx] != g]
        for r in range(R):
            rng = np.random.default_rng(zlib.crc32(f"{ds}|{t}|{gname}|{g}|{m}|{r}".encode()))
            for row in one(K, y, Xs, grp, T, N, m, rng):
                row.update(dataset=ds, trait=t, grouping=gname, target=str(g), m=m, rep=r); out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--R", type=int, default=10); ap.add_argument("--m", type=int, default=10)
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default="results/exploratory/secondary_v1.csv")
    a = ap.parse_args(); jobs = []
    for ds in EARLY:
        b = bundle.build(ds, part="dev")
        targets = [t for t in data.trait_list(b["Y"]) if t not in EARLY[ds] and t not in EXCLUDE.get(ds, [])]
        for t in targets:
            for gname in ["km10"] + [g for g in bundle.real_groups(ds, b["ids"]) if g != "family"]:
                jobs.append((ds, t, gname, a.m, a.R))
    t0 = time.time(); rows = []
    with Pool(a.workers) as p:
        for i, r in enumerate(p.imap_unordered(job, jobs)):
            rows += r; print(f"{i + 1}/{len(jobs)} jobs, {time.time() - t0:.0f}s", flush=True)
    pd.DataFrame(rows).to_csv(a.out, index=False); print(f"wrote {a.out}: {len(rows)} rows, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
