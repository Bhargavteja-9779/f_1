#!/usr/bin/env python3
"""Pre-registered analysis (PREREGISTRATION.md §6). Reads results/runs/**/metrics.csv.gz for one scope
('dev' or 'release') and writes results/<scope>/raw_results.csv.gz, unit_summary.csv, statistics.json.

Units: dataset x trait x grouping (x target group for E3). Replicate = one partition.
- Unit FDR = mean FDP over replicates, 95% percentile bootstrap CI over replicates (2,000).
- Pooled FDR/power = mean over units; 95% CI by bootstrap over units (2,000).
- Validity: pooled FDR <= alpha and pooled upper CI <= alpha + 0.02 and share of units with CI lower bound > alpha <= 5%.
- Paired power comparisons: per unit mean paired difference (same replicates); Wilcoxon signed-rank across units; Holm."""
import argparse, glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs import data as gdata  # noqa: E402
EXTERNAL = []

ROOT = Path(__file__).resolve().parents[1]
B = 2000


def load(scope, exps):
    fs = []
    for e in exps:
        fs += glob.glob(str(ROOT / "results" / "runs" / e / "*" / scope / "*" / "*" / "metrics.csv.gz"))
    dfs = [pd.read_csv(f) for f in fs]
    dfs = [d for d in dfs if len(d)]
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()


def boot_mean(x, rng, b=B):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    bs = rng.choice(x, (b, len(x))).mean(1)
    return float(x.mean()), float(np.quantile(bs, .025)), float(np.quantile(bs, .975))


def unit_summary(d, keys, rng):
    rows = []
    for k, g in d.groupby(keys, dropna=False):
        f, lo, hi = boot_mean(g.fdp.values, rng, B)   # B = 2,000 as pre-registered (was 500 until Deviation 6)
        ne = g[g.nsel > 0]
        rows.append(dict(zip(keys, k if isinstance(k, tuple) else (k,)), fdr=f, fdr_lo=lo, fdr_hi=hi,
                         power=float(np.nanmean(g.power)), nsel=float(g.nsel.mean()), seldiff=float(g.seldiff.mean()),
                         prop_empty=float((g.nsel == 0).mean()), n_rep=len(g),
                         # Amendment 3 (post hoc, review R00-01): error of the lists actually returned
                         cfdp=float(ne.fdp.mean()) if len(ne) else np.nan,
                         nsel_nonempty=float(ne.nsel.median()) if len(ne) else np.nan))
    return pd.DataFrame(rows)


def pooled(us, by, rng):
    out = []
    for k, g in us.groupby(by, dropna=False):
        f, lo, hi = boot_mean(g.fdr.values, rng)
        p, plo, phi = boot_mean(g.power.values, rng)
        a = g.alpha.iloc[0]
        viol = float((g.fdr_lo > a).mean())
        valid = bool(f <= a and hi <= a + 0.02 and viol <= 0.05)
        extra = {}
        if "cfdp" in g:   # Amendment 3: conditional (positive) FDR over units that ever returned a list
            cf, clo, chi = boot_mean(g.cfdp.values, np.random.default_rng(20261202))   # own stream: existing intervals unchanged
            extra = dict(cfdr=cf, cfdr_lo=clo, cfdr_hi=chi, units_nonempty=int(g.cfdp.notna().sum()),
                         share_units_cfdp_above_alpha=float((g.cfdp.dropna() > a).mean()) if g.cfdp.notna().any() else np.nan,
                         nsel_nonempty_median=float(np.nanmedian(g.nsel_nonempty)) if g.nsel_nonempty.notna().any() else np.nan)
        out.append(dict(zip(by, k if isinstance(k, tuple) else (k,)), units=len(g), fdr=f, fdr_lo=lo, fdr_hi=hi, power=p, power_lo=plo,
                        power_hi=phi, share_units_ci_above_alpha=viol, valid=valid, seldiff=float(g.seldiff.mean()),
                        prop_empty=float(g.prop_empty.mean()), **extra))
    return pd.DataFrame(out)


def add_e5_ci(d5, g5, rng, b=B):
    """95% CIs for the E5 summary by a cluster bootstrap over datasets: resample datasets with replacement and
    recompute the row-weighted mean FDP (power) of the setting. Point estimates are those of the plain mean."""
    keys = ["design", "h2", "arch", "truth", "rule", "alpha"]
    ci = []
    for k, g in d5[d5.rule.isin(g5.rule.unique())].groupby(keys):
        per = g.groupby("dataset").agg(sf=("fdp", "sum"), sp=("power", "sum"), n=("fdp", "size"), npow=("power", "count"))
        idx = rng.integers(0, len(per), (b, len(per)))
        sf, sp, n, npw = (per[c].to_numpy()[idx].sum(1) for c in ("sf", "sp", "n", "npow"))
        bf, bp = sf / n, np.divide(sp, npw, out=np.full(b, np.nan), where=npw > 0)
        ci.append(dict(zip(keys, k), fdr_lo=np.quantile(bf, .025), fdr_hi=np.quantile(bf, .975),
                       power_lo=np.nanquantile(bp, .025), power_hi=np.nanquantile(bp, .975), datasets=len(per)))
    return g5.merge(pd.DataFrame(ci), on=keys, how="left")


def paired(d, unit_keys, a_rule, b_rule, rng):
    x = d[d.rule == a_rule].set_index(unit_keys + ["rep"])["power"]
    y = d[d.rule == b_rule].set_index(unit_keys + ["rep"])["power"]
    j = pd.concat([x.rename("a"), y.rename("b")], axis=1).dropna()
    if j.empty:
        return None
    u = (j.a - j.b).groupby(level=list(range(len(unit_keys)))).mean()
    if len(u) < 3 or np.allclose(u, 0):
        return dict(n_units=len(u), median_diff=float(u.median()) if len(u) else np.nan, p=np.nan)
    stat, p = wilcoxon(u.values)
    bs = [np.median(rng.choice(u.values, len(u))) for _ in range(B)]
    # Hodges-Lehmann estimate (the location estimate matching the Wilcoxon test); separate stream (review R00-15)
    r2 = np.random.default_rng(20261205); x = u.values; i, j = np.triu_indices(len(x))
    hl = float(np.median((x[i] + x[j]) / 2))
    hb = []
    for _ in range(500):
        y = r2.choice(x, len(x)); hb.append(np.median((y[i] + y[j]) / 2))
    return dict(n_units=int(len(u)), median_diff=float(u.median()), mean_diff=float(u.mean()),
                ci_lo=float(np.quantile(bs, .025)), ci_hi=float(np.quantile(bs, .975)), p=float(p),
                hl=hl, hl_lo=float(np.quantile(hb, .025)), hl_hi=float(np.quantile(hb, .975)))


def holm(ps):
    keys = [k for k, v in ps.items() if v is not None and not np.isnan(v)]
    order = sorted(keys, key=lambda k: ps[k]); m = len(order); adj = {}; run = 0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[k])); adj[k] = run
    return adj


def main():
    global EXTERNAL
    ap = argparse.ArgumentParser(); ap.add_argument("--scope", default="dev"); a = ap.parse_args()
    EXTERNAL = list(gdata.EXTERNAL) if a.scope == "release" else []
    rng = np.random.default_rng(20261130)
    out = ROOT / "results" / a.scope; out.mkdir(parents=True, exist_ok=True)
    stats = {"scope": a.scope, "bootstrap": B}
    d12 = load(a.scope, ["E1", "E2"])
    if len(d12):
        d12["grouping"] = d12["grouping"].fillna("none")
        d12.to_csv(out / "raw_results_E1E2.csv.gz", index=False, compression="gzip")
        uk = ["exp", "dataset", "trait", "grouping", "design", "model", "rule", "alpha", "q"]
        us_full = unit_summary(d12, uk, rng); us_full.to_csv(out / "unit_summary_E1E2.csv", index=False)
        # Deviation 8: the pre-registered lock (data/LOCK.md) makes pig and oyster external, supplementary checks;
        # pooled (primary) estimates use the plant datasets only. Unit summaries above keep all datasets.
        us = us_full[~us_full.dataset.isin(EXTERNAL)]; d12 = d12[~d12.dataset.isin(EXTERNAL)]
        pl = pooled(us, ["exp", "design", "grouping", "rule", "alpha", "q"], rng); pl.to_csv(out / "pooled_E1E2.csv", index=False)
        pl_all = pooled(us, ["exp", "design", "rule", "alpha", "q"], rng); pl_all.to_csv(out / "pooled_E1E2_allgroupings.csv", index=False)
        pl_ds = pooled(us_full, ["exp", "design", "dataset", "rule", "alpha", "q"], rng); pl_ds.to_csv(out / "pooled_E1E2_by_dataset.csv", index=False)
        if EXTERNAL:   # all nine datasets, as reported before Deviation 8 (supplementary)
            pooled(us_full, ["exp", "design", "rule", "alpha", "q"], np.random.default_rng(20261204)).to_csv(
                out / "pooled_E1E2_allgroupings_with_external.csv", index=False)
        prim = pl_all[(pl_all.exp == "E2") & (pl_all.alpha == 0.2) & (pl_all.q == 0.2)]
        stats["primary_E2_alpha0.2_q0.2"] = prim.set_index("rule")[["fdr", "fdr_lo", "fdr_hi", "power", "power_lo", "power_hi", "valid", "units"]].to_dict("index")
        comps, ps = {}, {}
        for exp in ("E1", "E2"):
            for alpha in (0.1, 0.2):
                dd = d12[(d12.exp == exp) & (d12.alpha == alpha) & (d12.q == 0.2)]
                for other in ("bayesFDR", "CS-shared", "WCS-r", "WBH-r", "CS-z"):
                    if other == "CS-shared" and exp == "E1":
                        continue
                    r = paired(dd, ["dataset", "trait", "grouping"], "RM-CS", other, rng)
                    key = f"{exp}|alpha={alpha}|RM-CS vs {other}"
                    comps[key] = r; ps[key] = None if r is None else r.get("p")
                for a_rule, b_rule in (("LGO-CS", "RM-CS"), ("LGO-CS", "bayesFDR")):   # Amendment 1 (H2b)
                    r = paired(dd, ["dataset", "trait", "grouping"], a_rule, b_rule, rng)
                    key = f"{exp}|alpha={alpha}|{a_rule} vs {b_rule}"
                    comps[key] = r; ps[key] = None if r is None else r.get("p")
        adj = holm(ps)
        for k, v in comps.items():
            if v is not None:
                v["p_holm"] = adj.get(k, np.nan)
        stats["paired_power_comparisons"] = comps
        h1 = pl_all[(pl_all.alpha == 0.2) & (pl_all.q == 0.2) & pl_all.rule.isin(["truncation", "plugin"])]
        stats["H1_truncation_plugin"] = h1.set_index(["exp", "rule"])[["fdr", "fdr_lo", "fdr_hi", "power"]].reset_index().to_dict("records")
    d3 = load(a.scope, ["E3"])
    if len(d3):
        d3.to_csv(out / "raw_results_E3.csv.gz", index=False, compression="gzip")
        us3 = unit_summary(d3, ["dataset", "trait", "grouping", "target", "design", "rule", "alpha", "q"], rng)
        us3.to_csv(out / "unit_summary_E3.csv", index=False)
        s3 = []
        for k, g in us3[~us3.dataset.isin(EXTERNAL)].groupby(["design", "rule", "alpha", "q"]):   # Deviation 8
            s3.append(dict(design=k[0], rule=k[1], alpha=k[2], q=k[3], groups=len(g), mean_fdr=g.fdr.mean(),
                           p90_fdr=g.fdr.quantile(.9), share_groups_ci_above_alpha=float((g.fdr_lo > k[2]).mean()),
                           share_groups_fdr_above_alpha=float((g.fdr > k[2]).mean()), power=g.power.mean()))
        s3 = pd.DataFrame(s3); s3.to_csv(out / "summary_E3.csv", index=False)
        stats["E3_conditional"] = s3[(s3.alpha == 0.2) & (s3.q == 0.2)].to_dict("records")
    d5 = load(a.scope, ["E5"])
    if len(d5):
        d5.to_csv(out / "raw_results_E5.csv.gz", index=False, compression="gzip")
        d5 = d5[~d5.dataset.isin(EXTERNAL)]   # Deviation 8
        g5 = d5[d5.rule.isin(["RM-CS", "bayesFDR", "truncation", "CS-shared"])].groupby(
            ["design", "h2", "arch", "truth", "rule", "alpha"]).agg(fdr=("fdp", "mean"), power=("power", "mean")).reset_index()
        g5 = add_e5_ci(d5, g5, rng)   # Deviation 7: cluster-bootstrap CIs over datasets (point estimates unchanged)
        g5.to_csv(out / "summary_E5.csv", index=False)
        stats["E5_semisynthetic_alpha0.2"] = g5[g5.alpha == 0.2].to_dict("records")
    for e in ("E4", "E6"):
        d = load(a.scope, [e])
        if len(d):
            d["grouping"] = d["grouping"].fillna("none")
            us = unit_summary(d, ["dataset", "trait", "grouping", "design", "model", "rule", "alpha", "q"], rng)
            pe = pooled(us, ["design", "grouping", "model", "rule", "alpha", "q"], rng); pe.to_csv(out / f"pooled_{e}.csv", index=False)
            stats[f"{e}_alpha0.2_q0.2"] = pe[(pe.alpha == 0.2) & (pe.q == 0.2)].to_dict("records")
    (out / "statistics.json").write_text(json.dumps(stats, indent=1, default=float))
    print(json.dumps(stats.get("primary_E2_alpha0.2_q0.2", {}), indent=1, default=float))


if __name__ == "__main__":
    main()
