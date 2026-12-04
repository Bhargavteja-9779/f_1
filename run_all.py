#!/usr/bin/env python3
"""Run the pre-registered study (experiments/PREREGISTRATION.md).

  python run_all.py --mode quick                      # minutes on CPU, exercises every code path (dev pool only)
  python run_all.py --mode full --exp E1 E2 ...       # development pool (dev datasets only)
  python run_all.py --mode full --release --reason "confirmatory release v1"   # locked lines + locked datasets

Each unit (experiment x dataset x grouping x trait) writes results/runs/<exp>/<config_hash>/<unit>/ with
config.yaml, metrics.csv.gz (one row per replicate x rule x alpha x q), log.txt, env.json and a DONE marker.
Units with DONE are skipped (resume is the default)."""
from __future__ import annotations
import argparse, gzip, hashlib, json, os, pickle, platform, subprocess, sys, time, traceback
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("MKL_NUM_THREADS", "1")
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from gscs import data, bundle, __version__
from gscs import experiments as E

RUNS = ROOT / "results" / "runs"
FULL = dict(E1=dict(R=100), E2=dict(R=100), E3=dict(R=50, m_local=(10, 20)), E4=dict(R=20, ntraits=6, models=("GBLUP", "RKHS", "LightGBM")),
            E5=dict(R=50, h2=(0.2, 0.5, 0.8), arch=("qtl", "poly")), E6=dict(R=100),
            # Amendment 3 (post hoc, review R00): same partitions as E1/E2 (E7) and E5 (E8)
            E7=dict(R=100, fracs=(0.01, 0.02, 0.05, 0.1, 0.2)), E8=dict(R=50, h2=(0.2, 0.5, 0.8), arch=("qtl", "poly")),
            # Amendment 4 (post hoc, review R01): E1+E2 in the desirable trait direction, same partitions
            E9=dict(R=100),
            # Amendment 5 (post hoc, review R01): E1+E2 with GBLUP (reproduction + predictive ability) and GBLUP-PC
            E10=dict(R=100, models=("GBLUP", "GBLUP-PC"), n_pc=5),
            # Amendment 6 (post hoc, review R01-13; development data only): fixed vs re-drawn candidate cohort
            E11=dict(R=100), E12=dict(R=100), E13=dict(R=100), E14=dict(R=100))
QUICK = dict(E1=dict(R=2), E2=dict(R=2), E3=dict(R=2, m_local=(10,)), E4=dict(R=1, ntraits=1, models=("GBLUP", "RKHS", "LightGBM")),
             E5=dict(R=1, h2=(0.5,), arch=("qtl",)), E6=dict(R=2), E7=dict(R=2, fracs=(0.05, 0.2)), E8=dict(R=1, h2=(0.5,), arch=("qtl",)), E9=dict(R=2),
             E10=dict(R=2, models=("GBLUP", "GBLUP-PC"), n_pc=5), E11=dict(R=2), E12=dict(R=2), E13=dict(R=2), E14=dict(R=2))


def commit():
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def env_info():
    try:
        mem = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    except Exception:
        mem = None
    return dict(cpu=platform.processor() or platform.machine(), n_cpu=os.cpu_count(), ram_gb=mem, gpu=None,
                python=platform.python_version(), numpy=np.__version__, commit=commit(), gscs=__version__)


def chash(cfg):
    return hashlib.sha1(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:10]


def groupings(ds, b, exp):
    g = {"km10": b["clusters"]["km10"]}
    if exp == "E6":
        g = {"none": None, "km5": b["clusters"]["km5"], "km20": b["clusters"]["km20"]}
    else:
        g.update(bundle.real_groups(ds, b["ids"]))
    return g


def units(mode, exps, release):
    S = QUICK if mode == "quick" else FULL
    out = []
    dsets = list(data.DEV) if not release else list(data.DEV) + list(data.LOCKED) + list(data.EXTERNAL)
    if mode == "quick":
        dsets = ["wheatG"]
    for exp in exps:
        if exp in ("E4", "E6", "E11") and release:
            continue                                         # dev-only experiments
        for ds in dsets:
            out.append(dict(exp=exp, ds=ds, release=release, cfg=S[exp], mode=mode))
    return out


def _write(unitdir, rows, cfg, log, t0):
    unitdir.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows) if rows else pd.DataFrame(columns=["rule", "alpha", "q", "fdp", "power", "nsel", "rep"])
    df.to_csv(unitdir / "metrics.csv.gz", index=False, compression="gzip")
    (unitdir / "config.yaml").write_text("\n".join(f"{k}: {json.dumps(v)}" for k, v in cfg.items()) + "\n")
    (unitdir / "env.json").write_text(json.dumps(env_info(), indent=1))
    (unitdir / "log.txt").write_text(log + f"\nwall_seconds: {time.time() - t0:.1f}\n")
    (unitdir / "DONE").write_text(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")


def run_unit(u):
    exp, ds, release, S, mode = u["exp"], u["ds"], u["release"], u["cfg"], u["mode"]
    reason = u.get("reason", "")
    cfg = dict(exp=exp, ds=ds, release=release, mode=mode, settings=S, alphas=E.ALPHAS, qs=E.QS,
               prereg={"E4": "v1+amendment1+amendment2", "E7": "v1+amendment3", "E8": "v1+amendment3", "E9": "v1+amendment4", "E10": "v1+amendment5", "E11": "v1+amendment6", "E12": "v1+amendment7", "E13": "v1+amendment8", "E14": "v1+amendment9"}.get(exp, "v1+amendment1"))
    h = chash(cfg); root = RUNS if mode == "full" else ROOT / "results" / "quick"
    base = root / exp / h / ("release" if release else "dev") / ds
    part = "full" if release else "dev"
    b = None; done_all = True
    t0 = time.time(); logs = []
    try:
        b = bundle.build(ds, part=part, release=release, reason=reason, method_version=f"gscs {__version__} @ {commit()}")
        locked_mask = None
        if release and ds in data.DEV:
            lock = data.locked_lines(ds, b["ids"]); locked_mask = np.array([i in lock for i in b["ids"]])
        traits = data.trait_list(b["Y"])
        tidx = list(enumerate(traits))                       # original trait index (seeds) is kept
        if exp == "E9":                                      # Amendment 4: directed traits only
            dirs = data.trait_directions(ds)
            tidx = [(i, t) for i, t in tidx if dirs.get(t, 0) != 0]
        if exp == "E4" or mode == "quick":
            tidx = tidx[: S.get("ntraits", 2)]
        X = None
        if exp in ("E4", "E5", "E8"):
            X = bundle.X_for(ds, b["ids"])
        if exp in ("E5", "E8"):
            traits = ["simulated"]
        for ti, t in tidx:
            if u.get("trait_idx") is not None and ti != u["trait_idx"]:
                continue
            gl = ([("none", None)] if exp in ("E1", "E4", "E5", "E8", "E11") else list(groupings(ds, b, "E2" if exp in ("E9", "E10", "E12", "E13", "E14") else exp).items()))
            if exp in ("E7", "E9", "E10", "E12", "E14"):
                gl = [("none", None)] + gl
            for gname, grp in gl:
                unitdir = base / f"{t}__{gname}"
                if (unitdir / "DONE").exists():
                    continue
                t1 = time.time()
                y = b["Y"][t].values.astype(float) if t in b["Y"] else np.zeros(len(b["ids"])); ok = ~np.isnan(y)
                if exp == "E9":
                    y = y * dirs[t]                          # desirable tail becomes the upper tail
                rows = []
                if exp in ("E1", "E2", "E6", "E9", "E10"):
                    rows = _run_e12(exp, ds, ti, y, ok, b, grp, gname, S, locked_mask)
                elif exp == "E11":
                    rows = _run_e11(ds, ti, y, ok, b, S)
                elif exp == "E14":
                    rows = _run_e14(ds, ti, y, ok, b, grp, gname, S, locked_mask)
                elif exp == "E13":
                    rows = _run_e13(ds, ti, y, ok, b, grp, gname, S, locked_mask)
                elif exp == "E12":
                    rows = _run_e12x(ds, ti, y, ok, b, grp, gname, S, locked_mask)
                elif exp == "E3":
                    rows = _run_e3(ds, ti, y, ok, b, grp, gname, S, locked_mask)
                elif exp == "E4":
                    rows = _run_e4(ds, ti, y, ok, b, X, S, ckpt=unitdir.with_name(unitdir.name + ".reps"))
                elif exp == "E5":
                    rows = _run_e5(ds, ti, y, ok, b, X, S, locked_mask)
                elif exp == "E7":
                    rows = _run_e7(ds, ti, y, ok, b, grp, gname, S, locked_mask)
                elif exp == "E8":
                    rows = _run_e8(ds, ti, y, ok, b, X, S, locked_mask)
                for r in rows:
                    r.update(dataset=ds, trait=t, grouping=gname, exp=exp)
                _write(unitdir, rows, cfg | dict(trait=t, grouping=gname), f"unit {exp}/{ds}/{t}/{gname}: {len(rows)} rows", t1)
        return f"OK {exp} {ds} trait_idx={u.get('trait_idx')} {time.time() - t0:.0f}s"
    except Exception:
        return f"FAIL {exp} {ds}\n{traceback.format_exc()}"


def _run_e12(exp, ds, ti, y, ok, b, grp, gname, S, locked_mask):
    rows = []
    e_idx = {"E1": 1, "E2": 2, "E6": 6}.get(exp, 1 if grp is None else 2)   # E9/E10 reuse E1/E2 seeds
    models = S.get("models", ("GBLUP",)); F = b["P"][:, : S.get("n_pc", 5)]
    if exp == "E10":
        rows = []
        for model in models:
            Xm = F if model == "GBLUP-PC" else None
            rows += _run_e12_model(ds, ti, y, ok, b, grp, gname, S, locked_mask, e_idx, model, Xm)
        return rows
    for r in range(S["R"]):
        rng = np.random.default_rng(E.seed_for(e_idx, ds, ti, r))
        if exp == "E1" or grp is None:
            tr, ca, te = E.e1_split(b, ok, rng, locked_mask=locked_mask)
            if exp != "E6":
                rows += E.run_replicate(b, y, tr, ca, te, tag=dict(rep=r, design="random"))
                rows += _lgo(b, y, np.r_[tr, ca], te, None, e_idx, ds, ti, r, tr, dict(rep=r, design="random"))
            if exp == "E6":
                tr, ca, te = E.e1_split(b, ok, rng, frac_cal=0.4)
                rows += E.run_replicate(b, y, tr, ca, te, tag=dict(rep=r, design="random_cal40"))
        else:
            sp = E.e2_split(grp, ok, rng, "family" if gname == "family" else "group", locked_mask=locked_mask)
            if sp is None:
                continue
            tr, ca, sh, te, tg = sp
            rows += E.run_replicate(b, y, tr, ca, te, shared_ca=sh, tag=dict(rep=r, design="newgroup", target=tg))
            rows += _lgo(b, y, np.r_[tr, ca, sh], te, grp, e_idx, ds, ti, r, tr, dict(rep=r, design="newgroup", target=tg))
    return rows


def _run_e11(ds, ti, y, ok, b, S):
    """E11 (Amendment 6): random split with a fixed 20% candidate cohort vs a re-drawn 20% cohort (development lines)."""
    rows = []; idx = np.nonzero(ok)[0]
    rng0 = np.random.default_rng(E.seed_for(11, ds, ti, 99))
    fixed = np.zeros(len(y), bool); fixed[E.split_atoms(b["atoms"], idx, [1, 4], rng0)[0]] = True
    for r in range(S["R"]):
        for design in ("fixed_cohort", "redrawn_cohort"):
            rng = np.random.default_rng(E.seed_for(11, ds, ti, r))
            if design == "fixed_cohort":
                mask = fixed
            else:
                mask = np.zeros(len(y), bool); mask[E.split_atoms(b["atoms"], idx, [1, 4], np.random.default_rng(E.seed_for(11, ds, ti, r) + 333_333))[0]] = True
            tr, ca, te = E.e1_split(b, ok, rng, locked_mask=mask)
            tag = dict(rep=r, design=design)
            rows += E.run_replicate(b, y, tr, ca, te, tag=tag)
            rows += _lgo(b, y, np.r_[tr, ca], te, None, 11, ds, ti, r, tr, dict(tag))
    return rows


def _run_e12_model(ds, ti, y, ok, b, grp, gname, S, locked_mask, e_idx, model, Xm):
    """E10 (Amendment 5): E1/E2 partitions (same seeds) with one score model; E2 rows carry the target-group shift."""
    rows = []
    for r in range(S["R"]):
        rng = np.random.default_rng(E.seed_for(e_idx, ds, ti, r))
        if grp is None:
            tr, ca, te = E.e1_split(b, ok, rng, locked_mask=locked_mask)
            tag = dict(rep=r, design="random")
            rows += E.run_replicate(b, y, tr, ca, te, model=model, X=Xm, tag=tag)
            rows += _lgo(b, y, np.r_[tr, ca], te, None, e_idx, ds, ti, r, tr, dict(tag), model=model, X=Xm)
        else:
            sp = E.e2_split(grp, ok, rng, "family" if gname == "family" else "group", locked_mask=locked_mask)
            if sp is None:
                continue
            tr, ca, sh, te, tg = sp
            N = np.r_[tr, ca, sh]; shift = float((y[te].mean() - y[N].mean()) / y[ok].std())
            tag = dict(rep=r, design="newgroup", target=tg, shift=shift)
            rows += E.run_replicate(b, y, tr, ca, te, model=model, X=Xm, shared_ca=sh, tag=tag)
            rows += _lgo(b, y, N, te, grp, e_idx, ds, ti, r, tr, dict(tag), model=model, X=Xm)
    return rows


def _run_e12x(ds, ti, y, ok, b, grp, gname, S, locked_mask, delta=0.1):
    """E12 (Amendment 7): E1/E2 partitions (same seeds); hCe / hCe-U (Lee & Ren 2025) on the RM-CS calibration
    lines, and a simultaneous (1 - delta) FDP upper bound for truncation, RM-CS, hCe and hCe-U lists."""
    from gscs.hierarchical import hce_select, fdp_upper_bound, dkw_lambda
    rows = []; e_idx = 1 if grp is None else 2
    for r in range(S["R"]):
        rng = np.random.default_rng(E.seed_for(e_idx, ds, ti, r))
        if grp is None:
            tr, ca, te = E.e1_split(b, ok, rng, locked_mask=locked_mask)
            gc, gt = b["atoms"][ca], b["atoms"][te]; tag = dict(rep=r, design="random")
        else:
            sp = E.e2_split(grp, ok, rng, "family" if gname == "family" else "group", locked_mask=locked_mask)
            if sp is None:
                continue
            tr, ca, sh, te, tg = sp
            gc, gt = grp[ca], grp[te]; tag = dict(rep=r, design="newgroup", target=tg)
        t0 = time.time()
        P, info = E.score_models("GBLUP", b["K"], None, tr, {"ca": ca, "te": te}, y)
        mu_te, mu_ca = np.asarray(P["te"][0], float), np.asarray(P["ca"][0], float)
        urng = np.random.default_rng(E.seed_for(e_idx, ds, ti, r) + 777_777); U = urng.uniform()
        lam = dkw_lambda(delta, len(ca), len(te))
        for q in E.QS:
            c = float(np.quantile(y[tr], 1 - q))
            for a in E.ALPHAS:
                R0 = E.apply_rules(y[te], P["te"], y[ca], P["ca"], c, a, q, {})
                L = {"truncation": R0["truncation"], "RM-CS": R0["RM-CS"]}
                L["hCe"], ev = hce_select(mu_ca, y[ca], gc, mu_te, c, a, test_groups=gt, return_evalues=True)
                L["hCe-U"] = E_ebh(ev / U, a)
                for rule, sel in L.items():
                    f, pw, n, sd = E.metrics(sel, y[te], c, y[te])
                    bd = fdp_upper_bound(y[ca], mu_ca, mu_te, c, sel, delta, lam=lam)
                    rows.append(dict(rule=rule, alpha=a, q=q, fdp=f, power=pw, nsel=n, seldiff=sd, fdp_bound=bd,
                                     n_sup=int((y[te] > c).sum()), m=len(te), n_cal=len(ca), n_tr=len(tr),
                                     n_cal_groups=len(np.unique(gc)), model="GBLUP", sec=time.time() - t0, **info, **tag))
    return rows


def _run_e13(ds, ti, y, ok, b, grp, gname, S, locked_mask):
    """E13 (Amendment 8): E2 partitions; a random pilot of b lines of the target group is phenotyped and removed
    from the candidates; Choi (2026) pilot-only, uncorrected and corrected pooling vs RM-CS and truncation."""
    from gscs.pooling import pooled_select
    rows = []
    for r in range(S["R"]):
        rng = np.random.default_rng(E.seed_for(2, ds, ti, r))
        sp = E.e2_split(grp, ok, rng, "family" if gname == "family" else "group", locked_mask=locked_mask)
        if sp is None:
            continue
        tr, ca, sh, te, tg = sp
        prng = np.random.default_rng(E.seed_for(2, ds, ti, r) + 888_888)
        perm = prng.permutation(te)
        P, info = E.score_models("GBLUP", b["K"], None, tr, {"ca": ca, "te": te}, y)
        mu = dict(zip(te, np.asarray(P["te"][0], float))); mu_ca = np.asarray(P["ca"][0], float)
        for bb in (10, 20):
            if len(te) < bb + 5:
                continue
            pil, cand = perm[:bb], np.sort(perm[bb:])
            s_p = np.array([mu[i] for i in pil]); s_c = np.array([mu[i] for i in cand])
            for q in E.QS:
                c = float(np.quantile(y[tr], 1 - q))
                for a in E.ALPHAS:
                    L = {"truncation": E.S.truncation(s_c, q), "RM-CS": E.S.cs(y[ca], mu_ca, s_c, c, a)}
                    for mode, name in (("pilot_only", "pilot-CS"), ("matched", "pooled"), ("corrected", "pooled-corr")):
                        L[name] = pooled_select(y[ca], mu_ca, y[pil], s_p, s_c, c, a, mode=mode)
                    for rule, sel in L.items():
                        f, pw, n, sd = E.metrics(np.asarray(sel, bool), y[cand], c, y[cand])
                        rows.append(dict(rule=rule, alpha=a, q=q, fdp=f, power=pw, nsel=n, seldiff=sd, pilot=bb,
                                         n_sup=int((y[cand] > c).sum()), m=len(cand), n_cal=len(ca), n_tr=len(tr),
                                         model="GBLUP", rep=r, design=f"newgroup_pilot{bb}", target=tg, **info))
    return rows


def _bh(p, a):
    p = np.asarray(p, float); m = p.size; sel = np.zeros(m, bool)
    if m == 0:
        return sel
    o = np.argsort(p); ok = p[o] <= a * np.arange(1, m + 1) / m
    if ok.any():
        sel[o[: np.nonzero(ok)[0].max() + 1]] = True
    return sel


def _run_e14(ds, ti, y, ok, b, grp, gname, S, locked_mask):
    """E14 (Amendment 9): OptCS-Full (Bai & Jin 2026, Alg. 2) on the LGO-CS labelled lines, E1/E2 partitions."""
    from gscs.optcs import optcs_full_select
    rows = []; e_idx = 1 if grp is None else 2
    for r in range(S["R"]):
        rng = np.random.default_rng(E.seed_for(e_idx, ds, ti, r))
        if grp is None:
            tr, ca, te = E.e1_split(b, ok, rng, locked_mask=locked_mask); N = np.r_[tr, ca]; tag = dict(rep=r, design="random")
        else:
            sp = E.e2_split(grp, ok, rng, "family" if gname == "family" else "group", locked_mask=locked_mask)
            if sp is None:
                continue
            tr, ca, sh, te, tg = sp; N = np.r_[tr, ca, sh]; tag = dict(rep=r, design="newgroup", target=tg)
        t0 = time.time()
        for q in E.QS:
            c = float(np.quantile(y[tr], 1 - q))
            _, det = optcs_full_select(b["K"], y, N, te, c, 0.5, return_details=True)
            for a in E.ALPHAS:
                sel = _bh(det["pvalues"], a)
                f, pw, n, sd = E.metrics(sel, y[te], c, y[te])
                rows.append(dict(rule="OptCS-Full", alpha=a, q=q, fdp=f, power=pw, nsel=n, seldiff=sd,
                                 n_sup=int((y[te] > c).sum()), m=len(te), n_cal=len(N), n_tr=len(N), model="GBLUP",
                                 sec=time.time() - t0, **tag))
    return rows


def E_ebh(e, a):
    from gscs.hierarchical import ebh
    return ebh(e, a)


def _lgo(b, y, N, te, grp, e_idx, ds, ti, r, tr, tag, model="GBLUP", X=None):
    """LGO-CS rows (Amendment 1); separate RNG stream so pre-existing rules are unaffected."""
    rng = np.random.default_rng(E.seed_for(e_idx, ds, ti, r) + 555_555)
    c_by_q = {q: float(np.quantile(y[tr], 1 - q)) for q in E.QS}
    return E.lgo_rows(b, y, N, te, grp, rng, c_by_q, tag=tag, model=model, X=X)


def _run_e3(ds, ti, y, ok, b, grp, gname, S, locked_mask):
    rows = []; idx = np.nonzero(ok)[0]
    if gname == "family":
        rng0 = np.random.default_rng(E.seed_for(3, ds, ti, 99)); G = np.unique(grp[idx])
        targets = [list(rng0.choice(G, 4, replace=False)) for _ in range(10)]
    else:
        targets = [[g] for g in np.unique(grp[idx]) if (grp[idx] == g).sum() >= 30]
    for k, tg in enumerate(targets):
        te_all = idx[np.isin(grp[idx], tg)]
        if locked_mask is not None:
            te_all = te_all[locked_mask[te_all]]
            if len(te_all) < 15:
                continue
        others = [g for g in np.unique(grp[idx]) if g not in tg]
        for r in range(S["R"]):
            rng = np.random.default_rng(E.seed_for(3, ds, ti, 100 * k + r) + 7)
            o = rng.permutation(others); ntr = int(round(0.7 * len(o)))
            pool_tr = idx[np.isin(grp[idx], o[:ntr])]; ca = idx[np.isin(grp[idx], o[ntr:])]
            if locked_mask is not None:
                pool_tr = pool_tr[~locked_mask[pool_tr]]; ca = ca[~locked_mask[ca]]
            pool_tr = rng.permutation(pool_tr); nsh = len(ca)
            if len(ca) < 15 or len(pool_tr) - nsh < 30:
                continue
            tr, sh = pool_tr[nsh:], pool_tr[:nsh]
            tag = dict(rep=r, target="|".join(map(str, tg)), design="newgroup")
            rows += E.run_replicate(b, y, tr, ca, te_all, shared_ca=sh, weights=False, tag=tag)
            rows += _lgo(b, y, np.r_[tr, ca, sh], te_all, grp, 3, ds, ti, 100 * k + r, tr, tag)
            for m in S["m_local"]:
                if len(te_all) < m + 10:
                    continue
                perm = rng.permutation(te_all); loc, te = perm[:m], perm[m:]
                rr = E.run_replicate(b, y, tr, loc, te, weights=False, tag=dict(tag, design=f"local{m}"))
                rows += [x for x in rr if x["rule"] == "RM-CS"]
    return rows


def _run_e4(ds, ti, y, ok, b, X, S, ckpt=None):
    """E4 score models. Amendment 2 adds LGO-CS for every model (separate RNG stream, so the pre-existing rules
    reproduce exactly with the same seeds). Replicates are seeded independently, so each one is checkpointed
    (<unit>.reps/rep_<r>.pkl.gz, committed to Git) and a killed unit resumes at the first missing replicate (MASTER_PROMPT C.4)."""
    rows = []
    for r in range(S["R"]):
        f = ckpt / f"rep_{r:03d}.pkl.gz" if ckpt is not None else None
        if f is not None and f.exists():
            with gzip.open(f, "rb") as fh:
                rows += pickle.load(fh)
            continue
        n0 = len(rows)
        _e4_rep(ds, ti, y, ok, b, X, S, r, rows)
        if f is not None:
            ckpt.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp")
            with gzip.open(tmp, "wb") as fh:
                pickle.dump(rows[n0:], fh)
            tmp.rename(f)
    return rows


def _e4_rep(ds, ti, y, ok, b, X, S, r, rows):
    rng = np.random.default_rng(E.seed_for(4, ds, ti, r))
    tr, ca, te = E.e1_split(b, ok, rng)
    for mdl in S["models"]:
        rows += E.run_replicate(b, y, tr, ca, te, model=mdl, X=X, weights=False, tag=dict(rep=r, design="random"))
        rows += _lgo(b, y, np.r_[tr, ca], te, None, 4, ds, ti, r, tr, dict(rep=r, design="random"), model=mdl, X=X)
    grp = b["clusters"]["km10"]
    sp = E.e2_split(grp, ok, rng, "group")
    if sp is not None:
        tr, ca, sh, te, tg = sp
        for mdl in S["models"]:
            rows += E.run_replicate(b, y, tr, ca, te, model=mdl, X=X, shared_ca=sh, weights=False,
                                    tag=dict(rep=r, design="newgroup", target=tg))
            rows += _lgo(b, y, np.r_[tr, ca, sh], te, grp, 4, ds, ti, r, tr, dict(rep=r, design="newgroup", target=tg), model=mdl, X=X)
    return rows


def _run_e5(ds, ti, y, ok, b, X, S, locked_mask):
    rows = []; ok_all = np.ones(len(b["ids"]), bool)
    for hi, h2 in enumerate(S["h2"]):
        for ai, arch in enumerate(S["arch"]):
            for r in range(S["R"]):
                rng = np.random.default_rng(E.seed_for(5, ds, 10 * hi + ai, r))
                g, ysim = E.simulate_genetic(X, rng, h2, arch)
                for design in ("random", "newgroup"):
                    if design == "random":
                        tr, ca, te = E.e1_split(b, ok_all, rng, locked_mask=locked_mask); sh = None
                    else:
                        sp = E.e2_split(b["clusters"]["km10"], ok_all, rng, "group", locked_mask=locked_mask)
                        if sp is None:
                            continue
                        tr, ca, sh, te, _ = sp
                    tag = dict(rep=r, design=design, h2=h2, arch=arch)
                    rows += [dict(x, truth="phenotype") for x in E.run_replicate(b, ysim, tr, ca, te, shared_ca=sh, weights=False, tag=tag, qs=(0.2,))]
                    rows += [dict(x, truth="genetic") for x in E.run_replicate(b, ysim, tr, ca, te, shared_ca=sh, weights=False, tag=tag, qs=(0.2,),
                                                                              y_eval=g, c_from=g[tr])]
    return rows


def _topk(mu, k):
    sel = np.zeros(len(mu), bool)
    if k > 0:
        sel[np.argsort(-np.asarray(mu))[:k]] = True
    return sel


def _run_e7(ds, ti, y, ok, b, grp, gname, S, locked_mask):
    """Amendment 3 (post hoc; review R00-07, R00-19). Exactly the E1 (gname 'none') or E2 partitions and seeds.
    Adds (i) truncation at fixed fractions (intensity frontier), (ii) truncation of the same number of lines as each
    alpha-controlled rule selected (matched list size), (iii) RM-CS and LGO-CS with the threshold c computed from all
    non-candidate lines (selection and evaluation)."""
    from gscs import selection as SEL
    rows = []; e_idx = 1 if grp is None else 2
    for r in range(S["R"]):
        rng = np.random.default_rng(E.seed_for(e_idx, ds, ti, r))
        if grp is None:
            tr, ca, te = E.e1_split(b, ok, rng, locked_mask=locked_mask); sh = None; tag = dict(rep=r, design="random"); N = np.r_[tr, ca]
        else:
            sp = E.e2_split(grp, ok, rng, "family" if gname == "family" else "group", locked_mask=locked_mask)
            if sp is None:
                continue
            tr, ca, sh, te, tg = sp; tag = dict(rep=r, design="newgroup", target=tg); N = np.r_[tr, ca, sh]
        base = E.run_replicate(b, y, tr, ca, te, shared_ca=sh, weights=False, tag=tag)
        base += _lgo(b, y, N, te, grp, e_idx, ds, ti, r, tr, tag)
        P, _ = E.score_models("GBLUP", b["K"], None, tr, {"te": te, "ca": ca}, y)
        mu_te, mu_ca = P["te"][0], P["ca"][0]; m = len(te)
        for q in E.QS:
            c = float(np.quantile(y[tr], 1 - q))
            for f in S["fracs"]:
                f_, p_, n_, sd_ = E.metrics(_topk(mu_te, max(1, int(round(f * m)))), y[te], c, y[te])
                rows.append(dict(rule=f"trunc{f:g}", alpha=np.nan, q=q, fdp=f_, power=p_, nsel=n_, seldiff=sd_, m=m, **tag))
            for x in base:
                if x["q"] != q or x["rule"] not in ("RM-CS", "LGO-CS", "bayesFDR", "CS-shared", "interval"):
                    continue
                rows.append(dict(x, rule=x["rule"]))                       # the rule itself (identical to E1/E2)
                f_, p_, n_, sd_ = E.metrics(_topk(mu_te, x["nsel"]), y[te], c, y[te])
                rows.append(dict(rule=f"matched:{x['rule']}", alpha=x["alpha"], q=q, fdp=f_, power=p_, nsel=n_, seldiff=sd_, m=m, **tag))
            cN = float(np.quantile(y[N], 1 - q))
            for a in E.ALPHAS:
                f_, p_, n_, sd_ = E.metrics(SEL.cs(y[ca], mu_ca, mu_te, cN, a), y[te], cN, y[te])
                rows.append(dict(rule="RM-CS_cN", alpha=a, q=q, fdp=f_, power=p_, nsel=n_, seldiff=sd_, m=m, **tag))
        rng2 = np.random.default_rng(E.seed_for(e_idx, ds, ti, r) + 555_555)
        cNq = {q: float(np.quantile(y[N], 1 - q)) for q in E.QS}
        rows += [dict(x, rule="LGO-CS_cN") for x in E.lgo_rows(b, y, N, te, grp, rng2, cNq, tag=tag)]
    return rows


def _run_e8(ds, ti, y, ok, b, X, S, locked_mask):
    """Amendment 3 (post hoc; review R00-11): E5 partitions and simulated traits (same seeds), LGO-CS added for
    phenotype and genetic truth."""
    rows = []; ok_all = np.ones(len(b["ids"]), bool)
    for hi, h2 in enumerate(S["h2"]):
        for ai, arch in enumerate(S["arch"]):
            for r in range(S["R"]):
                rng = np.random.default_rng(E.seed_for(5, ds, 10 * hi + ai, r))
                g, ysim = E.simulate_genetic(X, rng, h2, arch)
                for di, design in enumerate(("random", "newgroup")):
                    if design == "random":
                        tr, ca, te = E.e1_split(b, ok_all, rng, locked_mask=locked_mask); N = np.r_[tr, ca]; grp = None
                    else:
                        grp = b["clusters"]["km10"]
                        sp = E.e2_split(grp, ok_all, rng, "group", locked_mask=locked_mask)
                        if sp is None:
                            continue
                        tr, ca, sh, te, _ = sp; N = np.r_[tr, ca, sh]
                    tag = dict(rep=r, design=design, h2=h2, arch=arch)
                    c = {0.2: float(np.quantile(ysim[tr], 0.8))}; cg = {0.2: float(np.quantile(g[tr], 0.8))}
                    seed = E.seed_for(5, ds, 10 * hi + ai, r) + 555_555 + di
                    rows += [dict(x, truth="phenotype") for x in E.lgo_rows(b, ysim, N, te, grp, np.random.default_rng(seed), c, tag=tag)]
                    rows += [dict(x, truth="genetic") for x in E.lgo_rows(b, ysim, N, te, grp, np.random.default_rng(seed), c, tag=tag,
                                                                         y_eval=g, ce_by_q=cg)]
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["quick", "full"], default="quick")
    ap.add_argument("--exp", nargs="*", default=["E1", "E2", "E3", "E4", "E5", "E6"])   # E7, E8: Amendment 3 (post hoc)
    ap.add_argument("--datasets", nargs="*", default=None)
    ap.add_argument("--release", action="store_true"); ap.add_argument("--reason", default="")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2)))
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--split-traits", action="store_true", help="one job per trait (E4: first ntraits; other experiments: all traits)")
    a = ap.parse_args()
    if a.release and not a.reason:
        sys.exit("refusing: --release requires --reason (test-set lock, PREREGISTRATION.md §8)")
    U = units(a.mode, a.exp, a.release)
    if a.datasets:
        U = [u for u in U if u["ds"] in a.datasets]
    if a.split_traits:   # one job per (dataset, trait index); unit outputs and seeds are unchanged
        U = [dict(u, trait_idx=i) for u in U for i in range(u["cfg"].get("ntraits", 40))]   # 40 >= traits of any dataset; extra indices are no-ops
    for u in U:
        u["reason"] = a.reason
    if a.no_resume:
        print("note: --no-resume only affects units whose DONE you delete manually; DONE markers are never removed automatically")
    print(f"{len(U)} jobs; workers={a.workers}", flush=True)
    with Pool(a.workers) as p:
        for msg in p.imap_unordered(run_unit, U):
            print(msg, flush=True)


if __name__ == "__main__":
    main()
