"""Tests for the simultaneous FDP upper bound (Gazin, Blanchard & Roquain 2024, Thm 2.4 / Cor. 4.1)."""
import numpy as np, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs.conformal import conformal_selection
from gscs.selection import truncation
from gscs.hierarchical import dkw_lambda, dkw_bound_prob, mc_lambda, fdp_upper_bound


def test_dkw_lambda_satisfies_eq8():
    for n, m, d in [(50, 20, 0.1), (200, 100, 0.05), (1000, 30, 0.2), (5, 5, 0.1)]:
        lam = dkw_lambda(d, n, m)
        assert 0 < lam <= 1 and dkw_bound_prob(lam, n, m) <= d + 1e-12


def test_mc_lambda_not_larger_than_dkw():
    rng = np.random.default_rng(0)
    assert mc_lambda(0.1, 150, 60, rng, B=1000) <= dkw_lambda(0.1, 150, 60)


def test_fdp_bound_simultaneous_coverage():
    """Coverage of the bound jointly over several lists per data set (BH lists at 3 levels and truncation lists
    at 3 proportions): P(all covered) >= 1 - delta (minus MC tolerance)."""
    rng = np.random.default_rng(7); n, m, c, delta, reps = 1000, 200, 1.0, 0.1, 300
    covered = []; nontrivial = []
    for _ in range(reps):
        x = rng.normal(size=n + m); y = x + rng.normal(size=n + m); mu = 0.8 * x + 0.1
        yc, mc, yt, mt = y[:n], mu[:n], y[n:], mu[n:]
        lists = [conformal_selection(yc, mc, mt, c, a)[0] for a in (0.1, 0.2, 0.3)]
        lists += [truncation(mt, q) for q in (0.05, 0.1, 0.3)]
        ok = True
        for sel in lists:
            b = fdp_upper_bound(yc, mc, mt, c, sel, delta)
            fdp = (sel & (yt <= c)).sum() / max(sel.sum(), 1)
            ok &= fdp <= b + 1e-12
            if sel.sum() >= 40:
                nontrivial.append(b < 1)
        covered.append(ok)
    assert np.mean(covered) >= 1 - delta - 0.03
    assert np.mean(nontrivial) > 0.5          # bound is informative (< 1) for most lists of >= 40 lines


def test_fdp_bound_mc_coverage():
    rng = np.random.default_rng(8); n, m, c, delta, reps = 150, 60, 1.0, 0.2, 300; cov = []
    lam = mc_lambda(delta, n, m, rng, B=2000)          # envelope depends only on (delta, n, m): compute once
    assert lam <= dkw_lambda(delta, n, m)
    for _ in range(reps):
        x = rng.normal(size=n + m); y = x + rng.normal(size=n + m); mu = x
        sel = truncation(mu[n:], 0.2)
        b = fdp_upper_bound(y[:n], mu[:n], mu[n:], c, sel, delta, lam=lam)
        cov.append((sel & (y[n:] <= c)).sum() / max(sel.sum(), 1) <= b)
    assert np.mean(cov) >= 1 - delta - 0.04


def test_fdp_bound_edge_cases():
    rng = np.random.default_rng(2); yc = rng.normal(size=50); mc = yc + rng.normal(size=50); mt = rng.normal(size=10)
    assert fdp_upper_bound(yc, mc, mt, 0.5, np.zeros(10, bool), 0.1) == 0.0          # empty list
    assert fdp_upper_bound(yc, mc, mt[:0], 0.5, np.zeros(0, bool), 0.1) == 0.0       # empty test set
    # no superior calibration lines: valid, bounded in [0, 1]
    b = fdp_upper_bound(yc, mc, mt, yc.max() + 1, np.ones(10, bool), 0.1)
    assert 0 <= b <= 1
    # no calibration data at all -> trivial bound
    assert fdp_upper_bound(yc[:0], mc[:0], mt, 0.5, np.ones(10, bool), 0.1) == 1.0
