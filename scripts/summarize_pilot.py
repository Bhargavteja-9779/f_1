#!/usr/bin/env python3
"""Summarise scripts/explore_pilot.py output (development pool, exploratory).
Unit = dataset x trait x grouping. Pooled FDR/power = mean over units of the unit mean over partitions.
Group-level: per (dataset, trait, grouping, target) mean FDP over pilot draws; share above alpha."""
import sys
import numpy as np, pandas as pd

f = sys.argv[1] if len(sys.argv) > 1 else "results/exploratory/pilot_v1.csv"
d = pd.read_csv(f)
d["nonempty"] = d.nsel > 0
U = ["dataset", "trait", "grouping"]
out = []
for (rule, a, m), g in d.groupby(["rule", "alpha", "m"]):
    unit = g.groupby(U).agg(fdp=("fdp", "mean"), power=("power", "mean"), pne=("nonempty", "mean"), pa=("pa", "mean"))
    grp = g.groupby(U + ["target"]).fdp.mean()
    ne = g[g.nonempty]
    out.append(dict(rule=rule, alpha=a, m=m, units=len(unit), FDR=unit.fdp.mean(), power=unit.power.mean(),
                    p_list=unit.pne.mean(), cFDR=ne.fdp.mean() if len(ne) else np.nan,
                    med_list=ne.nsel.median() if len(ne) else 0,
                    groups_above_alpha=(grp > a).mean(), units_above_alpha=(unit.fdp > a).mean(), PA=unit.pa.mean()))
o = pd.DataFrame(out)
order = ["TRUNC", "TRUNC-P", "LOCAL", "LGO-CS", "OFF-LGO", "PM-LGO", "PM-LGO-FE"]
o["o"] = o.rule.map({r: i for i, r in enumerate(order)}); o = o.sort_values(["m", "alpha", "o"]).drop(columns="o")
pd.set_option("display.width", 200)
print(o.round(3).to_string(index=False))
for ds, g in d[(d.alpha == 0.2) & (d.m == 10)].groupby("dataset"):
    print("\n", ds); print(g.groupby("rule").agg(FDR=("fdp", "mean"), power=("power", "mean"), p_list=("nonempty", "mean"), PA=("pa", "mean")).round(3).to_string())
