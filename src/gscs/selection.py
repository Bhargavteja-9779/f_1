"""Selection rules compared in the study. Each returns a boolean mask over candidates.

Target: select candidates whose phenotype exceeds threshold c, with FDR = E[#false / max(#selected,1)] <= alpha.
"""
from __future__ import annotations
import numpy as np
from scipy.stats import norm
from .conformal import bh, conformal_selection, weighted_conformal_selection, weighted_bh


def plugin(mu_test, c, **_):
    """Naive rule: select every candidate predicted above the threshold."""
    return np.asarray(mu_test) > c


def truncation(mu_test, prop, **_):
    """Common breeding practice: advance the top `prop` fraction by predicted value."""
    m = len(mu_test); k = max(1, int(round(prop * m)))
    sel = np.zeros(m, bool); sel[np.argsort(-np.asarray(mu_test))[:k]] = True
    return sel


def interval_rule(mu_test, var_test, c, alpha, **_):
    """Select if the lower one-sided (1-alpha) Gaussian prediction bound exceeds c (no multiplicity control)."""
    return np.asarray(mu_test) - norm.ppf(1 - alpha) * np.sqrt(var_test) > c


def bayes_fdr(mu_test, var_test, c, alpha, **_):
    """Bayesian FDR rule (Müller et al. 2004 style): rank by posterior null probability P(y <= c | data) under the
    GBLUP Gaussian predictive distribution; select the largest top set whose mean null probability <= alpha."""
    pnull = norm.cdf((c - np.asarray(mu_test)) / np.sqrt(var_test))
    order = np.argsort(pnull); run = np.cumsum(pnull[order]) / np.arange(1, len(order) + 1)
    k = np.nonzero(run <= alpha)[0]
    sel = np.zeros(len(pnull), bool)
    if k.size:
        sel[order[: k.max() + 1]] = True
    return sel


def cs(y_cal, mu_cal, mu_test, c, alpha, **_):
    return conformal_selection(y_cal, mu_cal, mu_test, c, alpha)[0]


def wcs(y_cal, mu_cal, mu_test, c, alpha, w_cal, w_test, **_):
    return weighted_conformal_selection(y_cal, mu_cal, w_cal, mu_test, w_test, c, alpha)[0]


def wbh(y_cal, mu_cal, mu_test, c, alpha, w_cal, w_test, **_):
    return weighted_bh(y_cal, mu_cal, w_cal, mu_test, w_test, c, alpha)[0]


def cs_z(y_cal, mu_cal, sd_cal, mu_test, sd_test, c, alpha, **_):
    """Relatedness-aware conformal selection: score s(x) = (c - mu(x)) / sd(x), where sd is the GBLUP
    predictive SD (larger for candidates weakly related to the training set)."""
    from .conformal import conformal_selection_score
    return conformal_selection_score(y_cal, (c - mu_cal) / sd_cal, (c - mu_test) / sd_test, c, alpha)[0]
