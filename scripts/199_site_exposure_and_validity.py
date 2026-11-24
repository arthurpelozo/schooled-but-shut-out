"""Leave-cohort-out site exposure design + validity of the subjective counterfactual (ANALYSIS_LOG #32).
PRE-SPECIFIED HERE BEFORE COMPUTING (20 Nov 2026), after seeing script 198 results (S1 mixed; S5 timeline).

X1  DOSE-RESPONSE ACROSS THE 20 R1 SITES (Ethiopia; India and Peru as comparisons).
    Outcome d_s: the site mean of the YC NEET residual from the Gate-B OC LPM (main spec, site FE),
    computed on the E1 sample. The OC residual has mean zero in every site, so d_s is the site's
    cohort divergence.
    Exposure, measured on the OTHER cohort (OC at 29, R7 in-person) so that it is not built from YC
    outcomes. Only OC respondents still living in their R1 site (R7 clustid == R1 site) are used
    (main); all OC respondents in a robustness check.
      E_job   (primary)  share whose household reported a job loss / loss of income source / family
                         enterprise in any of EC2013-EC2015 (about Sept 2020 - Sept 2023)
      E_conf             share 'unable to continue work or find work' because of the conflict
                         (17.1; Ethiopia only)
      E_food             share reporting a food-price increase in EC2014 or EC2015
      (India and Peru: E_job and E_food in Gregorian 2020-2022.)
    Estimator: WLS of d_s on E_s, weights = YC n per site; slope beta (pp of NEET per 10pp of exposure).
    Inference: randomisation inference permuting E across sites (99,999 draws, seed 20261120) and HC2
    with t(G-2). Holm across the 3 Ethiopian exposures.
    Prediction under the period-shock story: beta > 0 for E_job and E_conf.
    Also the site-level slope of the subjective STE on E_s, as a validity check on the self-reports.
    Reliability: correlation of OC-based and YC-based (plain site mean, own household included) site exposure.
    Cannot rule out: site-level confounders correlated with both the shocks and youth outcomes
    (urbanity, region). Report a version that partials out urban (site share urban) as well.

X2  VALIDITY OF THE SUBJECTIVE COUNTERFACTUAL (Ethiopia, YC; descriptive).
    (a) Criterion validity: P(NEET who would have worked) and P(worker who would not have worked) by
        own report of conflict work disruption (unwrkr7) and household job loss (EC2013-2015).
    (b) What actual workers who say they would NOT have worked would be doing instead, by sex and
        cohort (YC 22 / OC 29). A large 'other' share, or 'studying' among OC men at 29, signals that
        the hypothetical was misread.
    (c) Education channel: among YC saying 'would study, no work', the share reporting
        conflict-interrupted education (eduintr7) or a COVID/conflict enrolment counterfactual
        (section 6.3).
Reads restricted microdata; writes aggregates only.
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
g2 = load("g2", "192_gateC_completion.py")
cw = load("cw", "198_causal_why.py")
OUT = gb.OUT
SEED = 20261120
R_PERM = 99_999
# year columns of the 2.2 shock grid: column k = EC 2008+k (Ethiopia) or Gregorian 2015+k (India, Peru)
YEARS_JOB = {"Ethiopia": [5, 6, 7], "India": [5, 6, 7], "Peru": [5, 6, 7]}      # EC2013-2015 / 2020-2022
YEARS_FOOD = {"Ethiopia": [6, 7], "India": [6, 7], "Peru": [6, 7]}            # EC2014-2015 / 2021-2022


def shock_flags(country, cohort):
    f = cw.r7_path(country, cohort)
    cols = ["childid", "shkjblossr7", "shkincfdr7"] + [f"shkjblossyrr7_{k}" for k in YEARS_JOB[country]] + [f"shkincfdyrr7_{k}" for k in YEARS_FOOD[country]]
    if country == "Ethiopia":
        cols += ["unwrkr7", "eduintr7", "fdshrtgr7"]
    r = pd.read_stata(f, convert_categoricals=False, columns=cols)
    o = pd.DataFrame({"childid": r.childid})
    o["job"] = np.where(r.shkjblossr7.isin([0, 1]), ((r.shkjblossr7 == 1) & (r[[f"shkjblossyrr7_{k}" for k in YEARS_JOB[country]]] == 1).any(axis=1)).astype(float), np.nan)
    o["food"] = np.where(r.shkincfdr7.isin([0, 1]), ((r.shkincfdr7 == 1) & (r[[f"shkincfdyrr7_{k}" for k in YEARS_FOOD[country]]] == 1).any(axis=1)).astype(float), np.nan)
    if country == "Ethiopia":
        for v, n in (("unwrkr7", "conf"), ("eduintr7", "eduint"), ("fdshrtgr7", "fdshort")):
            o[n] = (r[v] == 1).astype(float).where(r[v].isin([0, 1]))
    return o


def site_exposure(country, stayers_only):
    con = pd.read_stata(gb.CON / gb.COUNTRY[country]["con"], convert_categoricals=False, columns=["childid", "yc", "round", "clustid", "inround"])
    s1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
    s7 = con[(con["round"] == 7) & (con.yc == 0) & (con.inround == 1)][["childid", "clustid"]].rename(columns={"clustid": "cur"})
    oc = shock_flags(country, "oc").merge(s1, on="childid").merge(s7, on="childid", how="left")
    assert oc.site.notna().all()
    oc["site"] = oc.site.astype(int)
    if stayers_only:
        oc = oc[oc.cur == oc.site]
    cols = ["job", "food"] + (["conf"] if country == "Ethiopia" else [])
    g = oc.groupby("site")[cols].mean()
    g["n_oc"] = oc.groupby("site").size()
    return g


def wls_slope(y, x, w, z=None):
    X = np.column_stack([np.ones_like(x), x] + ([z] if z is not None else []))
    W = np.diag(w / w.sum())
    XtWX = X.T @ W @ X
    b = np.linalg.solve(XtWX, X.T @ W @ y)
    e = y - X @ b
    H = X @ np.linalg.solve(XtWX, X.T @ W)
    h = np.diag(H)
    meat = X.T @ W @ np.diag(e ** 2 / (1 - h)) @ W @ X
    V = np.linalg.solve(XtWX, meat) @ np.linalg.inv(XtWX)
    return b[1], np.sqrt(V[1, 1]), X.shape[0] - X.shape[1]


def ri_p(y, x, w, rng, z=None):
    b0, _, _ = wls_slope(y, x, w, z)
    cnt = 0
    for _ in range(R_PERM):
        bp, _, _ = wls_slope(y, rng.permutation(x), w, z)
        cnt += abs(bp) >= abs(b0) - 1e-12
    return (cnt + 1) / (R_PERM + 1)


def x1_country(country, rng):
    df = gb.build(country)
    sp = gc.main_spec(country); xc = sp.xcols
    d = gb.prepare(df, sp, "neet")
    cf = cw.counterfactual_vars(country, "yc")[["childid", "neet_cf"]]
    d = d.merge(cf, on="childid", how="left")
    oc = (d.yc == 0).to_numpy()
    p = g2.fit_lpm(d, xc, "neet", oc)
    d["res"] = d.neet - p
    d["ste_i"] = d.neet - d.neet_cf
    assert np.allclose(d[oc].groupby("site").res.mean(), 0, atol=1e-10), "OC residual must have zero site means (site FE)"
    y = d[d.yc == 1].groupby("site").agg(d_s=("res", "mean"), ste_s=("ste_i", "mean"), n_yc=("res", "size"), urban=("urban15", "mean"))
    # YC-based leave-own-out exposure (reliability check)
    ycs = shock_flags(country, "yc").merge(d[d.yc == 1][["childid", "site"]], on="childid")
    out = {}
    for stay in (True, False):
        ex = site_exposure(country, stay)
        m = y.join(ex, how="inner")
        res = {"G": int(len(m)), "n_oc_per_site_min": int(m.n_oc.min()), "exposure_site_mean_pct": {k: float(100 * m[k].mean()) for k in ex.columns if k != "n_oc"}}
        for k in [c for c in ex.columns if c != "n_oc"]:
            x = m[k].to_numpy(float); w = m.n_yc.to_numpy(float)
            for lab, yy in (("d_s", m.d_s.to_numpy(float)), ("STE_s", m.ste_s.to_numpy(float))):
                if np.isnan(yy).any():
                    continue
                b, se, dof = wls_slope(yy, x, w)
                row = {"slope_pp_per_10pp": float(100 * b * 0.1), "se": float(100 * se * 0.1), "p_hc2_t": float(2 * stats.t.sf(abs(b / se), dof)),
                       "p_ri": float(ri_p(yy, x, w, rng)) if stay else None}
                bz, sez, dofz = wls_slope(yy, x, w, m.urban.to_numpy(float))
                row["slope_partial_urban"] = float(100 * bz * 0.1); row["p_hc2_partial_urban"] = float(2 * stats.t.sf(abs(bz / sez), dofz))
                res[f"{lab}_on_{k}"] = row
        out["stayers_only" if stay else "all_oc"] = res
    yx = ycs.groupby("site")[["job", "food"]].mean()
    exs = site_exposure(country, True)
    j = yx.join(exs, rsuffix="_oc", how="inner")
    out["reliability_corr_YC_vs_OC_site_exposure"] = {k: float(np.corrcoef(j[k], j[f"{k}_oc"])[0, 1]) for k in ("job", "food")}
    if country == "Ethiopia":
        ps = [out["stayers_only"][f"d_s_on_{k}"]["p_ri"] for k in ("job", "conf", "food")]
        order = np.argsort(ps); adj = np.empty(3); run = 0
        for rank, i in enumerate(order):
            run = max(run, min(1, (3 - rank) * ps[i])); adj[i] = run
        out["holm_ri_d_s"] = dict(zip(("job", "conf", "food"), map(float, adj)))
    return out


def x2_validity():
    out = {}
    df = gb.build("Ethiopia")
    sp = gc.main_spec("Ethiopia")
    d = gb.prepare(df, sp, "neet")
    y = d[d.yc == 1].merge(cw.counterfactual_vars("Ethiopia", "yc"), on="childid", how="left").merge(shock_flags("Ethiopia", "yc"), on="childid", how="left")
    y = y[y.work_cf.notna()]
    y["neet_would_work"] = ((y.neet == 1) & (y.work_cf == 1)).astype(float)
    y["worker_would_not"] = ((y.work12 == 1) & (y.work_cf == 0)).astype(float)
    crit = {}
    for flag in ("conf", "job", "eduint"):
        for v in (0, 1):
            g = y[y[flag] == v]
            crit[f"{flag}={v}"] = {"n": int(len(g)), "NEET_pct": float(100 * g.neet.mean()), "NEET_would_have_worked_pct_of_all": float(100 * g.neet_would_work.mean()),
                                   "worker_would_not_have_worked_pct_of_all": float(100 * g.worker_would_not.mean()),
                                   "would_study_no_work_pct": float(100 * ((g.work_cf == 0) & (g.study_cf == 1)).mean())}
    out["a_criterion_validity_YC"] = crit
    lab = {1: "study", 2: "housewife", 3: "care", 4: "volunteer", 5: "other"}
    alt = {}
    for cohort in ("yc", "oc"):
        c = cw.counterfactual_vars("Ethiopia", cohort)
        con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round", "chsex", "inround"])
        sx = con[(con["round"] == 7) & (con.yc == (1 if cohort == "yc" else 0))][["childid", "chsex"]]
        c = c.merge(sx, on="childid", how="left")
        for sex, k in (("men", 1), ("women", 2)):
            w = c[(c.work12_file == 1) & (c.work_cf == 0) & (c.chsex == k)]
            base = c[(c.work12_file == 1) & (c.chsex == k) & c.work_cf.notna()]
            alt[f"{cohort}_{sex}"] = {"workers_n": int(len(base)), "workers_would_not_work_pct": float(100 * len(w) / len(base)),
                                      "instead_pct": (100 * w.steact.map(lab).value_counts(normalize=True)).round(1).to_dict()}
    out["b_workers_who_would_not_have_worked"] = alt
    ws = y[(y.work_cf == 0) & (y.study_cf == 1)]
    out["c_education_channel"] = {"n_would_study_no_work": int(len(ws)), "eduint_conflict_pct": float(100 * ws.eduint.mean()),
                                  "currently_enrolled_pct": float(100 * ws.enrolled.mean()),
                                  "actual_status_pct": (100 * pd.Series(np.select([ws.neet == 1, ws.work12 == 1], ["NEET", "working"], "studying")).value_counts(normalize=True)).round(1).to_dict()}
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    rng = np.random.default_rng(SEED)
    res = {"prespecified_in_docstring": True, "seed": SEED, "R_perm": R_PERM}
    for country in ("Ethiopia", "India", "Peru"):
        res[f"X1_{country}"] = x1_country(country, rng)
    res["X2_validity_Ethiopia"] = x2_validity()
    (OUT / "site_exposure_validity_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
