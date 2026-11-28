"""Demand or crowding? (ANALYSIS_LOG #82; written 24 Nov 2026 BEFORE any of these estimates was computed.)
Post hoc relative to the original design: requested in the pre-submission review (required analysis 1). The paper reads
the period effect as a fall in labour demand. The alternative is crowding: a much larger and better-schooled cohort
entering the same non-farm entry positions, which in the paper's own queue framework raises NEET at every level of
schooling with no fall in the number of positions. The tests below ask which of the two the data favour. None can
separate them on its own; the readings are stated here, before running.

A. Sites (Young Lives Ethiopia, 20 baseline sites). Outcome: the site divergence d_s, the site mean of the younger
   cohort's residual from the older cohort's linear probability model (main specification, site fixed effects), for
   NEET and for 12-month work, as in script 199 X1. Regressors, each measured at the site:
     demand    E_job: share of older-cohort households reporting a job loss in 2020/21-2022/23 (the other cohort, so
               not built from younger-cohort outcomes; script 199);
     crowding  dG12: younger minus older cohort share that reached the end of grade 12 by 22 (corrected flag, #81);
               dGrade15: younger minus older cohort mean grade completed at 15 (pre-determined);
               dFarm: younger minus older cohort share whose main activity at 22 is the household farm (leaving farm
               work raises the number competing for non-farm positions).
   WLS with younger-cohort site counts as weights; HC2 standard errors with t(G-k); randomisation inference permuting the
   regressor of interest across sites (9,999 draws, seed fixed). Bivariate and with E_job as a control.
   Reading: crowding predicts a larger divergence where schooling expanded more or where more young people left farm
   work (positive slopes for NEET, negative for work), holding E_job fixed. A fall in demand predicts the divergence to
   rise with E_job. With 20 sites only large slopes are detectable; the minimum detectable slope (80 percent power,
   5 percent two-sided: 2.8 standard errors) is reported for each, scaled to one site standard deviation.
B. Zones (DHS 2016 and 2024-25, 67 exposure units of script 225). Unit-level crowding measure dS_u: change in the share
   of men aged 20-24 with 9 or more years of schooling (and, separately, 12 or more), units with at least 20 such men in
   each round. Individual-level difference-in-differences for men: NEET at 15-24 and 12-month work at 15-29 on
   Post x dS_u (standardised across units), with unit, round, single-year age and schooling-band fixed effects, urban,
   and Post x log(1 + fatalities) as a control; standard errors clustered by unit, wild cluster restricted bootstrap
   p-value for the crowding term (999 draws). Reading: crowding predicts a positive NEET coefficient. dS_u is itself
   affected by conflict and migration, so this is an association; the conflict control absorbs the main confounder.
   [Deviation recorded after the first run: only 13 units had 20 men aged 20-24 in both rounds, so a second version
   measures composition on both sexes aged 20-24 with at least 30 per round. Both are reported.]
C. Prices. (i) 2023 entrant-incumbent pay gap: mean log monthly cash pay of paid employees, younger cohort at 22 minus
   older cohort at 29, Round 7 in person, in Ethiopia, India and Peru (the Round 7 earnings items are worded and coded
   the same in the three countries, so no deflator is needed within a year). Site jackknife within country; the
   Ethiopia minus comparison difference uses independent-country standard errors. (ii) Ethiopia: real pay of paid
   employees in the older cohort at 22 (2016) and at 29 (2023), national CPI, cross-sections, site jackknife.
   Reading: if the 2016-23 pay fall was specific to entrants (crowding, or a fall in demand for entry positions only),
   Ethiopia's entrant-incumbent gap is much more negative than India's and Peru's; if the shock lowered pay at all
   experience levels, as a general fall in demand or a price shock does, the gap looks like the comparison countries'.
   Together with the job losses of incumbents (older-cohort men, Table 3), a general shock is the demand reading;
   crowding by entrants would not raise incumbents' job loss.
Licensed microdata: aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import warnings

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
SEED, R_PERM = 20261124, 9_999


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
g2 = load("g2", "192_gateC_completion.py")
cw = load("cw", "198_causal_why.py")
sx = load("sx", "199_site_exposure_and_validity.py")


def wls(y, X, w):
    """WLS with HC2 covariance; X includes the constant. Returns coefficients, standard errors and dof."""
    W = w / w.sum()
    XtWX = X.T @ (X * W[:, None])
    b = np.linalg.solve(XtWX, X.T @ (W * y))
    e = y - X @ b
    H = X @ np.linalg.solve(XtWX, (X * W[:, None]).T)
    h = np.diag(H)
    meat = (X * (W * e / np.sqrt(1 - h))[:, None]).T @ (X * (W * e / np.sqrt(1 - h))[:, None])
    V = np.linalg.solve(XtWX, meat) @ np.linalg.inv(XtWX)
    return b, np.sqrt(np.diag(V)), X.shape[0] - X.shape[1]


def site_test(tab, y, x, ctrl, rng):
    m = tab.dropna(subset=[y, x] + ctrl)
    w = m.n_yc.to_numpy(float)
    X = np.column_stack([np.ones(len(m)), m[x].to_numpy(float)] + [m[c].to_numpy(float) for c in ctrl])
    b, se, dof = wls(m[y].to_numpy(float), X, w)
    cnt = 0
    xv = m[x].to_numpy(float)
    for _ in range(R_PERM):
        Xp = X.copy(); Xp[:, 1] = rng.permutation(xv)
        bp, _, _ = wls(m[y].to_numpy(float), Xp, w)
        cnt += abs(bp[1]) >= abs(b[1]) - 1e-12
    sd = float(np.sqrt(np.cov(xv, aweights=w)))
    return {"slope_pp_per_unit": float(100 * b[1]), "se_pp": float(100 * se[1]), "p_hc2_t": float(2 * stats.t.sf(abs(b[1] / se[1]), dof)),
            "p_ri": float((cnt + 1) / (R_PERM + 1)), "site_sd_of_x": sd, "slope_pp_per_site_sd": float(100 * b[1] * sd),
            "mde_pp_per_site_sd": float(2.8 * 100 * se[1] * sd), "G": int(len(m)), "controls": ctrl}


def part_a(rng):
    df = gc.education_flags(gb.build("Ethiopia"))
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    d = gb.prepare(df, sp, "neet").copy()
    oc = (d.yc == 0).to_numpy()
    for y in ("neet", "work12"):
        d[f"res_{y}"] = d[y] - g2.fit_lpm(d, xc, y, oc)
    sec = cw.ethiopia_sector_codes()
    d = d.merge(sec, on="childid", how="left")
    d["farm_main"] = ((d.work12 == 1) & (d.act_type.map(cw.CODE2SECTOR) == "farm_self")).astype(float)
    yc = d[d.yc == 1].groupby("site").agg(d_neet=("res_neet", "mean"), d_work=("res_work12", "mean"), n_yc=("res_neet", "size"),
                                          g12_yc=("reach_g12", "mean"), gr_yc=("grade15", "mean"), farm_yc=("farm_main", "mean"))
    ocs = d[d.yc == 0].groupby("site").agg(g12_oc=("reach_g12", "mean"), gr_oc=("grade15", "mean"), farm_oc=("farm_main", "mean"))
    tab = yc.join(ocs, how="inner")
    tab["dG12"], tab["dGrade15"], tab["dFarm"] = tab.g12_yc - tab.g12_oc, tab.gr_yc - tab.gr_oc, tab.farm_yc - tab.farm_oc
    ex = sx.site_exposure("Ethiopia", False)[["job"]].rename(columns={"job": "E_job"})
    tab = tab.join(ex, how="left")
    out = {"G": int(len(tab)), "site_means": {k: float(np.average(tab[k], weights=tab.n_yc)) for k in ("dG12", "dGrade15", "dFarm", "E_job", "d_neet", "d_work")},
           "corr_E_job_with": {k: float(np.corrcoef(tab.E_job, tab[k])[0, 1]) for k in ("dG12", "dGrade15", "dFarm")}}
    tests = {}
    for y in ("d_neet", "d_work"):
        for x in ("E_job", "dG12", "dGrade15", "dFarm"):
            tests[f"{y}_on_{x}"] = site_test(tab, y, x, [], rng)
        for x in ("dG12", "dGrade15", "dFarm"):
            tests[f"{y}_on_{x}_given_E_job"] = site_test(tab, y, x, ["E_job"], rng)
            tests[f"{y}_on_E_job_given_{x}"] = site_test(tab, y, "E_job", [x], rng)
    out["tests"] = tests
    return out


def part_b():
    m224 = load("m224", "224_dhs_national_validation.py")
    m225 = load("m225", "225_dhs_zone_conflict_did.py")
    z, geoms = m225.load_zones()
    expo, _ = m225.load_exposure(z)
    cz, _ = m225.cluster_units(z, geoms)
    D = {}
    for key in ("ET2016", "ET2024"):
        dd, _ = m224.load(key)
        dd = dd.drop(columns=["region"]).merge(cz[key][["cluster", "unit", "region"]], on="cluster", how="inner")
        dd = dd.merge(expo[["E"]], left_on="unit", right_index=True, how="left")
        dd["round"] = key
        D[key] = dd[dd.unit != "SNNP_MISSING"]
    out = {}
    # version 1 is the pre-stated measure (men 20-24, n >= 20 per round). Deviation recorded after the first run: only 13
    # of the units met that threshold, so version 2 measures composition on both sexes aged 20-24 (n >= 30 per round).
    for ver, sexes, nmin in (("men_20_24_n20_prestated", (0,), 20), ("both_sexes_20_24_n30_deviation", (0, 1), 30)):
        comp = {}
        for key, dd in D.items():
            m = dd[dd.female.isin(sexes) & dd.age.between(20, 24) & dd.educ_years.notna()]
            g = m.groupby("unit")
            comp[key] = pd.DataFrame({"n": g.size(), "s9": g.apply(lambda q: np.average(q.educ_years >= 9, weights=q.w)),
                                      "s12": g.apply(lambda q: np.average(q.educ_years >= 12, weights=q.w))})
        c = comp["ET2016"].join(comp["ET2024"], lsuffix="_16", rsuffix="_24", how="inner")
        c = c[(c.n_16 >= nmin) & (c.n_24 >= nmin)]
        c["dS9"], c["dS12"] = c.s9_24 - c.s9_16, c.s12_24 - c.s12_16
        o = {"units": int(len(c)), "mean_dS9_pp": float(100 * c.dS9.mean()), "sd_dS9_pp": float(100 * c.dS9.std()),
             "mean_dS12_pp": float(100 * c.dS12.mean()), "sd_dS12_pp": float(100 * c.dS12.std()),
             "corr_dS9_with_conflict_E": float(np.corrcoef(c.dS9, expo.loc[c.index, "E"])[0, 1])}
        f = pd.concat([D["ET2016"], D["ET2024"]], ignore_index=True)
        f = f[f.unit.isin(c.index)].copy()
        f["post"] = (f["round"] == "ET2024").astype(float)
        for s in ("dS9", "dS12"):
            f[s] = f.unit.map((c[s] - c[s].mean()) / c[s].std())
            f[f"post_{s}"] = f.post * f[s]
        f["post_E"] = f.post * f.E
        f["age_c"] = f.age.astype(int)
        res = {}
        for lab, yv, ages in (("NEET_15_24_men", "neet", (15, 24)), ("work12_15_29_men", "work12", (15, 29))):
            g = f[(f.female == 0) & f.age.between(*ages)]
            for s in ("dS9", "dS12"):
                r = m225.Reg(g, yv, [f"post_{s}", "post_E"], ["unit", "round", "age_c", "band"], ["urban"], wcol="w").fit(boot=f"post_{s}")
                res[f"{lab}_{s}"] = {k: {kk: (100 * vv if kk in ("beta", "se") else vv) for kk, vv in v.items()} for k, v in r.items()}
        o["did"] = res
        out[ver] = o
    out["note"] = "beta in percentage points per unit standard deviation of the schooling change (crowding term) and per log point of fatalities (conflict control)"
    return out


def pay_frame(country, cohort):
    r7 = pd.read_stata(cw.r7_path(country, cohort), convert_categoricals=False,
                       columns=["childid", "employer12r7", "frmpymtn12r7", "ntearncsh12r7", "prdpymnt12r7", "wrkdys12r7", "wrkwks12r7", "wrkhrs12r7"])
    days7 = r7.wrkdys12r7.where(r7.wrkdys12r7.between(1, 7)) * r7.wrkwks12r7.where(r7.wrkwks12r7.between(1, 5))
    hrs7 = r7.wrkhrs12r7.where(r7.wrkhrs12r7.between(1, 24))
    p = r7.prdpymnt12r7
    mult = np.select([p == 1, p == 2, p == 3, p == 4, p == 5, p == 7], [hrs7 * days7, days7, cw.WEEKS_PER_MONTH, 1.0, 1 / 12, cw.FORTNIGHTS_PER_MONTH], np.nan)
    e = pd.DataFrame({"childid": r7.childid, "emp": r7.employer12r7.isin(cw.EMPLOYEE_CODES) & r7.frmpymtn12r7.isin(cw.CASH_CODES),
                      "earn": r7.ntearncsh12r7.where(r7.ntearncsh12r7 > 0) * mult})
    con = pd.read_stata(gb.CON / gb.COUNTRY[country]["con"], convert_categoricals=False)
    yc = 1 if cohort == "yc" else 0
    s1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
    keep = con[(con.yc == yc) & (con["round"] == 7) & (con.inround == 1)]
    if "in_phone_r7" in keep:
        keep = keep[keep.in_phone_r7 != 1]
    e = e.merge(keep[["childid"]], on="childid").merge(s1, on="childid")
    e = e[e.emp & e.earn.notna() & (e.earn > 0)].copy()
    e["learn"] = np.log(e.earn)
    return e


def jk_gap(a, b):
    """mean log pay b - a with a site jackknife (sites dropped from both groups)."""
    est = b.learn.mean() - a.learn.mean()
    sites = sorted(set(a.site) | set(b.site))
    th = np.array([b[b.site != s].learn.mean() - a[a.site != s].learn.mean() for s in sites]); G = len(sites)
    se = float(np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2)))
    q = stats.t.ppf(0.975, G - 1)
    return {"est": float(est), "se": se, "ci": [float(est - q * se), float(est + q * se)], "p": float(2 * stats.t.sf(abs(est / se), G - 1)), "G": G,
            "n": [int(len(a)), int(len(b))], "medians": [float(np.exp(a.learn.median())), float(np.exp(b.learn.median()))]}


def part_c():
    out = {"entrant_minus_incumbent_2023": {}}
    for c in ("Ethiopia", "India", "Peru"):
        out["entrant_minus_incumbent_2023"][c] = jk_gap(pay_frame(c, "oc"), pay_frame(c, "yc"))
    E = out["entrant_minus_incumbent_2023"]
    for c in ("India", "Peru"):
        diff = E["Ethiopia"]["est"] - E[c]["est"]; se = float(np.hypot(E["Ethiopia"]["se"], E[c]["se"]))
        out[f"Ethiopia_minus_{c}"] = {"est": float(diff), "se": se, "ci": [float(diff - 1.96 * se), float(diff + 1.96 * se)], "p": float(2 * stats.norm.sf(abs(diff / se)))}
    # Ethiopia: older cohort at 22 (2016) vs at 29 (2023), real 2016 birr
    df = gb.build("Ethiopia")
    defl = cw.deflator_2016_to_2023()
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False, columns=["CHILDCODE", "ACTMSTR5"])
    a5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"].parent / "et_r5_occh_activity.dta", convert_categoricals=False)
    mr = a5.merge(r5, on="CHILDCODE"); mr = mr[mr.ACTR5 == mr.ACTMSTR5].drop_duplicates("CHILDCODE")
    days5 = mr.ACTDYMTR5.where(mr.ACTDYMTR5.between(1, 31)); hrs5 = mr.ACTHRSR5.where(mr.ACTHRSR5.between(1, 24))
    mult5 = np.select([mr.HWPAIDR5 == k for k in (1, 2, 3, 4, 5)], [hrs5 * days5, days5, cw.WEEKS_PER_MONTH, 1.0, 1 / 12], np.nan)
    e5 = pd.DataFrame({"childid": mr.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6)), "emp": mr.ACTOWNR5.isin(cw.EMPLOYEE_CODES) & mr.PYMRECR5.isin(cw.CASH_CODES),
                       "earn": mr.ERNCSHR5.where(mr.ERNCSHR5 > 0) * mult5})
    base = df[(df.yc == 0) & (df.observed22 == 1)][["childid", "site", "work12"]]
    e5 = base.merge(e5, on="childid")
    e5 = e5[e5.emp.fillna(False) & (e5.work12 == 1) & e5.earn.notna()].copy(); e5["learn"] = np.log(e5.earn)
    o29 = pay_frame("Ethiopia", "oc"); o29["learn"] = o29.learn - np.log(defl)
    out["Ethiopia_OC_real_pay_22_to_29"] = {**jk_gap(e5, o29), "deflator": defl}
    return out


def main():
    warnings.filterwarnings("ignore")
    rng = np.random.default_rng(SEED)
    res = {"prespecified_in_docstring": True, "post_hoc": True}
    res["A_sites"] = part_a(rng)
    res["C_prices"] = part_c()
    res["B_zones"] = part_b()
    (OUT / "demand_vs_crowding_2026_11_24.json").write_text(json.dumps(res, indent=1, default=float))
    A = res["A_sites"]
    print("A sites:", json.dumps({k: A[k] for k in ("G", "site_means", "corr_E_job_with")}))
    for k, v in A["tests"].items():
        print(f"  {k:32s} {v['slope_pp_per_site_sd']:+6.2f} pp/site-sd  se {v['se_pp']:.2f}  p_hc2 {v['p_hc2_t']:.3f}  p_ri {v['p_ri']:.3f}  MDE {v['mde_pp_per_site_sd']:.2f}")
    print("C prices:", json.dumps(res["C_prices"], indent=1))
    print("B zones:", json.dumps(res["B_zones"], indent=1))


if __name__ == "__main__":
    main()
