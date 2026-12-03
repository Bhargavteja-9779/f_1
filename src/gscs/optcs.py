"""Full-sample optimized conformal selection (OptCS-Full).

Reference
- Bai, T. and Jin, Y. (2026). Optimized conformal selection: powerful selective inference after
  data-dependent score construction. JRSS-B, doi:10.1093/jrsssb/qkag139; arXiv:2411.17983v2
  (version of 21 Oct 2026, the one read for this implementation). Section/equation numbers below
  refer to the arXiv v2 text.

Procedure (Algorithm 2 "OptCS-Full", Section 4.2, with n1 = 0, i.e. every labelled line is both a
training and a calibration point, as in the paper's experiments):
  1. Encode training labels Z_i^T = (X_i, T(Y_i, c_i)) for labelled i and impute every candidate as a
     null, Zhat_{n+j}^T = (X_{n+j}, T(c_{n+j}, c_{n+j})) ("all-test null imputation"). T must satisfy
     T(y, c) = T(c, c) whenever y <= c (footnote 4): binary T = 1{y > c} (paper default) or the
     positive part T = (y - c)_+.
  2. Leave-one-out training, eq. (8): for every calibration and candidate point l, fit
     mu_l = A(D_{-l}) on all n + m encoded points except l, with a symmetric training algorithm A, eq. (7).
  3. Scores, eq. (9), with the clipped score of Assumption 1 / Appendix A.5.3,
     v(x, y | mu) = M * 1{y > c} - mu(x)  (M = +inf here):  V_i = v(X_i, Y_i | mu_i),
     Vhat_{n+j} = v(X_{n+j}, c_{n+j} | mu_{n+j}) = -mu_{n+j}(X_{n+j}).
  4. Conformal p-values, eq. (4): p_j = (1 + sum_i 1{V_i <= Vhat_{n+j}}) / (n + 1).
  5. Plain Benjamini-Hochberg at level alpha (Algorithm 2, line 10). No pruning / e-values are needed:
     Proposition 4.5 shows that OptCS (Algorithm 1) with R_j = |S_BH| returns exactly S_BH.

Guarantee (Theorem 3.4 + Proposition 4.5): FDR = E[#{j in S: Y_{n+j} <= c_{n+j}} / max(|S|, 1)] <= alpha
in finite samples, assuming (i) for each j the labelled points and candidate j, (X_i, c_i, Y_i), are
exchangeable conditional on the other candidates (Assumption 1 / Theorem 3.4(1); i.i.d. sampling of
labelled and candidate lines from one population suffices; the GRM K is a fixed function of the
markers and enters only as covariates), and (ii) the training algorithm treats its input set
symmetrically, eq. (7). Ties in the p-values are handled conservatively (<=), no randomisation needed.
No guarantee under covariate shift between labelled and candidate lines (e.g. new families).

Computational cost. Exact Algorithm 2 needs n_lab + m model fits (footnote 5); the paper's
"Non-LOO" variant (one fit on all encoded data, scores from in-sample fits; Section 4.2, "remains
valid") needs 1 fit. The paper gives no further shortcut. For GBLUP with *fixed* variance ratio
delta = s2e/s2g the fit is a penalised least-squares linear smoother, so all n_lab + m leave-one-out
predictions are available exactly from ONE eigendecomposition of the (n_lab + m) x (n_lab + m) GRM:
with V = K + delta I and P = V^-1 - V^-1 1 1' V^-1 / (1' V^-1 1) (GLS intercept),
    mu_{-l}(x_l) = y_l - (P y)_l / P_ll       (standard LOO identity for ridge/kriging).
Choice of delta (argument `vc`):
  * "full" (default): REML once on the full encoded augmented set {Z_i^T} U {Zhat_{n+j}^T}. This is a
    symmetric function of that set, which is identical under the true and the null-imputed j-th
    candidate whenever Y_{n+j} <= c, so the two properties used in the proof of Prop. 4.5 (Appendix
    B.3: permutation equivariance of the scores and mu_i = mu_i^* under the null) still hold. This
    is an extension argued from the paper's proof, not a variant stated in the paper.
  * a float: fixed delta, chosen without the candidates' labels (e.g. from an earlier cycle).
  * "loo": REML re-estimated inside every LOO fit = literal Algorithm 2 with A = GBLUP-REML;
    n_lab + m eigendecompositions (cost O((n_lab + m)^4)); use for checking, not routinely.
A user-supplied `fit_predict` always uses the literal Algorithm 2 (n_lab + m refits, or 1 if loo=False).
"""
from __future__ import annotations
import numpy as np

from .conformal import bh
from .models import GBLUPK


# ---------------------------------------------------------------------------------------------------
def encode(y, c, encoding="binary"):
    """Training-label encoding T(y, c) with T(y, c) = T(c, c) for y <= c (paper footnote 4)."""
    y = np.asarray(y, float); c = np.broadcast_to(np.asarray(c, float), y.shape)
    if encoding == "binary":
        return (y > c).astype(float)
    if encoding == "positive":
        return np.clip(y - c, 0.0, None)
    raise ValueError("encoding must be 'binary' or 'positive'")


def _reml_delta(K, yT):
    if np.ptp(yT) == 0:          # constant encoded labels: predictions are constant for any delta
        return 1.0
    return GBLUPK().fit(K, yT).delta


def gblup_loo_predictions(K, yT, delta):
    """Exact leave-one-out GBLUP predictions (fixed delta, GLS intercept) for every point of K.

    One eigendecomposition; returns mu_{-l}(x_l) for l = 0..N-1."""
    yT = np.asarray(yT, float); N = yT.size
    d, U = np.linalg.eigh(K); h = np.clip(d, 0, None) + delta
    Uy, U1 = U.T @ yT, U.T @ np.ones(N)
    Vinv_y = U @ (Uy / h); Vinv_1 = U @ (U1 / h)
    s11 = float(Vinv_1.sum())
    Py = Vinv_y - Vinv_1 * (Vinv_1 @ yT) / s11
    Pdiag = np.einsum("ij,j,ij->i", U, 1.0 / h, U) - Vinv_1 ** 2 / s11
    return yT - Py / Pdiag


def gblup_fit_predict(K, delta=None):
    """fit_predict(train_idx, pred_idx, y_train) using the repository's GBLUPK on the GRM K.

    delta=None: REML inside every fit (symmetric in the training set, eq. (7)); otherwise fixed delta."""
    def fit_predict(train_idx, pred_idx, y_train):
        train_idx = np.asarray(train_idx); pred_idx = np.asarray(pred_idx)
        Ktr = K[np.ix_(train_idx, train_idx)]
        if delta is None and np.ptp(y_train) == 0:
            return np.full(len(pred_idx), float(np.asarray(y_train)[0]))
        if delta is None:
            m = GBLUPK().fit(Ktr, y_train)
            return m.predict(K[np.ix_(pred_idx, train_idx)])
        d, U = np.linalg.eigh(Ktr); h = np.clip(d, 0, None) + delta
        y_train = np.asarray(y_train, float); U1, Uy = U.T @ np.ones(len(y_train)), U.T @ y_train
        mu = float((U1 * Uy / h).sum() / (U1 ** 2 / h).sum())
        return mu + K[np.ix_(pred_idx, train_idx)] @ (U @ ((Uy - U1 * mu) / h))
    return fit_predict


# ---------------------------------------------------------------------------------------------------
def optcs_full_select(K, y, lab_idx, te_idx, c, alpha, fit_predict=None, *, encoding="binary",
                      vc="full", loo=True, return_details=False):
    """OptCS-Full (Bai & Jin 2026, Algorithm 2) for selecting candidates with Y > c at FDR level alpha.

    Parameters
    ----------
    K : (n, n) genomic relationship matrix over all lines (labelled and candidates).
    y : phenotypes, either length n (global indexing; only y[lab_idx] is read) or length len(lab_idx).
    lab_idx, te_idx : disjoint integer index arrays of labelled lines and candidate lines.
    c : threshold; scalar or length-n array (c_i for labelled lines, c_{n+j} for candidates).
    alpha : target FDR in (0, 1).
    fit_predict : optional callable fit_predict(train_idx, pred_idx, y_train) -> predictions at pred_idx,
        trained on (global) train_idx with encoded labels y_train. Must treat the training set
        symmetrically (eq. (7)). If None, GBLUP with the exact one-eigendecomposition LOO shortcut.
    encoding : "binary" (T = 1{y > c}, paper default) or "positive" (T = (y - c)_+).
    vc : only for the default GBLUP: "full" | "loo" | float delta (see module docstring).
    loo : True = Algorithm 2 (leave-one-out training); False = Non-LOO variant (one fit, valid,
        usually less powerful).
    return_details : also return dict with p-values, predictions and the number of model fits.

    Returns
    -------
    Boolean mask over te_idx (selected candidates), and the details dict if requested.
    """
    K = np.asarray(K, float); n = K.shape[0]
    lab = np.asarray(lab_idx, int).ravel(); te = np.asarray(te_idx, int).ravel()
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1)")
    if lab.size == 0:
        raise ValueError("need at least one labelled line")
    allidx = np.concatenate([lab, te])
    if np.unique(allidx).size != allidx.size or allidx.min() < 0 or allidx.max() >= n:
        raise ValueError("lab_idx and te_idx must be disjoint, unique, valid indices into K")
    y = np.asarray(y, float)
    if y.shape[0] == n:
        y_lab = y[lab]
    elif y.shape[0] == lab.size:
        y_lab = y
    else:
        raise ValueError("y must have length n or len(lab_idx)")
    if not np.all(np.isfinite(y_lab)):
        raise ValueError("labelled phenotypes must be finite")
    c_arr = np.broadcast_to(np.asarray(c, float), (n,)) if np.ndim(c) == 0 else np.asarray(c, float)
    if c_arr.shape != (n,):
        raise ValueError("c must be scalar or length n")
    c_lab, c_te = c_arr[lab], c_arr[te]
    m, nl = te.size, lab.size
    if m == 0:
        out = np.zeros(0, bool)
        return (out, dict(pvalues=np.zeros(0), n_fits=0)) if return_details else out

    # Step 1: encoded training labels with all-test null imputation (Algorithm 2, line 2)
    yT = np.concatenate([encode(y_lab, c_lab, encoding), encode(c_te, c_te, encoding)])
    N = nl + m

    # Step 2: (leave-one-out) predictions mu_l(X_l) for every calibration and candidate point
    if fit_predict is None:
        Kaug = K[np.ix_(allidx, allidx)]
        if vc == "loo":
            fp = gblup_fit_predict(K, delta=None)
            mu, n_fits = _generic(fp, allidx, yT, loo), (N if loo else 1)
            delta = None
        else:
            delta = _reml_delta(Kaug, yT) if vc == "full" else float(vc)
            if not delta > 0:
                raise ValueError("vc must be 'full', 'loo' or a positive float")
            if loo:
                mu = gblup_loo_predictions(Kaug, yT, delta)
            else:
                mu = gblup_fit_predict(K, delta)(allidx, allidx, yT)
            n_fits = 1  # one eigendecomposition (+ one REML search if vc == "full")
    else:
        mu, n_fits, delta = _generic(fit_predict, allidx, yT, loo), (N if loo else 1), None
    mu_lab, mu_te = mu[:nl], mu[nl:]

    # Step 3: clipped scores (M = +inf); Step 4: conformal p-values eq. (4)
    V = np.where(y_lab > c_lab, np.inf, -mu_lab)
    Vhat = -mu_te
    Vs = np.sort(V)
    p = (1.0 + np.searchsorted(Vs, Vhat, side="right")) / (nl + 1.0)

    # Step 5: BH (Algorithm 2, line 10; Prop. 4.5)
    sel = bh(p, alpha)
    if return_details:
        return sel, dict(pvalues=p, mu_lab=mu_lab, mu_te=mu_te, n_fits=n_fits, delta=delta)
    return sel


def _generic(fit_predict, allidx, yT, loo):
    N = allidx.size
    if not loo:
        return np.asarray(fit_predict(allidx, allidx, yT), float).ravel()
    mu = np.empty(N); keep = np.ones(N, bool)
    for l in range(N):
        keep[l] = False
        mu[l] = np.asarray(fit_predict(allidx[keep], allidx[l:l + 1], yT[keep]), float).ravel()[0]
        keep[l] = True
    return mu
