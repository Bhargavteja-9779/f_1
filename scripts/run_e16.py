#!/usr/bin/env python3
"""E16 (Amendment 11, post hoc): the E15 design on the external non-plant datasets pig and oyster (all lines).
Same per-job logic as scripts/run_e15.py; output results/release/e16/, seed prefix "E16", own access reason."""
from __future__ import annotations
import os, sys, time, zlib
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from gscs import bundle, data, __version__            # noqa: E402
from explore_pilot import one_partition                 # noqa: E402
from run_e15 import commit                              # noqa: E402

REASON = "Amendment 11 (post hoc): external non-plant check of the Amendment 10 rules"
OUT = ROOT / "results" / "release" / "e16"


def job(args):
    ds, ti, gname, m, R = args
    f = OUT / f"{ds}__{ti}__{gname}__m{m}.csv.gz"
    if f.exists():
        return f"skip {f.name}"
    t0 = time.time()
    b = bundle.build(ds, part="full", release=True, reason=REASON, method_version=f"gscs {__version__} @ {commit()}")
    t = data.trait_list(b["Y"])[ti]; y = b["Y"][t].values.astype(float); ok = ~np.isnan(y)
    grp = np.asarray(b["clusters"]["km10"]).astype(str); rows = []
    for g in np.unique(grp[ok]):
        T = np.nonzero(ok & (grp == g))[0]
        if len(T) < m + 15:
            continue
        N = np.nonzero(ok & (grp != g))[0]
        for r in range(R):
            rng = np.random.default_rng(zlib.crc32(f"E16|{ds}|{t}|{gname}|{g}|{m}|{r}".encode()))
            for row in one_partition(b["K"], y, grp, T, N, m, rng):
                row.update(dataset=ds, trait=t, grouping=gname, target=str(g), m=m, rep=r); rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True); tmp = f.with_name(f.name + f".{os.getpid()}.tmp")
    pd.DataFrame(rows).to_csv(tmp, index=False, compression="gzip"); os.replace(tmp, f)
    return f"OK {f.name}: {len(rows)} rows, {time.time() - t0:.0f}s"


def main():
    jobs = []
    for ds in ("pig", "oyster"):
        b = bundle.build(ds, part="full", release=True, reason=REASON, method_version=f"gscs {__version__} @ {commit()}")
        jobs += [(ds, ti, "km10", m, 10) for ti in range(len(data.trait_list(b["Y"]))) for m in (10, 20)]
    jobs.sort(key=lambda j: j[0] != "pig"); t0 = time.time()
    with Pool(int(os.environ.get("WORKERS", 4))) as p:
        for i, msg in enumerate(p.imap_unordered(job, jobs)):
            print(f"[{i + 1}/{len(jobs)} {time.time() - t0:.0f}s] {msg}", flush=True)


if __name__ == "__main__":
    main()
