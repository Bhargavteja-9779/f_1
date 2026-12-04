"""Amendment 4 check: E9 rows for direction +1 traits must reproduce E1/E2 rows exactly (same seeds and partitions).

Amendment 7: E12 truncation/RM-CS rows likewise. Amendment 5: E10 rows with model GBLUP (all traits) must likewise reproduce E1/E2.
Usage: python scripts/check_e9_reproduces.py [dev|release] [E9|E10|E12]. Exit code 1 on any mismatch. Writes results/<scope>/e9_reproduction_check.json.
"""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
scope = sys.argv[1] if len(sys.argv) > 1 else "dev"
EXP = sys.argv[2] if len(sys.argv) > 2 else "E9"
KEY = ["dataset", "trait", "grouping", "rep", "rule", "alpha", "q"]
VAL = ["fdp", "power", "nsel", "seldiff", "n_sup", "m", "n_cal", "n_tr"]


def load(exp):
    fs = glob.glob(str(ROOT / f"results/runs/{exp}/*/{scope}/*/*/metrics.csv.gz"))
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True) if fs else pd.DataFrame()


e9 = load(EXP)
if EXP == "E9":
    dirs = pd.read_csv(ROOT / "data/trait_direction.csv")
    pos = dirs[dirs.direction == 1][["dataset", "trait"]]
    e9p = e9.merge(pos, on=["dataset", "trait"])
elif EXP == "E12":                       # Amendment 7: truncation and RM-CS rows
    e9p = e9[e9.rule.isin(["truncation", "RM-CS"])].copy()
else:
    e9p = e9[e9.model == "GBLUP"].copy()
base = pd.concat([load("E1"), load("E2")], ignore_index=True)
base["grouping"] = base.grouping.fillna("none").astype(str); e9p["grouping"] = e9p.grouping.fillna("none").astype(str)
base = base[base.rule.isin(e9p.rule.unique())]
m = e9p.merge(base, on=KEY, how="left", suffixes=("", "_b"), indicator=True)
res = dict(scope=scope, exp=EXP, rows_checked=int(len(e9p)), matched=int((m._merge == "both").sum()),
           unmatched=int((m._merge != "both").sum()))
mm = m[m._merge == "both"]
res["max_abs_diff"] = {c: float(np.nanmax(np.abs(mm[c].astype(float) - mm[c + "_b"].astype(float)))) if len(mm) else None for c in VAL}
res["exact"] = bool(res["unmatched"] == 0 and all(v is not None and v < 1e-9 for v in res["max_abs_diff"].values()))
if res["unmatched"]:
    res["unmatched_examples"] = m[m._merge != "both"][KEY].drop_duplicates(["dataset", "trait", "grouping"]).head(10).to_dict("records")
out = ROOT / "results" / scope / f"{EXP.lower()}_reproduction_check.json"; out.write_text(json.dumps(res, indent=1, default=str))
print(json.dumps(res, indent=1, default=str))
sys.exit(0 if res["exact"] else 1)
