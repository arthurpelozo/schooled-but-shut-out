"""Gate C completion (COMPLETION_CHECKLIST C-1 .. C-14).

Same data build and main specification as scripts 180/190 (official NEET, R1 sites, within-cohort
maths rank, ...). Ethiopia is the focal country; C-14 repeats the core tests for India and Peru.

C-1  insurance test: E1 (NEET) by tercile of maths rank at 15 and by grade band at 15, each with a
     null band from 300 OC split-sample placebos (same grouping applied to the placebo half).
C-2  E1 by decile of OC-predicted P(ever tertiary by 22 | X15) with the null band (T2).
C-3  ITT exam timing (T3): predicted G12 class from grade completed at 15 (on track: G12 class =
     2016 + 11 - grade15). Groups: pre-reform (class <= 2020: grade15 >= 7), reform-exposed
     (class 2021-2022: grade15 in 5-6), too delayed to reach tertiary by 22 (grade15 <= 4).
     Outcome residuals (YC actual minus OC-model prediction) for ever-tertiary and NEET by group.
C-4  employment trajectory of the OC: last-week employment at 22 (2016), pre-COVID, calls, 29 (2023).
C-5  coefficient stability (T7): pooled model with YC x {grade15, math_pct, wi15} interactions.
C-6  E1 for women by partner/child status at 22, and for men (T8; descriptive split).
C-7  job quality (T9): written contract and >48 weekly hours among the employed, OC 22 vs YC 22.
     Earnings are NOT analysed: reference periods vary and the price level roughly tripled
     2016-2023; a deflator was not pre-specified.
C-8  exam-failure attribution (M4): YC 'would not have failed my exams' reasons, by tercile of
     OC-predicted P(ever tertiary).
C-9  NEET reason components: OC at 22 vs OC at 29 (M5), code 9 collapsed into 'other'.
C-10 sequential decomposition: links R = reach end of G12 | X; E = enrolled at 22 | R, X;
     N = NEET | not enrolled, R, X. Counterfactual NEET = mean_X sum_R P(R|X)(1-P(E|R,X))P(N|R,X);
     Shapley shares over the 3 links; site-bootstrap intervals (B = 199).
C-11 selection sensitivity (Oster 2019 delta, R_max = 1.3 R~): for E1 (pooled delta), the tertiary
     link (reached-G12 sample) and NEET | not enrolled & never reached G12.
C-12 E4 range across restrictions (a) cross-country age profile, (b) pre-shock validation,
     (c) ILOSTAT national change.
C-13 Holm correction across the Gate C confirmatory test family.
C-14 India and Peru: insurance test and NEET | not enrolled link.
Aggregates only. Seeds fixed.
"""
from pathlib import Path
import importlib.util
import json
import warnings
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
OUT = gb.OUT
SEED = 20261123
R7 = gb.B7 / "ethiopia_r7"


def fit_lpm(d, xc, y, mask):
    sites = sorted(d.site.unique())
    X = gb.design(d, xc, sites)
    b = np.linalg.lstsq(X[mask], d[y].to_numpy(float)[mask], rcond=None)[0]
    return X @ b


def group_e1_with_null(d, xc, y, group_fn, rng, R=300):
    """E1 by group for the YC, plus a null band from OC split placebos with the same grouping rule."""
    oc = (d.yc == 0).to_numpy()
    p = fit_lpm(d, xc, y, oc)
    yc = d[~oc].assign(res=d[y].to_numpy(float)[~oc] - p[~oc])
    yc["g"] = group_fn(yc)
    est = yc.groupby("g").res.agg(["mean", "size"])
    ocd = d[oc].reset_index(drop=True)
    sims = []
    for _ in range(R):
        half = ocd.groupby("site", group_keys=False)[ocd.columns.tolist()].apply(lambda g: g.sample(frac=0.5, random_state=int(rng.integers(1e9))))
        a = ocd.drop(index=half.index)
        sites = sorted(a.site.unique())
        Xa = gb.design(a, xc, sites); ba = np.linalg.lstsq(Xa, a[y].to_numpy(float), rcond=None)[0]
        hb = half[half.site.isin(sites)]
        r = hb[y].to_numpy(float) - gb.design(hb, xc, sites) @ ba
        sims.append(pd.Series(r).groupby(group_fn(hb).to_numpy()).mean())
    band = pd.concat(sims, axis=1).quantile([0.025, 0.975], axis=1).T
    rows = []
    for g in est.index:
        lo, hi = (band.loc[g].tolist() if g in band.index else [np.nan, np.nan])
        rows.append({"group": str(g), "n_yc": int(est.loc[g, "size"]), "E1_pp": float(100 * est.loc[g, "mean"]),
                     "null_band_pp": [float(100 * lo), float(100 * hi)], "outside_null": bool(est.loc[g, "mean"] > hi or est.loc[g, "mean"] < lo)})
    # test of equal E1 across groups: jackknife over sites on (max - min) is unstable; report the linear trend
    return rows


def trend_test(d, xc, y, score_col):
    """Slope of the YC residual on a pre-determined score (jackknife SE): does E1 vary with preparation?"""
    oc = (d.yc == 0).to_numpy()
    sites = sorted(d.site.unique())
    def slope(dd):
        o = (dd.yc == 0).to_numpy()
        p = fit_lpm(dd, xc, y, o)
        r = dd[y].to_numpy(float)[~o] - p[~o]
        s = dd[score_col].to_numpy(float)[~o]
        return np.polyfit(s, r, 1)[0]
    b = slope(d)
    th = np.array([slope(d[d.site != s]) for s in sites]); G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))
    return {"slope_pp_per_unit": float(100 * b), "se_pp": float(100 * se), "p_t": float(2 * stats.t.sf(abs(b / se), G - 1))}


def oster_delta(d, xc, y, cohort_col="yc", rmax_mult=1.3):
    """Oster (2019) delta for the cohort coefficient to reach 0; uncontrolled = site FE only."""
    sites = sorted(d.site.unique())
    yv = d[y].to_numpy(float)
    def fit(cols):
        X = np.column_stack([gb.design(d, cols, sites), d[cohort_col].to_numpy(float)])
        b = np.linalg.lstsq(X, yv, rcond=None)[0]
        r2 = 1 - np.sum((yv - X @ b) ** 2) / np.sum((yv - yv.mean()) ** 2)
        return b[-1], r2
    b0, r0 = fit([])
    b1, r1 = fit(xc)
    rmax = min(1.0, rmax_mult * r1)
    denom = (b0 - b1) * (r1 - r0)
    delta = (b1 * (rmax - r1)) / denom if abs(denom) > 1e-12 else np.inf
    return {"beta_uncontrolled": float(b0), "beta_controlled": float(b1), "R2_uncontrolled": float(r0), "R2_controlled": float(r1),
            "R_max": float(rmax), "delta_for_beta_zero": float(delta),
            "reading": "delta > 1: unobservables would need to be more important than observables to explain the result away"}


def shapley_decomp(d, xc, rng, B=999):  # 199 -> 999 draws on 24 Nov 2026 (#81): too few for stable 95% limits
    """Three-link sequential decomposition of the YC-OC predicted NEET difference."""
    links = ("R", "E", "N")
    def models(dd):
        sites = sorted(dd.site.unique())
        X = gb.design(dd, xc, sites)
        Xr = np.column_stack([X, dd.reach_g12.to_numpy(float)])
        out = {}
        for c in (0, 1):
            m = (dd.yc == c).to_numpy()
            out[("R", c)] = (X, np.linalg.lstsq(X[m], dd.reach_g12.to_numpy(float)[m], rcond=None)[0])
            out[("E", c)] = (Xr, np.linalg.lstsq(Xr[m], dd.enrolled.to_numpy(float)[m], rcond=None)[0])
            ne = m & (dd.enrolled == 0).to_numpy()
            out[("N", c)] = (Xr, np.linalg.lstsq(Xr[ne], dd.neet.to_numpy(float)[ne], rcond=None)[0])
        return X, out
    def predicted(dd, combo):
        X, M = models(dd)
        yc = (dd.yc == 1).to_numpy()
        Xy = X[yc]
        pR = np.clip(Xy @ M[("R", combo["R"])][1], 0, 1)
        tot = np.zeros(yc.sum())
        for r_val, w in ((1.0, pR), (0.0, 1 - pR)):
            Xr = np.column_stack([Xy, np.full(len(Xy), r_val)])
            pE = np.clip(Xr @ M[("E", combo["E"])][1], 0, 1)
            pN = np.clip(Xr @ M[("N", combo["N"])][1], 0, 1)
            tot += w * (1 - pE) * pN
        return tot.mean()
    import itertools
    def shares(dd):
        vals = {}
        for combo in itertools.product((0, 1), repeat=3):
            vals[combo] = predicted(dd, dict(zip(links, combo)))
        total = vals[(1, 1, 1)] - vals[(0, 0, 0)]
        sh = {}
        for i, k in enumerate(links):
            contribs = []
            for perm in itertools.permutations(range(3)):
                state = [0, 0, 0]
                for j in perm:
                    before = vals[tuple(state)]
                    state[j] = 1
                    if j == i:
                        contribs.append(vals[tuple(state)] - before)
                        break
            sh[k] = float(np.mean(contribs))
        return total, sh
    total, sh = shares(d)
    sites = d.site.unique(); grp = {s: g for s, g in d.groupby("site")}
    draws = []
    for _ in range(B):
        pick = rng.choice(sites, len(sites), replace=True)
        bs = pd.concat([grp[s].assign(site=i) for i, s in enumerate(pick)], ignore_index=True)
        if bs.yc.nunique() < 2:
            continue
        t, s = shares(bs); draws.append([t] + [s[k] for k in links])
    draws = np.array(draws)
    ci = np.percentile(draws, [2.5, 97.5], axis=0)
    names = {"R": "reach end of G12", "E": "enrolled at 22 | R", "N": "NEET | not enrolled, R"}
    return {"model_total_pp": float(100 * total), "model_total_ci_pp": (100 * ci[:, 0]).tolist(),
            "shapley_pp": {names[k]: {"pp": float(100 * sh[k]), "ci_pp": (100 * ci[:, j + 1]).tolist(), "share_of_total": float(sh[k] / total)}
                           for j, k in enumerate(links)}, "B": int(len(draws))}


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    rng = np.random.default_rng(SEED)
    res = {}
    df = gb.build("Ethiopia")
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    df = gc.education_flags(df)
    d = gb.prepare(df, sp, "neet")
    d = d.dropna(subset=["reach_g12", "ever_tert"])
    pvals = {}

    # C-1 insurance
    terc = lambda g: pd.cut(g.math_pct, [0, 1 / 3, 2 / 3, 1.0001], labels=["low", "mid", "high"], include_lowest=True).astype(str)
    gband = lambda g: pd.cut(g.grade15, [-1, 4, 6, 8, 13], labels=["0-4", "5-6", "7-8", "9+"]).astype(str)
    res["C1_insurance_by_maths_tercile"] = group_e1_with_null(d, xc, "neet", terc, rng)
    res["C1_insurance_by_grade15_band"] = group_e1_with_null(d, xc, "neet", gband, rng)
    res["C1_trend_E1_on_maths_pct"] = trend_test(d, xc, "neet", "math_pct")
    res["C1_trend_E1_on_grade15"] = trend_test(d, xc, "neet", "grade15")
    pvals["C1 trend maths"] = res["C1_trend_E1_on_maths_pct"]["p_t"]

    # C-2 deciles of OC-predicted P(ever tertiary)
    oc = (d.yc == 0).to_numpy()
    d = d.assign(p_tert=fit_lpm(d, xc, "ever_tert", oc))
    edges = np.quantile(d.p_tert[oc], np.linspace(0, 1, 11)); edges[0], edges[-1] = -np.inf, np.inf
    dec = lambda g: pd.Series(np.digitize(g.p_tert, edges[1:-1]) + 1, index=g.index)
    # p_tert must exist in placebo halves: it is a column of d, inherited by the OC rows
    res["C2_E1_by_decile_of_P_tertiary"] = group_e1_with_null(d, xc, "neet", dec, rng)
    res["C2_trend_E1_on_P_tertiary"] = trend_test(d, xc, "neet", "p_tert")
    pvals["C2 trend P(tertiary)"] = res["C2_trend_E1_on_P_tertiary"]["p_t"]

    # C-3 ITT exam timing
    d["pred_class"] = 2016 + 11 - d.grade15
    d["itt_group"] = np.select([d.grade15 >= 7, d.grade15.between(5, 6)], ["pre-reform (class<=2020)", "reform-exposed (2021-22)"], "too delayed (grade15<=4)")
    c3 = {}
    for y in ("ever_tert", "neet"):
        p = fit_lpm(d, xc, y, oc)
        r = d[~oc].assign(res=d[y].to_numpy(float)[~oc] - p[~oc])
        c3[y] = {g: {"n": int(len(h)), "resid_pp": float(100 * h.res.mean()), "yc_mean": float(h[y].mean())} for g, h in r.groupby("itt_group")}
        # difference reform-exposed minus pre-reform, jackknife
        def diff(dd):
            o = (dd.yc == 0).to_numpy(); pp = fit_lpm(dd, xc, y, o)
            rr = dd[~o].assign(res=dd[y].to_numpy(float)[~o] - pp[~o])
            return rr[rr.itt_group.str.startswith("reform")].res.mean() - rr[rr.itt_group.str.startswith("pre")].res.mean()
        sites = sorted(d.site.unique())
        e = diff(d); th = np.array([diff(d[d.site != s]) for s in sites]); G = len(sites)
        se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))
        c3[y]["reform_minus_pre_pp"] = {"est": float(100 * e), "se": float(100 * se), "p_t": float(2 * stats.t.sf(abs(e / se), G - 1))}
        pvals[f"C3 ITT {y}"] = c3[y]["reform_minus_pre_pp"]["p_t"]
    res["C3_ITT_exam_timing"] = c3

    # C-4 OC employment trajectory (last-week employment)
    s170 = load("s170", "170_gateA_official_outcomes.py")
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    oc22 = s170.attach(s170.r5_oc(), 0, 5, con); oc29 = s170.attach(s170.r7("oc"), 0, 7, con); oc29 = oc29[oc29.phone != 1]
    calls = pd.read_stata(gc.CALL, convert_categoricals=False); calls = calls[(calls.incall == 1) & (calls.yc == 0)]
    res["C4_OC_last_week_employment_pct"] = {"age22_2016_R5": float(100 * oc22.work_lastweek.mean()),
                                              "preCOVID_Dec19_Feb20": float(100 * calls[calls.call == 2].work_bf_cov.mean()),
                                              **{f"call{int(k)}": float(100 * g.work_week.mean()) for k, g in calls.groupby("call") if g.work_week.notna().any()},
                                              "age29_2023_R7_in_person": float(100 * oc29.work_lastweek.mean()),
                                              "note": "R5/R7 in-person vs phone calls; last-week concept in all; R5 lacks the 'has a job but did not work' item"}

    # C-5 coefficient stability
    c5 = {}
    for y in ("neet", "work12", "ever_tert"):
        dd = d.dropna(subset=[y])
        sites = sorted(dd.site.unique())
        X0 = gb.design(dd, xc, sites)
        inter = ["grade15", "math_pct", "wi15"]
        Xi = np.column_stack([X0, dd.yc.to_numpy(float)] + [dd[c].to_numpy(float) * dd.yc.to_numpy(float) for c in inter])
        b = np.linalg.lstsq(Xi, dd[y].to_numpy(float), rcond=None)[0]
        th = []
        for s in sites:
            k = (dd.site != s).to_numpy()
            th.append(np.linalg.lstsq(Xi[k], dd[y].to_numpy(float)[k], rcond=None)[0][-3:])
        th = np.array(th); G = len(sites)
        se = np.sqrt((G - 1) / G * np.sum((th - th.mean(axis=0)) ** 2, axis=0))
        oc_slopes = np.linalg.lstsq(X0[(dd.yc == 0).to_numpy()], dd[y].to_numpy(float)[(dd.yc == 0).to_numpy()], rcond=None)[0]
        c5[y] = {c: {"OC_slope": float(oc_slopes[1 + xc.index(c)]), "YC_minus_OC": float(b[-3 + j]), "se": float(se[j]),
                     "p_t": float(2 * stats.t.sf(abs(b[-3 + j] / se[j]), G - 1))} for j, c in enumerate(inter)}
    res["C5_coefficient_stability"] = c5

    # C-6 E1 by women partner/child, men
    fam = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]])[["childid", "marrcohab", "birth"]]
    p = fit_lpm(d, xc, "neet", oc)
    r = d[~oc].assign(res=d.neet.to_numpy(float)[~oc] - p[~oc]).merge(fam, on="childid", how="left")
    def grp(row):
        if row.female == 0:
            return "men"
        return "women partner or child" if (row.marrcohab == 1 or row.birth == 1) else "women no partner no child"
    r["g6"] = r.apply(grp, axis=1)
    res["C6_E1_by_family_status"] = {g: {**gc.jk_mean_diff(h, "res"), "share_of_YC": float(len(h) / len(r))} for g, h in r.groupby("g6")}

    # C-7 job quality among the employed (main activity)
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False)
    a5 = pd.read_stata(gb.B5 / "ethiopia_r5/etoc_ch_anon/et_r5_occh_activity.dta", convert_categoricals=False)
    cid = lambda x: "ET" + str(int(x)).zfill(6)
    main_act = r5[["CHILDCODE", "ACTMSTR5", "WRTCNTR5"]].assign(childid=r5.CHILDCODE.map(cid))
    a5m = a5.merge(main_act[["CHILDCODE", "ACTMSTR5"]], on="CHILDCODE")
    a5m = a5m[a5m.ACTIDR5 == a5m.ACTMSTR5]
    a5m["weekly_hours"] = a5m.ACTDYMTR5 / 4.33 * a5m.ACTHRSR5
    q5 = main_act.merge(a5m[["CHILDCODE", "weekly_hours"]], on="CHILDCODE", how="left")
    y7 = pd.read_stata(R7 / "et_r7_ycch_arch.dta", convert_categoricals=False)
    q7 = pd.DataFrame({"childid": y7.childid, "contract": y7.cntrctwk7r7, "weekly_hours": y7.wrkdys7r7 * y7.wrkhrs7r7})
    q5 = pd.DataFrame({"childid": q5.childid, "contract": q5.WRTCNTR5, "weekly_hours": q5.weekly_hours})
    jq = {}
    for lab, q in (("OC22_2016", q5), ("YC22_2023", q7)):
        c = q[q.contract.isin([0, 1])]
        h = q[q.weekly_hours.between(1, 112)]
        jq[lab] = {"n_contract_answered": int(len(c)), "written_contract_pct": float(100 * (c.contract == 1).mean()),
                   "n_hours": int(len(h)), "long_hours_gt48_pct": float(100 * (h.weekly_hours > 48).mean()), "median_weekly_hours": float(h.weekly_hours.median())}
    jq["note"] = "Main activity; OC hours from the R5 activity roster (days/month / 4.33 x hours/day), YC from the R7 last-week module. Earnings not analysed (see header)."
    res["C7_job_quality"] = jq

    # C-8 exam-failure attribution
    reasons = {}
    for col in ("whyenrlr7_9", "whymredur7_9"):
        if col in y7:
            v = pd.DataFrame({"childid": y7.childid, col: y7[col]}).merge(d[d.yc == 1][["childid", "p_tert"]], on="childid")
            v["t"] = pd.qcut(v.p_tert, 3, labels=["low", "mid", "high"]).astype(str)
            answered = v[v[col].isin([0, 1])]
            reasons[col] = {"n_answered": int(len(answered)), "share_yes_among_answered": float((answered[col] == 1).mean()),
                            "share_yes_of_all_YC": float((v[col] == 1).mean()),
                            "by_P_tertiary_tercile_share_yes_of_all": v.groupby("t")[col].apply(lambda s: float((s == 1).mean())).to_dict()}
    res["C8_exam_failure_attribution"] = reasons

    # C-9 NEET components OC22 vs OC29
    lab = {1: "housewife/childcare", 2: "student", 3: "disabled/illness", 4: "disabled/illness", 5: "waiting", 6: "waiting", 7: "waiting", 8: "other", 9: "other"}
    comp = {}
    for g, m in (("OC22", oc22), ("OC29", oc29)):
        cl = s170.classify(m, "none")
        ne = m[cl.neet == 1]
        looked = ne.looked_lastweek.fillna(0) == 1
        rs = ne.notlook_reason.map(lab).fillna("missing").where(~looked, "searched last week")
        rate = float(cl.neet.mean())
        comp[g] = {"neet_pct": 100 * rate, **{k: float(100 * rate * v) for k, v in rs.value_counts(normalize=True).items()}}
    res["C9_NEET_components_pp_of_cohort"] = comp

    # C-10 Shapley decomposition
    dd = d.dropna(subset=["enrolled"]).copy()
    res["C10_shapley"] = shapley_decomp(dd, xc, rng)

    # C-11 Oster sensitivity
    res["C11_oster"] = {"E1_NEET_pooled": oster_delta(d, xc, "neet"),
                        "tertiary_given_reached_G12": oster_delta(d[d.reach_g12 == 1], xc, "ever_tert"),
                        "NEET_given_not_enrolled_never_G12": oster_delta(d[(d.enrolled == 0) & (d.reach_g12 == 0)], xc, "neet")}

    # C-12 E4 range
    g190 = json.loads((OUT / "gateC_results_2026_11_20.json").read_text())["E4a"]
    v191 = json.loads((OUT / "E4_age_profile_validation_2026_11_20.json").read_text())
    raw22 = g190["Ethiopia_raw_change_at_22"]
    res["C12_E4_range"] = {"raw_YC_minus_OC_at_22_pp": raw22,
                           "(a)_period_shift_at_29_common_age_profile_pp": g190["Ethiopia_period_shift_at_29_assuming_common_age_profile"],
                           "(a)_implied_period_share_of_raw_change_at_22": {s: min(1.0, g190["Ethiopia_period_shift_at_29_assuming_common_age_profile"][s] / raw22[s]) for s in raw22},
                           "(b)_pre_shock_check_ET_minus_INPE_19to22_pp": v191["Ethiopia_minus_IN_PE_age_profile_19_22"],
                           "(c)_ILOSTAT_15_24_change_2013_2021_pp": {"all": 17.529 - 10.482, "male": 9.869 - 5.663, "female": 24.875 - 15.127},
                           "(c)_implied_period_share": {"all": (17.529 - 10.482) / raw22["all"], "male": (9.869 - 5.663) / raw22["male"], "female": (24.875 - 15.127) / raw22["female"]},
                           "caveat": "(a) assumes common 22->29 age profiles (validated only for 19->22 pre-shock); (c) compares different cohorts and different ages (15-24), excludes Tigray in 2021."}

    # C-14 India and Peru
    c14 = {}
    for country in ("India", "Peru"):
        dfc = gb.build(country)
        spc = gc.main_spec(country)
        dc = gb.prepare(dfc, spc, "neet")
        c14[country] = {"insurance_by_maths_tercile": group_e1_with_null(dc, spc.xcols, "neet", terc, rng, R=200),
                        "trend_E1_on_maths_pct": trend_test(dc, spc.xcols, "neet", "math_pct"),
                        "NEET_given_not_enrolled": gc.link_divergence(dfc, spc.xcols, "neet", (dfc.observed22 == 1) & (dfc.enrolled == 0))}
    res["C14_India_Peru"] = c14

    # C-13 Holm across the Gate C confirmatory family (this script + script 190 tests)
    g190all = json.loads((OUT / "gateC_results_2026_11_20.json").read_text())
    def p_from_ci(link):
        est, se = link["divergence"], link["se"]
        return float(2 * stats.t.sf(abs(est / se), link["G"] - 1))
    for k in ("L2_ever_tertiary_given_reached_G12", "L3_NEET_given_not_enrolled_at_22", "L3b_NEET_given_not_enrolled_and_never_reached_G12"):
        pvals[f"190 {k}"] = p_from_ci(g190all["C2_link_divergences"][k])
    pvals["190 T6 conflict"] = g190all["T6_conflict"]["divergence_at_22_resid_site_means"]["ri_p"]
    pvals["190 T6 pre-war placebo"] = g190all["T6_conflict"]["prewar_placebo_YC_work_change_preCOVID_to_call2"]["ri_p"]
    pvals["190 CF head-teacher support"] = g190all["CF_headteacher_support_vs_site_divergence"]["ri_p"]
    t3 = g190all["T3_exam_timing_YC"]
    pvals["190 T3 tertiary adjusted"] = t3["ever_tert_adjusted_X15_post_minus_pre"]["p_t"]
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items); running = 0.0; holm = {}
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        holm[k] = {"p_raw": p, "p_holm": running}
    res["C13_holm_family"] = holm
    (OUT / "gateC_completion_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
