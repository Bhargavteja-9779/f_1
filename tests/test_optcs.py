import numpy as np, sys, time
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs.models import vanraden
from gscs.optcs import (optcs_full_select, gblup_loo_predictions, gblup_fit_predict, encode)


def _pop(rng, N, p=300, h2=0.6, nqtl=50):
    X = rng.binomial(2, rng.uniform(0.1, 0.9, p), size=(N, p)).astype(float)
    b = np.zeros(p); q = rng.choice(p, nqtl, replace=False); b[q] = rng.normal(size=nqtl)
    g = (X - X.mean(0)) @ b; g = (g - g.mean()) / g.std()
    y = np.sqrt(h2) * g + np.sqrt(1 - h2) * rng.normal(size=N)
    return vanraden(X), y


def test_loo_shortcut_matches_refits():
    rng = np.random.default_rng(0); K, y = _pop(rng, 40)
    yT = encode(y, 0.3)
    fast = gblup_loo_predictions(K, yT, delta=0.7)
    fp = gblup_fit_predict(K, delta=0.7); idx = np.arange(40)
    slow = np.array([fp(np.delete(idx, l), [l], np.delete(yT, l))[0] for l in range(40)])
    assert np.allclose(fast, slow, atol=1e-8)


def test_paths_agree_and_counts():
    rng = np.random.default_rng(1); K, y = _pop(rng, 50)
    lab, te = np.arange(35), np.arange(35, 50)
    s1, d1 = optcs_full_select(K, y, lab, te, 0.0, 0.3, vc=0.8, return_details=True)
    s2, d2 = optcs_full_select(K, y, lab, te, 0.0, 0.3, gblup_fit_predict(K, 0.8), return_details=True)
    assert np.allclose(d1["pvalues"], d2["pvalues"]) and (s1 == s2).all()
    assert d1["n_fits"] == 1 and d2["n_fits"] == 50
    s3, d3 = optcs_full_select(K, y, lab, te, 0.0, 0.3, vc="loo", return_details=True)   # REML per fit
    assert d3["n_fits"] == 50 and s3.shape == (15,)
    # y given aligned with lab_idx gives the same answer as global indexing
    s4 = optcs_full_select(K, y[lab], lab, te, 0.0, 0.3, vc=0.8)
    assert (s4 == s1).all()
    # non-LOO variant: one fit
    _, d5 = optcs_full_select(K, y, lab, te, 0.0, 0.3, loo=False, return_details=True)
    assert d5["n_fits"] == 1


def test_edge_cases():
    rng = np.random.default_rng(2); K, y = _pop(rng, 30)
    lab = np.arange(25)
    assert optcs_full_select(K, y, lab, np.array([], int), 0.0, 0.1).size == 0
    with pytest.raises(ValueError):
        optcs_full_select(K, y, lab, np.array([24, 25]), 0.0, 0.1)        # overlap
    with pytest.raises(ValueError):
        optcs_full_select(K, y, lab, np.arange(25, 30), 0.0, 1.5)          # bad alpha
    with pytest.raises(ValueError):
        optcs_full_select(K, y[:10], lab, np.arange(25, 30), 0.0, 0.1)     # bad y length
    # all labelled lines non-null (threshold below everything): calibration scores are all +inf,
    # p_j = 1/(n+1) for every candidate -> all selected (correct: every candidate is non-null a.s.)
    sel = optcs_full_select(K, y, lab, np.arange(25, 30), y.min() - 10, 0.2)
    assert sel.all()
    # threshold above everything: nothing can be selected at level < (n+1)^-1 * m ... p_j >= 1/(n+1)
    sel = optcs_full_select(K, y, lab, np.arange(25, 30), y.max() + 10, 0.01)
    assert not sel.any()
    # vector threshold accepted
    sel = optcs_full_select(K, y, lab, np.arange(25, 30), np.full(30, 0.0), 0.2)
    assert sel.shape == (5,)


@pytest.mark.parametrize("n_lab,m,alpha,encoding,min_power", [(120, 30, 0.2, "binary", 0.05),
                                                              (60, 90, 0.1, "positive", 0.0)])
def test_fdr_exchangeable(n_lab, m, alpha, encoding, min_power):
    # second setting: m > n_lab (heavy null imputation), coarse p-values; validity only
    t0 = time.time(); rng = np.random.default_rng(10 + m); reps = 300; fdp, pw = [], []
    c = 0.5
    for _ in range(reps):
        K, y = _pop(rng, n_lab + m, p=200)
        perm = rng.permutation(n_lab + m); lab, te = perm[:n_lab], perm[n_lab:]
        sel = optcs_full_select(K, y, lab, te, c, alpha, encoding=encoding)
        nonnull = y[te] > c
        fdp.append((sel & ~nonnull).sum() / max(sel.sum(), 1))
        pw.append((sel & nonnull).sum() / max(nonnull.sum(), 1))
    fdp = np.array(fdp)
    se = fdp.std() / np.sqrt(reps)
    assert fdp.mean() <= alpha + 3 * se, (fdp.mean(), se)
    assert np.mean(pw) >= min_power      # the procedure is not trivially powerless
    assert time.time() - t0 < 40
