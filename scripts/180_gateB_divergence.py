"""Gate B: is the cohort divergence real?  (RESEARCH_DESIGN_2026_11_19.md §5, with deviations D1-D17.)

Estimand E1 (predictive divergence): mean(Y_YC) - mean(m_OC(X_YC)), where m_OC is the OC
conditional mean of the age-22 outcome given age-15 preparation X and the R1 baseline site.

Fixed choices (pre-specified in the design and in Gate A):
  outcome    official 12-month NEET (D14); enrolment rule: constructed `enrol` (ET, IN) and the
             full-time item (PE, D14a); Ethiopian R7 phone interviews excluded.
  X (main)   within-cohort maths percentile at 15 (D16), grade at 15 (not Peru: absent for OC),
             enrolled at 15, wealth index at 15, female, urban at 15, caregiver education.
  site       Round 1 baseline sentinel site (D15), fixed effects and clusters (G = 20).
  estimators OB (OLS, OC reference); DFL reweighting; doubly robust AIPW (D1);
             pooled-coefficient regression with a YC indicator (for WCR inference).
  inference  leave-one-site-out jackknife (CV3-type) with t(G-1); site-pairs bootstrap (B=999);
             WCR wild cluster bootstrap with Rademacher weights (B=9,999) for the pooled delta (D13).
Specification set (Altonji-type stability and confounder checks):
  main | no_math | math_interp (OC maths at 15 interpolated from ages 12 and 19) |
  plus_ppvt (PPVT theta, within language) | rich (main + height-for-age z at 15 + household size
  + ethnicity) | plus_month (interview month at 22) | drought (Ethiopia only: 2015 kiremt
  rainfall z for the OC community, YC predicted at z = 0 -- an explicit extrapolation).
Selection (§5.4): response IPW; Lee bounds; migrants-abroad scenarios (NEET = 0 / 1).
Sanity checks: S1 OC split-sample placebo; S2 injection with known shifts (bias and coverage
of the jackknife CI); S3 placebo life stage (age 12 -> enrolled at 15); S6 statsmodels check.
Seeds fixed. Reads restricted microdata; writes aggregates only.
"""
from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
YL = ROOT / "data_raw/restricted/young_lives/extracted"
CON = YL / "9543/UKDA-9543-stata/stata/stata13"
IRT = YL / "7483/UKDA-7483-stata/stata/stata13"
B5 = YL / "8357/UKDA-8357-stata/stata/stata13"
B7 = YL / "9538/UKDA-9538-stata/stata/stata13"
CLIM = YL / "9251/UKDA-9251-stata/stata/stata13/et_udel_clim.dta"
OUT = ROOT / "results"
SEED = 20261120
B_BOOT, B_WCR, R_S1, R_S2 = 999, 9999, 200, 200
COUNTRY = {
    "Ethiopia": dict(code=1, pre="ET", con="ethiopia_constructed_r1r7.dta",
                     r5=B5 / "ethiopia_r5/etoc_ch_anon/et_r5_occh_olderchild.dta", w5=["WRMM12R5", "WRNO12R5", "WROW12R5"],
                     r7=B7 / "ethiopia_r7/et_r7_ycch_arch.dta", fulltime=None, grade15=True),
    "India": dict(code=2, pre="IN", con="india_constructed_r1r7.dta",
                  r5=B5 / "india_r5/inoc_ch_anon/in_r5_occh_olderchild.dta", w5=["WRMM12R5", "WRNO12R5", "WROW12R5"],
                  r7=B7 / "india_r7/in_r7_ycch_arch.dta", fulltime=None, grade15=True),
    "Peru": dict(code=3, pre="PE", con="peru_constructed_r1r7.dta",
                 r5=B5 / "peru_r5/pe_oc_ch_anon/pe_r5_occh_olderchild.dta", w5=["W12MEMR5", "W12NOMR5", "W12OWNR5"],
                 r7=B7 / "peru_r7/pe_r7_ycch_arch.dta", fulltime=("ENRSCHR5", "curredur7"), grade15=False),
}
OUTCOMES = ["neet", "work12", "enrolled"]


# ----------------------------------------------------------------------------- data
def years(s):
    out = s.astype(float)
    out = out.where(~out.between(13, 16), 13).where(~out.isin([28, 29]), 0)
    return out.where(out.between(0, 13))


def build(country: str) -> pd.DataFrame:
    c = COUNTRY[country]
    con = pd.read_stata(CON / c["con"], convert_categoricals=False)
    cid = lambda x: c["pre"] + str(int(x)).zfill(6)
    # outcomes at 22
    r5 = pd.read_stata(c["r5"], convert_categoricals=False)
    o5 = pd.DataFrame({"childid": r5.CHILDCODE.map(cid), "work12": (r5[c["w5"]] == 1).any(axis=1).astype(float), "phone": 0.0})
    if c["fulltime"]:
        o5["ft"] = (r5[c["fulltime"][0]] == 1).astype(float).where(r5[c["fulltime"][0]].isin([0, 1, 2]))
    r7 = pd.read_stata(c["r7"], convert_categoricals=False)
    o7 = pd.DataFrame({"childid": r7.childid, "work12": (r7[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float), "phone": 0.0})
    if c["fulltime"]:
        o7["ft"] = (r7[c["fulltime"][1]] == 1).astype(float).where(r7[c["fulltime"][1]].isin([0, 1, 2, 3]))
    # skills
    math = pd.read_stata(IRT / "all_countries_math_irt_scores.dta", convert_categoricals=False)
    math = math[math.country == c["code"]]
    ppvt = pd.read_stata(IRT / "all_countries_ppvt_irt_scores.dta", convert_categoricals=False)
    ppvt = ppvt[ppvt.country == c["code"]]
    site1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
    frames = []
    for yc, r15, r22, o22 in ((0, 3, 5, o5), (1, 5, 7, o7)):
        cols15 = ["childid", "enrol", "hghschoolgrade", "wi", "chsex", "typesite", "caredu", "zhfa", "hhsize", "chethnic"]
        cols15 += ["commid"] if "commid" in con else []  # Peru has no commid (placeid instead); only Ethiopia uses it (drought)
        p = con[(con.yc == yc) & (con["round"] == r15) & (con.inround == 1)][cols15]
        p = p.merge(math[math["round"] == r15][["childid", "math"]], on="childid", how="left")
        if yc == 0:  # interpolated OC maths at 15 from ages 12 (R2) and 19 (R4), D16 sensitivity
            mi = math[math["round"].isin([2, 4])].pivot_table(index="childid", columns="round", values="math")
            p = p.merge((mi[2] * 4 / 7 + mi[4] * 3 / 7).rename("math_interp").reset_index(), on="childid", how="left")
        else:
            p["math_interp"] = p["math"]
        p = p.merge(ppvt[ppvt["round"] == r15][["childid", "theta_eap", "language"]], on="childid", how="left")
        a = con[(con.yc == yc) & (con["round"] == r22)][["childid", "inround", "status", "enrol", "dint", "in_phone_r7" if "in_phone_r7" in con else "inround"]]
        a = a.loc[:, ~a.columns.duplicated()].rename(columns={"enrol": "enrol22", "inround": "inround22"})
        m = p.merge(a, on="childid", how="left").merge(o22, on="childid", how="left").merge(site1, on="childid", how="left")
        m["yc"] = yc
        frames.append(m)
    df = pd.concat(frames, ignore_index=True)
    assert df.site.notna().all(), "every child must have an R1 baseline site"
    df["site"] = df.site.astype(int)
    # Ethiopian phone interviews (R7) -> treated as not observed for the official outcome
    if "in_phone_r7" in df:
        df.loc[(df.yc == 1) & (df.in_phone_r7 == 1), "work12"] = np.nan
    if c["fulltime"]:
        df["enrolled"] = df.ft
    else:
        df["enrolled"] = (df.enrol22 == 1).astype(float).where(df.enrol22.notna() & (df.enrol22 < 77))
    df["observed22"] = ((df.inround22 == 1) & df.work12.notna() & df.enrolled.notna()).astype(float)
    df["neet"] = ((df.work12 == 0) & (df.enrolled == 0)).astype(float).where(df.observed22 == 1)
    df.loc[df.observed22 == 0, ["work12", "enrolled"]] = np.nan
    df["enrol15"] = (df.enrol == 1).astype(float).where(df.enrol.notna() & (df.enrol < 77))
    df["grade15"] = years(df.hghschoolgrade)
    df["wi15"] = df.wi
    df["female"] = (df.chsex == 2).astype(float)
    df["urban15"] = (df.typesite == 1).astype(float).where(df.typesite.isin([1, 2]))
    df["caredu15"] = years(df.caredu)
    df["math_pct"] = df.groupby("yc").math.rank(pct=True)
    df["math_interp_z"] = (df.math_interp - df.math_interp.mean()) / df.math_interp.std()
    df["ppvt_z"] = df.groupby("language").theta_eap.transform(lambda s: (s - s.mean()) / s.std())
    df["zhfa15"] = df.zhfa.where(df.zhfa.between(-6, 6))
    df["hhsize15"] = df.hhsize
    df["month22"] = pd.to_datetime(df.dint, errors="coerce").dt.month
    df["abroad22"] = (df.status == 3).astype(float)
    df["died22"] = (df.status == 2).astype(float)
    df.attrs["country"] = country
    return df


def add_drought(df: pd.DataFrame) -> pd.DataFrame:
    clim = pd.read_stata(CLIM, convert_categoricals=False)
    k = clim[clim.MONTH.isin([6, 7, 8, 9])].groupby(["COMMID", "YEAR"]).PRCP.sum().reset_index()
    base = k[k.YEAR.between(1981, 2010)].groupby("COMMID").PRCP.agg(["mean", "std"])
    z15 = (k[k.YEAR == 2015].set_index("COMMID").PRCP - base["mean"]) / base["std"]
    df = df.copy()
    df["drought_z"] = np.where(df.yc == 0, df.commid.map(z15), 0.0)  # YC evaluated at a normal year (z = 0)
    return df


# ----------------------------------------------------------------------------- estimators
def design(d: pd.DataFrame, xcols: list, sites: list, extra_dummies: list | None = None) -> np.ndarray:
    parts = [np.ones(len(d)), d[xcols].to_numpy(float).T]
    S = (d.site.to_numpy()[:, None] == np.array(sites)[None, 1:]).astype(float)
    mats = [np.column_stack([parts[0], parts[1].T]) if len(xcols) else parts[0][:, None], S]
    for col in extra_dummies or []:
        levels = sorted(d[col].dropna().unique())[1:]
        mats.append((d[col].to_numpy()[:, None] == np.array(levels)[None, :]).astype(float))
    return np.column_stack(mats)


def logit_fit(X, y, w=None, iters=50):
    w = np.ones(len(y)) if w is None else w
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        g = X.T @ (w * (y - p))
        H = (X * (w * p * (1 - p))[:, None]).T @ X + 1e-6 * np.eye(X.shape[1])
        step = np.linalg.solve(H, g)
        b += step
        if np.max(np.abs(step)) < 1e-8:
            break
    return b


class Spec:
    def __init__(self, name, xcols, dummies=(), drought=False):
        self.name, self.xcols, self.dummies, self.drought = name, list(xcols), list(dummies), drought


def prepare(df, spec, y):
    need = spec.xcols + spec.dummies + [y, "site", "yc"] + (["drought_z"] if spec.drought else [])
    d = df[df.observed22 == 1].dropna(subset=need).copy()
    shared = sorted(set(d[d.yc == 0].site) & set(d[d.yc == 1].site))
    d = d[d.site.isin(shared)]
    for col in spec.dummies:  # dummy levels must appear in the OC (reference) sample
        d = d[d[col].isin(set(d[d.yc == 0][col]))]
    return d


def estimate(d, spec, y, w=None, which=("ob", "dfl", "dr")):
    sites = sorted(d.site.unique())
    x = spec.xcols + (["drought_z"] if spec.drought else [])
    X = design(d, x, sites, spec.dummies)
    yv = d[y].to_numpy(float)
    oc, yc = (d.yc == 0).to_numpy(), (d.yc == 1).to_numpy()
    w = np.ones(len(d)) if w is None else w
    sw = np.sqrt(w[oc])
    b, *_ = np.linalg.lstsq(X[oc] * sw[:, None], yv[oc] * sw, rcond=None)
    m0 = X @ b
    ybar = np.average(yv[yc], weights=w[yc])
    out = {"yc_mean": ybar, "oc_mean": np.average(yv[oc], weights=w[oc]), "n_oc": int(oc.sum()), "n_yc": int(yc.sum())}
    if "ob" in which:
        out["ob"] = ybar - np.average(m0[yc], weights=w[yc])
    if "dfl" in which or "dr" in which:
        Xp = X[:, [i for i in range(X.shape[1]) if spec.drought is False or i != 1 + x.index("drought_z")]]
        g = logit_fit(Xp, yc.astype(float), w)
        p = 1 / (1 + np.exp(-np.clip(Xp @ g, -30, 30)))
        odds = w[oc] * p[oc] / (1 - p[oc])
        out["overlap_yc_p_gt_0.95"] = float((p[yc] > 0.95).mean())
        out["max_norm_weight_oc"] = float(odds.max() / odds.sum())
        if "dfl" in which:
            out["dfl"] = ybar - np.sum(odds * yv[oc]) / odds.sum()
        if "dr" in which:
            mu = np.average(m0[yc], weights=w[yc]) + np.sum(odds * (yv[oc] - m0[oc])) / odds.sum()
            out["dr"] = ybar - mu
    return out


def jackknife(d, spec, y, key):
    sites = sorted(d.site.unique())
    th = np.array([estimate(d[d.site != s], spec, y, which=(key,))[key] for s in sites])
    G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))
    return se, G, th


def site_bootstrap(d, spec, y, keys, rng, B):
    sites = d.site.unique()
    grp = {s: g for s, g in d.groupby("site")}
    draws = []
    for _ in range(B):
        pick = rng.choice(sites, len(sites), replace=True)
        bs = pd.concat([grp[s].assign(site=i) for i, s in enumerate(pick)], ignore_index=True)
        if bs.yc.nunique() < 2:
            continue
        r = estimate(bs, spec, y, which=keys)
        draws.append([r[k] for k in keys])
    return np.array(draws)


def pooled_wcr(d, spec, y, rng, B):
    """Pooled regression y = X b + delta*YC + site FE; CV3 jackknife SE for delta and WCR p-value."""
    sites = sorted(d.site.unique())
    X0 = design(d, spec.xcols, sites, spec.dummies)
    X = np.column_stack([X0, d.yc.to_numpy(float)])
    yv = d[y].to_numpy(float)
    cl = d.site.to_numpy()
    beta = np.linalg.lstsq(X, yv, rcond=None)[0]
    delta = beta[-1]
    XtXi = np.linalg.pinv(X.T @ X)

    def cv1_t(yy):
        bb = XtXi @ (X.T @ yy)
        e = yy - X @ bb
        meat = np.zeros((X.shape[1], X.shape[1]))
        for s in sites:
            idx = cl == s
            sg = X[idx].T @ e[idx]
            meat += np.outer(sg, sg)
        G = len(sites)
        V = G / (G - 1) * (len(yy) - 1) / (len(yy) - X.shape[1]) * XtXi @ meat @ XtXi
        return bb[-1] / np.sqrt(V[-1, -1])
    t_obs = cv1_t(yv)
    # restricted model (delta = 0)
    br = np.linalg.lstsq(X0, yv, rcond=None)[0]
    fit_r, e_r = X0 @ br, yv - X0 @ br
    site_idx = np.searchsorted(sites, cl)
    tb = np.empty(B)
    for i in range(B):
        v = rng.choice([-1.0, 1.0], len(sites))[site_idx]
        tb[i] = cv1_t(fit_r + e_r * v)
    p_wcr = float((np.abs(tb) >= abs(t_obs)).mean())
    th = []
    for s in sites:
        k = cl != s
        th.append(np.linalg.lstsq(X[k], yv[k], rcond=None)[0][-1])
    th = np.array(th)
    G = len(sites)
    se_cv3 = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))
    return {"delta": delta, "se_cv3": se_cv3, "p_cv3_t": float(2 * stats.t.sf(abs(delta / se_cv3), G - 1)),
            "t_cv1": float(t_obs), "p_wcr": p_wcr, "G": G}


def ci_t(est, se, G):
    q = stats.t.ppf(0.975, G - 1)
    return [est - q * se, est + q * se]


# ----------------------------------------------------------------------------- selection
def ipw_weights(df, spec):
    """P(observed at 22 | X15, site) within cohort, among those alive and not abroad; weights 1/p."""
    w = pd.Series(np.nan, index=df.index)
    base = df.dropna(subset=spec.xcols + spec.dummies)
    base = base[(base.died22 != 1)]
    for yc, g in base.groupby("yc"):
        sites = sorted(g.site.unique())
        X = design(g, spec.xcols, sites, spec.dummies)
        r = (g.observed22 == 1).astype(float).to_numpy()
        b = logit_fit(X, r)
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        w.loc[g.index] = 1 / np.clip(p, 0.05, 1)
    return w


def lee_and_abroad(df, spec, y):
    base = df.dropna(subset=spec.xcols + spec.dummies)
    alive = base[base.died22 != 1]
    ret = alive.groupby("yc").observed22.mean()
    d = prepare(df, spec, y)
    out = {"retention_alive": {("YC" if k else "OC"): round(float(v), 3) for k, v in ret.items()}}
    hi = int(ret.idxmax())
    frac = float((ret.max() - ret.min()) / ret.max())
    out["trim_cohort"], out["trim_fraction"] = ("YC" if hi else "OC"), round(frac, 4)
    res = {}
    for side, drop_val in (("drop_y1", 1.0), ("drop_y0", 0.0)):
        g = d[d.yc == hi]
        cand = g[g[y] == drop_val].index
        k = min(int(round(frac * len(g))), len(cand))
        rng = np.random.default_rng(SEED)
        drop = rng.choice(cand, k, replace=False) if k > 0 else []
        res[side] = estimate(d.drop(index=drop), spec, y, which=("ob",))["ob"]
    out["lee_bounds_ob"] = sorted(res.values())
    # migrants-abroad scenarios: add them back with imputed outcome, both cohorts
    ab = base[(base.abroad22 == 1)].copy()
    ab = ab[ab.site.isin(set(d.site))]
    for val in (0.0, 1.0):
        a = ab.copy(); a[y] = val; a["observed22"] = 1.0
        out[f"abroad_as_{int(val)}_ob"] = estimate(pd.concat([d, a]), spec, y, which=("ob",))["ob"]
    out["n_abroad_added"] = {("YC" if k else "OC"): int(v) for k, v in ab.groupby("yc").size().items()}
    return out


# ----------------------------------------------------------------------------- sanity checks
def s1_placebo(d, spec, y, rng):
    oc = d[d.yc == 0]
    vals = []
    for _ in range(R_S1):
        half = oc.groupby("site", group_keys=False).apply(lambda g: g.sample(frac=0.5, random_state=int(rng.integers(1e9))))
        a = oc.drop(index=half.index).assign(yc=0)
        bpart = half.assign(yc=1)
        vals.append(estimate(pd.concat([a, bpart]), spec, y, which=("ob",))["ob"])
    v = np.array(vals)
    return {"mean": float(v.mean()), "sd": float(v.std()), "p2.5": float(np.percentile(v, 2.5)), "p97.5": float(np.percentile(v, 97.5))}


def s2_injection(d, spec, y, rng):
    sites = sorted(d.site.unique())
    X = design(d, spec.xcols, sites, spec.dummies)
    oc, yc = (d.yc == 0).to_numpy(), (d.yc == 1).to_numpy()
    b = np.linalg.lstsq(X[oc], d[y].to_numpy(float)[oc], rcond=None)[0]
    base_p = np.clip(X[yc] @ b, 0.001, 0.999)
    out = {}
    for delta in (0.0, 0.05, 0.10):
        est, cover = [], []
        for _ in range(R_S2):
            ysim = d[y].to_numpy(float).copy()
            ysim[yc] = rng.binomial(1, np.clip(base_p + delta, 0.001, 0.999))
            ds = d.assign(**{y: ysim})
            e = estimate(ds, spec, y, which=("ob",))["ob"]
            se, G, _ = jackknife(ds, spec, y, "ob")
            lo, hi = ci_t(e, se, G)
            truth = np.mean(np.clip(base_p + delta, 0.001, 0.999)) - np.mean(base_p)
            est.append(e - truth); cover.append(lo <= truth <= hi)
        out[f"delta_{delta}"] = {"bias": float(np.mean(est)), "rmse": float(np.sqrt(np.mean(np.square(est)))), "coverage_95": float(np.mean(cover))}
    return out


def s3_lifestage(country):
    c = COUNTRY[country]
    con = pd.read_stata(CON / c["con"], convert_categoricals=False)
    math = pd.read_stata(IRT / "all_countries_math_irt_scores.dta", convert_categoricals=False)
    math = math[math.country == c["code"]]
    site1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
    frames = []
    for yc, r12, r15 in ((0, 2, 3), (1, 4, 5)):
        p = con[(con.yc == yc) & (con["round"] == r12) & (con.inround == 1)][["childid", "enrol", "hghschoolgrade", "wi", "chsex", "typesite", "caredu"]]
        p = p.merge(math[math["round"] == r12][["childid", "math"]], on="childid", how="left")
        o = con[(con.yc == yc) & (con["round"] == r15) & (con.inround == 1)][["childid", "enrol"]].rename(columns={"enrol": "enrol_next"})
        m = p.merge(o, on="childid").merge(site1, on="childid")
        m["yc"] = yc
        frames.append(m)
    d = pd.concat(frames, ignore_index=True)
    d["site"] = d.site.astype(int)
    d["enrolled_next"] = (d.enrol_next == 1).astype(float).where(d.enrol_next.notna() & (d.enrol_next < 77))
    d["enrol12"] = (d.enrol == 1).astype(float).where(d.enrol.notna() & (d.enrol < 77))
    d["grade12"] = years(d.hghschoolgrade)
    d["female"] = (d.chsex == 2).astype(float)
    d["urban12"] = (d.typesite == 1).astype(float).where(d.typesite.isin([1, 2]))
    d["caredu12"] = years(d.caredu)
    d["math_pct"] = d.groupby("yc").math.rank(pct=True)
    d["observed22"] = 1.0
    sp = Spec("lifestage", ["math_pct", "enrol12", "wi", "female", "urban12", "caredu12"] + (["grade12"] if c["grade15"] else []))
    dd = prepare(d, sp, "enrolled_next")
    e = estimate(dd, sp, "enrolled_next", which=("ob",))
    se, G, _ = jackknife(dd, sp, "enrolled_next", "ob")
    return {"outcome": "enrolled at 15 given preparation at 12", "oc_mean": e["oc_mean"], "yc_mean": e["yc_mean"],
            "ob": e["ob"], "se_jk": se, "ci_t": ci_t(e["ob"], se, G), "n_oc": e["n_oc"], "n_yc": e["n_yc"]}


def s6_statsmodels(d, spec, y):
    import statsmodels.formula.api as smf
    oc = d[d.yc == 0]
    f = f"{y} ~ " + " + ".join(spec.xcols + ["C(site)"] + [f"C({c})" for c in spec.dummies])
    m = smf.ols(f, data=oc).fit()
    return float(d[d.yc == 1][y].mean() - m.predict(d[d.yc == 1]).mean())


# ----------------------------------------------------------------------------- main
def main():
    warnings.filterwarnings("error", category=RuntimeWarning)  # fail loudly on numerical problems
    rng = np.random.default_rng(SEED)
    rows, extra = [], {}
    for country in COUNTRY:
        df = build(country)
        g15 = ["grade15"] if COUNTRY[country]["grade15"] else []
        core = ["enrol15", "wi15", "female", "urban15", "caredu15"] + g15
        specs = [Spec("main", ["math_pct"] + core), Spec("no_math", core), Spec("math_interp", ["math_interp_z"] + core),
                 Spec("plus_ppvt", ["math_pct", "ppvt_z"] + core, dummies=["language"]),
                 Spec("rich", ["math_pct", "zhfa15", "hhsize15"] + core, dummies=["chethnic"]),
                 Spec("plus_month", ["math_pct"] + core, dummies=["month22"])]
        if country == "Ethiopia":
            df = add_drought(df)
            specs.append(Spec("drought_z0", ["math_pct"] + core, drought=True))
        main_spec = specs[0]
        extra[country] = {"n_R15_linked": {("YC" if k else "OC"): int(v) for k, v in df.groupby("yc").size().items()},
                          "observed22": {("YC" if k else "OC"): int(v) for k, v in df.groupby("yc").observed22.sum().items()}}
        for spec in specs:
            for y in (OUTCOMES if spec.name == "main" else ["neet"]):
                d = prepare(df, spec, y)
                est = estimate(d, spec, y)
                row = {"country": country, "spec": spec.name, "outcome": y, "n_oc": est["n_oc"], "n_yc": est["n_yc"],
                       "oc_mean": est["oc_mean"], "yc_mean": est["yc_mean"], "raw_gap": est["yc_mean"] - est["oc_mean"],
                       "overlap_yc_p_gt_0.95": est["overlap_yc_p_gt_0.95"], "max_norm_weight_oc": est["max_norm_weight_oc"]}
                for k in ("ob", "dfl", "dr"):
                    se, G, th = jackknife(d, spec, y, k)
                    row[k], row[f"{k}_se_jk"], row[f"{k}_ci_t"] = est[k], se, ci_t(est[k], se, G)
                    row[f"{k}_p_t"] = float(2 * stats.t.sf(abs(est[k] / se), G - 1))
                    if k == "ob":
                        row["ob_loo_min"], row["ob_loo_max"] = float(th.min()), float(th.max())
                        row["fragility_sites_to_drop_for_ci_to_cover_0"] = None  # computed below for the primary test
                row["G"] = G
                if spec.name == "main":
                    bd = site_bootstrap(d, spec, y, ("ob", "dfl", "dr"), rng, B_BOOT)
                    for j, k in enumerate(("ob", "dfl", "dr")):
                        row[f"{k}_ci_boot"] = np.percentile(bd[:, j], [2.5, 97.5]).tolist()
                    pw = pooled_wcr(d, spec, y, rng, B_WCR)
                    row.update({f"pooled_{k}": v for k, v in pw.items()})
                rows.append(row)
        # selection, sanity checks on the primary outcome / main spec
        d = prepare(df, main_spec, "neet")
        w = ipw_weights(df, main_spec)
        e_ipw = estimate(d, main_spec, "neet", w=w.loc[d.index].to_numpy(float))
        extra[country]["ipw"] = {k: e_ipw[k] for k in ("ob", "dr")}
        extra[country]["lee_abroad"] = lee_and_abroad(df, main_spec, "neet")
        extra[country]["S1_oc_split_placebo"] = s1_placebo(d, main_spec, "neet", rng)
        extra[country]["S2_injection"] = s2_injection(d, main_spec, "neet", rng)
        extra[country]["S3_lifestage"] = s3_lifestage(country)
        extra[country]["S6_statsmodels_ob"] = s6_statsmodels(d, main_spec, "neet")
        # fragility: drop sites in order of most positive leave-one-out influence until CI covers 0
        e0 = estimate(d, main_spec, "neet", which=("ob",))["ob"]
        order = sorted(d.site.unique(), key=lambda s: estimate(d[d.site != s], main_spec, "neet", which=("ob",))["ob"] - e0)
        k, dd = 0, d
        while True:
            e = estimate(dd, main_spec, "neet", which=("ob",))["ob"]
            se, G, _ = jackknife(dd, main_spec, "neet", "ob")
            lo, hi = ci_t(e, se, G)
            if (lo <= 0 <= hi) or k >= 10:
                break
            dd = dd[dd.site != (order[k] if e0 > 0 else order[-1 - k])]
            k += 1
        extra[country]["fragility_sites_dropped_until_ci_covers_0"] = k if k < 10 else ">=10"
    res = pd.DataFrame(rows)
    # cross-country contrasts (independent samples; jackknife SEs combined)
    prim = res[(res.spec == "main") & (res.outcome == "neet")].set_index("country")
    contrasts = {}
    for a, b in (("Ethiopia", "Peru"), ("Ethiopia", "India")):
        for k in ("ob", "dr"):
            diff = prim.loc[a, k] - prim.loc[b, k]
            se = np.hypot(prim.loc[a, f"{k}_se_jk"], prim.loc[b, f"{k}_se_jk"])
            contrasts[f"{a}-{b}_{k}"] = {"diff": diff, "se": se, "ci_t19": ci_t(diff, se, 20), "p_t19": float(2 * stats.t.sf(abs(diff / se), 19))}
    # secondary family (main spec, Ethiopia, work12/enrolled): Holm on jackknife-t p-values (D18)
    sec = res[(res.spec == "main") & (res.country == "Ethiopia") & (res.outcome != "neet")][["outcome", "ob_p_t"]].sort_values("ob_p_t")
    m = len(sec)
    sec["holm_p"] = np.minimum(1, np.maximum.accumulate([(m - i) * p for i, p in enumerate(sec.ob_p_t)]))
    extra["secondary_holm_ethiopia"] = sec.to_dict("records")
    extra["contrasts"] = contrasts
    tag = "2026_11_20"
    res.to_csv(OUT / f"gateB_estimates_{tag}.csv", index=False)
    (OUT / f"gateB_checks_{tag}.json").write_text(json.dumps(extra, indent=1, default=float))
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    show = res[["country", "spec", "outcome", "n_oc", "n_yc", "oc_mean", "yc_mean", "ob", "ob_ci_t", "dfl", "dr", "dr_ci_t", "ob_loo_min", "ob_loo_max"]].copy()
    for col in ("oc_mean", "yc_mean", "ob", "dfl", "dr", "ob_loo_min", "ob_loo_max"):
        show[col] = (100 * show[col]).round(1)
    for col in ("ob_ci_t", "dr_ci_t"):
        show[col] = show[col].map(lambda v: [round(100 * x, 1) for x in v])
    print(show.to_string(index=False))
    print(json.dumps(extra, indent=1, default=float))


if __name__ == "__main__":
    main()
