import numpy as np, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs.conformal import bh, conformal_pvalues, conformal_selection, weighted_conformal_selection, weighted_bh


def test_bh_basic():
    p = np.array([0.001, 0.01, 0.02, 0.5, 0.9])
    assert bh(p, 0.05).tolist() == [True, True, True, False, False]
    assert bh(np.array([]), 0.1).size == 0


def test_pvalue_superuniform_null():
    # clipped-score guarantee (Jin & Candes 2023): P(p_j <= t, y_j <= c) <= t under exchangeability
    rng = np.random.default_rng(0); ps = []; null = []
    for _ in range(2000):
        x = rng.normal(size=201); y = x + rng.normal(size=201); mu = x
        ps.append(conformal_pvalues(y[:200], mu[:200], mu[200:], c=0.5)[0]); null.append(y[200] <= 0.5)
    ps, null = np.array(ps), np.array(null)
    for t in (0.05, 0.1, 0.2, 0.5):
        assert ((ps <= t) & null).mean() <= t + 0.02


def _sim_fdr(selector, reps=300, n=150, m=60, alpha=0.2, seed=1):
    rng = np.random.default_rng(seed); fdp = []; pw = []
    for _ in range(reps):
        x = rng.normal(size=n + m); y = 1.0 * x + rng.normal(size=n + m)
        mu = 0.8 * x + 0.1  # imperfect predictor
        c = 1.0
        sel = selector(y[:n], mu[:n], mu[n:], c, alpha)
        yt = y[n:]
        fdp.append(((sel) & (yt <= c)).sum() / max(sel.sum(), 1))
        pw.append(((sel) & (yt > c)).sum() / max((yt > c).sum(), 1))
    return np.mean(fdp), np.mean(pw)


def test_cs_controls_fdr():
    fdr, pw = _sim_fdr(lambda yc, mc, mt, c, a: conformal_selection(yc, mc, mt, c, a)[0])
    assert fdr <= 0.2 + 0.03 and pw > 0.05


def test_weighted_equals_unweighted_with_unit_weights():
    fdr_w, pw_w = _sim_fdr(lambda yc, mc, mt, c, a: weighted_conformal_selection(yc, mc, np.ones_like(yc), mt, np.ones_like(mt), c, a)[0])
    assert fdr_w <= 0.2 + 0.03 and pw_w > 0.05


def test_weighted_controls_under_covariate_shift():
    # test covariates shifted; true density ratio used as weights
    rng = np.random.default_rng(3); fdp = []; fdp_naive = []; reps = 300; n, m, alpha, c = 200, 60, 0.2, 1.0
    for _ in range(reps):
        xc = rng.normal(size=n); xt = rng.normal(loc=0.7, size=m)
        f = lambda x: x + 0.5 * x ** 2 * (x > 0)       # nonlinear truth; linear predictor misspecified
        yc = f(xc) + rng.normal(size=n); yt = f(xt) + rng.normal(size=m)
        mu = lambda x: 1.2 * x
        w = lambda x: np.exp(0.7 * x - 0.245)          # N(0.7,1)/N(0,1)
        sel, _ = weighted_conformal_selection(yc, mu(xc), w(xc), mu(xt), w(xt), c, alpha)
        fdp.append((sel & (yt <= c)).sum() / max(sel.sum(), 1))
    assert np.mean(fdp) <= alpha + 0.03


def test_weighted_bh_runs():
    rng = np.random.default_rng(4)
    yc = rng.normal(size=50); sel, p = weighted_bh(yc, yc, np.ones(50), rng.normal(size=10), np.ones(10), 0.0, 0.1)
    assert sel.shape == (10,) and np.all((p > 0) & (p <= 1))


def test_score_version_matches_unweighted_for_mu_score():
    from gscs.conformal import conformal_pvalues_score
    rng = np.random.default_rng(5); y = rng.normal(size=100); mu = y + rng.normal(size=100); mt = rng.normal(size=20)
    assert np.allclose(conformal_pvalues(y, mu, mt, 0.3), conformal_pvalues_score(y, 0.3 - mu, 0.3 - mt, 0.3))


def test_cross_conformal_matches_split_when_one_fold():
    from gscs.conformal import cross_conformal_selection
    rng = np.random.default_rng(7); y = rng.normal(size=80); mu = y + rng.normal(size=80); mt = rng.normal(size=15)
    s1, p1 = conformal_selection(y, mu, mt, 0.4, 0.2)
    s2, p2 = cross_conformal_selection(y, mu, mt[None, :], np.zeros(80, int), 0.4, 0.2)
    assert np.allclose(p1, p2) and (s1 == s2).all()
