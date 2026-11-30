import numpy as np, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs import experiments as E


def _b(n=200, seed=0):
    rng = np.random.default_rng(seed); atoms = np.arange(n); atoms[1] = 0; atoms[3] = 2   # two near-dup pairs
    return {"atoms": atoms, "K": np.eye(n)}


def test_e1_split_disjoint_and_atoms_together():
    b = _b(); ok = np.ones(200, bool)
    tr, ca, te = E.e1_split(b, ok, np.random.default_rng(1))
    s = [set(tr), set(ca), set(te)]
    assert not (s[0] & s[1]) and not (s[0] & s[2]) and not (s[1] & s[2]) and sum(map(len, s)) == 200
    for a, bb in ((0, 1), (2, 3)):
        assert any(a in x and bb in x for x in s)


def test_e1_release_candidates_are_locked_only():
    b = _b(); ok = np.ones(200, bool); lock = np.zeros(200, bool); lock[150:] = True
    tr, ca, te = E.e1_split(b, ok, np.random.default_rng(2), locked_mask=lock)
    assert set(te) == set(range(150, 200)) and not lock[tr].any() and not lock[ca].any()


def test_e2_split_group_disjoint():
    rng = np.random.default_rng(3); grp = np.repeat(np.arange(10), 30); ok = np.ones(300, bool)
    tr, ca, sh, te, tg = E.e2_split(grp, ok, rng, "group")
    gtr, gca, gte = set(grp[tr]), set(grp[ca]), set(grp[te])
    assert not (gtr & gca) and not (gtr & gte) and not (gca & gte)
    assert set(grp[sh]) <= gtr and not (set(tr) & set(sh)) and len(sh) == len(ca)


def test_seed_determinism():
    assert E.seed_for(2, "rice", 3, 7) == E.seed_for(2, "rice", 3, 7) != E.seed_for(2, "rice", 3, 8)
    b = _b(); ok = np.ones(200, bool)
    a1 = E.e1_split(b, ok, np.random.default_rng(E.seed_for(1, "pine", 0, 0)))
    a2 = E.e1_split(b, ok, np.random.default_rng(E.seed_for(1, "pine", 0, 0)))
    assert all((x == y).all() for x, y in zip(a1, a2))


def test_metrics():
    y = np.array([1., 2., 3., 4.]); sel = np.array([False, True, True, True])
    f, p, n, sd = E.metrics(sel, y, 2.5, y)
    assert abs(f - 1 / 3) < 1e-9 and p == 1.0 and n == 3
