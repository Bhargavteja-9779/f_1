"""Conformal selection with false-discovery-rate control.

References
- Jin, Y. and Candès, E. J. (2023). Selection by prediction with conformal p-values. JMLR 24(244).
- Jin, Y. and Candès, E. J. Model-free selective inference under covariate shift via weighted
  conformal p-values (arXiv:2307.09291).

Notation: calibration lines i=1..n with labels y_i and predictions mu_i; candidate (test) lines
j=1..m with predictions muhat_j. Goal: select R ⊆ {1..m} such that E[#{j in R: y_j <= c} / max(|R|,1)] <= alpha.
Clipped non-conformity score: V(x, y) = M * 1{y > c} + c - mu(x); candidate score Vhat_j = c - muhat_j.
"""
from __future__ import annotations
import numpy as np

BIG = 1e12


def bh(pvals: np.ndarray, alpha: float) -> np.ndarray:
    """Benjamini–Hochberg step-up. Returns boolean selection mask."""
    p = np.asarray(pvals, float); m = p.size
    if m == 0:
        return np.zeros(0, bool)
    order = np.argsort(p, kind="mergesort")
    thresh = alpha * np.arange(1, m + 1) / m
    ok = p[order] <= thresh
    if not ok.any():
        return np.zeros(m, bool)
    k = np.max(np.nonzero(ok)[0])
    sel = np.zeros(m, bool); sel[order[: k + 1]] = True
    return sel


def _scores(y_cal, mu_cal, c):
    return BIG * (np.asarray(y_cal) > c) + c - np.asarray(mu_cal)


def conformal_pvalues(y_cal, mu_cal, mu_test, c, rng=None):
    """Unweighted conformal p-values (Jin & Candès 2023, eq. with random tie-breaking if rng given)."""
    V = np.sort(_scores(y_cal, mu_cal, c)); n = V.size
    Vh = c - np.asarray(mu_test)
    less = np.searchsorted(V, Vh, side="left")
    if rng is None:
        return (less + 1.0) / (n + 1.0)
    eq = np.searchsorted(V, Vh, side="right") - less
    U = rng.uniform(size=Vh.size)
    return (less + U * (1.0 + eq)) / (n + 1.0)


def conformal_selection(y_cal, mu_cal, mu_test, c, alpha, rng=None):
    p = conformal_pvalues(y_cal, mu_cal, mu_test, c, rng)
    return bh(p, alpha), p


def weighted_pvalues(y_cal, mu_cal, w_cal, mu_test, w_test, c):
    """Weighted conformal p-values: p_j = (sum_i w_i 1{V_i < Vhat_j} + w_j) / (sum_i w_i + w_j)."""
    V = _scores(y_cal, mu_cal, c); w_cal = np.asarray(w_cal, float)
    order = np.argsort(V); Vs = V[order]; cw = np.concatenate([[0.0], np.cumsum(w_cal[order])])
    Vh = c - np.asarray(mu_test); w_test = np.asarray(w_test, float)
    num = cw[np.searchsorted(Vs, Vh, side="left")] + w_test
    return num / (cw[-1] + w_test)


def weighted_bh(y_cal, mu_cal, w_cal, mu_test, w_test, c, alpha):
    """Plain BH applied to weighted conformal p-values (no pruning)."""
    p = weighted_pvalues(y_cal, mu_cal, w_cal, mu_test, w_test, c)
    return bh(p, alpha), p


def weighted_conformal_selection(y_cal, mu_cal, w_cal, mu_test, w_test, c, alpha):
    """Weighted conformal selection with deterministic pruning (Jin & Candès, arXiv:2307.09291, Alg. 1).

    Step 1: for each j, auxiliary p-values p_l^(j) = (sum_i w_i 1{V_i < Vhat_l} + w_j 1{Vhat_j < Vhat_l})
            / (sum_i w_i + w_j), l != j, and p_j^(j) = 0 (paper eq. 6); R_j = BH rejection set at level alpha
            (so j is always in R_j).
    Step 2: first-stage set R1 = {j : p_j <= alpha |R_j| / m}.
    Step 3 (deterministic pruning): r* = max{r : #{j in R1 : |R_j| <= r} >= r}; select {j in R1 : |R_j| <= r*}.
    """
    V = _scores(y_cal, mu_cal, c); w_cal = np.asarray(w_cal, float)
    order = np.argsort(V); Vs = V[order]; cw = np.concatenate([[0.0], np.cumsum(w_cal[order])])
    Vh = c - np.asarray(mu_test); w_test = np.asarray(w_test, float); m = Vh.size
    base = cw[np.searchsorted(Vs, Vh, side="left")]          # sum_i w_i 1{V_i < Vhat_l}
    W = cw[-1]
    p = (base + w_test) / (W + w_test)
    Rsize = np.zeros(m, int)
    for j in range(m):
        pl = (base + w_test[j] * (Vh[j] < Vh)) / (W + w_test[j])
        pl[j] = 0.0
        Rsize[j] = bh(pl, alpha).sum()
    R1 = p <= alpha * Rsize / m
    cand = Rsize[R1]
    rstar = 0
    for r in range(1, m + 1):
        if (cand <= r).sum() >= r:
            rstar = r
    sel = R1 & (Rsize <= rstar)
    return sel, p


def conformal_pvalues_score(y_cal, s_cal, s_test, c):
    """Conformal p-values for a general calibration-independent score s(x) (lower = more promising):
    V_i = BIG*1{y_i > c} + s(x_i), Vhat_j = s(x_j). Validity of conformal selection holds for any s that is
    fitted without the calibration/test labels (Jin & Candès 2023, monotone clipped score)."""
    V = np.sort(BIG * (np.asarray(y_cal) > c) + np.asarray(s_cal)); n = V.size
    less = np.searchsorted(V, np.asarray(s_test), side="left")
    return (less + 1.0) / (n + 1.0)


def conformal_selection_score(y_cal, s_cal, s_test, c, alpha):
    p = conformal_pvalues_score(y_cal, s_cal, s_test, c)
    return bh(p, alpha), p


def cross_conformal_selection(y_cal, mu_cal_own, mu_test_by_fold, fold_of_cal, c, alpha):
    """Cross-conformal (CV+-style) selection.
    y_cal: labels of all calibration lines; mu_cal_own[i] = prediction of line i from the model that did not see
    its fold; mu_test_by_fold[k, j] = prediction of candidate j from model k; fold_of_cal[i] = k(i).
    p_j = (1 + #{i : y_i <= c and mu_{k(i)}(x_i) > mu_{k(i)}(x_j)}) / (n + 1); BH at alpha."""
    y_cal = np.asarray(y_cal); null = y_cal <= c; n = y_cal.size
    m = mu_test_by_fold.shape[1]; cnt = np.zeros(m)
    for k in np.unique(fold_of_cal):
        sel = null & (fold_of_cal == k)
        if not sel.any():
            continue
        v = np.sort(np.asarray(mu_cal_own)[sel])
        cnt += sel.sum() - np.searchsorted(v, mu_test_by_fold[k], side="right")   # #{mu_i > mu_k(x_j)}
    p = (1.0 + cnt) / (n + 1.0)
    return bh(p, alpha), p
