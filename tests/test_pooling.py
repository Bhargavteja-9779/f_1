"""Tests for gscs.pooling: Choi (2026, arXiv:2606.22336) pooled source + pilot calibration (eq. (3), (10),
Algorithm 1, Proposition 3, Corollary 5) and the computable FDR bounds (eq. (5), (11), (20))."""
import numpy as np, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs.conformal import bh
from gscs.selection import cs
from gscs.pooling import (pooled_select, pilot_level, fdr_bound_clipped, fdr_bound_pilot,
                          fdr_bound_pooled_unmatched)

C = 1.0


def _gen(rng, n, shift):
    """y = x + noise, score = x; non-targets (y <= c) get their score shifted upward by `shift`."""
    x = rng.normal(size=n); y = x + 0.5 * rng.normal(size=n)
    return y, x + shift * (y <= C)


def _mc(shift, b, reps, alpha=0.2, n_src=300, m=60, seed=0):
    rng = np.random.default_rng(seed)
    fdp = {k: [] for k in ("cs", "corrected", "matched", "pilot_only")}; nsel = {k: [] for k in fdp}
    for _ in range(reps):
        ys, ss = _gen(rng, n_src, 0.0); yl, sl = _gen(rng, b, shift); yt, st = _gen(rng, m, shift)
        sels = {"cs": cs(ys, ss, st, C, alpha)}
        for mode in ("corrected", "matched", "pilot_only"):
            sels[mode] = pooled_select(ys, ss, yl, sl, st, C, alpha, mode=mode)
        assert not (sels["corrected"] & ~sels["pilot_only"]).any()        # Corollary 5 containment
        for k, sel in sels.items():
            fdp[k].append((sel & (yt <= C)).sum() / max(sel.sum(), 1)); nsel[k].append(sel.sum())
    se = {k: np.std(v) / np.sqrt(reps) for k, v in fdp.items()}
    return ({k: np.mean(v) for k, v in fdp.items()}, se, {k: np.mean(v) for k, v in nsel.items()})


def test_exchangeable_fdr_control():
    alpha = 0.2
    fdr, se, nsel = _mc(shift=0.0, b=100, reps=400, alpha=alpha, seed=1)
    for k in ("corrected", "matched", "pilot_only"):
        assert fdr[k] <= alpha + 3 * se[k] + 1e-12, (k, fdr[k])
    assert nsel["corrected"] > 0 and nsel["matched"] > 0        # nonempty selections do occur
    assert nsel["corrected"] <= nsel["pilot_only"] + 1e-12


def test_shifted_group_source_cs_fails_corrected_pooling_holds():
    alpha = 0.2
    fdr, se, nsel = _mc(shift=1.0, b=30, reps=300, alpha=alpha, seed=2)
    assert fdr["cs"] > 2 * alpha                                  # source-only cs breaks down
    assert fdr["matched"] > alpha                                 # uncorrected pooling also fails here
    for k in ("corrected", "pilot_only"):
        assert fdr[k] <= alpha + 3 * se[k] + 1e-12, (k, fdr[k])


def test_pvalues_and_levels_by_hand():
    src_y = np.array([0.0, 0.0, 0.0, 5.0]); src_s = np.array([0.0, 1.0, 2.0, 9.0])   # 3 nulls, 1 target
    loc_y = np.array([0.0, 5.0]); loc_s = np.array([1.5, 9.0])                         # b=2, B=1
    test_s = np.array([3.0, 1.5, -1.0])
    sel, d = pooled_select(src_y, src_s, loc_y, loc_s, test_s, C, 0.5, mode="matched", return_details=True)
    np.testing.assert_allclose(d["pvalues"], [1 / 5, 3 / 5, 1.0])          # eq. (10), ties count against
    assert (d["K"], d["B"], d["b"]) == (3, 1, 2)
    assert d["alpha_B"] == pytest.approx(pilot_level(0.5, 2, 1)) == pytest.approx(0.75)   # eq. (3)
    assert d["level"] == pytest.approx(0.75)
    np.testing.assert_array_equal(sel, bh(d["pvalues"], 0.75))
    _, d2 = pooled_select(src_y, src_s, loc_y, loc_s, test_s, C, 0.5, return_details=True)
    assert d2["level"] == pytest.approx(0.75 * 2 / 5)                       # Corollary 5
    _, d3 = pooled_select(src_y, src_s, loc_y, loc_s, test_s, C, 0.5, mode="pilot_only", return_details=True)
    np.testing.assert_allclose(d3["pvalues"], [1 / 2, 1.0, 1.0])            # eq. (12)


def test_no_local_lines():
    rng = np.random.default_rng(3)
    ys, ss = _gen(rng, 200, 0.0); _, st = _gen(rng, 40, 0.0); st = st + 3.0   # very promising candidates
    e = np.array([])
    assert not pooled_select(ys, ss, e, e, st, C, 0.2).any()                 # q(b+1) < 1 -> empty
    assert not pooled_select(ys, ss, e, e, st, C, 0.2, mode="pilot_only").any()
    sel, d = pooled_select(ys, ss, e, e, st, C, 0.2, mode="matched", return_details=True)
    p0 = (1 + (ss[ys <= C][None, :] >= st[:, None]).sum(1)) / ((ys <= C).sum() + 1)   # cfBH0, eq. (1)
    np.testing.assert_array_equal(sel, bh(p0, 0.2)); assert sel.any() and d["level"] == 0.2


def test_resolution_minimum_and_empty_cases():
    rng = np.random.default_rng(4)
    ys, ss = _gen(rng, 200, 0.0); yl, sl = _gen(rng, 4, 0.0); _, st = _gen(rng, 30, 0.0)
    assert not pooled_select(ys, ss, yl, sl, st + 10, C, 0.1).any()          # b=4: q(b+1)=0.5 < 1
    assert pooled_select(ys, ss, yl, sl, np.array([]), C, 0.1).size == 0     # empty test set
    yl, sl = _gen(rng, 50, 0.0)
    sel = pooled_select(ys, ss, yl, sl, st, C, 0.2)
    m, b = st.size, yl.size
    assert sel.sum() == 0 or sel.sum() >= np.ceil(m / (0.2 * (b + 1)))      # minimum nonempty size
    with pytest.raises(ValueError):
        pooled_select(ys, ss, yl, sl, st, C, 0.2, mode="bogus")


def test_bounds_match_paper():
    # Section 5.4: (n, p, r, q) = (999, .2, .8, .1) -> 34.79% (b=100), 14.99% (b=500)
    assert fdr_bound_pooled_unmatched(999, 0.2, 100, 0.8, 0.1) == pytest.approx(0.3479, abs=1e-4)
    assert fdr_bound_pooled_unmatched(999, 0.2, 500, 0.8, 0.1) == pytest.approx(0.1499, abs=1e-4)
    # Proposition 1 / Corollary 1 example: q=.1, p=.2, r=.8 -> limit 0.40; p >= r -> <= q
    assert fdr_bound_clipped(999, 0.2, 0.8, 0.1) == pytest.approx(0.40, abs=1e-3)
    assert fdr_bound_clipped(200, 0.8, 0.5, 0.1) <= 0.1
    # eq. (11): <= q {1 - (1 - r)^(b+1)}
    assert fdr_bound_pilot(100, 0.8, 0.1) <= 0.1 * (1 - 0.2 ** 101) + 1e-12
