"""Replicate engine for the pre-registered experiments E1–E5 (experiments/PREREGISTRATION.md)."""
from __future__ import annotations
import time
import numpy as np
import pandas as pd
from . import selection as S
from .models import GBLUPK, GBLUPKF, RKHS, LGBM
from .shift import scalar_density_ratio_weights

ALPHAS = (0.05, 0.1, 0.2, 0.3)
QS = (0.1, 0.2, 0.3)
DS_ORDER = ("wheatG", "rice", "pine", "barley", "bean", "lentil", "maize", "soybean", "pig", "oyster")


def seed_for(e, ds, t_idx, r):
    return 10 ** 6 * e + 10 ** 4 * DS_ORDER.index(ds) + 100 * t_idx + r


def metrics(sel, y, c, ycand):
    sup = y > c; ns = int(sel.sum())
    fdp = float((sel & ~sup).sum() / max(ns, 1))
    power = float((sel & sup).sum() / sup.sum()) if sup.any() else np.nan
    sd = ycand.std() if ycand.std() > 0 else 1.0
    sdiff = float((y[sel].mean() - ycand.mean()) / sd) if ns else 0.0
    return fdp, power, ns, sdiff


def relatedness(K, cand, train, top=5):
    k = min(top, len(train))
    return np.sort(K[np.ix_(cand, train)], axis=1)[:, -k:].mean(1)


def split_atoms(atoms, idx, fracs, rng):
    """Random split of lines `idx` into len(fracs) parts, keeping near-duplicate atoms together."""
    at = atoms[idx]; ua = rng.permutation(np.unique(at))
    cum = np.cumsum(fracs) / np.sum(fracs); parts = [[] for _ in fracs]
    sizes = {a: (at == a).sum() for a in ua}; n = len(idx); acc = 0
    for a in ua:
        p = int(np.searchsorted(cum, (acc + 0.5 * sizes[a]) / n, side="right")); p = min(p, len(fracs) - 1)
        parts[p].append(a); acc += sizes[a]
    return [idx[np.isin(at, ps)] for ps in parts]


def score_models(name, K, X, tr, others, y):
    """Fit score model on training lines; return dict of predictions (and GBLUP variances) for each index array."""
    if name == "GBLUP":
        m = GBLUPK().fit(K[np.ix_(tr, tr)], y[tr])
        out = {}
        for key, ix in others.items():
            mu, vg, vy = m.predict(K[np.ix_(ix, tr)], np.diag(K)[ix]); out[key] = (mu, np.sqrt(vy))
        return out, {"h2_hat": m.s2g / (m.s2g + m.s2e)}
    if name == "GBLUP-PC":                                   # Amendment 5: X holds the PC covariates
        m = GBLUPKF().fit(K[np.ix_(tr, tr)], y[tr], X[tr])
        out = {}
        for key, ix in others.items():
            mu, vg, vy = m.predict(K[np.ix_(ix, tr)], X[ix], np.diag(K)[ix]); out[key] = (mu, np.sqrt(vy))
        return out, {"h2_hat": m.s2g / (m.s2g + m.s2e)}
    M = {"RKHS": RKHS, "LightGBM": LGBM}[name]().fit(X[tr], y[tr])
    return {key: (M.predict(X[ix]), None) for key, ix in others.items()}, {}


def apply_rules(y_te, preds, y_cal, cal_pred, c, alpha, q, extra):
    """All pre-registered rules for one (alpha, q). preds/cal_pred = (mu, sd or None)."""
    mu_te, sd_te = preds; mu_ca, sd_ca = cal_pred
    R = {"truncation": S.truncation(mu_te, q), "plugin": S.plugin(mu_te, c),
         "RM-CS": S.cs(y_cal, mu_ca, mu_te, c, alpha)}
    if sd_te is not None:
        R["interval"] = S.interval_rule(mu_te, sd_te ** 2, c, alpha)
        R["bayesFDR"] = S.bayes_fdr(mu_te, sd_te ** 2, c, alpha)
        R["CS-z"] = S.cs_z(y_cal, mu_ca, sd_ca, mu_te, sd_te, c, alpha)
    for k, v in extra.items():
        kind, arg = v
        if kind == "cs":
            yc, (mc, _) = arg; R[k] = S.cs(yc, mc, mu_te, c, alpha)
        elif kind in ("wcs", "wbh"):
            wc, wt = arg
            R[k] = (S.wcs if kind == "wcs" else S.wbh)(y_cal, mu_ca, mu_te, c, alpha, wc, wt)
    return R


def run_replicate(b, y, tr, ca, te, model="GBLUP", X=None, shared_ca=None, weights=True, alphas=ALPHAS, qs=QS,
                  tag=None, y_eval=None, c_from=None):
    """One replicate: fit on tr, calibrate on ca, select among te. Returns list of metric rows.
    y_eval: values defining truth on candidates (default y; genetic values in E5). c_from: values for threshold."""
    t0 = time.time(); K = b["K"]
    idx = {"ca": ca, "te": te}
    if shared_ca is not None:
        idx["sh"] = shared_ca
    P, info = score_models(model, K, X, tr, idx, y)
    rows = []
    ye = y if y_eval is None else y_eval
    pte = np.asarray(P["te"][0] if isinstance(P["te"], tuple) else P["te"], dtype=float)
    pa = float(np.corrcoef(pte, ye[te])[0, 1]) if len(te) > 2 and np.std(ye[te]) > 0 and np.std(pte) > 0 else np.nan
    pa_s = float(pd.Series(pte).corr(pd.Series(ye[te]), method="spearman")) if not np.isnan(pa) else np.nan
    cf = y[tr] if c_from is None else c_from          # values defining the evaluation threshold
    extra = {}
    if shared_ca is not None:
        extra["CS-shared"] = ("cs", (y[shared_ca], P["sh"]))
    if weights and model == "GBLUP":
        rc, rt = relatedness(K, ca, tr), relatedness(K, te, tr)
        wc, wt = scalar_density_ratio_weights(rc, rt)
        extra["WCS-r"] = ("wcs", (wc, wt)); extra["WBH-r"] = ("wbh", (wc, wt))
    for q in qs:
        c = float(np.quantile(y[tr], 1 - q))             # selection threshold (phenotype scale)
        ce = float(np.quantile(cf, 1 - q))               # evaluation threshold (equals c unless E5)
        for a in alphas:
            R = apply_rules(ye[te], P["te"], y[ca], P["ca"], c, a, q, extra)
            for rule, sel in R.items():
                f, p, n, sdiff = metrics(sel, ye[te], ce, ye[te])
                rows.append(dict(rule=rule, alpha=a, q=q, fdp=f, power=p, nsel=n, seldiff=sdiff,
                                 n_sup=int((ye[te] > ce).sum()), m=len(te), n_cal=len(ca), n_tr=len(tr), model=model, pa=pa, pa_s=pa_s, **(tag or {})))
    for r in rows:
        r["sec"] = time.time() - t0; r.update(info)
    return rows


def e1_split(b, ok, rng, frac_cal=0.25, locked_mask=None):
    """E1 random split. Release (locked_mask given): train/cal from unlocked lines (2/3, 1/3), candidates = locked."""
    idx = np.nonzero(ok)[0]
    if locked_mask is not None:
        dev = idx[~locked_mask[idx]]; te = idx[locked_mask[idx]]
        tr, ca = split_atoms(b["atoms"], dev, [2, 1], rng)
        return tr, ca, te
    ftr = 0.5 if frac_cal == 0.25 else 0.35
    return split_atoms(b["atoms"], idx, [ftr, frac_cal, 1 - ftr - frac_cal], rng)


def e2_split(grp, ok, rng, kind, locked_mask=None, min_size=20, n_fam=4):
    """E2 new-group split. Returns tr, ca_rm, ca_shared, te, target label or None if infeasible."""
    idx = np.nonzero(ok)[0]; G = np.unique(grp[idx])
    if kind == "family":
        tg = list(rng.choice(G, n_fam, replace=False))
    else:
        elig = [g for g in G if (grp[idx] == g).sum() >= min_size]
        if not elig:
            return None
        tg = [rng.choice(elig)]
    te = idx[np.isin(grp[idx], tg)]
    others = rng.permutation([g for g in G if g not in tg]); ntr = int(round(0.7 * len(others)))
    trg, cag = others[:ntr], others[ntr:]
    pool_tr = idx[np.isin(grp[idx], trg)]; ca = idx[np.isin(grp[idx], cag)]
    if locked_mask is not None:
        te = te[locked_mask[te]]; pool_tr = pool_tr[~locked_mask[pool_tr]]; ca = ca[~locked_mask[ca]]
    pool_tr = rng.permutation(pool_tr); nsh = len(ca)
    if len(ca) < 15 or len(pool_tr) - nsh < 30 or len(te) < 5:
        return None
    return pool_tr[nsh:], ca, pool_tr[:nsh], te, "|".join(map(str, tg))


def simulate_genetic(X, rng, h2, arch, nqtl=100):
    Z = X - X.mean(0)
    if arch == "qtl":
        loci = rng.choice(X.shape[1], nqtl, replace=False); g = Z[:, loci] @ rng.normal(size=nqtl)
    else:
        g = Z @ rng.normal(size=X.shape[1])
    g = (g - g.mean()) / g.std()
    y = g + rng.normal(scale=np.sqrt((1 - h2) / h2), size=len(g))
    return g, y


def lgo_rows(b, y, N, te, grp, rng, c_by_q, alphas=ALPHAS, K=10, tag=None, y_eval=None, ce_by_q=None, model="GBLUP", X=None):
    """LGO-CS (Amendment 1): leave-group-out cross-conformal selection using all non-target lines N.
    grp=None -> folds over near-duplicate atoms (random).
    model != GBLUP (Amendment 2, E4 only): hyperparameters are tuned once by the model's inner CV on all of N
    (never on candidates) and the K fold models are refitted with those fixed hyperparameters."""
    from .conformal import cross_conformal_selection
    if model not in ("GBLUP", "GBLUP-PC"):
        from .models import MODELS, fixed_like
        tuned = MODELS[model]().fit(X[N], y[N])
    Kmat = b["K"]; units = grp[N] if grp is not None else b["atoms"][N]
    ug = rng.permutation(np.unique(units)); k = min(K, len(ug))
    fold_of_group = {g: i % k for i, g in enumerate(ug)}
    fold = np.array([fold_of_group[u] for u in units])
    mu_own = np.zeros(len(N)); mu_te = np.zeros((k, len(te)))
    for f in range(k):
        tr = N[fold != f]; ca = N[fold == f]
        if model == "GBLUP":
            m = GBLUPK().fit(Kmat[np.ix_(tr, tr)], y[tr])
            mu_own[fold == f] = m.predict(Kmat[np.ix_(ca, tr)]); mu_te[f] = m.predict(Kmat[np.ix_(te, tr)])
        elif model == "GBLUP-PC":
            m = GBLUPKF().fit(Kmat[np.ix_(tr, tr)], y[tr], X[tr])
            mu_own[fold == f] = m.predict(Kmat[np.ix_(ca, tr)], X[ca]); mu_te[f] = m.predict(Kmat[np.ix_(te, tr)], X[te])
        else:
            m = fixed_like(tuned).fit(X[tr], y[tr])
            mu_own[fold == f] = m.predict(X[ca]); mu_te[f] = m.predict(X[te])
    ye = y if y_eval is None else y_eval; rows = []
    for q, c in c_by_q.items():
        ce = c if ce_by_q is None else ce_by_q[q]
        for a in alphas:
            sel, _ = cross_conformal_selection(y[N], mu_own, mu_te, fold, c, a)
            f_, p_, n_, sd_ = metrics(sel, ye[te], ce, ye[te])
            rows.append(dict(rule="LGO-CS", alpha=a, q=q, fdp=f_, power=p_, nsel=n_, seldiff=sd_, n_sup=int((ye[te] > ce).sum()),
                             m=len(te), n_cal=len(N), n_tr=int(np.mean([np.sum(fold != f) for f in range(k)])), model=model, **(tag or {})))
    return rows
