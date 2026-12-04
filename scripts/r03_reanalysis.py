#!/usr/bin/env python3
"""Reanalysis for review R03 (post hoc; stored E15/E16 rows only, no new access to locked data).

Outputs (results/release/):
  r03_groups.csv         target groups and units per dataset (E15, E16), m = 10 and 20       (R03-05)
  r03_e15_cluster.csv    FDR/power with target-group cluster-bootstrap intervals, dataset-weighted estimates,
                         unit-level part of the validity criterion and the full three-part verdict    (R03-05, R03-03)
  r03_e15_paired.csv     paired power differences vs LGO-CS: dataset two-stage bootstrap p, Holm over all 20
                         E15 comparisons, exact sign test over dataset means, number of datasets with a gain (R03-04)
  r03_ceiling.csv        per-partition conditional ceiling (share of partitions with non-zero conditional power,
                         its mean) and the marginal ceiling for the score without and with the pilot      (R03-01/02)
  r03_e2_sizes.csv       share of E2 new groups (release) large enough to host a pilot of m = 5, 10, 20   (R03-08)
"""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "scripts"))
from oracle_frontier import curves   # noqa: E402

OUT = ROOT / "results" / "release"; B = 2000
U = ["dataset", "trait", "grouping"]; G = ["dataset", "grouping", "target"]


def load(exp):
    parts = []
    for f in sorted(glob.glob(str(OUT / exp / "*.csv.gz"))):
        try:
            parts.append(pd.read_csv(f))
        except pd.errors.EmptyDataError:
            pass
    d = pd.concat(parts, ignore_index=True); d["target"] = d.target.astype(str); return d


def cell_table(g, col):
    """Mean of col per (unit, target group); the unit estimate is the mean over its cells (equal reps per cell)."""
    return g.groupby(U + ["target"])[col].mean().reset_index()


def unit_mean(cells, col):
    return cells.groupby(U)[col].mean().mean()


def group_boot(g, col, rng):
    """Cluster bootstrap over distinct target groups (all traits and partitions of a group move together)."""
    cells = cell_table(g, col).dropna(subset=[col])
    gid = pd.factorize(cells.dataset + "|" + cells.grouping + "|" + cells.target)[0]
    uid = pd.factorize(cells.dataset + "|" + cells.trait + "|" + cells.grouping)[0]
    v = cells[col].values; members = [np.nonzero(gid == k)[0] for k in range(gid.max() + 1)]
    bs = []
    for _ in range(B):
        idx = np.concatenate([members[k] for k in rng.integers(0, len(members), len(members))])
        su = np.bincount(uid[idx], weights=v[idx], minlength=uid.max() + 1); n = np.bincount(uid[idx], minlength=uid.max() + 1)
        bs.append((su[n > 0] / n[n > 0]).mean())
    return np.percentile(bs, [2.5, 97.5])


def unit_violation_share(g, a, rng):
    """Share of units whose own 95% bootstrap interval of the FDR (over partitions) lies entirely above alpha."""
    v = []
    for _, u in g.groupby(U):
        x = u.fdp.values; lo = np.percentile(x[rng.integers(0, len(x), (B, len(x)))].mean(1), 2.5); v.append(lo > a)
    return float(np.mean(v))


def holm(p):
    p = np.asarray(p); o = np.argsort(p); adj = np.empty(len(p)); run = 0.0
    for i, j in enumerate(o):
        run = max(run, min(1.0, (len(p) - i) * p[j])); adj[j] = run
    return adj


def main():
    rng = np.random.default_rng(20261205)
    # --- groups per dataset (R03-05) and E2 group sizes (R03-08)
    rows = []
    for exp in ("e15", "e16"):
        d = load(exp); t = d[(d.rule == "LGO-CS") & (d.alpha == 0.2)]
        for (m, ds), g in t.groupby(["m", "dataset"]):
            rows.append(dict(exp=exp, m=m, dataset=ds, units=g[U].drop_duplicates().shape[0],
                             target_groups=g[G].drop_duplicates().shape[0], partitions=len(g),
                             median_candidates=float(g.m_cand.median())))
    gr = pd.DataFrame(rows); gr.to_csv(OUT / "r03_groups.csv", index=False)

    PLANT = ["wheatG", "rice", "pine", "barley", "bean", "lentil", "soybean"]
    fs = glob.glob(str(ROOT / "results/runs/E2/*/release/*/*/metrics.csv.gz"))
    r = pd.concat([pd.read_csv(f, usecols=["dataset", "rule", "alpha", "q", "m", "rep", "trait", "grouping"]) for f in fs], ignore_index=True)
    r = r[r.dataset.isin(PLANT) & (r.rule == "truncation") & (r.alpha == 0.2) & (r.q == 0.2)].drop_duplicates(["dataset", "trait", "grouping", "rep"])
    pd.DataFrame([dict(m=m, share_partitions_ge_m_plus_15=float((r.m >= m + 15).mean()), median_candidates=float(r.m.median()),
                       partitions=len(r)) for m in (5, 10, 20)]).to_csv(OUT / "r03_e2_sizes.csv", index=False)

    # --- E15 cluster intervals, dataset weighting, full validity criterion (R03-03/05)
    d = load("e15"); d["nonempty"] = d.nsel > 0
    S = []
    for (rule, a, m), g in d.groupby(["rule", "alpha", "m"]):
        u = g.groupby(U).agg(fdp=("fdp", "mean"), power=("power", "mean"))
        f, p = u.fdp.mean(), u.power.mean()
        flo, fhi = group_boot(g, "fdp", rng); plo, phi = group_boot(g.dropna(subset=["power"]), "power", rng)
        dsw = u.groupby(level=0).mean()
        viol = unit_violation_share(g, a, rng)
        S.append(dict(rule=rule, alpha=a, m=m, units=len(u), target_groups=g[G].drop_duplicates().shape[0],
                      FDR=f, FDR_glo=flo, FDR_ghi=fhi, power=p, power_glo=plo, power_ghi=phi,
                      FDR_dsw=dsw.fdp.mean(), power_dsw=dsw.power.mean(), share_units_ci_above_alpha=viol,
                      valid_full=bool(f <= a and fhi <= a + 0.02 and viol <= 0.05)))
    S = pd.DataFrame(S); S.to_csv(OUT / "r03_e15_cluster.csv", index=False)

    # --- paired comparisons: bootstrap p, Holm, exact sign test over datasets (R03-04)
    P = []
    for m in sorted(d.m.unique()):
        for a in sorted(d.alpha.unique()):
            base = d[(d.rule == "LGO-CS") & (d.alpha == a) & (d.m == m)].groupby(U).power.mean()
            for r in ["PPA-PM", "PPA", "PM-LGO", "PM-LGO-FE", "OFF-LGO"]:
                u = d[(d.rule == r) & (d.alpha == a) & (d.m == m)].groupby(U).power.mean()
                dp = (u - base).dropna()
                by = {ds: g.values for ds, g in dp.groupby(level=0)}; keys = list(by); bs = []
                for _ in range(B):
                    bs.append(np.concatenate([rng.choice(by[k], len(by[k])) for k in rng.choice(keys, len(keys))]).mean())
                bs = np.array(bs); pb = float(min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean())))
                dsm = dp.groupby(level=0).mean(); npos = int((dsm > 0).sum())
                ps = float(binomtest(npos, len(dsm), 0.5).pvalue) if len(dsm) else np.nan
                P.append(dict(rule=r, alpha=a, m=m, units=len(dp), datasets=len(dsm), d_power=dp.mean(),
                              d_power_dsw=dsm.mean(), datasets_gain=npos, p_boot=pb, p_sign_exact=ps))
    P = pd.DataFrame(P); P["p_holm20"] = holm(P.p_boot.values)
    P.to_csv(OUT / "r03_e15_paired.csv", index=False)

    # --- ceilings (R03-01/02)
    C = []
    key = U + ["target", "rep"]
    for m in sorted(d.m.unique()):
        for score in ("TRUNC", "TRUNC-P"):
            base = d[(d.rule == score) & (d.alpha == 0.2) & (d.m == m) & (d.n_sup > 0) & d.pa.notna()].copy()
            base["pi"] = base.n_sup / base.m_cand
            cv = [curves(rh, pi) for rh, pi in zip(base.pa, base.pi)]
            F = np.array([c[0] for c in cv]); Pw = np.array([c[1] for c in cv])
            for a in (0.1, 0.2):
                cond = np.where(F <= a + 1e-12, Pw, 0).max(1)
                lo, hi = 0.0, 200.0
                for _ in range(60):
                    lam = (lo + hi) / 2; j = np.argmax(Pw - lam * F, 1); f = F[np.arange(len(j)), j].mean()
                    lo, hi = (lam, hi) if f > a else (lo, lam)
                j = np.argmax(Pw - hi * F, 1); i = np.arange(len(j))
                row = dict(m=m, alpha=a, score=score, partitions=len(base), share_all_partitions=len(base) / len(d[(d.rule == score) & (d.alpha == 0.2) & (d.m == m)]),
                           cond_share_nonzero=float((cond > 0).mean()), cond_mean_power=float(cond.mean()),
                           marg_FDR=float(F[i, j].mean()), marg_power=float(Pw[i, j].mean()))
                for r in ["LGO-CS", "PM-LGO", "PPA-PM"]:
                    g = d[(d.rule == r) & (d.alpha == a) & (d.m == m)].merge(base[key], on=key)
                    row[f"{r}_power"] = g.power.mean(); row[f"{r}_FDR"] = g.fdp.mean()
                    row[f"{r}_share_of_marg"] = g.power.mean() / row["marg_power"]
                C.append(row)
    pd.DataFrame(C).to_csv(OUT / "r03_ceiling.csv", index=False)
    pd.set_option("display.width", 250)
    for f in ("r03_groups", "r03_e2_sizes", "r03_e15_cluster", "r03_e15_paired", "r03_ceiling"):
        print(f); print(pd.read_csv(OUT / f"{f}.csv").round(3).to_string(index=False)); print()


def ratio_boot(g, col, cl, rng):
    """Partition-weighted mean of col with a cluster bootstrap over cl (ratio of resampled sums)."""
    g = g.dropna(subset=[col]); k = pd.factorize(g[cl].astype(str).agg("|".join, axis=1))[0]
    s = np.bincount(k, weights=g[col].values); n = np.bincount(k).astype(float)
    i = rng.integers(0, len(s), (B, len(s))); bs = s[i].sum(1) / n[i].sum(1)
    return g[col].mean(), *np.percentile(bs, [2.5, 97.5])


def dev_ci():
    """R03-03: cluster-bootstrap intervals (clusters = distinct target groups; in simulation dataset x target) for the
    development-pool and simulation estimates, and the share of clusters whose FDR exceeds alpha."""
    rng = np.random.default_rng(20261206); EX = ROOT / "results" / "exploratory"
    specs = {"B": ("sim_v1.csv.gz", ["h2", "tau2"], ["dataset", "target"]),
             "B2": ("sim_v2_nonnormal.csv.gz", ["noise", "tau2"], ["dataset", "target"]),
             "C": (["pilot_v5_msize.csv.gz", "pilot_v6_msize.csv.gz"], ["m"], ["dataset", "grouping", "target"]),
             "D": ("bias_v1.csv.gz", ["design"], ["dataset", "grouping", "target"]),
             "v7": ("pilot_v7.csv", ["m"], ["dataset", "grouping", "target"])}
    for name, (fs, by, cl) in specs.items():
        fs = [fs] if isinstance(fs, str) else fs
        if not all((EX / f).exists() for f in fs):
            continue
        d = pd.concat([pd.read_csv(EX / f) for f in fs], ignore_index=True)
        if name == "C":
            d = d.drop_duplicates(["rule", "alpha", "dataset", "trait", "grouping", "target", "m", "rep"])
        rows = []
        for key, g in d.groupby(by + ["rule", "alpha"]):
            r = dict(zip(by + ["rule", "alpha"], key))
            r["FDR"], r["FDR_lo"], r["FDR_hi"] = ratio_boot(g, "fdp", cl, rng)
            r["power"], r["power_lo"], r["power_hi"] = ratio_boot(g, "power", cl, rng)
            cm = g.groupby(cl).fdp.mean(); r["clusters"] = len(cm); r["share_clusters_fdr_above_alpha"] = float((cm > r["alpha"]).mean())
            r["valid"] = bool(r["FDR"] <= r["alpha"] and r["FDR_hi"] <= r["alpha"] + 0.02)
            if "n_sup_pilot" in g:   # Amendment 12: pilot-credited power (all superior lines of the group, pilot included)
                tot = g.n_sup + g.n_sup_pilot; ok = tot > 0
                r["power_pilot_credit"] = float(((g.ntp + g.n_sup_pilot)[ok] / tot[ok]).mean())
            rows.append(r)
        pd.DataFrame(rows).to_csv(EX / f"r03_ci_{name}.csv", index=False)
        print(name, len(rows), "rows")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        dev_ci()
    else:
        main()
