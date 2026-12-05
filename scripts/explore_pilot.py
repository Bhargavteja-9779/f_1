#!/usr/bin/env python3
"""Novelty iteration 4 (exploratory, development pool by default (the same rule functions are imported by run_e15.py and run_e16.py for the locked evaluations); never locked lines or datasets).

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
from gscs.selection import bayes_fdr   # noqa: E402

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


from scipy.stats import norm as _norm, multivariate_normal as _mvn
SGRID = np.r_[0.0, np.linspace(0.01, 1.0, 100)]
LAMS = np.r_[np.geomspace(0.02, 50, 80), np.inf]


def _curves(rho, pi):
    rho = float(np.clip(rho, -0.95, 0.95)); pi = float(np.clip(pi, 1e-4, 1 - 1e-4)); a = _norm.ppf(1 - pi)
    s = SGRID[1:]; t = _norm.ppf(1 - s)
    tp = _mvn(mean=[0, 0], cov=[[1, rho], [rho, 1]]).cdf(np.column_stack([np.full(len(t), -a), -t]))
    tp = np.clip(tp, 0, np.minimum(s, pi))
    return np.r_[0.0, 1 - tp / s], np.r_[0.0, tp / pi]


def _beta_prior(pis):
    pis = np.asarray(pis, float); mu = float(np.clip(pis.mean(), 0.02, 0.98)); v = float(pis.var())
    k = mu * (1 - mu) / v - 1 if v > 0 else 50.0; k = float(np.clip(k, 1.0, 200.0))
    return mu * k, (1 - mu) * k


def ppa_select(y, grp, N, gN, mu_own, mu_c, PT, C, c, m, rng, n_pilot_draws=5):
    """Pilot-prevalence adaptive selection. List fraction s maximises power - lambda * FDR under a bivariate-normal
    working model with within-group predictive ability rho_hat (historical groups, leave-group-out predictions) and
    the group's prevalence estimated from its m-line pilot with a Beta prior (historical groups). lambda is the
    most liberal value whose mean FDP over historical pseudo-targets (each with its own pilot and leave-group-out
    predictions, prior refitted without it) is <= alpha."""
    groups = [g for g in np.unique(gN) if (gN == g).sum() >= m + 5]
    out = {a: np.zeros(len(C), bool) for a in ALPHAS}
    if len(groups) < 3:
        return out
    pis = {g: float((y[N][gN == g] > c).mean()) for g in groups}
    rhos, wts = [], []
    for g in groups:
        mk = gN == g
        if np.std(mu_own[mk]) > 0 and np.std(y[N][mk]) > 0:
            rhos.append(np.corrcoef(mu_own[mk], y[N][mk])[0, 1]); wts.append(mk.sum())
    rho = float(np.clip(np.average(rhos, weights=wts), 0.0, 0.95)) if rhos else 0.0
    cache = {}
    def lists(pi_hat, n):
        key = round(pi_hat, 4)
        if key not in cache:
            cache[key] = _curves(rho, pi_hat)
        F, P = cache[key]
        j = np.argmax(P[None, :] - np.where(np.isinf(LAMS), 1e12, LAMS)[:, None] * F[None, :], 1)
        return np.round(SGRID[j] * n).astype(int)          # list size per lambda
    fdp = np.zeros(len(LAMS)); cnt = 0
    for g in groups:
        A, B = _beta_prior([pis[h] for h in groups if h != g])
        idx = np.nonzero(gN == g)[0]
        for _ in range(n_pilot_draws):
            pil = rng.choice(idx, m, replace=False); cand = np.setdiff1d(idx, pil)
            k = int((y[N][pil] > c).sum()); n_sel = lists((k + A) / (m + A + B), len(cand))
            order = cand[np.argsort(-mu_own[cand])]; ysup = y[N][order] > c
            cum_f = np.r_[0, np.cumsum(~ysup)]
            fdp += np.where(n_sel > 0, cum_f[n_sel] / np.maximum(n_sel, 1), 0.0); cnt += 1
    fdp /= cnt
    A, B = _beta_prior(list(pis.values())); k = int((y[PT] > c).sum())
    n_sel = lists((k + A) / (m + A + B), len(C)); order = np.argsort(-mu_c)
    for a in ALPHAS:
        ok = np.nonzero(fdp <= a)[0]
        li = ok.min() if ok.size else len(LAMS) - 1                # smallest lambda = most liberal
        n = int(n_sel[li]); sel = np.zeros(len(C), bool); sel[order[:n]] = True; out[a] = sel
    return out


def ppa_core(pseudo, target, prior_pis, rho, alphas=ALPHAS):
    """pseudo: list of (k_pilot, m, prior_pis_without_group, cand_scores, cand_y_superior_bool);
    target: (k_pilot, m, cand_scores). Returns {alpha: selected mask over target candidates}."""
    cache = {}
    def sizes(pi_hat, n):
        key = round(pi_hat, 4)
        if key not in cache:
            cache[key] = _curves(rho, pi_hat)
        F, P = cache[key]
        j = np.argmax(P[None, :] - np.where(np.isinf(LAMS), 1e12, LAMS)[:, None] * F[None, :], 1)
        return np.round(SGRID[j] * n).astype(int)
    fdp = np.zeros(len(LAMS))
    for k, m, pis, sc, sup in pseudo:
        A, B = _beta_prior(pis); n_sel = sizes((k + A) / (m + A + B), len(sc))
        cum = np.r_[0, np.cumsum(~sup[np.argsort(-sc)])]
        fdp += np.where(n_sel > 0, cum[n_sel] / np.maximum(n_sel, 1), 0.0)
    fdp /= max(len(pseudo), 1)
    k, m, sc = target; A, B = _beta_prior(prior_pis); n_sel = sizes((k + A) / (m + A + B), len(sc)); order = np.argsort(-sc)
    out = {}
    for a in alphas:
        ok = np.nonzero(fdp <= a)[0]; li = ok.min() if ok.size else len(LAMS) - 1
        sel = np.zeros(len(sc), bool); sel[order[: int(n_sel[li])]] = True; out[a] = sel
    return out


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
        sd = (float(yC[sel].mean() - yC.mean()) / float(yC.std())) if n and yC.std() > 0 else 0.0   # selection differential (candidate SD units)
        rows.append(dict(rule=rule, fdp=f, power=p, nsel=n, pa=pa, n_sup=int((yC > c).sum()), m_cand=len(C), seldiff=sd,
                         n_sup_pilot=int((y[PT] > c).sum()), ntp=int((yC[sel] > c).sum()) if n else 0))   # Amendment 12: pilot credit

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
    # Amendment 12 (R03-07): truncation with the pilot in training, list size = pilot prevalence x candidates
    kP = int(round(float((y[PT] > c).mean()) * len(C)))
    selPS = np.zeros(len(C), bool); selPS[np.argsort(-muP)[:kP]] = True
    for a in ALPHAS:
        add("TRUNC-PPS", selPS, muP); rows[-1]["alpha"] = a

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
    # Amendment 12 (R03-07): LGO-CS with the target pilot in every fold's training set (same folds, no calibration
    # pilots): isolates the effect of design matching from the effect of the extra target phenotypes.
    mu_ownP = np.zeros(len(N)); mu_teP = np.zeros((kf, len(C)))
    for f in range(kf):
        tr, ca = np.r_[N[foldN != f], PT], N[foldN == f]
        a_, b_ = fit_pred(K, y, tr, [ca, C]); mu_ownP[foldN == f] = a_; mu_teP[f] = b_
    for a in ALPHAS:
        sel, _ = cross_conformal_selection(y[N], mu_ownP, mu_teP, foldN, c, a)
        add("LGO-CS-P", sel, mu_teP.mean(0)); rows[-1]["alpha"] = a

    # Empirical-Bayes group-offset model from leave-group-out residuals of the historical groups:
    # residual of line i in group g = d_g + e_i, d_g ~ N(0, tau2), e_i ~ N(0, s2w).
    res = y[N] - mu_own
    gm = pd.Series(res).groupby(gN).agg(["mean", "var", "count"])
    gm = gm[gm["count"] >= 3]
    s2w = float(np.average(gm["var"], weights=gm["count"] - 1))
    tau2 = max(float(gm["mean"].var() - np.mean(s2w / gm["count"])), 1e-6)
    mu0 = muN[0]
    for a in ALPHAS:
        # EB-FDR: no pilot; group offset unknown (prior N(0, tau2))
        add("EB-FDR", bayes_fdr(mu0, np.full(len(C), s2w + tau2), c, a), mu0); rows[-1]["alpha"] = a
    # PPA: pilot-prevalence adaptive selection, calibrated across historical groups (pseudo-targets)
    for a, sel in ppa_select(y, grp, N, gN, mu_own, mu0, PT, C, c, m, rng).items():
        add("PPA", sel, mu0); rows[-1]["alpha"] = a
    # PB-FDR: pilot residuals (model on N, pilot not in training) update the offset; pilot variance shrunk to s2w
    rP = y[PT] - muN[1]
    prec = 1 / tau2 + m / s2w; vd = 1 / prec; d_hat = vd * (rP.sum() / s2w)
    nu0 = 10.0; s2T = (nu0 * s2w + (m - 1) * float(np.var(rP, ddof=1))) / (nu0 + m - 1)
    for a in ALPHAS:
        add("PB-FDR", bayes_fdr(mu0 + d_hat, np.full(len(C), s2T + vd), c, a), mu0); rows[-1]["alpha"] = a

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
    # PPA-PM: PPA list sizing with the pilot-matched (pilot in training) scores
    mo = np.concatenate(own["PM-LGO"]); calg_all = np.concatenate([grp[np.concatenate([np.setdiff1d(N[gN == g], pilot[g]) for g in elig if fog2[g] == f])] for f in range(kf2)])
    pis_e = {g: float((y[N][gN == g] > c).mean()) for g in elig}
    rr, ww = [], []
    for g in elig:
        mk = calg_all == g
        if mk.sum() > 3 and np.std(mo[mk]) > 0:
            rr.append(np.corrcoef(mo[mk], cy[mk])[0, 1]); ww.append(mk.sum())
    rho_pm = float(np.clip(np.average(rr, weights=ww), 0, 0.95)) if rr else 0.0
    pseudo = [(int((y[pilot[g]] > c).sum()), m, [pis_e[h] for h in elig if h != g], mo[calg_all == g], cy[calg_all == g] > c) for g in elig]
    if len(elig) >= 3:
        for a, sel in ppa_core(pseudo, (int((y[PT] > c).sum()), m, te["PM-LGO"].mean(0)), list(pis_e.values()), rho_pm).items():
            add("PPA-PM", sel, te["PM-LGO"].mean(0)); rows[-1]["alpha"] = a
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


def _job_keyed(j):
    return j, job(j)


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
    ck = Path(a.out + ".parts"); ck.mkdir(parents=True, exist_ok=True)  # per-job checkpoints (restart-safe)
    key = lambda j: "_".join(map(str, j)) + ".pkl"
    for j in jobs:
        if (ck / key(j)).exists():
            rows += pd.read_pickle(ck / key(j))
    todo = [j for j in jobs if not (ck / key(j)).exists()]
    print(f"{len(jobs) - len(todo)} jobs restored from checkpoints, {len(todo)} to run", flush=True)
    with Pool(a.workers) as p:
        for i, (j, r) in enumerate(p.imap_unordered(_job_keyed, todo)):
            pd.to_pickle(r, ck / key(j)); rows += r
            if True:
                print(f"{i + 1}/{len(jobs)} jobs, {time.time() - t0:.0f}s", flush=True)
    df = pd.DataFrame(rows); Path(a.out).parent.mkdir(parents=True, exist_ok=True); df.to_csv(a.out, index=False)
    print(f"wrote {a.out}: {len(df)} rows, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
