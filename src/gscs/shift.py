"""Genetic structure and covariate-shift utilities (genotype-only; never uses phenotypes)."""
from __future__ import annotations
import numpy as np
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression


def pcs(X, k=10):
    """Top-k principal components of centred genotypes (genotype-only, so transductive use is legitimate)."""
    Z = X - X.mean(0)
    U, s, _ = np.linalg.svd(Z, full_matrices=False)
    return U[:, :k] * s[:k]


def genetic_clusters(X, k=5, seed=0, npc=10):
    """k-means on top PCs -> genetic cluster label per line (proxy for families / subpopulations)."""
    P = pcs(X, npc)
    return KMeans(n_clusters=k, n_init=20, random_state=seed).fit_predict(P)


def density_ratio_weights(P_cal, P_test, C=1.0, clip=20.0):
    """w(x) ∝ dQ/dP estimated by a probabilistic classifier (test=1 vs calibration=0) on genomic PCs.
    Weights are normalised so the calibration weights have mean 1 and then capped at `clip`."""
    Xc = np.vstack([P_cal, P_test]); lab = np.r_[np.zeros(len(P_cal)), np.ones(len(P_test))]
    mu, sd = Xc.mean(0), Xc.std(0) + 1e-9
    clf = LogisticRegression(C=C, max_iter=2000).fit((Xc - mu) / sd, lab)
    pr = clf.predict_proba((Xc - mu) / sd)[:, 1].clip(1e-6, 1 - 1e-6)
    w = pr / (1 - pr) * (len(P_cal) / len(P_test))
    w_cal, w_test = w[: len(P_cal)], w[len(P_cal):]
    s = w_cal.mean(); w_cal, w_test = w_cal / s, w_test / s
    return np.minimum(w_cal, clip), np.minimum(w_test, clip)
