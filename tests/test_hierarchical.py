"""Tests for gscs.hierarchical: Lee & Ren (2025) hierarchical conformal e-values (Algorithm 2) + e-BH."""
import numpy as np, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs.conformal import conformal_selection
from gscs.hierarchical import ebh, hce_evalues, hce_select, hcp_pvalues


def _fdp(sel, y, c):
    return (sel & (y <= c)).sum() / max(sel.sum(), 1)


def test_ebh_basic():
    assert ebh(np.array([]), 0.1).size == 0
    # n=4, alpha=0.5: need l*e_(l)/4 >= 2  ->  e=(10, 9, 0, 0): l=2 gives 9*2/4 = 4.5 >= 2
    assert ebh(np.array([10.0, 0.0, 9.0, 0.0]), 0.5).tolist() == [True, False, True, False]
    assert not ebh(np.array([1.0, 1.0, 1.0]), 0.1).any()


def _sim_groups(rng, K, M, sb, n_test_group=20, lam=4):
    N = np.r_[2 + rng.poisson(lam, size=K), np.full(M, n_test_group)]
    G = K + M
    b = rng.normal(scale=sb, size=G); g = np.repeat(np.arange(G), N)
    x = rng.normal(size=g.size)
    y = b[g] + 2 * x + rng.normal(size=g.size)            # group random effect b_g
    mu = 2 * x + 0.8 * b[g]                                 # predictor partially sees the group effect
    cal = g < K
    return g[cal], y[cal], mu[cal], g[~cal], y[~cal], mu[~cal]


def test_hce_fdr_exchangeable_groups():
    """Gaussian scores, many groups, i.i.d. groups (hierarchical exchangeability): FDR <= alpha (+ MC tol).
    Deterministic Algorithm 2 (default alpha_tilde = 0.9 alpha), a smaller alpha_tilde and U-eBH boosting."""
    rng = np.random.default_rng(11); alpha, c, reps = 0.2, 1.0, 300
    f = {"det": [], "det_at": [], "boost": []}; nsel = 0
    for _ in range(reps):
        gc, yc, mc, gt, yt, mt = _sim_groups(rng, K=60, M=8, sb=0.7)
        f["det"].append(_fdp(hce_select(mc, yc, gc, mt, c, alpha, test_groups=gt), yt, c))
        s = hce_select(mc, yc, gc, mt, c, alpha, test_groups=gt, alpha_tilde=0.5 * alpha)
        f["det_at"].append(_fdp(s, yt, c)); nsel += s.sum()
        f["boost"].append(_fdp(hce_select(mc, yc, gc, mt, c, alpha, rng=rng, test_groups=gt, boost=True), yt, c))
    for k, v in f.items():
        assert np.mean(v) <= alpha + 0.03, (k, np.mean(v))
    assert nsel > 0                                         # the rule is not vacuous in this setting


def _paired_groups(rng, G):
    """Hierarchical data with within-group dependence (groups of 2; Lee & Ren Appendix-C-type construction,
    tuned for alpha = 0.2, c = 0.9, y = mu = x). Each unit is marginally Unif(0,1), groups i.i.d., units
    exchangeable within groups. Null units with small p-values are paired with non-selected nulls; null units
    with moderate p-values are paired with clear non-nulls, which makes BH on pooled p-values anti-conservative."""
    x1 = rng.uniform(size=G); x2 = np.empty(G)
    A = (x1 >= 0.8) & (x1 <= 0.9); D = x1 < 0.1; B = (x1 >= 0.7) & (x1 < 0.8); C = x1 > 0.9
    R = ~(A | D | B | C)
    x2[A] = x1[A] - 0.8; x2[D] = x1[D] + 0.8; x2[B] = x1[B] + 0.2; x2[C] = x1[C] - 0.2; x2[R] = 0.8 - x1[R]
    sw = rng.uniform(size=G) < 0.5
    return np.where(sw[:, None], np.stack([x2, x1], 1), np.stack([x1, x2], 1))


def test_pooled_cs_anticonservative_but_hce_valid():
    rng = np.random.default_rng(5); alpha, c, K, reps = 0.2, 0.9, 200, 1500
    pooled, hce1, hce_b, hce5 = [], [], [], []
    for _ in range(reps):
        X = _paired_groups(rng, K + 5)
        xc = X[:K].ravel(); gc = np.repeat(np.arange(K), 2)
        xt1 = X[K]                                          # one new test group (M = 1)
        pooled.append(_fdp(conformal_selection(xc, xc, xt1, c, alpha)[0], xt1, c))
        hce1.append(_fdp(hce_select(xc, xc, gc, xt1, c, alpha), xt1, c))
        hce_b.append(_fdp(hce_select(xc, xc, gc, xt1, c, alpha, rng=rng, boost=True), xt1, c))
        xt5 = X[K:].ravel(); gt5 = np.repeat(np.arange(5), 2)
        hce5.append(_fdp(hce_select(xc, xc, gc, xt5, c, alpha, test_groups=gt5), xt5, c))
    se = np.std(pooled) / np.sqrt(reps)
    assert np.mean(pooled) > alpha + 3 * se, np.mean(pooled)        # ~0.30 at alpha = 0.2
    for v in (hce1, hce_b, hce5):
        assert np.mean(v) <= alpha + 0.03, np.mean(v)


def test_single_test_group_is_all_or_nothing():
    """M = 1: T_j = +inf (empty sums over l != j in eq. (17)), e = (K+1)/(1 + sum_k pi0_k) for all candidates."""
    rng = np.random.default_rng(0)
    gc, yc, mc, gt, yt, mt = _sim_groups(rng, K=30, M=1, sb=0.5)
    e = hce_evalues(mc, yc, gc, mt, 1.0, 0.18)
    pi0 = np.array([np.mean(yc[gc == k] <= 1.0) for k in np.unique(gc)])
    assert np.allclose(e, 31 / (1 + pi0.sum()))
    sel = hce_select(mc, yc, gc, mt, 1.0, 0.2)
    assert sel.all() or (~sel).all()


def test_edge_cases():
    rng = np.random.default_rng(1)
    gc, yc, mc, gt, yt, mt = _sim_groups(rng, K=20, M=3, sb=0.5)
    # empty test set
    assert hce_select(mc, yc, gc, mt[:0], 1.0, 0.2, test_groups=gt[:0]).size == 0
    assert hce_evalues(mc, yc, gc, mt[:0], 1.0, 0.18).size == 0
    # no superior calibration lines (all y <= c): every calibration unit is null
    c_hi = yc.max() + 1
    s = hce_select(mc, yc, gc, mt, c_hi, 0.2, test_groups=gt)
    assert s.dtype == bool and s.shape == mt.shape and np.isfinite(hce_evalues(mc, yc, gc, mt, c_hi, 0.18, gt)).all()
    # all calibration lines superior (no nulls): denominator = 1, e in {0, K+1}
    c_lo = yc.min() - 1
    e = hce_evalues(mc, yc, gc, mt, c_lo, 0.18, gt)
    assert set(np.unique(e)) <= {0.0, 21.0}
    # hierarchical p-values in (0, 1]
    p = hcp_pvalues(mc, yc, gc, mt, 1.0)
    assert ((p > 0) & (p <= 1)).all()
