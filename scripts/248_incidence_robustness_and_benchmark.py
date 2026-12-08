"""Who the shock hit: war exposure, the measurement of mathematics, sex, a pre-shock placebo span and a high-income
benchmark (ANALYSIS_LOG #98; written 7 Dec 2026 BEFORE any estimate below was computed). All post hoc relative to the
original design: requested in the pre-submission review of 7 Dec 2026. Ethiopia unless stated; main specification of
script 180 (older-cohort linear probability model with baseline-site fixed effects); site jackknife, t(G-1).
Slopes are the slope of the divergence in grade completed at 15 (script 234); the mathematics contrast is the divergence of
the top minus the bottom half of maths at 15 within the more schooled half (script 239); the predicted-leaver group is the
bottom two-thirds of the predicted chance of reaching the end of grade 12 (script 237 C), a split on preparation at 15 only.

W. War exposure. For the NEET and work slopes, the work slope among those not enrolled at 22, the NEET and work slopes in the
   predicted-leaver group, and the maths contrast: the estimate on the 14 other sites and on the 6 war-exposed sites (the
   older cohort's model refitted on each), and other minus exposed, with a joint 20-site jackknife. Gates: the other-site
   NEET and work slopes reproduce script 244 R3 (no_war_14) and the 20-site predicted-leaver slopes reproduce script 237 C,
   to 1e-6. Reading: if other minus exposed is small relative to its interval, the data do not show that the schooling
   result differs with war exposure; if it is large and significant in the protective direction, the schooling result is
   a war result and the paper must say so.
M. Measurement of mathematics (the older cohort's Round 3 test behaves anomalously on the equated scale).
   (a) Within-cohort Spearman correlation of maths at 12 and at 15 (older cohort Rounds 2 and 3; younger cohort Rounds 4
       and 5), and for the older cohort 15-19 and 12-19, in Ethiopia, India and Peru. (b) Equated score means by round and
       cohort in the three countries. (c) The maths contrast with the older cohort's halves taken from its score at 15
       interpolated from 12 and 19. (d) The contrast with both cohorts' halves taken from the age-12 score, beside the
       age-15 contrast on the same sample. (e) Errors in variables: the coefficient on the maths rank at 15 in each cohort's
       NEET model (main specification, site fixed effects), OLS and two-stage least squares with the age-12 rank as the
       instrument, in the more schooled half and in the full sample; the cohort change in each.
   Reading: differential reliability does not produce the contrast if (c) and (d) stay negative and of similar size and the
   IV change in (e) has the sign and roughly the size of the OLS change; if the contrast shrinks toward zero under (c)-(e),
   part of it is measurement. (f) Added after the above was seen: Ethiopia minus India for the contrast, from script 239's
   estimates, with independent-country standard errors.
S. By sex: NEET and work slopes and the maths contrast for men and for women (the older cohort's model refitted on each
   sex), and women minus men. Reading: the pooled result describes both sexes if neither shows a slope whose interval lies
   in the protective direction and the maths contrast is negative in both; otherwise the paper reports the sex in which it
   sits.
J. Placebo span for incumbents. Older cohort: among those working at 19, the share not working at 22 (2013 -> 2016, before
   the shocks); among those working at 22, the share not working at 29 (2016 -> 2023; script 244 construction). Site
   fixed-effect slopes of job loss on the maths rank at 15 and on grade at 15, men and women pooled; the change between the
   spans within each country (joint jackknife); Ethiopia minus India (maths and grade) and minus Peru (maths; Peru's older
   cohort has no grade at 15). Gate: the Ethiopian 22 -> 29 maths slope reproduces script 245 K(c). Reading (the
   reviewer's): achievement protected during the shock if the maths slope steepens between the spans in Ethiopia more than
   in India and the grade slope does not.
B. Benchmark for protection. Relative incidence r = the response of the more educated over that of the less educated:
   (1) Hoynes, Miller and Schaller (2012; NBER Working Paper 17951, Table 2): peak-to-trough change in the US employment
   rate, May 2007 to October 2009, college graduates -2.15 and less than high school -8.72 points, r = 0.247; (2) script
   204, high-income youth unemployment panel: b_advanced / b_basic, read from its results. The schooling gap between the two
   groups is set at 6 years for both (about 10 against 16 years) before running, and one grade at 15 is treated as one
   year. Benchmark slope on a margin = -(1 - r) / 6 x the mean divergence on that margin and sample (negative for NEET,
   positive for work, where the divergence is a shortfall). Margins: NEET and work in all 20 sites, in the 14 other sites,
   among the not-enrolled (work), and in the predicted-leaver group. For each: a t(G-1) test of the slope against each
   benchmark and the largest multiple of the benchmark that the 95 percent interval allows. Reading: the paper may say the
   high-income gradient is absent on a margin only where the interval excludes the benchmark; elsewhere it says the data
   cannot tell a gradient of high-income size from none.
S2. Added after S was seen (women's work slope protective, men's NEET slope positive, the maths contrast in women): by
   sex, the work slope among those not enrolled at 22, the NEET and work slopes in the predicted-leaver group, and the
   maths contrast in the 14 other sites; and the younger cohort's share in the waiting group (reached the end of grade 12
   by 22 without a post-secondary place) by grade half at 15. Reading: locates where the women's work slope comes from
   (still enrolled or in work) and whether the women's maths contrast survives away from the war.
F. First stage of the grade slope: the divergence in highest grade completed at 22 and its slope in grade at 15, with the raw
   slope of grade at 22 on grade at 15 in each cohort (site fixed effects). Reading: shows how far an extra grade at 15
   still meant extra attainment at 22 in each cohort, which the grade slopes take as given.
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
EXPOSED = {5, 7, 17, 18, 19, 20}
GAP_YEARS = 6.0
HMS_COLLEGE, HMS_LTHS = -2.15, -8.72   # Hoynes, Miller and Schaller (2012), Table 2, employment rate, 2007-09


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
ed = load("ed", "203_education_storyline.py")
v191 = load("v191", "191_E4_age_profile_validation.py")
rc = load("rc", "234_schooling_slopes_and_overlap.py")
r239 = load("r239", "239_numeracy_falsification.py")
c244 = load("c244", "244_confidence_sets_and_margins.py")


# ----------------------------------------------------------------------------- helpers
def jk(d, stat):
    """Leave-one-site-out jackknife of a scalar statistic (already in reporting units)."""
    sites = sorted(d.site.unique())
    est = float(stat(d))
    th = np.array([stat(d[d.site != s]) for s in sites]); G = len(sites)
    assert np.all(np.isfinite(th)), "jackknife replicate not finite"
    se = float(np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2)))
    q = stats.t.ppf(0.975, G - 1)
    return {"est": est, "se": se, "ci": [est - q * se, est + q * se],
            "p": float(2 * stats.t.sf(abs(est / se), G - 1)) if se > 0 else None, "G": G}


def slope(dd, sp, y):
    """Slope of the divergence in grade at 15, pp per grade (script 234 statistic)."""
    m0 = rc.oc_fit(dd, sp, y)
    r = dd[y].to_numpy(float) - m0
    out = []
    for c in (1, 0):
        mk = (dd.yc == c).to_numpy()
        out.append(np.polyfit(dd.grade15.to_numpy(float)[mk], r[mk], 1)[0])
    return 100 * (out[0] - out[1])


def mean_div(dd, sp, y):
    return 100 * gb.estimate(dd, sp, y, which=("ob",))["ob"]


def contrast(z, xc, y="neet", ind="hm"):
    return 100 * r239.contrast(z, xc, y, ind=ind)


def iv_coef(g, xc, y, endog, inst):
    sites = sorted(g.site.unique())
    X = gb.design(g, xc, sites)
    j = 1 + xc.index(endog)
    Z = X.copy(); Z[:, j] = g[inst].to_numpy(float)
    xh = Z @ np.linalg.lstsq(Z, X[:, j], rcond=None)[0]
    X2 = X.copy(); X2[:, j] = xh
    b_iv = np.linalg.lstsq(X2, g[y].to_numpy(float), rcond=None)[0][j]
    b_ols = np.linalg.lstsq(X, g[y].to_numpy(float), rcond=None)[0][j]
    return 100 * b_ols, 100 * b_iv


def math_rounds(country):
    m = pd.read_stata(gb.IRT / "all_countries_math_irt_scores.dta", convert_categoricals=False)
    m = m[m.country == gb.COUNTRY[country]["code"]]
    w = m.pivot_table(index="childid", columns=["yc", "round"], values="math")
    oc = w[0][[2, 3, 4]].rename(columns={2: "m12", 3: "m15", 4: "m19"}).dropna(how="all")
    yc = w[1][[4, 5]].rename(columns={4: "m12", 5: "m15"}).dropna(how="all")
    means = m.groupby(["yc", "round"]).math.mean().round(1)
    return oc, yc, {f"{'YC' if k[0] else 'OC'}_R{k[1]}": float(v) for k, v in means.items()}


# ----------------------------------------------------------------------------- build
def build():
    d, xc = ed.build()
    d = r239.add_cells(d)
    sp = rc.main_spec()
    assert sp.xcols == xc, (sp.xcols, xc)
    # predicted-leaver group (script 237 C)
    sites = sorted(d.site.unique())
    X = gb.design(d, sp.xcols, sites, sp.dummies)
    oc = (d.yc == 0).to_numpy()
    b = np.linalg.lstsq(X[oc], d.reach_g12.to_numpy(float)[oc], rcond=None)[0]
    d["p_g12"] = X @ b
    d["low_p"] = (d.p_g12 <= float(np.quantile(d.p_g12, 2 / 3))).astype(int)
    d["exposed"] = d.site.isin(EXPOSED).astype(int)
    # alternative maths ranks, ranked within cohort on the full build frame (as math_pct)
    full = gb.build("Ethiopia")
    oc_r, yc_r, _ = math_rounds("Ethiopia")
    sc = pd.concat([full[full.yc == 0][["childid", "yc"]].merge(oc_r[["m12"]].reset_index(), on="childid", how="left"),
                    full[full.yc == 1][["childid", "yc"]].merge(yc_r[["m12"]].reset_index(), on="childid", how="left")])
    sc["m12_pct"] = sc.groupby("yc").m12.rank(pct=True)
    full["mi_pct"] = full.groupby("yc").math_interp.rank(pct=True)
    d = d.merge(sc[["childid", "m12_pct"]], on="childid", how="left").merge(full[["childid", "mi_pct"]], on="childid", how="left")
    return d, xc, sp


# ----------------------------------------------------------------------------- W
def part_w(d, xc, sp):
    out = {}
    other = lambda q: q.exposed == 0
    expo = lambda q: q.exposed == 1
    dn = d[d.enrolled == 0]
    lp = d[d.low_p == 1]
    stats_ = {
        "slope_neet": (d, lambda q: slope(q, sp, "neet")),
        "slope_work12": (d, lambda q: slope(q, sp, "work12")),
        "slope_work12_not_enrolled": (dn, lambda q: slope(q, sp, "work12")),
        "slope_neet_predicted_leavers": (lp, lambda q: slope(q, sp, "neet")),
        "slope_work12_predicted_leavers": (lp, lambda q: slope(q, sp, "work12")),
        "maths_contrast_high_grade": (d, lambda q: contrast(q, xc)),
    }
    for k, (dd, f) in stats_.items():
        o = {"other_14": jk(dd[other(dd)], f), "exposed_6": jk(dd[expo(dd)], f),
             "other_minus_exposed": jk(dd, lambda q, f=f: f(q[other(q)]) - f(q[expo(q)])),
             "all_20": jk(dd, f), "n_yc": [int(((dd.yc == 1) & other(dd)).sum()), int(((dd.yc == 1) & expo(dd)).sum())]}
        out[k] = o
    pub_all = json.loads((OUT / "confidence_sets_and_margins_2026_11_30.json").read_text())["R3_outside_war_sites"]
    pub = pub_all["no_war_14"]
    pub237 = json.loads((OUT / "protection_outside_gate_2026_11_24.json").read_text())["C_low_predicted_g12"]
    gate = {"neet_other": [out["slope_neet"]["other_14"]["est"], pub["slope_neet"]["est"]],
            "work_other": [out["slope_work12"]["other_14"]["est"], pub["slope_work12"]["est"]],
            "neet_predicted_leavers_20": [out["slope_neet_predicted_leavers"]["all_20"]["est"], pub237["neet"]["est"]],
            "work_predicted_leavers_20": [out["slope_work12_predicted_leavers"]["all_20"]["est"], pub237["work12"]["est"]]}
    for k, (a, b) in gate.items():
        assert abs(a - b) < 1e-6, (k, a, b)
    out["gates_pass"] = gate
    # mean divergences on the margins (for the benchmark)
    out["mean_divergence"] = {}
    for lab, dd in (("all_20", d), ("other_14", d[other(d)]), ("exposed_6", d[expo(d)])):
        out["mean_divergence"][lab] = {"neet": mean_div(dd, sp, "neet"), "work12": mean_div(dd, sp, "work12"),
                                       "work12_not_enrolled": mean_div(dd[dd.enrolled == 0], sp, "work12"),
                                       "neet_predicted_leavers": mean_div(dd[dd.low_p == 1], sp, "neet"),
                                       "work12_predicted_leavers": mean_div(dd[dd.low_p == 1], sp, "work12")}
    # sample sizes behind the site subsets of script 244 R3 (older, younger cohort; NEET sample)
    dq = d[d.neet.notna()]
    out["n_neet_by_site_set"] = {lab: [int(((dq.yc == 0) & dq.site.isin(k)).sum()), int(((dq.yc == 1) & dq.site.isin(k)).sum())]
                                 for lab, k in (("all_20", set(range(1, 21))), ("no_war_14", set(range(1, 21)) - EXPOSED),
                                                ("no_tigray_16", set(range(1, 21)) - c244.TIGRAY))}
    for lab, (_, nyc) in out["n_neet_by_site_set"].items():
        assert nyc == pub_all[lab]["Delta_neet"]["n_yc"], (lab, nyc)
    return out


# ----------------------------------------------------------------------------- M
def part_m(d, xc, sp):
    out = {"a_rank_correlations": {}, "b_equated_means": {}}
    for country in ("Ethiopia", "India", "Peru"):
        oc_r, yc_r, means = math_rounds(country)
        full = gb.build(country)
        o = oc_r.loc[oc_r.index.isin(full[full.yc == 0].childid)]
        y = yc_r.loc[yc_r.index.isin(full[full.yc == 1].childid)]
        sp_ = lambda a, b: float(stats.spearmanr(a, b, nan_policy="omit").correlation)
        out["a_rank_correlations"][country] = {
            "OC_12_15": sp_(o.m12, o.m15), "OC_15_19": sp_(o.m15, o.m19), "OC_12_19": sp_(o.m12, o.m19),
            "YC_12_15": sp_(y.m12, y.m15), "n_OC_12_15": int(o[["m12", "m15"]].dropna().shape[0]), "n_YC_12_15": int(y[["m12", "m15"]].dropna().shape[0])}
        out["b_equated_means"][country] = means
    # (c) interpolated older-cohort score
    z = d.copy()
    z["hm"] = np.where(z.yc == 0, (z.mi_pct >= 0.5).astype(int), z.hm)
    z = z[(z.yc == 1) | z.mi_pct.notna()]
    out["c_contrast_oc_interpolated"] = jk(z, lambda q: contrast(q, xc))
    # (d) age-12 halves
    z = d[d.m12_pct.notna()].copy()
    z["h12"] = (z.m12_pct >= 0.5).astype(int)
    out["d_contrast_age12_halves"] = jk(z, lambda q: contrast(q, xc, ind="h12"))
    out["d_contrast_age15_same_sample"] = jk(z, lambda q: contrast(q, xc))
    out["d_n"] = [int((z.yc == 0).sum()), int((z.yc == 1).sum())]
    # (e) errors in variables
    E = {}
    for lab, mk in (("high_grade_half", lambda q: q.hg == 1), ("full_sample", lambda q: q.hg.notna())):
        zz = d[mk(d) & d.m12_pct.notna()].copy()
        def f(q, which):
            o_ = iv_coef(q[q.yc == 0], xc, "neet", "math_pct", "m12_pct")
            y_ = iv_coef(q[q.yc == 1], xc, "neet", "math_pct", "m12_pct")
            return {"ols_oc": o_[0], "iv_oc": o_[1], "ols_yc": y_[0], "iv_yc": y_[1],
                    "ols_change": y_[0] - o_[0], "iv_change": y_[1] - o_[1]}[which]
        E[lab] = {w: jk(zz, lambda q, w=w: f(q, w)) for w in ("ols_oc", "iv_oc", "ols_yc", "iv_yc", "ols_change", "iv_change")}
        E[lab]["first_stage_partial_corr"] = {c: float(np.corrcoef(zz[zz.yc == k].math_pct, zz[zz.yc == k].m12_pct)[0, 1]) for c, k in (("OC", 0), ("YC", 1))}
        E[lab]["n"] = [int((zz.yc == 0).sum()), int((zz.yc == 1).sum())]
    E["units"] = "pp of NEET per unit of maths rank (0-1)"
    out["e_errors_in_variables"] = E
    f239 = json.loads((OUT / "numeracy_falsification_2026_11_24.json").read_text())
    out["f_ethiopia_minus_india_contrast"] = c244.diff_indep(f239["Ethiopia_neet"], f239["F1_comparison_countries"]["India"])
    return out


# ----------------------------------------------------------------------------- S
def part_s(d, xc, sp):
    out = {}
    W = lambda q: q[q.female == 1]
    M = lambda q: q[q.female == 0]
    for k, f in (("slope_neet", lambda q: slope(q, sp, "neet")), ("slope_work12", lambda q: slope(q, sp, "work12")),
                 ("maths_contrast_high_grade", lambda q: contrast(q, xc))):
        out[k] = {"men": jk(M(d), f), "women": jk(W(d), f), "women_minus_men": jk(d, lambda q, f=f: f(W(q)) - f(M(q)))}
    out["mean_divergence"] = {s: {"neet": mean_div(g, sp, "neet"), "work12": mean_div(g, sp, "work12")} for s, g in (("men", M(d)), ("women", W(d)))}
    out["n_yc"] = {"men": int((M(d).yc == 1).sum()), "women": int((W(d).yc == 1).sum())}
    return out


def part_s2(d, xc, sp):
    out = {}
    for s, k in (("men", 0), ("women", 1)):
        g = d[d.female == k]
        out[s] = {"slope_work12_not_enrolled": jk(g[g.enrolled == 0], lambda q: slope(q, sp, "work12")),
                  "slope_neet_predicted_leavers": jk(g[g.low_p == 1], lambda q: slope(q, sp, "neet")),
                  "slope_work12_predicted_leavers": jk(g[g.low_p == 1], lambda q: slope(q, sp, "work12")),
                  "maths_contrast_other_14": jk(g[g.exposed == 0], lambda q: contrast(q, xc)),
                  "share_enrolled_at_22_yc_pct": float(100 * g[g.yc == 1].enrolled.mean())}
    wait = (d.reach_g12 == 1) & (d.ever_tert == 0)
    out["waiting_share_yc_by_grade_half_pct"] = {("high" if h else "low"): float(100 * wait[(d.yc == 1) & (d.hg == h)].mean()) for h in (0, 1)}
    out["waiting_share_yc_high_grade_by_maths_half_pct"] = {("high" if m else "low"): float(100 * wait[(d.yc == 1) & (d.hg == 1) & (d.hm == m)].mean()) for m in (0, 1)}
    return out


# ----------------------------------------------------------------------------- J
def panels(country):
    cfg = v191.CFG[country]
    con = pd.read_stata(gb.CON / cfg["con"], convert_categoricals=False)
    s1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
    full = gb.build(country)
    pre = full[full.yc == 0][["childid", "math_pct", "grade15"]]
    r4, r5 = v191.neet_round(cfg, 4), v191.neet_round(cfg, 5)
    a = r4[["childid", "work12", "female"]].merge(r5[["childid", "work12"]], on="childid", suffixes=("19", "22")).dropna()
    a = a.merge(s1, on="childid").merge(pre, on="childid", how="left")
    a = a[a.work1219 == 1].copy(); a["lost"] = (a.work1222 == 0).astype(float)
    p = c244.panel_22_29(country)
    b = p[p.work22 == 1].drop(columns=["grade15"]).merge(pre, on="childid", how="left")
    b["lost"] = (b.work29 == 0).astype(float)
    return a, b


def part_j():
    out = {}
    fe = lambda z, x: 100 * c244.fe_slope(z.dropna(subset=[x]), "lost", x)
    for country in ("Ethiopia", "India", "Peru"):
        a, b = panels(country)
        o = {"n_19_22": int(len(a)), "n_22_29": int(len(b)),
             "job_loss_pct": {"19_22": float(100 * a.lost.mean()), "22_29": float(100 * b.lost.mean())}}
        xs = ("math_pct", "grade15") if b.grade15.notna().sum() > 50 else ("math_pct",)
        for x in xs:
            def change(sites_drop, x=x):
                aa = a if sites_drop is None else a[a.site != sites_drop]
                bb = b if sites_drop is None else b[b.site != sites_drop]
                return fe(bb, x) - fe(aa, x)
            sites = sorted(set(a.site) | set(b.site))
            est, se, _, G = c244.jk_reps(sites, change)
            o[x] = {"19_22": c244.jk_df(a, lambda z, x=x: fe(z, x)), "22_29": c244.jk_df(b, lambda z, x=x: fe(z, x)),
                    "change_22_29_minus_19_22": c244.summ(est, se, G)}
        out[country] = o
    pub = json.loads((OUT / "prices_reweighting_and_capability_2026_11_30.json").read_text())["K_broader_capability"]["c_incumbent_job_loss_by_maths"]["Ethiopia"]["est"]
    out["gate_22_29_maths_reproduces_245"] = {"computed": out["Ethiopia"]["math_pct"]["22_29"]["est"], "published": pub}
    assert abs(out["Ethiopia"]["math_pct"]["22_29"]["est"] - pub) < 1e-6, out["gate_22_29_maths_reproduces_245"]
    for c in ("India", "Peru"):
        for x in ("math_pct", "grade15"):
            if x in out[c]:
                out[f"Ethiopia_minus_{c}_{x}"] = {k: c244.diff_indep(out["Ethiopia"][x][k], out[c][x][k]) for k in ("19_22", "22_29", "change_22_29_minus_19_22")}
    out["units"] = "pp of job loss per unit of maths rank (0-1) or per grade at 15; men and women pooled"
    return out


# ----------------------------------------------------------------------------- B
def part_b(W):
    hic = json.loads((OUT / "crosscountry_education_insurance_2026_11_20.json").read_text())["pp_high"]["slopes"]
    r = {"HMS2012_employment_2007_09": HMS_COLLEGE / HMS_LTHS, "HIC_youth_unemployment_panel": hic["advanced"]["b"] / hic["basic"]["b"]}
    out = {"ratios": r, "gap_years": GAP_YEARS, "protection_per_grade_share_of_divergence": {k: (1 - v) / GAP_YEARS for k, v in r.items()}}
    margins = {"neet_all_20": ("slope_neet", "all_20", "neet"), "work12_all_20": ("slope_work12", "all_20", "work12"),
               "neet_other_14": ("slope_neet", "other_14", "neet"), "work12_other_14": ("slope_work12", "other_14", "work12"),
               "work12_not_enrolled_all_20": ("slope_work12_not_enrolled", "all_20", "work12_not_enrolled"),
               "neet_predicted_leavers_all_20": ("slope_neet_predicted_leavers", "all_20", "neet_predicted_leavers"),
               "work12_predicted_leavers_all_20": ("slope_work12_predicted_leavers", "all_20", "work12_predicted_leavers")}
    for lab, (sk, samp, mk) in margins.items():
        s = W[sk][samp]; D = W["mean_divergence"][samp][mk]
        o = {"slope": s["est"], "ci": s["ci"], "mean_divergence": D}
        for k, v in r.items():
            bench = -(1 - v) / GAP_YEARS * D
            t = (s["est"] - bench) / s["se"]
            edge = s["ci"][0] if bench < 0 else s["ci"][1]
            o[k] = {"benchmark_slope": bench, "t": t, "p_two_sided": float(2 * stats.t.sf(abs(t), s["G"] - 1)),
                    "interval_excludes_benchmark": bool(not (s["ci"][0] <= bench <= s["ci"][1])),
                    "largest_multiple_allowed": float(max(edge / bench, 0.0))}
        out[lab] = o
    return out


# ----------------------------------------------------------------------------- F
def part_f(d, sp):
    z = d.dropna(subset=["grade22"]).copy()
    out = {"divergence_grade22_years": jk(z, lambda q: mean_div(q, sp, "grade22") / 100),
           "slope_of_grade22_divergence_per_grade15": jk(z, lambda q: slope(q, sp, "grade22") / 100)}
    for lab, c in (("OC", 0), ("YC", 1)):
        out[f"raw_slope_grade22_on_grade15_{lab}"] = jk(z[z.yc == c], lambda q: c244.fe_slope(q, "grade22", "grade15"))
    out["n"] = [int((z.yc == 0).sum()), int((z.yc == 1).sum())]
    return out


def main():
    warnings.filterwarnings("ignore")
    d, xc, sp = build()
    gate = slope(d, sp, "neet")
    assert abs(gate - 0.7424053256431732) < 1e-6, gate
    res = {"prespecified_in_docstring": True, "post_hoc": True, "gate_neet_slope_reproduces_234": gate}
    res["W_war_exposure"] = W = part_w(d, xc, sp)
    res["M_measurement_of_maths"] = part_m(d, xc, sp)
    res["S_by_sex"] = part_s(d, xc, sp)
    res["S2_by_sex_followup_post_results"] = part_s2(d, xc, sp)
    res["J_placebo_span"] = part_j()
    res["B_benchmark"] = part_b(W)
    res["F_first_stage"] = part_f(d, sp)
    (OUT / "incidence_robustness_and_benchmark_2026_12_07.json").write_text(json.dumps(res, indent=1, default=float))

    f = lambda r: f"{r['est']:+.2f} [{r['ci'][0]:+.2f}, {r['ci'][1]:+.2f}]" + (f" p={r['p']:.3f}" if r.get("p") is not None else "")
    print("W")
    for k, v in W.items():
        if k in ("gates_pass", "mean_divergence", "n_neet_by_site_set"):
            continue
        print(f"  {k:32s} other {f(v['other_14'])} | exposed {f(v['exposed_6'])} | diff {f(v['other_minus_exposed'])}")
    print("  mean divergence", {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in W["mean_divergence"].items()})
    print("  N (OC, YC) by site set", W["n_neet_by_site_set"])
    M = res["M_measurement_of_maths"]
    print("M a", json.dumps(M["a_rank_correlations"], default=float))
    print("M b", M["b_equated_means"])
    print("M c interp", f(M["c_contrast_oc_interpolated"]), "| d age12", f(M["d_contrast_age12_halves"]), "| d age15 same", f(M["d_contrast_age15_same_sample"]), M["d_n"])
    for lab in ("high_grade_half", "full_sample"):
        e = M["e_errors_in_variables"][lab]
        print(f"M e {lab}", {k: f(v) for k, v in e.items() if isinstance(v, dict) and "est" in v}, e["first_stage_partial_corr"], e["n"])
    S = res["S_by_sex"]
    for k in ("slope_neet", "slope_work12", "maths_contrast_high_grade"):
        print(f"S {k:28s} men {f(S[k]['men'])} | women {f(S[k]['women'])} | W-M {f(S[k]['women_minus_men'])}")
    print("S mean div", S["mean_divergence"], S["n_yc"])
    S2 = res["S2_by_sex_followup_post_results"]
    for s in ("men", "women"):
        print(f"S2 {s}", {k: (f(v) if isinstance(v, dict) else round(v, 1)) for k, v in S2[s].items()})
    print("S2 waiting", S2["waiting_share_yc_by_grade_half_pct"], S2["waiting_share_yc_high_grade_by_maths_half_pct"])
    J = res["J_placebo_span"]
    for c in ("Ethiopia", "India", "Peru"):
        for x in ("math_pct", "grade15"):
            if x in J[c]:
                print(f"J {c:8s} {x:8s} 19-22 {f(J[c][x]['19_22'])} | 22-29 {f(J[c][x]['22_29'])} | change {f(J[c][x]['change_22_29_minus_19_22'])}")
        print("   n", J[c]["n_19_22"], J[c]["n_22_29"], J[c]["job_loss_pct"])
    for k, v in J.items():
        if k.startswith("Ethiopia_minus"):
            print(f"J {k}", {kk: f(vv) for kk, vv in v.items()})
    B = res["B_benchmark"]
    print("B ratios", B["ratios"], B["protection_per_grade_share_of_divergence"])
    for k, v in B.items():
        if isinstance(v, dict) and "slope" in v:
            print(f"B {k:32s} slope {v['slope']:+.2f} [{v['ci'][0]:+.2f}, {v['ci'][1]:+.2f}] D {v['mean_divergence']:+.2f} | "
                  + " | ".join(f"{kk[:4]} bench {v[kk]['benchmark_slope']:+.2f} p {v[kk]['p_two_sided']:.3f} excl {v[kk]['interval_excludes_benchmark']} mult {v[kk]['largest_multiple_allowed']:.1f}" for kk in B["ratios"]))
    F = res["F_first_stage"]
    print("F", {k: (f(v) if isinstance(v, dict) else v) for k, v in F.items()})


if __name__ == "__main__":
    main()
