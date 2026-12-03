"""Pooling a small random labelled sample of the new (test) group with source calibration lines.

Choi, S. (2026). Conformal Selection under Prevalence Shift: FDR Bounds and Finite Calibration.
arXiv:2606.22336 (v2, 22 Nov 2026). Equation / result numbers below refer to v2.

Paper notation -> breeding setting
    source calibration sample (n labelled units, K nulls)   -> historical calibration lines of other groups
    random pilot from the test population (b labels, B nulls) -> m_loc phenotyped lines of the new group
    test pool (m unlabelled candidates)                        -> unphenotyped candidates of the new group
    score g(x), larger = more promising                        -> prediction mu_hat
    null Z = 0                                                 -> y <= c (not superior); target: y > c
    nominal FDR level q                                        -> alpha

Implemented procedure (Section 4 and Section 5.4, Algorithm 1):
    * pooled null-reference p-value, eq. (10):
          p_j^+ = (1 + #{source nulls with score >= s_j} + #{pilot nulls with score >= s_j}) / (K + B + 1)
      (conservative ties: equal scores count against selection; the paper's "conservative" convention);
    * pilot level, eq. (3):  alpha(B) = min{1, q (b + 1) / (B + 1)};
    * mode="corrected" (default; Corollary 5, "FDR control and containment after level correction"):
          BH on p_j^+ at alpha_corr = alpha(B) (B + 1) / (K + B + 1).
      Controls FDR <= r E[alpha(B)] <= q for ARBITRARY source null scores (no agreement between source and
      test null-score distributions needed; Prop. 5 eq. (19)-(20) with the inflation factor cancelled),
      but the selection is always a subset of pilot-only clipped cfBH (mode="pilot_only").
    * mode="matched" ("Pooled pilot add-one", Algorithm 1; Proposition 3, eq. (11)): BH on p_j^+ at alpha(B).
      FDR <= q only if source and test null-score distributions agree; otherwise bounded by eq. (20).
    * mode="pilot_only" ("Pilot-only clipped cfBH", eq. (12), Corollary 3): BH on the pilot-only null-reference
      p-values u_j at alpha(B) (source lines ignored).

The FDR guarantees average over the random pilot (B ~ Bin(b, r)); they do not hold for every realised pilot.
They require the pilot to be a random sample of the test group, drawn independently of (and separate from) the
candidates, a fixed pilot size b, and a score fitted independently of pilot and test lines.

Resolution caveat (follows from eq. (3) and Corollary 5): in "corrected" and "pilot_only" modes a nonempty BH
selection of size R requires 1 <= alpha(B) (B + 1) R / m <= q (b + 1) R / m, i.e. R >= m / (q (b + 1)).
Hence nothing can be selected if q (b + 1) < 1 (e.g. alpha = 0.1 needs b >= 9 local lines), and any nonempty
selection contains at least ceil(m / (q (b + 1))) candidates.
"""
from __future__ import annotations
import numpy as np
from scipy.stats import binom
from .conformal import bh

MODES = ("corrected", "matched", "pilot_only")


def _null_ref_pvalues(null_scores, test_scores):
    """Conservative null-reference p-values, eq. (1)/(10): (1 + #{null score >= s_j}) / (k + 1)."""
    s0 = np.sort(np.asarray(null_scores, float)); st = np.asarray(test_scores, float)
    n_ge = s0.size - np.searchsorted(s0, st, side="left")
    return (1.0 + n_ge) / (s0.size + 1.0)


def pilot_level(alpha, b, B):
    """alpha(B) = min{1, q (b + 1) / (B + 1)}, eq. (3)."""
    return min(1.0, alpha * (b + 1.0) / (B + 1.0))


def pooled_select(src_y, src_scores, loc_y, loc_scores, test_scores, c, alpha, mode="corrected",
                  return_details=False):
    """Conformal selection pooling source calibration lines with a random local (pilot) sample, Choi (2026).

    Parameters
    ----------
    src_y, src_scores : phenotypes and predictions mu_hat of the source calibration lines (other groups).
                        Only lines with y <= c (nulls, K of them) enter; targets are ignored.
    loc_y, loc_scores : phenotypes and predictions of the b = m_loc randomly sampled, phenotyped lines of the new
                        group (pilot; B nulls). b = 0 is allowed.
    test_scores       : predictions of the m candidates of the new group (disjoint from the pilot).
    c, alpha          : superiority threshold (null H_j: y_j <= c) and nominal FDR level q.
    mode              : "corrected" (Corollary 5; default), "matched" (Algorithm 1 pooled pilot add-one,
                        Proposition 3) or "pilot_only" (eq. (12), Corollary 3). See module docstring.

    Returns
    -------
    Boolean mask over test candidates; with return_details=True also a dict with p-values, K, B, b, the pilot
    level alpha(B) and the BH level actually used.

    Edge cases: with b = 0 (no local lines) alpha(B) = alpha; "corrected" and "pilot_only" then select nothing
    (q (b + 1) < 1), and "matched" reduces to source null-reference BH (cfBH0) at level alpha. An empty test set
    returns an empty mask.
    """
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    src_y = np.asarray(src_y, float); src_s = np.asarray(src_scores, float)
    loc_y = np.asarray(loc_y, float).reshape(-1); loc_s = np.asarray(loc_scores, float).reshape(-1)
    test_s = np.asarray(test_scores, float).reshape(-1)
    if src_y.shape != src_s.shape or loc_y.shape != loc_s.shape:
        raise ValueError("y and score arrays must have equal shapes")
    if not 0 < alpha < 1:
        raise ValueError("alpha must lie in (0, 1)")
    src0 = src_s[src_y <= c]; loc0 = loc_s[loc_y <= c]
    K, B, b = src0.size, loc0.size, loc_y.size
    a_B = pilot_level(alpha, b, B)
    if mode == "pilot_only":
        p = _null_ref_pvalues(loc0, test_s); level = a_B                       # eq. (12), Corollary 3
    else:
        p = _null_ref_pvalues(np.r_[src0, loc0], test_s)                       # eq. (10)
        level = a_B if mode == "matched" else a_B * (B + 1.0) / (K + B + 1.0)  # Alg. 1 / Corollary 5
    sel = bh(p, level)
    if return_details:
        return sel, dict(pvalues=p, K=K, B=B, b=b, alpha_B=a_B, level=level, mode=mode)
    return sel


# ----------------------------------------------------------------------------------------------------------------
# computable FDR upper bounds (population-level: they need the null proportions p (source) and r (test))
# ----------------------------------------------------------------------------------------------------------------
def fdr_bound_clipped(n, p, r, q):
    """Proposition 1, eq. (5): source-only clipped cfBH (Jin & Candes 2023, = gscs.selection.cs up to ties) under
    prevalence shift with matching null-score distributions:
        FDR_clip <= r E[min{1, q (n + 1) / (K + 1)}],  K ~ Bin(n, p)   (returned, exact sum over K).
    Large-n limit eq. (6): r min{1, q / p}; exceeds q iff r > max{p, q}."""
    k = np.arange(n + 1)
    return float(r * np.sum(binom.pmf(k, n, p) * np.minimum(1.0, q * (n + 1.0) / (k + 1.0))))


def fdr_bound_pilot(b, r, q):
    """Proposition 3 eq. (11) / Corollary 3 eq. (13) / Corollary 5: r E[min{1, q (b + 1) / (B + 1)}], B ~ Bin(b, r).
    Valid for mode="matched" (if null-score distributions agree), "pilot_only" and "corrected" (any source)."""
    B = np.arange(b + 1)
    return float(r * np.sum(binom.pmf(B, b, r) * np.minimum(1.0, q * (b + 1.0) / (B + 1.0))))


def fdr_bound_pooled_unmatched(n, p, b, r, q):
    """Proposition 5, eq. (20): worst-case FDR of mode="matched" (BH on p_j^+ at alpha(B)) when the source null
    scores are arbitrary (no agreement with test null scores), K ~ Bin(n, p) independent of B ~ Bin(b, r):
        FDR <= r E[ 1{alpha(B) = 1} + 1{alpha(B) < 1} alpha(B) (K + B + 1) / (B + 1) ].
    May exceed 1 (then uninformative). Paper check: (n, p, r, q) = (999, .2, .8, .1) gives 0.3479 (b = 100),
    0.1499 (b = 500)."""
    K = np.arange(n + 1); pk = binom.pmf(K, n, p)
    EK = float(np.sum(pk * K))
    tot = 0.0
    for B in range(b + 1):
        a = min(1.0, q * (b + 1.0) / (B + 1.0))
        term = 1.0 if a >= 1.0 else a * (EK + B + 1.0) / (B + 1.0)  # linear in K -> use E[K]
        tot += binom.pmf(B, b, r) * term
    return float(r * tot)
