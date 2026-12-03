#!/usr/bin/env python3
"""Novelty iteration 4 (exploratory, DEVELOPMENT POOL ONLY; never locked lines or datasets).

Question: when a new genetic group arrives, a breeder can phenotype a small pilot of m of its lines. Does a
calibration design that applies the SAME pilot protocol to every historical calibration group (pilot-matched
leave-group-out cross-conformal selection) give FDR control with useful power and reliable returned lists?

Partition: target group T (>= m + 15 lines), all other lines N labelled. Pilot P_T = m random lines of T;
candidates C = T minus P_T (identical for every rule). Threshold c = (1 - q) quantile of y[N], q = 0.2.

Rules (all on the same C):
  TRUNC      GBLUP on N; top q of C.
  TRUNC-P    GBLUP on N + P_T; top q of C.
  LGO-CS     leave-group-out cross-conformal selection, no pilot (Amendment 1 rule).
  LOCAL      split CS: GBLUP on N, calibration = P_T only.
  PM-LGO     pilot-matched LGO-CS: fold f holds out calibration groups G_f; each g in G_f contributes a random
             pilot P_g of m lines to TRAINING and its other lines to calibration; P_T is in every fold's training.
             Target and calibration groups are therefore treated identically (group-level exchangeability).
  PM-LGO-FE  as PM-LGO with a fixed intercept for every pilot group (target and G_f), estimated from its pilot.
  OFF-LGO    pilot-matched offset: fold models trained without any pilot; every calibration group and the target
             get the mean pilot residual added to their predictions.
Groups smaller than m + 5 lines are always training groups (never calibration) in the pilot-matched rules.
"""
from __future__ import annotations
import argparse, json, sys, time, zlib
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT))
from gscs import bundle, data                       # noqa: E402
from gscs.models import GBLUPK, GBLUPKF             # noqa: E402
from gscs.conformal import cross_conformal_selection, conformal_selection   # noqa: E402

Q = 0.2; ALPHAS = (0.1, 0.2)


def metrics(sel, y, c):
    ns = int(sel.sum()); sup = y > c
    fdp = float((~sup[sel]).sum() / ns) if ns else 0.0
    pw = float((sup & sel).sum() / sup.sum()) if sup.any() else np.nan
    return fdp, pw, ns


def fit_pred(K, y, tr, te_list, F=None, Fte_list=None):
    if F is None:
        m = GBLUPK().fit(K[np.ix_(tr, tr)], y[tr])
        return [m.predict(K[np.ix_(te, tr)]) for te in te_list]
    m = GBLUPKF().fit(K[np.ix_(tr, tr)], y[tr], F)
    return [m.predict(K[np.ix_(te, tr)], Fte) for te, Fte in zip(te_list, Fte_list)]


def choose_pilot(K, idx, m, rng, design):
    """Pilot of m lines of one group. 'random', or 'cover': greedy facility location on the genomic relationship
    matrix (maximise the sum over the group's lines of their highest relationship to a pilot line). 'cover' uses
    genotypes only and is applied identically to target and calibration groups (design-matched calibration)."""
    if design == "random":
        return rng.choice(idx, m, replace=False)
    Kg = K[np.ix_(idx, idx)]; best = np.full(len(idx), -np.inf); chosen = []
    for _ in range(m):
        gain = np.maximum(Kg, best[None, :]).sum(1) if chosen else Kg.sum(1)
        gain = gain + 1e-9 * rng.random(len(idx)); gain[chosen] = -np.inf
        j = int(np.argmax(gain)); chosen.append(j); best = np.maximum(best, Kg[j])
    return idx[chosen]


def one_partition(K, y, grp, T, N, m, rng, kfold=10, design="random"):
    """Returns list of row dicts for every rule."""
    PT = choose_pilot(K, T, m, rng, design); C = np.setdiff1d(T, PT)
    c = float(np.quantile(y[N], 1 - Q)); yC = y[C]
    rows = []

    def add(rule, sel, score=None):
        f, p, n = metrics(sel, yC, c)
        pa = float(np.corrcoef(score, yC)[0, 1]) if score is not None and np.std(score) > 0 else np.nan
        rows.append(dict(rule=rule, fdp=f, power=p, nsel=n, pa=pa, n_sup=int((yC > c).sum()), m_cand=len(C)))

    # truncation
    muN = fit_pred(K, y, N, [C, PT])
    k = max(1, int(round(Q * len(C))))
    selT = np.zeros(len(C), bool); selT[np.argsort(-muN[0])[:k]] = True
    muP = fit_pred(K, y, np.r_[N, PT], [C])[0]
    selTP = np.zeros(len(C), bool); selTP[np.argsort(-muP)[:k]] = True
    for a in ALPHAS:
        for r, s, sc in (("TRUNC", selT, muN[0]), ("TRUNC-P", selTP, muP)):
            add(r, s, sc); rows[-1]["alpha"] = a
        sel, _ = conformal_selection(y[PT], muN[1], muN[0], c, a)
        add("LOCAL", sel, muN[0]); rows[-1]["alpha"] = a

    # folds over groups of N
    gN = grp[N]; ug = rng.permutation(np.unique(gN)); kf = min(kfold, len(ug))
    fog = {g: i % kf for i, g in enumerate(ug)}; foldN = np.array([fog[g] for g in gN])
    # LGO-CS without pilot
    mu_own = np.zeros(len(N)); mu_te = np.zeros((kf, len(C)))
    for f in range(kf):
        tr, ca = N[foldN != f], N[foldN == f]
        a_, b_ = fit_pred(K, y, tr, [ca, C]); mu_own[foldN == f] = a_; mu_te[f] = b_
    for a in ALPHAS:
        sel, _ = cross_conformal_selection(y[N], mu_own, mu_te, foldN, c, a)
        add("LGO-CS", sel, mu_te.mean(0)); rows[-1]["alpha"] = a

    # pilot-matched designs: eligible calibration groups have >= m + 5 lines
    size = {g: int((gN == g).sum()) for g in ug}
    elig = [g for g in ug if size[g] >= m + 5]
    if len(elig) < 2:
        return rows
    kf2 = min(kfold, len(elig)); fog2 = {g: i % kf2 for i, g in enumerate(rng.permutation(elig))}
    pilot = {}
    for g in elig:
        idx = N[gN == g]; pilot[g] = choose_pilot(K, idx, m, rng, design)
    variants = {"PM-LGO": dict(own=[], te=[]), "PM-LGO-FE": dict(own=[], te=[]), "OFF-LGO": dict(own=[], te=[])}
    cal_y, cal_fold = [], []
    own = {v: [] for v in variants}; te = {v: np.zeros((kf2, len(C))) for v in variants}
    for f in range(kf2):
        Gf = [g for g in elig if fog2[g] == f]
        cal = np.concatenate([np.setdiff1d(N[gN == g], pilot[g]) for g in Gf])
        calg = grp[cal]
        Pf = np.concatenate([pilot[g] for g in Gf])
        base = N[~np.isin(gN, Gf)]
        trP = np.r_[base, Pf, PT]
        # PM-LGO
        a_, b_ = fit_pred(K, y, trP, [cal, C]); own["PM-LGO"].append(a_); te["PM-LGO"][f] = b_
        # PM-LGO-FE: one-hot for each pilot group (Gf and target)
        labs = list(Gf) + ["__T__"]; L = len(labs)
        def onehot(gl):
            Fm = np.zeros((len(gl), L))
            for i, g in enumerate(gl):
                if g in labs:
                    Fm[i, labs.index(g)] = 1
            return Fm
        gtr = list(grp[base]) + list(grp[Pf]) + ["__T__"] * len(PT)
        a_, b_ = fit_pred(K, y, trP, [cal, C], F=onehot(gtr), Fte_list=[onehot(list(calg)), onehot(["__T__"] * len(C))])
        own["PM-LGO-FE"].append(a_); te["PM-LGO-FE"][f] = b_
        # OFF-LGO: model without pilots; offsets from pilot residuals
        mus = fit_pred(K, y, base, [cal, C, Pf, PT])
        off = {g: float(np.mean(y[pilot[g]] - mus[2][np.isin(Pf, pilot[g])])) for g in Gf}
        oT = float(np.mean(y[PT] - mus[3]))
        own["OFF-LGO"].append(mus[0] + np.array([off[g] for g in calg])); te["OFF-LGO"][f] = mus[1] + oT
        cal_y.append(y[cal]); cal_fold.append(np.full(len(cal), f))
    cy = np.concatenate(cal_y); cf = np.concatenate(cal_fold)
    for v in variants:
        mo = np.concatenate(own[v])
        for a in ALPHAS:
            sel, _ = cross_conformal_selection(cy, mo, te[v], cf, c, a)
            add(v, sel, te[v].mean(0)); rows[-1]["alpha"] = a
    return rows


def job(args):
    ds, ti, gname, m, R, design = args
    b = bundle.build(ds, part="dev"); traits = data.trait_list(b["Y"]); t = traits[ti]
    y = b["Y"][t].values.astype(float); ok = ~np.isnan(y)
    grp = b["clusters"]["km10"] if gname == "km10" else bundle.real_groups(ds, b["ids"])[gname]
    grp = np.asarray(grp).astype(str)
    K = b["K"]; idx = np.nonzero(ok)[0]
    out = []
    for g in np.unique(grp[idx]):
        T = idx[grp[idx] == g]
        if len(T) < m + 15:
            continue
        N = idx[grp[idx] != g]
        for r in range(R):
            rng = np.random.default_rng(zlib.crc32(f'{ds}|{ti}|{gname}|{g}|{m}|{r}'.encode()))
            for row in one_partition(K, y, grp, T, N, m, rng, design=design):
                row.update(dataset=ds, trait=t, grouping=gname, target=str(g), m=m, rep=r, design=design)
                out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--R", type=int, default=10); ap.add_argument("--design", default="random"); ap.add_argument("--m", type=int, nargs="*", default=[10])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default="results/exploratory/pilot_v1.csv")
    ap.add_argument("--ds", nargs="*", default=["wheatG", "rice", "pine"]); ap.add_argument("--maxtraits", type=int, default=99)
    a = ap.parse_args()
    jobs = []
    for ds in a.ds:
        b = bundle.build(ds, part="dev"); nt = min(a.maxtraits, len(data.trait_list(b["Y"])))
        gl = ["km10"] + [g for g in bundle.real_groups(ds, b["ids"]) if g != "family"]
        for ti in range(nt):
            for gname in gl:
                for m in a.m:
                    jobs.append((ds, ti, gname, m, a.R, a.design))
    t0 = time.time(); rows = []
    with Pool(a.workers) as p:
        for i, r in enumerate(p.imap_unordered(job, jobs)):
            rows += r
            if True:
                print(f"{i + 1}/{len(jobs)} jobs, {time.time() - t0:.0f}s", flush=True)
    df = pd.DataFrame(rows); Path(a.out).parent.mkdir(parents=True, exist_ok=True); df.to_csv(a.out, index=False)
    print(f"wrote {a.out}: {len(df)} rows, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
