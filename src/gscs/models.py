"""Genomic prediction score models.

GBLUP: y = 1*mu + g + e, g ~ N(0, s2g * K), e ~ N(0, s2e * I), K = VanRaden (2008) genomic relationship
matrix built from markers centred by training allele frequencies. Variance components by REML via the
spectral decomposition of K (Kang et al. 2008, EMMA), 1-D search over log(delta), delta = s2e/s2g.
Predictive mean/variance for new lines follow the standard BLUP/kriging formulas; these give the
posterior-predictive distribution used by the Bayesian selection baselines.
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import minimize_scalar


def vanraden(Xtr, Xte=None):
    p = Xtr.mean(0) / 2.0
    scale = 2.0 * np.sum(p * (1 - p))
    Ztr = Xtr - 2 * p
    Ktr = Ztr @ Ztr.T / scale
    if Xte is None:
        return Ktr
    Zte = Xte - 2 * p
    return Ktr, Zte @ Ztr.T / scale, np.einsum("ij,ij->i", Zte, Zte) / scale


class GBLUP:
    name = "GBLUP"

    def fit(self, X, y):
        self.X = X; y = np.asarray(y, float); n = y.size
        K = vanraden(X)
        d, U = np.linalg.eigh(K)
        d = np.clip(d, 0, None)
        # REML with intercept: project out the mean via contrast matrix (EMMA REML formulation)
        ones = np.ones(n)
        Uy, U1 = U.T @ y, U.T @ ones

        def nreml(logdelta):
            delta = np.exp(logdelta); h = d + delta
            w1 = U1 ** 2 / h
            mu = (U1 * Uy / h).sum() / w1.sum()
            r = Uy - U1 * mu
            s = (r ** 2 / h).sum()
            # REML: (n-1) log s + sum log h + log(1' H^-1 1)
            return (n - 1) * np.log(s / (n - 1)) + np.log(h).sum() + np.log(w1.sum())

        res = minimize_scalar(nreml, bounds=(-9, 9), method="bounded")
        self.delta = float(np.exp(res.x)); h = d + self.delta
        w1 = U1 ** 2 / h
        self.mu = float((U1 * Uy / h).sum() / w1.sum())
        r = Uy - U1 * self.mu
        self.s2g = float((r ** 2 / h).sum() / (n - 1)); self.s2e = self.delta * self.s2g
        self.U, self.h = U, h
        self.alpha = U @ ((U.T @ (y - self.mu)) / h)           # (K + delta I)^-1 (y - mu)
        return self

    def predict(self, Xte, return_var=False):
        _, Kte, kdiag = vanraden(self.X, Xte)
        mean = self.mu + Kte @ self.alpha
        if not return_var:
            return mean
        A = Kte @ self.U
        quad = np.einsum("ij,ij->i", A / self.h, A)            # k' (K + delta I)^-1 k
        var_g = self.s2g * np.clip(kdiag - quad, 1e-12, None)
        return mean, var_g, var_g + self.s2e                     # genetic and phenotype predictive variances

    @property
    def h2(self):
        return self.s2g / (self.s2g + self.s2e)


class RKHS:
    """Gaussian-kernel ridge regression on standardised markers; bandwidth and ridge tuned by inner CV."""
    name = "RKHS"

    def __init__(self, grid_theta=(0.25, 0.5, 1.0, 2.0), grid_lam=(0.1, 1.0, 10.0), folds=3, seed=0):
        self.grid_theta, self.grid_lam, self.folds, self.seed = grid_theta, grid_lam, folds, seed

    @staticmethod
    def _k(A, B, scale, theta):
        sq = (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None, :] - 2 * A @ B.T
        return np.exp(-theta * np.clip(sq, 0, None) / scale)

    def fit(self, X, y):
        y = np.asarray(y, float); self.m, self.s = X.mean(0), X.std(0) + 1e-6
        Z = (X - self.m) / self.s
        sq = (Z ** 2).sum(1); D = sq[:, None] + sq[None, :] - 2 * Z @ Z.T
        self.scale = float(np.median(D[np.triu_indices_from(D, 1)]))
        rng = np.random.default_rng(self.seed); fold = rng.permutation(len(y)) % self.folds
        best, bestsc = None, np.inf
        if len(self.grid_theta) == 1 and len(self.grid_lam) == 1:   # fixed hyperparameters: no inner CV
            best = (self.grid_theta[0], self.grid_lam[0])
        for th in (self.grid_theta if best is None else ()):
            Kfull = np.exp(-th * np.clip(D, 0, None) / self.scale)
            for lam in self.grid_lam:
                err = 0.0
                for f in range(self.folds):
                    tr, te = fold != f, fold == f
                    mu = y[tr].mean()
                    a = np.linalg.solve(Kfull[np.ix_(tr, tr)] + lam * np.eye(tr.sum()), y[tr] - mu)
                    err += ((Kfull[np.ix_(te, tr)] @ a + mu - y[te]) ** 2).sum()
                if err < bestsc:
                    best, bestsc = (th, lam), err
        self.theta, self.lam = best
        K = np.exp(-self.theta * np.clip(D, 0, None) / self.scale)
        self.mu = y.mean(); self.a = np.linalg.solve(K + self.lam * np.eye(len(y)), y - self.mu); self.Z = Z
        return self

    def predict(self, Xte):
        Zt = (Xte - self.m) / self.s
        return self._k(Zt, self.Z, self.scale, self.theta) @ self.a + self.mu


class LGBM:
    """LightGBM regressor; num_leaves and learning-rate/rounds tuned by inner CV with the same budget (6 configs)."""
    name = "LightGBM"

    def __init__(self, folds=3, seed=0, n_jobs=1):
        self.folds, self.seed, self.n_jobs = folds, seed, n_jobs
        self.grid = [dict(num_leaves=nl, learning_rate=lr, n_estimators=ne)
                     for nl in (4, 15) for (lr, ne) in ((0.05, 200), (0.02, 500), (0.1, 100))]

    def _model(self, **kw):
        import lightgbm as lgb
        return lgb.LGBMRegressor(min_child_samples=5, subsample=0.8, subsample_freq=1, colsample_bytree=0.3,
                                 random_state=self.seed, n_jobs=self.n_jobs, verbose=-1, **kw)

    def fit(self, X, y):
        y = np.asarray(y, float)
        rng = np.random.default_rng(self.seed); fold = rng.permutation(len(y)) % self.folds
        best, bestsc = None, np.inf
        if len(self.grid) == 1:   # fixed hyperparameters: no inner CV
            best = self.grid[0]
        for cfg in (self.grid if best is None else ()):
            err = 0.0
            for f in range(self.folds):
                tr, te = fold != f, fold == f
                m = self._model(**cfg).fit(X[tr], y[tr]); err += ((m.predict(X[te]) - y[te]) ** 2).sum()
            if err < bestsc:
                best, bestsc = cfg, err
        self.cfg = best; self.m = self._model(**best).fit(X, y)
        return self

    def predict(self, Xte):
        return self.m.predict(Xte)


MODELS = {"GBLUP": GBLUP, "RKHS": RKHS, "LightGBM": LGBM}


def fixed_like(model):
    """A fresh model of the same class whose hyperparameters are fixed to those tuned by `model` (no inner CV)."""
    if isinstance(model, RKHS):
        return RKHS(grid_theta=(model.theta,), grid_lam=(model.lam,), folds=model.folds, seed=model.seed)
    if isinstance(model, LGBM):
        m = LGBM(folds=model.folds, seed=model.seed, n_jobs=model.n_jobs); m.grid = [model.cfg]; return m
    raise TypeError(type(model))


class GBLUPK:
    """GBLUP from a precomputed GRM. fit(K_tr, y); predict(K_te_tr, kdiag_te) -> mean, var_g, var_y."""
    name = "GBLUP"

    def fit(self, K, y):
        y = np.asarray(y, float); n = y.size
        d, U = np.linalg.eigh(K); d = np.clip(d, 0, None)
        U1, Uy = U.T @ np.ones(n), U.T @ y

        def nreml(ld):
            h = d + np.exp(ld); w1 = U1 ** 2 / h
            mu = (U1 * Uy / h).sum() / w1.sum(); s = ((Uy - U1 * mu) ** 2 / h).sum()
            return (n - 1) * np.log(s / (n - 1)) + np.log(h).sum() + np.log(w1.sum())

        ld = minimize_scalar(nreml, bounds=(-9, 9), method="bounded").x
        self.delta = float(np.exp(ld)); h = d + self.delta; w1 = U1 ** 2 / h
        self.mu = float((U1 * Uy / h).sum() / w1.sum())
        self.s2g = float(((Uy - U1 * self.mu) ** 2 / h).sum() / (n - 1)); self.s2e = self.delta * self.s2g
        self.U, self.h = U, h
        self.alpha = U @ ((Uy - U1 * self.mu) / h)
        return self

    def predict(self, Kte, kdiag=None):
        mean = self.mu + Kte @ self.alpha
        if kdiag is None:
            return mean
        A = Kte @ self.U
        vg = self.s2g * np.clip(kdiag - np.einsum("ij,ij->i", A / self.h, A), 1e-12, None)
        return mean, vg, vg + self.s2e


class GBLUPKF:
    """GBLUP with fixed covariates (Amendment 5, GBLUP-PC): y = F b + g + e, g ~ N(0, s2g K).
    fit(K_tr, y, F_tr) with F excluding the intercept (added here); REML in the eigenbasis of K."""
    name = "GBLUP-PC"

    def fit(self, K, y, F):
        y = np.asarray(y, float); n = y.size
        F = np.column_stack([np.ones(n), np.asarray(F, float)]); p = F.shape[1]
        d, U = np.linalg.eigh(K); d = np.clip(d, 0, None)
        UF, Uy = U.T @ F, U.T @ y

        def gls(h):
            A = (UF / h[:, None]).T @ UF; b = np.linalg.solve(A, (UF / h[:, None]).T @ Uy)
            return A, b

        def nreml(ld):
            h = d + np.exp(ld); A, b = gls(h); r = Uy - UF @ b; s = (r ** 2 / h).sum()
            return (n - p) * np.log(s / (n - p)) + np.log(h).sum() + np.linalg.slogdet(A)[1]

        ld = minimize_scalar(nreml, bounds=(-9, 9), method="bounded").x
        self.delta = float(np.exp(ld)); h = d + self.delta; A, self.b = gls(h)
        r = Uy - UF @ self.b
        self.s2g = float((r ** 2 / h).sum() / (n - p)); self.s2e = self.delta * self.s2g
        self.U, self.h = U, h
        self.alpha = U @ (r / h)
        return self

    def predict(self, Kte, Fte, kdiag=None):
        Fte = np.column_stack([np.ones(Kte.shape[0]), np.asarray(Fte, float)])
        mean = Fte @ self.b + Kte @ self.alpha
        if kdiag is None:
            return mean
        A = Kte @ self.U
        vg = self.s2g * np.clip(kdiag - np.einsum("ij,ij->i", A / self.h, A), 1e-12, None)
        return mean, vg, vg + self.s2e
