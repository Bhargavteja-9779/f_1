"""Selection from hierarchical (grouped) data with conformal e-values, and simultaneous FDP bounds.

Part 1 -- hierarchical conformal e-values (hCe)
    Lee, Y. and Ren, Z. (2025). Selection from Hierarchical Data with Conformal e-values. arXiv:2501.02514
    (v2, 23 Oct 2026). Implemented variant: **Algorithm 2** (Section 4.3), i.e. the deterministic
    hierarchical conformal e-values of eq. (16) with the group-specific thresholds T_j^+ and T_j^- of eq. (17),
    followed by the e-BH procedure (Wang & Ramdas 2022; Section 2.1 / Algorithm 2 Step 5). FDR (indeed
    cFDR, eq. (3)) control is Theorem 2. Optional boosting: the U-eBH variant (Appendix A.5, eq. (22),
    Corollary 1; stated in Section 4.3 to apply equally to the e-values (16)) divides every e-value by one
    independent U ~ Unif(0, 1). No pruning step exists in this method. The randomised *subsampling* conformal
    e-values (Algorithm 1, eq. (11)-(12)) are NOT implemented.

    Mapping to the breeding setting: calibration lines k,i belong to K labelled genetic groups; candidates
    belong to M >= 1 unlabelled test groups. Score (Appendix A.6): V = s(x) = c - mu_hat(x) (smaller = more
    promising); null H_{j,i}: y <= c ("not superior"). Calibration lines with y > c never enter the
    calibration counts, which is the same as the clipped score V = BIG*1{y > c} + c - mu_hat used in
    gscs.conformal.

    IMPORTANT (single new group): the threshold T_j of eq. (17) is computed from the *other* test groups
    l != j only. With M = 1 the sums over l != j are empty, so FDP_j(t) = 0 for all t, T_j^+ = T_j^- = +inf and
    every candidate receives the same e-value (K+1) / (1 + sum_k pi0_k), where pi0_k is the fraction of
    non-superior lines in calibration group k. e-BH then selects *all* candidates iff that value >= 1/alpha and
    none otherwise. This is still valid (Theorem 2) but carries no ranking information. Useful selection with
    this method needs the candidates to come from several (M >= 2) test groups at the same hierarchical level
    as the calibration groups.

Part 2 -- simultaneous (post hoc) FDP upper bound for a conformal selection list
    Gazin, U., Blanchard, G. and Roquain, E. (2024). Transductive conformal inference with adaptive scores.
    arXiv:2310.18108 (v2, AISTATS 2024). Implemented: the DKW-type envelope of Theorem 2.4 (eq. (8)-(10)) and
    the resulting FDP bound of Corollary 4.1, eq. (24), transferred to conformal *selection* (see
    `fdp_upper_bound`). Optional: the Monte-Carlo envelope of Remark 2.6 (lambda^{num-DKW}).
"""
from __future__ import annotations
import math
import numpy as np


# ----------------------------------------------------------------------------------------------------------------
# e-BH
# ----------------------------------------------------------------------------------------------------------------
def ebh(e, alpha):
    """e-BH (Wang & Ramdas 2022; Lee & Ren Algorithm 2 Steps 4-5): with e_(1) >= ... >= e_(n),
    l* = max{l : l e_(l) / n >= 1/alpha}; reject {e >= e_(l*)} (nothing if no such l). Boolean mask."""
    e = np.asarray(e, float); n = e.size
    if n == 0:
        return np.zeros(0, bool)
    es = np.sort(e)[::-1]
    ok = np.nonzero(np.arange(1, n + 1) * es / n >= 1.0 / alpha)[0]
    if ok.size == 0:
        return np.zeros(n, bool)
    return e >= es[ok.max()]


# ----------------------------------------------------------------------------------------------------------------
# hierarchical conformal e-values
# ----------------------------------------------------------------------------------------------------------------
def _prep(cal_scores, cal_y, cal_groups, test_scores, c, test_groups):
    mu_c = np.asarray(cal_scores, float); y_c = np.asarray(cal_y, float); g_c = np.asarray(cal_groups)
    mu_t = np.asarray(test_scores, float)
    if not (mu_c.shape == y_c.shape == g_c.shape):
        raise ValueError("cal_scores, cal_y and cal_groups must have the same length")
    g_t = np.zeros(mu_t.size, int) if test_groups is None else np.asarray(test_groups)
    if g_t.shape != mu_t.shape:
        raise ValueError("test_groups must have the same length as test_scores")
    _, inv, cnt = np.unique(g_c, return_inverse=True, return_counts=True)
    K = cnt.size
    null = y_c <= c                                   # H: y <= c (not superior)
    V_c = c - mu_c                                    # s(x) = c - mu_hat(x)   (Lee & Ren, Appendix A.6)
    w = (1.0 / cnt[inv]) * null                       # weight 1/N_k on null calibration units, 0 otherwise
    V_t = c - mu_t
    return V_c, w, K, V_t, g_t


def _sup_threshold(Vc_sorted, cw, V_other, S, K, alpha_tilde, plus):
    """T_j^{+/-} of Lee & Ren eq. (17): sup{t in R : FDP_j(t) <= alpha_tilde} with
    FDP_j(t) = [sum_k N_k^{-1} sum_i 1{V_ki < t, Y_ki <= C_ki} + 1{plus}] / [1 v #{l != j, i : V_{K+l,i} < t}]
               * (sum_{l != j} N_{K+l}) / (K + 1).
    FDP_j is piecewise constant and left-continuous in t (strict '<'), constant on (v_a, v_{a+1}] between
    consecutive pooled score values, so the sup is attained at a pooled score value, or is +inf if the value
    on (v_max, inf) qualifies, or -inf if the set is empty."""
    if S == 0:                                        # no other test groups: FDP_j == 0, T = +inf
        return np.inf
    Vo = np.sort(V_other)
    cand = np.concatenate([np.unique(np.concatenate([Vc_sorted, Vo])), [np.inf]])
    A = cw[np.searchsorted(Vc_sorted, cand, side="left")]           # weighted null cal count with V < t
    D = np.searchsorted(Vo, cand, side="left")                       # other test units with V < t
    fdp = (A + float(plus)) / np.maximum(1, D) * S / (K + 1.0)
    ok = np.nonzero(fdp <= alpha_tilde)[0]
    return cand[ok.max()] if ok.size else -np.inf


def hce_evalues(cal_scores, cal_y, cal_groups, test_scores, c, alpha_tilde, test_groups=None):
    """Hierarchical conformal e-values, Lee & Ren (2025) eq. (16)-(17) (Algorithm 2, Steps 1-3).

    e_{j,i} = 1{V_{K+j,i} < T_j^+} * (K + 1) / (sum_k N_k^{-1} sum_{i'} 1{V_{k,i'} < T_j^-, Y_{k,i'} <= c} + 1).

    Parameters
    ----------
    cal_scores : (n,) predictions mu_hat on labelled calibration lines (score model fitted without them).
    cal_y      : (n,) phenotypes of calibration lines.
    cal_groups : (n,) group label of each calibration line (K = number of distinct labels; group sizes N_k).
    test_scores: (m,) predictions mu_hat on candidates.
    c          : selection threshold; a line is superior iff y > c; null H_{j,i}: y <= c.
    alpha_tilde: threshold level of eq. (17) (any value in (0,1) is valid; paper uses 0.9*alpha, Remark 2).
    test_groups: (m,) test-group label of each candidate (M distinct labels); None -> one test group (M = 1,
                 degenerate: see module docstring).
    Returns (m,) array of e-values (conditional e-values for H_{j,i}, Theorem 2).
    """
    V_c, w, K, V_t, g_t = _prep(cal_scores, cal_y, cal_groups, test_scores, c, test_groups)
    e = np.zeros(V_t.size)
    if V_t.size == 0:
        return e
    if K == 0:
        raise ValueError("need at least one calibration group")
    o = np.argsort(V_c); Vc_s = V_c[o]; cw = np.concatenate([[0.0], np.cumsum(w[o])])
    for gj in np.unique(g_t):
        inj = g_t == gj
        V_other = V_t[~inj]; S = V_other.size
        Tp = _sup_threshold(Vc_s, cw, V_other, S, K, alpha_tilde, plus=True)
        Tm = _sup_threshold(Vc_s, cw, V_other, S, K, alpha_tilde, plus=False)
        denom = cw[np.searchsorted(Vc_s, Tm, side="left")] + 1.0
        e[inj] = (V_t[inj] < Tp) * (K + 1.0) / denom
    return e


def hce_select(cal_scores, cal_y, cal_groups, test_scores, c, alpha, rng=None, test_groups=None,
               alpha_tilde=None, boost=False, return_evalues=False):
    """Selection from hierarchical data with hierarchical conformal e-values + e-BH
    (Lee & Ren 2025, Algorithm 2; FDR/cFDR <= alpha by Theorem 2).

    alpha_tilde: threshold level in eq. (17); default 0.9*alpha (Remark 2; value used in Section 6).
    boost      : if True, U-eBH (Appendix A.5, eq. (22), Corollary 1): e-BH applied to e/U with a single
                 U ~ Unif(0,1) drawn from `rng` (required). Default False = deterministic Algorithm 2, in which
                 case `rng` is unused (kept for interface compatibility).
    Other arguments as in `hce_evalues`. Returns boolean selection mask over candidates
    (and the e-values if return_evalues).
    """
    if alpha_tilde is None:
        alpha_tilde = 0.9 * alpha
    e = hce_evalues(cal_scores, cal_y, cal_groups, test_scores, c, alpha_tilde, test_groups)
    eb = e
    if boost:
        if rng is None:
            raise ValueError("boost=True needs rng")
        eb = e / rng.uniform()
    sel = ebh(eb, alpha)
    return (sel, e) if return_evalues else sel


def hcp_pvalues(cal_scores, cal_y, cal_groups, test_scores, c):
    """Hierarchical conformal p-values, Lee & Ren eq. (14):
    p_{j,i} = (sum_k N_k^{-1} sum_{i'} 1{V_{k,i'} <= V_{K+j,i}, Y_{k,i'} <= c} + 1) / (K + 1).
    Marginally valid (Proposition 2), but p-BH on them is NOT guaranteed to control FDR (Appendix C).
    Provided only as a heuristic reference/baseline."""
    V_c, w, K, V_t, _ = _prep(cal_scores, cal_y, cal_groups, test_scores, c, None)
    o = np.argsort(V_c); Vc_s = V_c[o]; cw = np.concatenate([[0.0], np.cumsum(w[o])])
    return (cw[np.searchsorted(Vc_s, V_t, side="right")] + 1.0) / (K + 1.0)


# ----------------------------------------------------------------------------------------------------------------
# Simultaneous FDP upper bound (Gazin, Blanchard & Roquain 2024)
# ----------------------------------------------------------------------------------------------------------------
def dkw_lambda(delta, n, m, iters=100):
    """lambda^{DKW}_{delta,n,m} = Psi^{(r)}(1) of Gazin et al. Theorem 2.4, eq. (10), with
    Psi(x) = 1 ^ sqrt( [log(1/delta) + log(1 + sqrt(2 pi) * 2 tau x / sqrt(n+m))] / (2 tau) ),
    tau = n m / (n + m). Any iterate r >= 1 satisfies B^{DKW}(lambda, n, m) <= delta (eq. (8)); we iterate to
    (near) the fixed point, which is the smallest such lambda."""
    if n < 1 or m < 1:
        return 1.0
    tau = n * m / (n + m); s = math.sqrt(n + m); x = 1.0
    for _ in range(iters):
        xn = min(1.0, math.sqrt((math.log(1 / delta) + math.log(1 + math.sqrt(2 * math.pi) * 2 * tau * x / s))
                                / (2 * tau)))
        if abs(xn - x) < 1e-12:
            x = xn; break
        x = xn
    return x


def dkw_bound_prob(lam, n, m):
    """B^{DKW}(lambda, n, m) of Gazin et al. eq. (8)."""
    if lam >= 1:
        return 0.0
    tau = n * m / (n + m)
    return (1 + 2 * math.sqrt(2 * math.pi) * lam * tau / math.sqrt(n + m)) * math.exp(-2 * tau * lam ** 2)


def mc_lambda(delta, n, m, rng, B=4000):
    """lambda^{num-DKW}(delta, n, m) of Gazin et al. Remark 2.6: (1-delta)-quantile (upper, conservative) of
    sup_l {F_m(l/(n+1)) - l/(n+1)} under P_{n,m} (eq. (5)-(6)), sampled exactly: U ~ Unif^n, then m i.i.d.
    draws from P^U, i.e. q = (1 + #{U_i < W})/(n+1), W ~ Unif. Monte-Carlo error not accounted for."""
    sups = np.empty(B); grid = np.arange(1, n + 2) / (n + 1)
    for b in range(B):
        U = np.sort(rng.uniform(size=n)); W = rng.uniform(size=m)
        lab = np.searchsorted(U, W)                                   # 0..n  -> p = (lab+1)/(n+1)
        F = np.cumsum(np.bincount(lab, minlength=n + 1)) / m
        sups[b] = np.max(F - grid)
    k = int(math.ceil((1 - delta) * (B + 1))) - 1
    return float(np.sort(sups)[min(k, B - 1)]) if k < B else 1.0


def conformal_pvalues_upper(cal_y, cal_scores, test_scores, c):
    """Conservative (tie-safe) split-conformal p-values for selection (Jin & Candès 2023, clipped score):
    p_j = (1 + #{i : y_i <= c, c - mu_i <= c - mu_j}) / (n + 1). Equal to the usual p-values when there are
    no ties."""
    Vc = np.where(np.asarray(cal_y) > np.asarray(c), np.inf, c - np.asarray(cal_scores, float))
    Vs = np.sort(Vc); n = Vs.size
    return (1.0 + np.searchsorted(Vs, c - np.asarray(test_scores, float), side="right")) / (n + 1.0)


def fdp_upper_bound(cal_y, cal_scores, test_scores, c, selected_mask, delta, method="dkw", rng=None, lam=None):
    """Simultaneous (1 - delta) upper confidence bound on the FDP of ANY selected list of candidates.

    Theory (Gazin, Blanchard & Roquain 2024, arXiv:2310.18108): under exchangeability of the n calibration
    and m test scores without ties, the conformal p-value vector has the universal law P_{n,m}
    (Proposition 2.2), and Theorem 2.4 gives, with probability >= 1 - delta,
        sup_t [F_m(t) - I_n(t)] <= lambda,   I_n(t) = floor((n+1)t)/(n+1),   lambda = lambda^{DKW}_{delta,n,m}
    (eq. (8)-(10)); this yields Corollary 4.1 eq. (24): FDP(R(t)) <= (m I_n(t) + m lambda) / (1 v |R(t)|)
    simultaneously for all thresholds t.
    Transfer to conformal selection (H_j: y_j <= c): apply Proposition 2.2 to the *oracle* clipped scores
    V*_j = BIG*1{y_j > c} + c - mu_j of all m candidates (Jin & Candès 2023), which are exchangeable with the
    calibration scores; for a null candidate p*_j = p_j. Hence #{null j : p_j <= t} <= m F*_m(t) and the same
    bound holds simultaneously over t. For an arbitrary list R (from any rule, possibly data-dependent),
    R is contained in R(t_R) with t_R = max_{j in R} p_j, so
        FDP(R) <= min{1, m (I_n(t_R) + lambda) / |R|}      for all R simultaneously, w.p. >= 1 - delta.
    Ties are handled conservatively by using p-values that count calibration ties (`conformal_pvalues_upper`).
    This uses all m candidates in the envelope (no m0 estimation, eq. (25)-(26), which does not transfer
    directly because calibration lines include non-nulls).

    Parameters: cal_y, cal_scores (mu_hat) of calibration lines; test_scores (mu_hat) of candidates; c;
    selected_mask: boolean mask over candidates; delta in (0,1);
    method: "dkw" (closed form, eq. (10)) or "mc" (Remark 2.6, needs rng).
    lam: optional precomputed envelope width for these (delta, n, m) (overrides `method`; e.g. reuse one
         `mc_lambda` across replicates with identical n, m).
    Returns float in [0, 1] (0 for an empty list).
    """
    sel = np.asarray(selected_mask, bool); m = sel.size; n = int(np.size(cal_y))
    if sel.sum() == 0:
        return 0.0
    if n == 0:
        return 1.0
    p = conformal_pvalues_upper(cal_y, cal_scores, test_scores, c)
    tR = p[sel].max()
    if lam is not None:
        pass
    elif method == "dkw":
        lam = dkw_lambda(delta, n, m)
    elif method == "mc":
        if rng is None:
            raise ValueError("method='mc' needs rng")
        lam = mc_lambda(delta, n, m, rng)
    else:
        raise ValueError(method)
    In = math.floor((n + 1) * tR + 1e-9) / (n + 1)
    return float(min(1.0, m * (In + lam) / sel.sum()))
