"""Post-hoc checks added to the first full draft on 24 Nov 2026 (ANALYSIS_LOG #79; written BEFORE it was run). Ethiopia only.
All use the main specification of script 180 (same build, prepare, OC linear probability model with baseline-site fixed
effects). Readings are stated before running; none of these checks was pre-specified in the original design, so all are
labelled post hoc in the paper.

A. Baseline insurance. Raw schooling gradients at 22: NEET, 12-month work, and work among those not enrolled, regressed
   on grade completed at 15 with site fixed effects, separately for the older cohort (2016) and the younger cohort (2023).
   Reading: if the 2016 NEET gradient is near zero, NEET at 22 is not a measure of schooling's insurance value at that age,
   and the insurance question must be posed as a change in gradients (B), with work outcomes alongside NEET.
B. Bounded insurance. Slope of the divergence on grade at 15: the younger cohort's residual from the older cohort's model
   regressed on grade at 15, net of the older cohort's slope (zero by construction for an OLS residual), for NEET,
   12-month work and NEET among those not enrolled (model fit on the not-enrolled older cohort, as link L3 of script 190).
   Site jackknife, t(19). Report the most protective slope inside the 95% interval and what it implies across the
   younger cohort's interquartile range of grade at 15. Gate: the NEET slope must reproduce results/gateC_completion
   C1_trend_E1_on_grade15 (+0.742 pp per grade) to 1e-6.
C. Overlap. Propensity of belonging to the younger cohort given preparation and site (logit, as in the DFL step of 180):
   quantiles by cohort, share of each cohort outside [0.05, 0.95], the largest normalised reweighting weight, the Kish
   effective sample size of the reweighted older cohort, and the Oaxaca-Blinder and reweighting estimates after trimming
   both cohorts to propensities in [0.05, 0.95]. Reading: if the trimmed estimates stay within 1pp of the main estimate,
   limited overlap does not drive the result.
D. Amhara phone interviews. The divergence when the younger-cohort phone respondents are included with their reported
   outcomes, and bounds that set their NEET to 0 or 1. [First run: none of the 126 phone respondents has the 12-month
   work items or enrolment, so only the bounds are informative; the bound code was corrected to set NEET directly.] Reading: if including them raises the divergence, the exclusion was
   conservative, as the draft asserts.
Licensed microdata: aggregates only.
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
spec = importlib.util.spec_from_file_location("gb", ROOT / "scripts/180_gateB_divergence.py")
gb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gb)


def main_spec():
    core = ["enrol15", "wi15", "female", "urban15", "caredu15", "grade15"]
    return gb.Spec("main", ["math_pct"] + core)


def oc_fit(d, sp, y):
    sites = sorted(d.site.unique())
    X = gb.design(d, sp.xcols, sites, sp.dummies)
    oc = (d.yc == 0).to_numpy()
    yv = d[y].to_numpy(float)
    b, *_ = np.linalg.lstsq(X[oc], yv[oc], rcond=None)
    return X @ b


def jk(d, stat):
    """Leave-one-site-out jackknife: estimate, SE, 95% CI with t(G-1)."""
    sites = sorted(d.site.unique())
    full = stat(d)
    reps = np.array([stat(d[d.site != s]) for s in sites])
    G = len(sites)
    se = float(np.sqrt((G - 1) / G * np.sum((reps - reps.mean()) ** 2)))
    t = stats.t.ppf(0.975, G - 1)
    return {"est": float(full), "se": se, "ci": [float(full - t * se), float(full + t * se)], "p": float(2 * stats.t.sf(abs(full / se), G - 1)) if se > 0 else None, "G": G}


def site_fe_slope(d, y, x="grade15"):
    """Slope of y on x with site fixed effects (within-site OLS)."""
    yy = d[y] - d.groupby("site")[y].transform("mean")
    xx = d[x] - d.groupby("site")[x].transform("mean")
    return float((xx * yy).sum() / (xx * xx).sum())


def divergence_slope(d, sp, y):
    def stat(dd):
        m0 = oc_fit(dd, sp, y)
        r = dd[y].to_numpy(float) - m0
        out = []
        for c in (1, 0):
            mk = (dd.yc == c).to_numpy()
            g = dd.grade15.to_numpy(float)[mk]
            out.append(np.polyfit(g, r[mk], 1)[0])
        return out[0] - out[1]
    return jk(d, stat)


def main():
    sp = main_spec()
    df = gb.build("Ethiopia")
    df["work_notenrol"] = df.work12.where(df.enrolled == 0)
    df["neet_notenrol"] = df.neet.where(df.enrolled == 0)
    res = {"prespecified_in_docstring": True, "note": "post hoc relative to the original design; requested in review"}

    # A. baseline and post-shock schooling gradients (pp per grade at 15, site FE)
    A = {}
    for y in ("neet", "work12", "work_notenrol"):
        d = gb.prepare(df, sp, "neet").dropna(subset=[y])
        A[y] = {lab: jk(d[d.yc == c], lambda dd, y=y: 100 * site_fe_slope(dd, y)) for lab, c in (("OC_2016", 0), ("YC_2023", 1))}
        A[y]["band_means_pct"] = {lab: {b: float(100 * g[y].mean()) for b, g in d[d.yc == c].groupby(pd.cut(d[d.yc == c].grade15, [-1, 4, 6, 8, 20], labels=["0-4", "5-6", "7-8", "9+"]), observed=True)}
                                  for lab, c in (("OC_2016", 0), ("YC_2023", 1))}
    res["A_raw_gradients_pp_per_grade"] = A

    # B. slope of the divergence in grade at 15
    B = {}
    d = gb.prepare(df, sp, "neet")
    for y in ("neet", "work12"):
        B[y] = {k: (100 * v if isinstance(v, float) else ([100 * x for x in v] if k == "ci" else v)) for k, v in divergence_slope(d, sp, y).items()}
    dn = d[d.enrolled == 0].copy()
    B["neet_notenrol"] = {k: (100 * v if isinstance(v, float) else ([100 * x for x in v] if k == "ci" else v)) for k, v in divergence_slope(dn, sp, "neet").items()}
    for k in ("p",):
        for y in B:
            B[y]["p"] = B[y]["p"] / 100 if B[y]["p"] is not None else None
    q25, q75 = np.percentile(d[d.yc == 1].grade15, [25, 75])
    B["yc_grade15_iqr"] = [float(q25), float(q75)]
    for y in ("neet", "neet_notenrol"):
        B[y]["most_protective_slope_in_ci"] = B[y]["ci"][0]
        B[y]["implied_over_iqr_pp"] = B[y]["ci"][0] * (q75 - q25)
    B["work12"]["most_protective_slope_in_ci"] = B["work12"]["ci"][1]
    B["work12"]["implied_over_iqr_pp"] = B["work12"]["ci"][1] * (q75 - q25)
    pub = json.loads((OUT / "gateC_completion_2026_11_20.json").read_text())["C1_trend_E1_on_grade15"]["slope_pp_per_unit"]
    res["gate_neet_slope"] = {"computed": B["neet"]["est"], "published": pub, "pass": bool(abs(B["neet"]["est"] - pub) < 1e-6)}
    res["B_divergence_slope_pp_per_grade"] = B

    # C. overlap
    sites = sorted(d.site.unique())
    X = gb.design(d, sp.xcols, sites, sp.dummies)
    ycm = (d.yc == 1).to_numpy()
    g = gb.logit_fit(X, ycm.astype(float))
    p = 1 / (1 + np.exp(-np.clip(X @ g, -30, 30)))
    oc = ~ycm
    w = p[oc] / (1 - p[oc])
    C = {"propensity_quantiles": {lab: [float(x) for x in np.quantile(p[m], [0, 0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 1])] for lab, m in (("OC", oc), ("YC", ycm))},
         "share_outside_05_95": {lab: float(((p[m] < 0.05) | (p[m] > 0.95)).mean()) for lab, m in (("OC", oc), ("YC", ycm))},
         "max_normalised_weight_oc": float(w.max() / w.sum()), "kish_ess_oc": float(w.sum() ** 2 / (w ** 2).sum()), "n_oc": int(oc.sum())}
    keep = (p >= 0.05) & (p <= 0.95)
    dt = d[keep].copy()
    full = gb.estimate(d, sp, "neet")
    trim = gb.estimate(dt, sp, "neet")
    C["main"] = {k: 100 * full[k] for k in ("ob", "dfl", "dr")}
    C["trimmed_05_95"] = {**{k: 100 * trim[k] for k in ("ob", "dfl", "dr")}, "n_oc": trim["n_oc"], "n_yc": trim["n_yc"]}
    res["C_overlap"] = C

    # D. phone interviews (Amhara, Round 7)
    r7 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False)
    w7 = pd.DataFrame({"childid": r7.childid, "work12_r7": (r7[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float)})
    dp = df.merge(w7, on="childid", how="left")
    ph = (dp.yc == 1) & (dp.in_phone_r7 == 1)
    dp.loc[ph, "work12"] = dp.loc[ph, "work12_r7"]
    dp["observed22"] = ((dp.inround22 == 1) & dp.work12.notna() & dp.enrolled.notna()).astype(float)
    dp["neet"] = ((dp.work12 == 0) & (dp.enrolled == 0)).astype(float).where(dp.observed22 == 1)
    D = {"n_phone_yc_with_outcome": int((ph & (dp.observed22 == 1)).sum()), "n_phone_yc": int(ph.sum()),
         "n_phone_yc_with_prep15": int((ph & dp[sp.xcols].notna().all(axis=1)).sum())}
    e_in = gb.estimate(gb.prepare(dp, sp, "neet"), sp, "neet")
    D["included"] = {k: 100 * e_in[k] for k in ("ob", "dfl", "dr")}
    D["phone_yc_neet_rate_pct"] = float(100 * dp.loc[ph & (dp.observed22 == 1), "neet"].mean()) if D["n_phone_yc_with_outcome"] else None
    for val in (0.0, 1.0):
        db = dp.copy()
        mm = ph  # phone respondents lack the 12-month work items and enrolment; bound their NEET at 0 and 1
        db.loc[mm, "neet"] = val
        db.loc[mm, "observed22"] = 1.0
        e = gb.estimate(gb.prepare(db, sp, "neet"), sp, "neet")
        D[f"phone_neet_set_to_{int(val)}"] = 100 * e["ob"]
    res["D_phone_interviews"] = D

    (OUT / "schooling_slopes_and_overlap_2026_11_24.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
