#!/usr/bin/env python3
"""E15 (Amendment 10, post hoc): pilot-matched and pilot-prevalence adaptive selection on LOCKED data.
Uses scripts/explore_pilot.py one_partition unchanged (frozen at the Amendment 10 commit).
Checkpoints: results/release/e15/<ds>__<trait_idx>__<grouping>__m<m>.csv.gz (a finished job is skipped)."""
from __future__ import annotations
import argparse, os, sys, time, zlib
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from gscs import bundle, data, __version__            # noqa: E402
from explore_pilot import one_partition                 # noqa: E402

REASON = "Amendment 10 (post hoc, novelty iteration 4): pilot-matched and pilot-prevalence adaptive selection"
OUT = ROOT / "results" / "release" / "e15"
DATASETS = ["barley", "bean", "lentil", "soybean", "wheatG", "rice", "pine"]


def commit():
    import subprocess
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()


def job(args):
    ds, ti, gname, m, R = args
    f = OUT / f"{ds}__{ti}__{gname}__m{m}.csv.gz"
    if f.exists():
        return f"skip {f.name}"
    t0 = time.time()
    b = bundle.build(ds, part="full", release=True, reason=REASON, method_version=f"gscs {__version__} @ {commit()}")
    traits = data.trait_list(b["Y"]); t = traits[ti]
    y = b["Y"][t].values.astype(float); ok = ~np.isnan(y)
    grp = (b["clusters"]["km10"] if gname == "km10" else bundle.real_groups(ds, b["ids"])[gname]).astype(str)
    if ds in data.DEV:
        lock = data.locked_lines(ds, b["ids"]); locked = np.array([i in lock for i in b["ids"]])
    else:
        locked = np.ones(len(y), bool)
    rows = []
    for g in np.unique(grp[ok]):
        T = np.nonzero(ok & (grp == g) & locked)[0]
        if len(T) < m + 15:
            continue
        N = np.nonzero(ok & (grp != g) & (~locked if ds in data.DEV else True))[0]
        for r in range(R):
            rng = np.random.default_rng(zlib.crc32(f"E15|{ds}|{t}|{gname}|{g}|{m}|{r}".encode()))
            for row in one_partition(b["K"], y, grp, T, N, m, rng):
                row.update(dataset=ds, trait=t, grouping=gname, target=str(g), m=m, rep=r); rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f.name + f".{os.getpid()}.tmp")
    pd.DataFrame(rows).to_csv(tmp, index=False, compression="gzip"); os.replace(tmp, f)
    return f"OK {f.name}: {len(rows)} rows, {time.time() - t0:.0f}s"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=4); ap.add_argument("--R", type=int, default=10)
    ap.add_argument("--m", type=int, nargs="*", default=[10, 20]); ap.add_argument("--ds", nargs="*", default=DATASETS)
    a = ap.parse_args(); jobs = []
    for ds in a.ds:
        b = bundle.build(ds, part="full", release=True, reason=REASON, method_version=f"gscs {__version__} @ {commit()}")
        gl = ["km10"] + [g for g in bundle.real_groups(ds, b["ids"]) if g != "family"]
        for ti in range(len(data.trait_list(b["Y"]))):
            for gname in gl:
                for m in a.m:
                    jobs.append((ds, ti, gname, m, a.R))
    jobs.sort(key=lambda j: -{"barley": 9, "pine": 5}.get(j[0], 1))     # long jobs first
    t0 = time.time()
    with Pool(a.workers) as p:
        for i, msg in enumerate(p.imap_unordered(job, jobs)):
            print(f"[{i + 1}/{len(jobs)} {time.time() - t0:.0f}s] {msg}", flush=True)


if __name__ == "__main__":
    main()
