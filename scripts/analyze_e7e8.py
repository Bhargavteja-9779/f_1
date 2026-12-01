#!/usr/bin/env python3
"""Amendment 3 (post hoc) analyses of E7 and E8. Usage: python scripts/analyze_e7e8.py --scope release [--root results/runs]

Outputs in results/<scope>/ (pooled over the plant datasets, Deviation 8; units = dataset x trait x grouping):
  e7_frontier.csv   FDR and power of truncation at fixed fractions and of each alpha-controlled rule (E1/E2 designs)
  e7_matched.csv    each alpha-controlled rule against truncation of the same number of lines in the same partition:
                    FDR, FDR of returned lists, power, paired differences with unit and two-stage (dataset->unit) bootstrap
  e7_threshold.csv  RM-CS / LGO-CS with c from all non-candidate lines: pooled FDR, validity criterion
  e8_summary.csv    LGO-CS (and RM-CS from E5) FDR on phenotype vs genetic value by heritability; cluster bootstrap over datasets
"""
import argparse, glob, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gscs import data  # noqa: E402

B = 2000
PLANTS = list(data.DEV) + list(data.LOCKED)
RULES = ["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "interval"]


def load(root, scope, exp):
    fs = glob.glob(str(root / exp / "*" / scope / "*" / "*" / "metrics.csv.gz"))
    d = pd.concat([pd.read_csv(f) for f in fs if Path(f).stat().st_size], ignore_index=True) if fs else pd.DataFrame()
    if len(d):
        d["grouping"] = d["grouping"].fillna("none")
    return d


def boot(x, rng, b=B):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    bs = rng.choice(x, (b, len(x))).mean(1)
    return float(x.mean()), float(np.quantile(bs, .025)), float(np.quantile(bs, .975))


def boot2(u, col, rng, b=B):
    g = {k: v[col].dropna().to_numpy() for k, v in u.groupby("dataset")}
    g = {k: v for k, v in g.items() if len(v)}
    keys = list(g)
    if len(keys) < 2:
        return np.nan, np.nan
    out = [np.concatenate([rng.choice(g[k], len(g[k])) for k in rng.choice(keys, len(keys))]).mean() for _ in range(b)]
    return float(np.quantile(out, .025)), float(np.quantile(out, .975))


def unit_means(d, keys):
    """Per unit: FDR (mean FDP), FDR of returned lists (mean FDP over partitions with nsel > 0), power, share non-empty, mean list size."""
    g = d.groupby(keys)
    u = g.agg(fdr=("fdp", "mean"), power=("power", "mean"), p_ne=("nsel", lambda s: float((s > 0).mean())), nsel=("nsel", "mean")).reset_index()
    ne = d[d.nsel > 0].groupby(keys).fdp.mean().rename("cfdp").reset_index()
    return u.merge(ne, on=keys, how="left")


def frontier(d7, rng):
    d = d7[(d7.q == 0.2) & d7.dataset.isin(PLANTS)]
    rows = []
    trunc = d[d.rule.str.startswith("trunc")]
    rules = d[d.rule.isin(RULES)]
    for src, dd in (("truncation", trunc), ("rule", rules)):
        k = ["design", "dataset", "trait", "grouping", "rule", "alpha"]
        dd = dd.assign(alpha=dd.alpha.fillna(-1))
        u = unit_means(dd, k)
        for (des, rule, a), g in u.groupby(["design", "rule", "alpha"]):
            f = boot(g.fdr, rng); p = boot(g.power, rng); cf = boot(g.cfdp, rng)
            rows.append(dict(design=des, kind=src, rule=rule, alpha=None if a < 0 else a, units=len(g), fdr=f[0], fdr_lo=f[1], fdr_hi=f[2],
                             power=p[0], power_lo=p[1], power_hi=p[2], cfdr=cf[0], p_nonempty=float(g.p_ne.mean()), mean_nsel=float(g.nsel.mean())))
    return pd.DataFrame(rows)


def matched(d7, rng):
    d = d7[(d7.q == 0.2) & d7.dataset.isin(PLANTS) & d7.alpha.isin([0.1, 0.2])]
    keys = ["design", "dataset", "trait", "grouping", "rep", "target", "alpha"]
    d = d.assign(target=d["target"].astype(str) if "target" in d else "")
    rows = []
    for rule in RULES:
        a_ = d[d.rule == rule].set_index(keys)[["fdp", "power", "nsel"]]
        b_ = d[d.rule == f"matched:{rule}"].set_index(keys)[["fdp", "power", "nsel"]]
        j = a_.join(b_, lsuffix="_rule", rsuffix="_trunc", how="inner").reset_index()
        if j.empty:
            continue
        assert (j.nsel_rule == j.nsel_trunc).all(), "matched list sizes differ"
        j["d_fdp"] = j.fdp_rule - j.fdp_trunc; j["d_power"] = j.power_rule - j.power_trunc
        ne = j[j.nsel_rule > 0]
        uk = ["design", "dataset", "trait", "grouping", "alpha"]
        u = j.groupby(uk).agg(fdr_rule=("fdp_rule", "mean"), fdr_trunc=("fdp_trunc", "mean"), d_power=("d_power", "mean"),
                              power_rule=("power_rule", "mean"), power_trunc=("power_trunc", "mean")).reset_index()
        un = ne.groupby(uk).agg(cfdp_rule=("fdp_rule", "mean"), cfdp_trunc=("fdp_trunc", "mean"), d_cfdp=("d_fdp", "mean")).reset_index()
        u = u.merge(un, on=uk, how="left")
        for (des, a), g in u.groupby(["design", "alpha"]):
            r = dict(design=des, rule=rule, alpha=a, units=len(g), units_ne=int(g.d_cfdp.notna().sum()))
            for c in ("fdr_rule", "fdr_trunc", "cfdp_rule", "cfdp_trunc", "power_rule", "power_trunc", "d_cfdp", "d_power"):
                m, lo, hi = boot(g[c], rng); r[c] = m; r[c + "_lo"] = lo; r[c + "_hi"] = hi
            for c in ("d_cfdp", "d_power"):
                r[c + "_lo2"], r[c + "_hi2"] = boot2(g, c, rng)
            r["share_units_rule_better"] = float((g.d_cfdp.dropna() < 0).mean())
            rows.append(r)
    return pd.DataFrame(rows)


def threshold(d7, rng):
    d = d7[(d7.q == 0.2) & d7.dataset.isin(PLANTS) & d7.rule.isin(["RM-CS_cN", "LGO-CS_cN", "RM-CS", "LGO-CS"]) & d7.alpha.isin([0.1, 0.2])]
    rows = []
    for (des, rule, a), g in d.groupby(["design", "rule", "alpha"]):
        units = []
        for _, x in g.groupby(["dataset", "trait", "grouping"]):
            f = x.fdp.to_numpy(); lo = np.quantile(rng.choice(f, (B, len(f))).mean(1), .025)
            units.append(dict(dataset=x.dataset.iloc[0], fdr=f.mean(), lo=lo, power=float(np.nanmean(x.power)),
                              cfdp=float(x.fdp[x.nsel > 0].mean()) if (x.nsel > 0).any() else np.nan))
        u = pd.DataFrame(units)
        f = boot(u.fdr, rng); p = boot(u.power, rng); cf = boot(u.cfdp, rng); share = float((u.lo > a).mean())
        rows.append(dict(design=des, rule=rule, alpha=a, units=len(u), fdr=f[0], fdr_lo=f[1], fdr_hi=f[2], power=p[0], cfdr=cf[0],
                         share_units_ci_above_alpha=share, valid=bool(f[0] <= a and f[2] <= a + 0.02 and share <= 0.05)))
    return pd.DataFrame(rows)


def e8(d8, d5, rng):
    d = pd.concat([d8, d5[d5.rule == "RM-CS"]], ignore_index=True)
    d = d[(d.alpha == 0.2) & d.dataset.isin(PLANTS)]
    rows = []
    for (des, h2, arch, truth, rule), g in d.groupby(["design", "h2", "arch", "truth", "rule"]):
        per = g.groupby("dataset").agg(s=("fdp", "sum"), n=("fdp", "size"))
        idx = rng.integers(0, len(per), (B, len(per)))
        bf = per.s.to_numpy()[idx].sum(1) / per.n.to_numpy()[idx].sum(1)
        ne = g[g.nsel > 0]
        rows.append(dict(design=des, h2=h2, arch=arch, truth=truth, rule=rule, fdr=float(g.fdp.mean()), fdr_lo=float(np.quantile(bf, .025)),
                         fdr_hi=float(np.quantile(bf, .975)), power=float(g.power.mean()), cfdr=float(ne.fdp.mean()) if len(ne) else np.nan,
                         p_nonempty=float((g.nsel > 0).mean()), datasets=len(per)))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--scope", default="release"); ap.add_argument("--root", default=str(ROOT / "results" / "runs"))
    ap.add_argument("--out", default=None); a = ap.parse_args()
    root = Path(a.root); out = Path(a.out) if a.out else ROOT / "results" / a.scope; out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261206)
    d7 = load(root, a.scope, "E7")
    if len(d7):
        frontier(d7, rng).to_csv(out / "e7_frontier.csv", index=False)
        m = matched(d7, rng); m.to_csv(out / "e7_matched.csv", index=False)
        threshold(d7, rng).to_csv(out / "e7_threshold.csv", index=False)
        print(m[["design", "rule", "alpha", "fdr_rule", "fdr_trunc", "cfdp_rule", "cfdp_trunc", "d_cfdp", "d_cfdp_lo2", "d_cfdp_hi2"]].round(3).to_string())
    d8 = load(root, a.scope, "E8"); d5 = load(root, a.scope, "E5")
    if len(d8):
        e8(d8, d5, rng).to_csv(out / "e8_summary.csv", index=False)
    print("done")


if __name__ == "__main__":
    main()
