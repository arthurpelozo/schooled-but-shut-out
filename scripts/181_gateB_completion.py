"""Gate B completion (COMPLETION_CHECKLIST items B-1 .. B-10, except B-4).

Uses the Gate B data build and main specification (script 180). Ethiopia is the focal country;
B-1/B-2/B-3/B-9 are also run for India and Peru so the cross-country contrast can be re-checked.

B-1  reference group: YC-reference and pooled (Neumark) reference.
B-2  functional form: logit OC outcome model; gradient boosting (sklearn HistGradientBoosting,
     fixed hyper-parameters recorded below) for OB and a 5-fold cross-fitted DR.
B-3  trimmed common support: propensity in [0.05, 0.95].
B-5  S1 with 500 reps; S5 calibration curve: E1 by decile of the OC-model p-hat(NEET), with the
     S1 null band per decile.
B-6  hump-shaped injection (shift concentrated around maths percentile 0.7, peak 10pp).
B-7  determinism: SHA-256 of every input file; primary estimate recomputed twice.
B-8  migrants abroad imputed at the NEET rate of observed internal movers; breakdown point:
     constant NEET rate q for all YC attritors (OC attritors imputed at OC-model predictions)
     at which E1 = 0.
B-9  CR2 (Bell-McCaffrey) with Imbens-Kolesar degrees of freedom for the pooled delta;
     randomisation inference permuting cohort labels within site.
B-10 secondary family by sex (Ethiopia): {NEET, work, enrolment, ever tertiary} x {all, women,
     men}; Romano-Wolf step-down on studentised site-bootstrap draws (B = 999).
Aggregates only; seed fixed.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import warnings
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import KFold

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
OUT = gb.OUT
SEED = 20261122
HGB = dict(max_iter=200, learning_rate=0.05, max_depth=3, min_samples_leaf=20, l2_regularization=1.0)


def main_spec(country):
    return gc.main_spec(country)


def jk(fun, d):
    sites = sorted(d.site.unique())
    th = np.array([fun(d[d.site != s]) for s in sites])
    G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))
    return se, G


def summarize(est, se, G):
    q = stats.t.ppf(0.975, G - 1)
    return {"est": float(est), "se": float(se), "ci": [float(est - q * se), float(est + q * se)], "p_t": float(2 * stats.t.sf(abs(est / se), G - 1)) if se > 0 else None}


# ---------------- B-1 reference groups
def e1_yc_reference(d, xc):
    sites = sorted(d.site.unique())
    X = gb.design(d, xc, sites)
    yc = (d.yc == 1).to_numpy(); y = d.neet.to_numpy(float)
    b = np.linalg.lstsq(X[yc], y[yc], rcond=None)[0]
    # unexplained part evaluated at OC characteristics: E[m_YC(X_OC)] - mean(Y_OC)
    return float((X[~yc] @ b).mean() - y[~yc].mean())


def e1_pooled_reference(d, xc):
    sites = sorted(d.site.unique())
    X = gb.design(d, xc, sites)
    yc = (d.yc == 1).to_numpy(); y = d.neet.to_numpy(float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    return float((y[yc].mean() - (X[yc] @ b).mean()) - (y[~yc].mean() - (X[~yc] @ b).mean()))


# ---------------- B-2 functional form
def e1_logit(d, xc):
    sites = sorted(d.site.unique())
    X = gb.design(d, xc, sites)
    yc = (d.yc == 1).to_numpy(); y = d.neet.to_numpy(float)
    b = gb.logit_fit(X[~yc], y[~yc])
    p = 1 / (1 + np.exp(-np.clip(X[yc] @ b, -30, 30)))
    return float(y[yc].mean() - p.mean())


def features(d, xc):
    S = pd.get_dummies(d.site.astype(int), prefix="s", dtype=float)
    return np.column_stack([d[xc].to_numpy(float), S.to_numpy()])


def e1_hgb(d, xc, crossfit_dr=False, rng_seed=SEED):
    F = features(d, xc)
    yc = (d.yc == 1).to_numpy(); y = d.neet.to_numpy(int)
    if not crossfit_dr:
        m = HistGradientBoostingClassifier(random_state=rng_seed, **HGB).fit(F[~yc], y[~yc])
        return float(y[yc].mean() - m.predict_proba(F[yc])[:, 1].mean())
    # cross-fitted AIPW: outcome model on OC folds, propensity on all folds
    idx = np.arange(len(d))
    m0 = np.zeros(len(d)); ps = np.zeros(len(d))
    for tr, te in KFold(5, shuffle=True, random_state=rng_seed).split(idx):
        tr_oc = tr[~yc[tr]]
        mo = HistGradientBoostingClassifier(random_state=rng_seed, **HGB).fit(F[tr_oc], y[tr_oc])
        m0[te] = mo.predict_proba(F[te])[:, 1]
        mp = HistGradientBoostingClassifier(random_state=rng_seed, **HGB).fit(F[tr], yc[tr].astype(int))
        ps[te] = np.clip(mp.predict_proba(F[te])[:, 1], 0.01, 0.99)
    odds = ps[~yc] / (1 - ps[~yc])
    mu = m0[yc].mean() + np.sum(odds * (y[~yc] - m0[~yc])) / odds.sum()
    return float(y[yc].mean() - mu)


# ---------------- B-9 CR2 + IK df for pooled delta; RI within site
def cr2_ik(d, xc):
    sites = sorted(d.site.unique())
    X = np.column_stack([gb.design(d, xc, sites), d.yc.to_numpy(float)])
    y = d.neet.to_numpy(float)
    XtXi = np.linalg.pinv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    c = np.zeros(X.shape[1]); c[-1] = 1.0
    cl = d.site.to_numpy()
    N = len(y)
    H = None
    meat = np.zeros((X.shape[1], X.shape[1]))
    Gcols = np.zeros((N, len(sites)))
    for j, s in enumerate(sites):
        idx = np.where(cl == s)[0]
        Xg = X[idx]
        Hgg = Xg @ XtXi @ Xg.T
        w, V = np.linalg.eigh(np.eye(len(idx)) - Hgg)
        w = np.clip(w, 1e-12, None)
        Ag = V @ np.diag(w ** -0.5) @ V.T
        ug = Xg.T @ Ag @ e[idx]
        meat += np.outer(ug, ug)
        # IK: column g = (I - H)[:, idx] A_g X_g (X'X)^-1 c
        v = Ag @ Xg @ XtXi @ c                        # length n_g
        col = -X @ (XtXi @ (Xg.T @ v))                # -H[:, idx] v
        col[idx] += v                                 # + I[:, idx] v
        Gcols[:, j] = col
    V = XtXi @ meat @ XtXi
    se = float(np.sqrt(V[-1, -1]))
    GtG = Gcols.T @ Gcols
    df = float(np.trace(GtG) ** 2 / np.trace(GtG @ GtG))
    t = b[-1] / se
    return {"delta": float(b[-1]), "se_cr2": se, "df_ik": df, "p_cr2_ik": float(2 * stats.t.sf(abs(t), df))}


def ri_within_site(d, xc, rng, R=2999):
    sites = sorted(d.site.unique())
    X0 = gb.design(d, xc, sites)
    y = d.neet.to_numpy(float)
    def delta(lab):
        X = np.column_stack([X0, lab])
        return np.linalg.lstsq(X, y, rcond=None)[0][-1]
    obs = delta(d.yc.to_numpy(float))
    lab0 = d.yc.to_numpy(float); grp = d.site.to_numpy()
    idx_by = {s: np.where(grp == s)[0] for s in sites}
    perm = np.empty(R)
    for r in range(R):
        lab = lab0.copy()
        for s, ix in idx_by.items():
            lab[ix] = rng.permutation(lab0[ix])
        perm[r] = delta(lab)
    return {"delta": float(obs), "ri_p": float((np.abs(perm) >= abs(obs)).mean()), "R": R}


# ---------------- B-5 S1 (500) + S5 calibration curve
def s1_s5(d, xc, rng, R=500):
    sp = gb.Spec("main", xc)
    sites = sorted(d.site.unique())
    X = gb.design(d, xc, sites)
    oc = (d.yc == 0).to_numpy(); y = d.neet.to_numpy(float)
    b = np.linalg.lstsq(X[oc], y[oc], rcond=None)[0]
    phat = X @ b
    edges = np.quantile(phat[oc], np.linspace(0, 1, 11))
    edges[0], edges[-1] = -np.inf, np.inf
    yc_bins = np.digitize(phat[~oc], edges[1:-1])
    e1_bins = pd.Series(y[~oc] - phat[~oc]).groupby(yc_bins).mean()
    ocd = d[oc].reset_index(drop=True)
    placebo_mean, placebo_bins = [], []
    for _ in range(R):
        half = ocd.groupby("site", group_keys=False)[ocd.columns.tolist()].apply(lambda g: g.sample(frac=0.5, random_state=int(rng.integers(1e9))))
        a, bpart = ocd.drop(index=half.index), half
        Xa = gb.design(a, xc, sorted(a.site.unique()))
        ba = np.linalg.lstsq(Xa, a.neet.to_numpy(float), rcond=None)[0]
        Xb = gb.design(bpart, xc, sorted(a.site.unique()))
        pb = Xb @ ba
        res = bpart.neet.to_numpy(float) - pb
        placebo_mean.append(res.mean())
        placebo_bins.append(pd.Series(res).groupby(np.digitize(pb, edges[1:-1])).mean())
    pbins = pd.concat(placebo_bins, axis=1)
    band = pbins.quantile([0.025, 0.975], axis=1).T
    out = {"S1_500": {"mean": float(np.mean(placebo_mean)), "sd": float(np.std(placebo_mean)),
                      "p2.5": float(np.percentile(placebo_mean, 2.5)), "p97.5": float(np.percentile(placebo_mean, 97.5))},
           "S5_deciles": []}
    for k in sorted(e1_bins.index):
        lo, hi = band.loc[k].tolist() if k in band.index else (np.nan, np.nan)
        out["S5_deciles"].append({"decile": int(k) + 1, "yc_n": int((yc_bins == k).sum()), "E1_pp": float(100 * e1_bins[k]),
                                  "null_band_pp": [float(100 * lo), float(100 * hi)], "outside_band": bool(e1_bins[k] > hi or e1_bins[k] < lo)})
    return out


# ---------------- B-6 hump injection
def hump_injection(d, xc, rng, R=200):
    sites = sorted(d.site.unique())
    X = gb.design(d, xc, sites)
    oc = (d.yc == 0).to_numpy(); y = d.neet.to_numpy(float)
    b = np.linalg.lstsq(X[oc], y[oc], rcond=None)[0]
    base = np.clip(X[~oc] @ b, 0.001, 0.999)
    shift = 0.10 * np.exp(-((d.math_pct.to_numpy()[~oc] - 0.7) / 0.12) ** 2)
    truth_mean = np.mean(np.clip(base + shift, 0.001, 0.999) - base)
    terc = pd.qcut(d.math_pct.to_numpy()[~oc], 3, labels=False)
    truth_terc = pd.Series(np.clip(base + shift, 0.001, 0.999) - base).groupby(terc).mean()
    est_m, cover, est_t = [], [], []
    sp = gb.Spec("main", xc)
    for _ in range(R):
        ys = y.copy()
        ys[~oc] = rng.binomial(1, np.clip(base + shift, 0.001, 0.999))
        ds = d.assign(neet=ys)
        e = gb.estimate(ds, sp, "neet", which=("ob",))["ob"]
        se, G, _ = gb.jackknife(ds, sp, "neet", "ob")
        lo, hi = gb.ci_t(e, se, G)
        est_m.append(e - truth_mean); cover.append(lo <= truth_mean <= hi)
        Xs = gb.design(ds, xc, sites)
        bs = np.linalg.lstsq(Xs[oc], ys[oc], rcond=None)[0]
        est_t.append(pd.Series(ys[~oc] - Xs[~oc] @ bs).groupby(terc).mean().to_numpy())
    est_t = np.array(est_t)
    return {"true_mean_shift_pp": float(100 * truth_mean), "bias_pp": float(100 * np.mean(est_m)), "coverage_95": float(np.mean(cover)),
            "true_shift_by_maths_tercile_pp": (100 * truth_terc).round(2).tolist(),
            "mean_estimated_shift_by_tercile_pp": (100 * est_t.mean(axis=0)).round(2).tolist(),
            "shape_recovered": bool(np.argmax(est_t.mean(axis=0)) == int(np.argmax(truth_terc.to_numpy())))}


# ---------------- B-7 determinism
def determinism(country, xc):
    cfg = gb.COUNTRY[country]
    files = [gb.CON / cfg["con"], cfg["r5"], cfg["r7"], gb.IRT / "all_countries_math_irt_scores.dta", gb.IRT / "all_countries_ppvt_irt_scores.dta"]
    hashes = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    sp = gb.Spec("main", xc)
    runs = []
    for _ in range(2):
        df = gb.build(country)
        d = gb.prepare(df, sp, "neet")
        runs.append(repr(gb.estimate(d, sp, "neet")))
    return {"input_sha256": hashes, "two_runs_identical": runs[0] == runs[1]}


# ---------------- B-8 movers scenario + breakdown point
def movers_and_breakdown(df, xc):
    sp = gb.Spec("main", xc)
    d = gb.prepare(df, sp, "neet")
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    cur = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]])[["childid", "clustid"]]
    dm = d.merge(cur, on="childid", how="left")
    mover = dm.clustid.notna() & (dm.clustid != dm.site)
    rate = dm[mover].groupby("yc").neet.mean()
    base = df.dropna(subset=xc)
    base = base[base.site.isin(set(d.site)) & (base.died22 != 1)]
    ab = base[base.abroad22 == 1].copy()
    ab["neet"] = ab.yc.map(rate); ab["observed22"] = 1.0
    e_mov = gb.estimate(pd.concat([d, ab]), sp, "neet", which=("ob",))["ob"]
    # breakdown: all alive non-observed (incl. abroad, phone, not found, refused)
    att = base[base.observed22 != 1].copy()
    sites = sorted(d.site.unique())
    X = gb.design(d, xc, sites)
    oc = (d.yc == 0).to_numpy()
    b = np.linalg.lstsq(X[oc], d.neet.to_numpy(float)[oc], rcond=None)[0]
    att_oc = att[att.yc == 0].copy()
    att_oc["neet"] = np.clip(gb.design(att_oc, xc, sites) @ b, 0, 1); att_oc["observed22"] = 1.0
    def e1_at(q):
        a = att[att.yc == 1].copy(); a["neet"] = q; a["observed22"] = 1.0
        return gb.estimate(pd.concat([d, att_oc, a]), sp, "neet", which=("ob",))["ob"]
    lo, hi = 0.0, 1.0
    e_lo = e1_at(0.0)
    if e_lo > 0:
        q_star = None  # even q = 0 does not kill E1
    else:
        for _ in range(40):
            mid = (lo + hi) / 2
            (lo, hi) = (mid, hi) if e1_at(mid) < 0 else (lo, mid)
        q_star = (lo + hi) / 2
    return {"mover_neet_rate": {("YC" if k else "OC"): float(v) for k, v in rate.items()}, "abroad_at_mover_rate_ob": float(e_mov),
            "n_attritors": {("YC" if k else "OC"): int(v) for k, v in att.groupby("yc").size().items()},
            "E1_if_all_YC_attritors_have_NEET_0": float(e_lo), "breakdown_q": q_star,
            "observed_YC_NEET": float(d[d.yc == 1].neet.mean())}


# ---------------- B-10 secondary family by sex, Romano-Wolf
def secondary_family(df, xc, rng, B=999):
    df = gc.education_flags(df)
    fam = []
    for y in ("neet", "work12", "enrolled", "ever_tert"):
        for sex, f in (("all", None), ("women", 1.0), ("men", 0.0)):
            fam.append((y, sex, f))
    def stat_all(dd):
        vals = []
        for y, sex, f in fam:
            s = dd if f is None else dd[dd.female == f]
            sp = gb.Spec("main", [c for c in xc if not (f is not None and c == "female")])
            p = gb.prepare(s, sp, y)
            vals.append(gb.estimate(p, sp, y, which=("ob",))["ob"])
        return np.array(vals)
    obs = stat_all(df)
    sites = df.site.unique()
    grp = {s: g for s, g in df.groupby("site")}
    draws = []
    for _ in range(B):
        pick = rng.choice(sites, len(sites), replace=True)
        bs = pd.concat([grp[s].assign(site=i) for i, s in enumerate(pick)], ignore_index=True)
        draws.append(stat_all(bs))
    draws = np.array(draws)
    sd = draws.std(axis=0)
    t_obs = np.abs(obs / sd)
    t_null = np.abs((draws - draws.mean(axis=0)) / sd)
    order = np.argsort(-t_obs)
    p_rw = np.empty(len(fam)); running = 0.0
    for rank, j in enumerate(order):
        remaining = order[rank:]
        p = float((t_null[:, remaining].max(axis=1) >= t_obs[j]).mean())
        running = max(running, p)
        p_rw[j] = running
    rows = []
    for j, (y, sex, _) in enumerate(fam):
        ci = np.percentile(draws[:, j], [2.5, 97.5]).tolist()
        rows.append({"outcome": y, "group": sex, "E1_pp": float(100 * obs[j]), "boot_ci_pp": [100 * c for c in ci], "p_romano_wolf": float(p_rw[j])})
    return rows


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    rng = np.random.default_rng(SEED)
    out = {"deferred": {"B-4": "Aspirations/self-efficacy at 12 are not in the constructed files; raw OC-R2 and YC-R4 items differ in wording/horizon, so comparability is not established. Not run."},
           "hgb_hyperparameters": HGB}
    for country in gb.COUNTRY:
        df = gb.build(country)
        sp = main_spec(country)
        xc = sp.xcols
        d = gb.prepare(df, sp, "neet")
        r = {}
        for name, fun in (("OC_reference_OB", lambda dd: gb.estimate(dd, sp, "neet", which=("ob",))["ob"]),
                          ("YC_reference", lambda dd: e1_yc_reference(dd, xc)),
                          ("pooled_Neumark_reference", lambda dd: e1_pooled_reference(dd, xc)),
                          ("logit_OB", lambda dd: e1_logit(dd, xc))):
            se, G = jk(fun, d)
            r[name] = summarize(fun(d), se, G)
        # HGB: point estimates + jackknife (OB) ; cross-fitted DR point estimate + jackknife
        for name, cf in (("HGB_OB", False), ("HGB_crossfit_DR", True)):
            f = lambda dd, cf=cf: e1_hgb(dd, xc, crossfit_dr=cf)
            se, G = jk(f, d)
            r[name] = summarize(f(d), se, G)
        # B-3 trimmed support
        sites = sorted(d.site.unique())
        X = gb.design(d, xc, sites)
        g = gb.logit_fit(X, d.yc.to_numpy(float))
        ps = 1 / (1 + np.exp(-np.clip(X @ g, -30, 30)))
        keep = (ps >= 0.05) & (ps <= 0.95)
        dt = d[keep]
        dt = dt[dt.site.isin(set(dt[dt.yc == 0].site) & set(dt[dt.yc == 1].site))]
        for k in ("ob", "dr"):
            fn = lambda dd, k=k: gb.estimate(dd, sp, "neet", which=(k,))[k]
            se, G = jk(fn, dt)
            r[f"trimmed_{k}"] = {**summarize(fn(dt), se, G), "share_dropped": float(1 - keep.mean())}
        r["B9_CR2_IK"] = cr2_ik(d, xc)
        r["B9_RI_within_site"] = ri_within_site(d, xc, rng)
        if country == "Ethiopia":
            r["B5_S1_S5"] = s1_s5(d, xc, rng)
            r["B6_hump_injection"] = hump_injection(d, xc, rng)
            r["B7_determinism"] = determinism(country, xc)
            r["B8_movers_breakdown"] = movers_and_breakdown(df, xc)
            r["B10_secondary_family_RW"] = secondary_family(df, xc, rng)
        out[country] = r
        print(country, "done", flush=True)
    (OUT / "gateB_completion_2026_11_20.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
