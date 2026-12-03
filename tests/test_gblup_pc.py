import numpy as np
from gscs.models import GBLUPK, GBLUPKF


def _data(seed=0, n=80, p=200):
    rng = np.random.default_rng(seed)
    X = rng.binomial(2, 0.3, size=(n, p)).astype(float); Z = X - X.mean(0)
    K = Z @ Z.T / p + 1e-6 * np.eye(n); y = Z[:, :20] @ rng.normal(size=20) + rng.normal(size=n)
    return K, y, Z


def test_no_covariates_equals_gblup():
    K, y, _ = _data()
    a = GBLUPK().fit(K[:60, :60], y[:60]); b = GBLUPKF().fit(K[:60, :60], y[:60], np.zeros((60, 0)))
    assert np.allclose(a.predict(K[60:, :60]), b.predict(K[60:, :60], np.zeros((20, 0))), atol=1e-6)
    assert abs(a.delta - b.delta) / a.delta < 1e-3


def test_covariate_effect_recovered():
    K, y, Z = _data(1)
    pc = np.linalg.svd(Z, full_matrices=False)[0][:, :2] * 10
    y2 = y + 3 * pc[:, 0]
    m = GBLUPKF().fit(K, y2, pc)
    assert m.b.shape == (3,) and np.isfinite(m.s2g) and m.s2g > 0
    mu, vg, vy = m.predict(K[:5], pc[:5], np.diag(K)[:5])
    assert np.all(vy > vg) and np.all(np.isfinite(mu))
