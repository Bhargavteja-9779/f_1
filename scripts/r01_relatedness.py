"""R01-16 (post hoc, genotypes only, development pool): is "relationship-matched" calibration matched?

For E2 new-group partitions (same split code; all genotyped development lines, no phenotypes used) compare the
relatedness to the training lines (mean of the 5 largest genomic relationships, as in the weighted rules) of
  candidates (target group), RM-CS calibration lines (held-out groups), shared-calibration lines (random training lines),
and for LGO-CS the relatedness of each fold's calibration lines to that fold's training lines versus the candidates'
relatedness to the same fold training lines. Output: results/dev/r01_relatedness.csv (per dataset x grouping x set:
median, quartiles, and the standardized mean difference to the candidates, averaged over partitions).
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from gscs import bundle, data
from gscs import experiments as E
from gscs.experiments import relatedness

R = 50


def smd(a, b):
    return (a.mean() - b.mean()) / np.sqrt((a.var() + b.var()) / 2)


rows = []
for ds in data.DEV:
    b = bundle.build(ds, part="dev")
    K = b["K"]; ok = np.ones(len(b["ids"]), bool)
    gl = {"km10": b["clusters"]["km10"], **bundle.real_groups(ds, b["ids"])}
    for gname, grp in gl.items():
        acc = {k: [] for k in ("candidates", "RM-CS calibration", "shared calibration", "LGO-CS fold calibration", "candidates vs LGO-CS fold training")}
        smds = {k: [] for k in acc}
        for r in range(R):
            rng = np.random.default_rng(E.seed_for(2, ds, 0, r))
            sp = E.e2_split(grp, ok, rng, "family" if gname == "family" else "group")
            if sp is None:
                continue
            tr, ca, sh, te, _ = sp
            rt, rc, rs = relatedness(K, te, tr), relatedness(K, ca, tr), relatedness(K, sh, tr)
            N = np.r_[tr, ca, sh]; units = grp[N]; ug = rng.permutation(np.unique(units)); k = min(10, len(ug))
            fold = np.array([{g: i % k for i, g in enumerate(ug)}[u] for u in units])
            f_ca, f_te = [], []
            for f in range(k):
                ftr = N[fold != f]; fca = N[fold == f]
                f_ca.append(relatedness(K, fca, ftr)); f_te.append(relatedness(K, te, ftr))
            f_ca, f_te = np.concatenate(f_ca), np.concatenate(f_te)
            for key, v in (("candidates", rt), ("RM-CS calibration", rc), ("shared calibration", rs),
                           ("LGO-CS fold calibration", f_ca), ("candidates vs LGO-CS fold training", f_te)):
                acc[key].append(v)
            smds["RM-CS calibration"].append(smd(rc, rt)); smds["shared calibration"].append(smd(rs, rt))
            smds["LGO-CS fold calibration"].append(smd(f_ca, f_te))
        for key, v in acc.items():
            v = np.concatenate(v) if v else np.array([np.nan])
            rows.append(dict(dataset=ds, grouping=gname, set=key, n_partitions=len(acc[key]), median=np.median(v),
                             q25=np.quantile(v, .25), q75=np.quantile(v, .75),
                             smd_vs_candidates=np.mean(smds[key]) if smds[key] else np.nan))
out = pd.DataFrame(rows); out.to_csv(ROOT / "results/dev/r01_relatedness.csv", index=False)
print(out.round(3).to_string())
