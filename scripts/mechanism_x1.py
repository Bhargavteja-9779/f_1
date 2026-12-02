#!/usr/bin/env python3
"""Exploratory analysis X1 (PREREGISTRATION Deviation 4): why does group-conditional FDR vary?
Development pool only (no locked data). For each E3 target group (dataset x trait x grouping x target) compute
  rel   = mean over target lines of the mean of their 5 largest genomic relationships with non-target lines
          (the relatedness statistic used by the weighted rules), and
  shift = (mean phenotype of target lines - mean of non-target lines) / SD of non-target lines,
then relate the group-level FDR (results/dev/unit_summary_E3.csv, design newgroup, alpha 0.2, q 0.2) to them.
Output: results/dev/mechanism_X1.csv (per group) and results/dev/mechanism_X1.json (Spearman rho, regression, bootstrap CIs)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gscs import bundle, data  # noqa: E402

RULES = ["RM-CS", "LGO-CS", "CS-shared", "bayesFDR", "truncation"]


def group_features():
    us = pd.read_csv(ROOT / "results" / "dev" / "unit_summary_E3.csv", dtype={"target": str})
    us = us[(us.design == "newgroup") & (us.alpha == 0.2) & (us.q == 0.2)]
    rows = []
    for ds in sorted(us.dataset.unique()):
        b = bundle.build(ds, part="dev")
        K = b["K"]; G = {"km10": b["clusters"]["km10"]}; G.update(bundle.real_groups(ds, b["ids"]))
        for (trait, gname, target), _ in us[us.dataset == ds].groupby(["trait", "grouping", "target"]):
            y = b["Y"][trait].values.astype(float); ok = ~np.isnan(y); grp = G[gname]
            tg = [int(t) for t in str(target).split("|")]
            te = np.nonzero(ok & np.isin(grp, tg))[0]; nt = np.nonzero(ok & ~np.isin(grp, tg))[0]
            k = min(5, len(nt))
            rel = float(np.sort(K[np.ix_(te, nt)], axis=1)[:, -k:].mean())
            shift = float((y[te].mean() - y[nt].mean()) / y[nt].std())
            rows.append(dict(dataset=ds, trait=trait, grouping=gname, target=str(target), rel=rel, shift=shift, n_target=len(te)))
    return us, pd.DataFrame(rows)


def main():
    us, F = group_features()
    us = us.assign(target=us.target.astype(str))
    D = us.merge(F, on=["dataset", "trait", "grouping", "target"])
    D.to_csv(ROOT / "results" / "dev" / "mechanism_X1.csv", index=False)
    rng = np.random.default_rng(20261201); out = {"n_groups": int(D[D.rule == "RM-CS"].shape[0]), "n_distinct_groups": int(D[D.rule == "RM-CS"][["dataset", "grouping", "target"]].drop_duplicates().shape[0]), "ci_method": "cluster bootstrap over distinct groups", "rules": {}}
    for r in RULES:
        d = D[D.rule == r].reset_index(drop=True)
        X = np.c_[np.ones(len(d)), (d.rel - d.rel.mean()) / d.rel.std(), (d["shift"] - d["shift"].mean()) / d["shift"].std()]
        beta = np.linalg.lstsq(X, d.fdr.values, rcond=None)[0]
        # Cluster bootstrap over distinct groups (a group enters once per trait; R00-26)
        gid = pd.factorize(d.dataset + "/" + d.grouping + "/" + d.target)[0]; members = [np.nonzero(gid == k)[0] for k in range(gid.max() + 1)]
        bs = []
        for _ in range(2000):
            i = np.concatenate([members[k] for k in rng.integers(0, len(members), len(members))])
            bs.append(np.linalg.lstsq(X[i], d.fdr.values[i], rcond=None)[0])
        bs = np.array(bs); pred = X @ beta
        r2 = 1 - ((d.fdr - pred) ** 2).sum() / ((d.fdr - d.fdr.mean()) ** 2).sum()
        rho_rel = spearmanr(d.fdr, d.rel); rho_sh = spearmanr(d.fdr, d["shift"])
        # FDR above alpha by tercile of shift
        terc = pd.qcut(d["shift"], 3, labels=["low", "mid", "high"])
        out["rules"][r] = dict(
            spearman_rel=float(rho_rel.statistic), spearman_rel_p=float(rho_rel.pvalue),
            spearman_shift=float(rho_sh.statistic), spearman_shift_p=float(rho_sh.pvalue),
            beta_rel_per_sd=float(beta[1]), beta_rel_ci=[float(np.quantile(bs[:, 1], .025)), float(np.quantile(bs[:, 1], .975))],
            beta_shift_per_sd=float(beta[2]), beta_shift_ci=[float(np.quantile(bs[:, 2], .025)), float(np.quantile(bs[:, 2], .975))],
            r2=float(r2),
            share_above_alpha_by_shift_tercile={str(k): float((g.fdr > 0.2).mean()) for k, g in d.groupby(terc, observed=True)},
            mean_fdr_by_shift_tercile={str(k): float(g.fdr.mean()) for k, g in d.groupby(terc, observed=True)})
    out["shift_tercile_bounds"] = [float(x) for x in np.quantile(D[D.rule == "RM-CS"]["shift"], [0, 1 / 3, 2 / 3, 1])]
    (ROOT / "results" / "dev" / "mechanism_X1.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
