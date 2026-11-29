import numpy as np, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs.models import GBLUP, RKHS, LGBM


def _sim(n=200, p=500, h2=0.5, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.binomial(2, rng.uniform(0.1, 0.9, p), size=(n, p)).astype(np.float32)
    b = rng.normal(size=p); g = (X - X.mean(0)) @ b; g = g / g.std() * np.sqrt(h2)
    y = 10 + g + rng.normal(scale=np.sqrt(1 - h2), size=n)
    return X, y, g


def test_gblup_recovers_h2_and_predicts():
    X, y, g = _sim(n=400, h2=0.6)
    m = GBLUP().fit(X[:300], y[:300])
    assert 0.3 < m.h2 < 0.9
    mean, vg, vy = m.predict(X[300:], return_var=True)
    assert np.corrcoef(mean, g[300:])[0, 1] > 0.3 and np.all(vy > vg) and np.all(vg > 0)


def test_gblup_deterministic():
    X, y, _ = _sim()
    a = GBLUP().fit(X[:150], y[:150]).predict(X[150:]); b = GBLUP().fit(X[:150], y[:150]).predict(X[150:])
    assert np.allclose(a, b)


def test_rkhs_and_lgbm_run():
    X, y, g = _sim(n=150, p=200)
    for M in (RKHS(), LGBM()):
        pr = M.fit(X[:100], y[:100]).predict(X[100:])
        assert pr.shape == (50,) and np.isfinite(pr).all()
