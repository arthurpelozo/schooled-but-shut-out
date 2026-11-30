"""Third pre-submission review: the period bounds with sampling error, insurance on the labour-market margin, the results
outside the war-exposed sites, and the war-site arithmetic (ANALYSIS_LOG #91; written 30 Nov 2026 BEFORE any estimate below
was computed). All post hoc relative to the original design. Main specification of script 180 (OC linear probability
model with baseline-site fixed effects), Ethiopia unless stated; site jackknife, t(G-1).

Convention change, decided before running: the upper bound on the men's age effect from 22 to 29, A_U, was the Young Lives
men's change in NEET between 19 and 22 (+0.2 points over three years of age) applied unscaled to a seven-year span, while
Section 7 scales the national synthetic-cohort profile linearly (7/5). Here A_U is scaled the same way: 0.2 x 7/3 = 0.47.
This widens the identified set (more conservative for the period claim); the lower bound A_L = -5.4 (India's 22 -> 29
change, already seven years) is unchanged.

R1. Men's age-period-cohort bounds with sampling error (review: required analysis 1).
  (a) Joint site jackknife of Delta_men (Table 3 model fitted on men) and D_OC_men (older-cohort men's NEET change 22 -> 29,
      in-person cross-sections as in script 197): theta = Delta - D_OC, with the same site dropped from both. Identified sets
      C in [theta + A_L, theta + A_U] and P in [D_OC - A_U, D_OC - A_L]; 95 percent confidence sets for each set by the
      Imbens-Manski (2004) method with t(19) quantiles; the breakdown value A* = D_OC - Delta with its interval.
      Reading: if the confidence set for C lies below zero, the younger cohort's men did better than predicted at 95 percent
      confidence; if it reaches above zero, the paper can claim only that the bounds are negative at the point estimates
      and must say that sampling error does not exclude a positive cohort component. The period claim needs only that the
      confidence set for P stays above zero.
  (b) The national age effect for men with the older cohort's schooling: DHS synthetic cohorts 2011 -> 2016 (NEET at 21-23
      to non-work at 26-28, scaled to seven years, as in script 238) for men with 9 or more and 12 or more years of
      schooling, for the poorest two-fifths, and an average of the schooling-band profiles weighted by the older cohort's
      men's schooling at 22. Caveat stated before running: schooling is still rising at 21-23, so conditioning on attainment
      mixes the age effect with selection into completion. Reading: if each stays below the breakdown value (1.8), the
      period attribution does not depend on the national profile describing a less schooled population.
  (c) The 22 -> 29 transition by enrolment at 22: older-cohort men's NEET at 29 minus NEET at 22 (panel: the same men,
      interviewed in person at both ages), separately for men enrolled and not enrolled at 22, in Ethiopia, India and Peru.
      India and Peru show what this transition does to NEET without the shocks. Reading: if Ethiopia's enrolled-at-22 men
      rise far more than India's and Peru's, the transition out of school does not by itself explain the rise.

R2. Insurance on the labour-market margin (review: required analysis 2).
  (a) Incumbents: among older-cohort members working at 22, the share not working at 29 regressed on schooling (grade
      completed at 15 where the older cohort has it, Ethiopia and India; years completed at 22 in all three countries), with
      site fixed effects, men and women pooled and men only; Ethiopia minus India and minus Peru. Also job loss for those
      who reached the end of grade 12 by 22 against those who did not. Reading: a negative slope in Ethiopia beyond the
      comparison countries' means schooling protected incumbents during the shock; a flat slope means it did not.
  (b) The not-enrolled: the slope of the 12-month work divergence in grade at 15 among young people not enrolled at 22
      (older cohort's model refitted on the not-enrolled), with what it rules out across the younger cohort's
      interquartile range (5 to 8), next to the mean work divergence among the not-enrolled.
  (c) A table of margins: for NEET, 12-month work, NEET and work among the not-enrolled, and incumbents' job loss, the
      slope, its interval, the largest protection over the interquartile range that the interval allows, and the mean
      divergence on that margin. Reading: the title's claim is supported on a margin only where the largest protection
      the data allow is well below the mean divergence on that margin.

R3. The results outside the war-exposed sites (14 sites) and without Tigray (16 sites) (review: required analysis 3).
  Re-estimated on each subset, with the older cohort's model refitted on it: the NEET and work divergences; the men's
  bounds (Delta_men, D_OC_men, identified sets and confidence sets as in R1a); older-cohort men's job loss 22 -> 29
  against India and Peru; employees' log real pay (raw gap and with preparation held fixed, as script 240 W1); the
  slopes of the NEET and work divergences in grade at 15; the maths contrast within the more schooled half (script 239);
  the Shapley decomposition of the gate (script 192 C-10, 499 site-bootstrap draws); the waiting group's share.
  Reading: if the results keep sign and rough size, they do not depend on the siege; if they shrink to zero, the paper's
  claims hold only with the war sites included and must be restated as such.

R4. War-site arithmetic (review: Agents 2 and 4). The paper reports 15.7 (six exposed sites) and 5.9 (other 14) from
  models refitted within each group, and a pre-specified contrast of 7.4 that weights each site equally. Here, from the
  headline model fitted on all 20 sites: the younger cohort's mean residual in the exposed sites, in the other sites and
  in Tigray, which average (person-weighted) to the headline 7.9 by construction (older-cohort residuals have zero mean
  within every site because of the site fixed effects); the person-weighted contrast, its jackknife interval and a
  randomisation p-value permuting the exposure label over sites (9,999 draws); and Tigray's share of the headline.
  Reading: none; this reconciles numbers.
Licensed microdata: aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import warnings

import numpy as np
import pandas as pd
from scipy import stats, optimize

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
SEED = 20261130
EXPOSED = {5, 7, 17, 18, 19, 20}
TIGRAY = {17, 18, 19, 20}
A_L = -5.4
A_U_RAW = 0.2
A_U = 0.2 * 7 / 3


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
cw = load("cw", "198_causal_why.py")
ed = load("ed", "203_education_storyline.py")
s170 = load("s170", "170_gateA_official_outcomes.py")
v191 = load("v191", "191_E4_age_profile_validation.py")
e4 = load("e4", "197_E4_bounds.py")
r234 = load("r234", "234_referee_checks.py")
r239 = load("r239", "239_numeracy_falsification.py")
g192 = load("g192", "192_gateC_completion.py")
m243 = load("m243", "243_second_review_checks.py")
m224 = load("m224", "224_dhs_national_validation.py")


# ----------------------------------------------------------------------------- helpers
def jk_reps(sites, f):
    est = f(None)
    th = np.array([f(s) for s in sites]); G = len(sites)
    se = float(np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2)))
    return float(est), se, th, G


def summ(est, se, G):
    q = stats.t.ppf(0.975, G - 1)
    return {"est": float(est), "se": float(se), "ci": [float(est - q * se), float(est + q * se)],
            "p": float(2 * stats.t.sf(abs(est / se), G - 1)) if se > 0 else None, "G": int(G)}


def im_crit(width, se, df):
    """Imbens-Manski critical value: Tcdf(c + width/se) - Tcdf(-c) = 0.95."""
    if se <= 0:
        return stats.t.ppf(0.975, df)
    f = lambda c: stats.t.cdf(c + width / se, df) - stats.t.cdf(-c, df) - 0.95
    return float(optimize.brentq(f, 0.0, 10.0))


def apc_block(men_d, sp_m, OC22, OC29, sites, a_u=A_U):
    """Joint jackknife of Delta_men and D_OC_men over `sites`; identified and confidence sets."""
    def delta(s):
        z = men_d if s is None else men_d[men_d.site != s]
        return 100 * gb.estimate(z, sp_m, "neet", which=("ob",))["ob"]
    def doc(s):
        a = OC22 if s is None else OC22[OC22.site != s]
        b = OC29 if s is None else OC29[OC29.site != s]
        return 100 * (b.neet.mean() - a.neet.mean())
    D, seD, thD, G = jk_reps(sites, delta)
    O, seO, thO, _ = jk_reps(sites, doc)
    th = thD - thO
    theta = D - O
    seT = float(np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2)))
    df = G - 1
    w = a_u - A_L
    cC = im_crit(w, seT, df); cP = im_crit(w, seO, df)
    q = stats.t.ppf(0.975, df)
    return {"Delta_men": summ(D, seD, G), "D_OC_men": summ(O, seO, G), "corr_jk_reps": float(np.corrcoef(thD, thO)[0, 1]),
            "theta_Delta_minus_DOC": summ(theta, seT, G),
            "A_bounds_used": [A_L, a_u],
            "C_identified_set": [theta + A_L, theta + a_u], "C_confidence_set_IM95": [theta + A_L - cC * seT, theta + a_u + cC * seT],
            "P_identified_set": [O - a_u, O - A_L], "P_confidence_set_IM95": [O - a_u - cP * seO, O - A_L + cP * seO],
            "breakdown_A_star": {"est": -theta, "ci": [-theta - q * seT, -theta + q * seT]},
            "C_confidence_excludes_positive": bool(theta + a_u + cC * seT < 0),
            "P_confidence_excludes_zero": bool(O - a_u - cP * seO > 0), "IM_crit": {"C": cC, "P": cP}}


def panel_22_29(country):
    """Older cohort observed in person at 22 and 29: enrolment, work and NEET at both ages (script 240 J construction)."""
    cfg = v191.CFG[country]
    con = pd.read_stata(gb.CON / cfg["con"], convert_categoricals=False)
    oc = gb.build(country)
    oc = oc[(oc.yc == 0) & (oc.observed22 == 1)][["childid", "enrolled", "work12", "neet", "female", "site", "grade15", "urban15"]]
    oc = oc.rename(columns={"enrolled": "enr22", "work12": "work22", "neet": "neet22"})
    g5 = con[(con.yc == 0) & (con["round"] == 5)][["childid", "hghschoolgrade"]]
    oc = oc.merge(g5.assign(grade22=gb.years(g5.hghschoolgrade))[["childid", "grade22"]], on="childid", how="left")
    g7 = gb.COUNTRY[country]
    o = pd.read_stata(g7["r7"].parent / g7["r7"].name.replace("ycch", "occh"), convert_categoricals=False)
    w29 = pd.DataFrame({"childid": o.childid, "work29": (o[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float)})
    wk = [c for c in ("lstwkfrmr7", "lstwknhsr7", "lstwkbsnr7") if c in o]
    if wk:
        lw = (o[wk] == 1).any(axis=1) | ((o["curjbr7"] == 1) if "curjbr7" in o else False)
        w29["work_lw29"] = lw.astype(float)
    if g7["fulltime"]:
        w29["enr29"] = (o[g7["fulltime"][1]] == 1).astype(float).where(o[g7["fulltime"][1]].isin([0, 1, 2, 3]))
    c29 = con[(con.yc == 0) & (con["round"] == 7) & (con.inround == 1)][["childid", "enrol"] + (["in_phone_r7"] if "in_phone_r7" in con else [])].merge(w29, on="childid")
    if "in_phone_r7" in c29:
        c29 = c29[c29.in_phone_r7 != 1]
    if "enr29" not in c29:
        c29["enr29"] = (c29.enrol == 1).astype(float).where(c29.enrol.notna() & (c29.enrol < 77))
    c29["neet29"] = ((c29.work29 == 0) & (c29.enr29 == 0)).astype(float).where(c29.work29.notna() & c29.enr29.notna())
    keep = ["childid", "neet29", "work29", "enr29"] + (["work_lw29"] if "work_lw29" in c29 else [])
    b = oc.merge(c29[keep], on="childid").dropna(subset=["neet29", "enr22"])
    if country == "Ethiopia":   # last-week work at 22 (separate items)
        lw22 = s170.r5_oc()[["childid", "work_lastweek"]].rename(columns={"work_lastweek": "work_lw22"})
        b = b.merge(lw22, on="childid", how="left")
    return b


def jk_df(d, f):
    sites = sorted(d.site.unique())
    est, se, _, G = jk_reps(sites, lambda s: f(d if s is None else d[d.site != s]))
    return summ(est, se, G)


def fe_slope(z, y, x):
    yy = z[y] - z.groupby("site")[y].transform("mean"); xx = z[x] - z.groupby("site")[x].transform("mean")
    return float((xx * yy).sum() / (xx * xx).sum())


def diff_indep(a, b):
    e = a["est"] - b["est"]; se = float(np.hypot(a["se"], b["se"]))
    return {"est": e, "se": se, "ci": [e - 1.96 * se, e + 1.96 * se], "p": float(2 * stats.norm.sf(abs(e / se))) if se > 0 else None}


# ----------------------------------------------------------------------------- R1
def r1(d_all, sp):
    spm = gb.Spec("main", [c for c in sp.xcols if c != "female"])
    men = d_all[d_all.female == 0]
    pub = json.loads((OUT / "E4_bounds_2026_11_20.json").read_text())
    cells = e4.cells()
    OC22 = cells["OC22"][cells["OC22"].female == 0]; OC29 = cells["OC29"][cells["OC29"].female == 0]
    sites = sorted(set(men.site) & set(OC22.site) & set(OC29.site))
    assert len(sites) == 20
    res = {}
    res["main_scaled_AU"] = apc_block(men, spm, OC22, OC29, sites, A_U)
    res["unscaled_AU_0p2"] = apc_block(men, spm, OC22, OC29, sites, A_U_RAW)
    g = res["main_scaled_AU"]
    res["gate"] = {"Delta_men": [g["Delta_men"]["est"], pub["men_conditional"]["E1_pp"]], "D_OC_men": [g["D_OC_men"]["est"], pub["observed_pp"]["DOC_men"][0]],
                   "pass": bool(abs(g["Delta_men"]["est"] - pub["men_conditional"]["E1_pp"]) < 1e-6 and abs(g["D_OC_men"]["est"] - pub["observed_pp"]["DOC_men"][0]) < 1e-6)}
    assert res["gate"]["pass"], res["gate"]
    # women: P_f = P_m assumption, C_f = Delta_f - P (identified), with the men's P confidence set
    # (b) national age profiles for schooled men
    D = m243.dhs()
    def cellx(dd, ages, y, extra):
        m = ((dd.female == 0) & dd.age.between(*ages) & extra(dd)).to_numpy()
        if m.sum() < 30:
            return None
        est, cov = m224.svy(dd, y, [m])
        return float(100 * est[0]), float(100 * np.sqrt(cov[0, 0])), int(m.sum())
    subs = {"all_men": lambda z: z.index == z.index, "years_9plus": lambda z: z.educ_years >= 9, "years_12plus": lambda z: z.educ_years >= 12,
            "poorest_two_fifths": lambda z: z.wq <= 2, "years_9plus_poorest_two_fifths": lambda z: (z.educ_years >= 9) & (z.wq <= 2)}
    B = {}
    for lab, f in subs.items():
        a = cellx(D["ET2011"], (21, 23), "neet", f); b = cellx(D["ET2016"], (26, 28), "nonwork", f)
        if a is None or b is None:
            B[lab] = {"too_small": [a[2] if a else None, b[2] if b else None]}; continue
        e = (b[0] - a[0]) * 7 / 5; se = float(np.hypot(b[1], a[1]) * 7 / 5)
        B[lab] = {"A_7yr": e, "se": se, "ci": [e - 1.96 * se, e + 1.96 * se], "n": [a[2], b[2]], "levels": [a[0], b[0]]}
    # band profiles weighted by the older cohort's men's schooling at 22
    dd, _ = ed.build()
    ocm = dd[(dd.yc == 0) & (dd.female == 0)].grade22.dropna()
    bands = ["0-4", "5-8", "9-11", "12+"]
    share = pd.cut(ocm, [-1, 4, 8, 11, 99], labels=bands).value_counts(normalize=True).reindex(bands).to_numpy()
    ests, covs = [], []
    for k, ages, y in (("ET2011", (21, 23), "neet"), ("ET2016", (26, 28), "nonwork")):
        z = D[k]
        masks = [((z.female == 0) & z.age.between(*ages) & (z.band == b)).to_numpy() for b in bands]
        e, c = m224.svy(z, y, masks); ests.append(100 * e); covs.append(1e4 * c)
    Ab = (ests[1] - ests[0]) * 7 / 5; covA = (covs[0] + covs[1]) * (7 / 5) ** 2
    wA = float(share @ Ab); seW = float(np.sqrt(share @ covA @ share))
    B["oc_schooling_weighted"] = {"A_7yr": wA, "se": seW, "ci": [wA - 1.96 * seW, wA + 1.96 * seW], "oc_men_band_shares_at_22": dict(zip(bands, share.tolist())),
                                  "A_by_band_7yr": dict(zip(bands, Ab.tolist())), "se_by_band": dict(zip(bands, np.sqrt(np.diag(covA)).tolist()))}
    B["breakdown_value"] = -g["theta_Delta_minus_DOC"]["est"]
    res["b_national_age_profiles_men"] = B
    # (c) transition by enrolment at 22
    C = {}
    for country in ("Ethiopia", "India", "Peru"):
        p = panel_22_29(country)
        pm = p[p.female == 0]
        for lab, mk in (("enrolled_at_22", pm.enr22 == 1), ("not_enrolled_at_22", pm.enr22 == 0), ("all", pm.enr22.notna())):
            q = pm[mk]
            r = jk_df(q, lambda z: 100 * (z.neet29.mean() - z.neet22.mean()))
            C[f"{country}_{lab}"] = {**r, "n": int(len(q)), "neet22": float(100 * q.neet22.mean()), "neet29": float(100 * q.neet29.mean()),
                                     "share_of_men": float(len(q) / len(pm)) if lab != "all" else 1.0}
    for lab in ("enrolled_at_22", "not_enrolled_at_22", "all"):
        for c in ("India", "Peru"):
            C[f"Ethiopia_minus_{c}_{lab}"] = diff_indep(C[f"Ethiopia_{lab}"], C[f"{c}_{lab}"])
    res["c_transition_by_enrolment_men"] = C
    return res


# ----------------------------------------------------------------------------- R2
def r2(d, sp):
    out = {}
    # (a) incumbents
    A = {}
    for country in ("Ethiopia", "India", "Peru"):
        p = panel_22_29(country)
        p["lost"] = (p.work29 == 0).astype(float)
        w = p[p.work22 == 1].copy()
        for sex, mk in (("all", w.female.notna()), ("men", w.female == 0)):
            q = w[mk]
            row = {"job_loss_pct": jk_df(q, lambda z: 100 * z.lost.mean()), "n": int(len(q))}
            for x in ("grade15", "grade22"):
                qq = q.dropna(subset=[x])
                if qq[x].notna().sum() < 50 or qq[x].std() == 0:
                    row[f"slope_{x}"] = None; continue
                row[f"slope_{x}"] = jk_df(qq, lambda z, x=x: 100 * fe_slope(z, "lost", x))
            qq = q.dropna(subset=["grade22"])
            # Peru's schooling codes have no grade 12 (secondary ends at year 11): the contrast is not computable there
            ok12 = (qq.grade22 >= 12).sum() > 0 and (qq.grade22 < 12).sum() > 0
            row["g12_minus_not"] = jk_df(qq, lambda z: 100 * (z[z.grade22 >= 12].lost.mean() - z[z.grade22 < 12].lost.mean())) if ok12 else None
            row["share_g12_at_22"] = float((qq.grade22 >= 12).mean())
            A[f"{country}_{sex}"] = row
    for sex in ("all", "men"):
        for c in ("India", "Peru"):
            for k in ("slope_grade15", "slope_grade22", "g12_minus_not", "job_loss_pct"):
                a, b = A[f"Ethiopia_{sex}"].get(k), A[f"{c}_{sex}"].get(k)
                if a and b:
                    A[f"Ethiopia_minus_{c}_{sex}_{k}"] = diff_indep(a, b)
    out["a_incumbent_job_loss"] = A
    # (b) not-enrolled work divergence slope (refit on not-enrolled OC)
    q25, q75 = np.percentile(d[d.yc == 1].grade15, [25, 75]); iqr = q75 - q25
    dn = d[d.enrolled == 0].copy()
    sl = {k: (100 * v if isinstance(v, float) else ([100 * x for x in v] if k == "ci" else v)) for k, v in r234.divergence_slope(dn, sp, "work12").items()}
    sl["p"] = sl["p"] / 100 if sl["p"] is not None else None
    se, G, _ = gb.jackknife(dn, sp, "work12", "ob")
    e = gb.estimate(dn, sp, "work12", which=("ob",))["ob"]
    out["b_not_enrolled_work"] = {"slope_pp_per_grade": sl, "mean_divergence_pp": summ(100 * e, 100 * se, G), "iqr": [float(q25), float(q75)],
                                  "largest_protection_over_iqr": sl["ci"][1] * iqr, "n": [int((dn.yc == 0).sum()), int((dn.yc == 1).sum())]}
    # (c) margins table
    M = {}
    for lab, dd_, y, sign in (("neet_all", d, "neet", -1), ("work12_all", d, "work12", +1), ("neet_not_enrolled", dn, "neet", -1), ("work12_not_enrolled", dn, "work12", +1)):
        s = {k: (100 * v if isinstance(v, float) else ([100 * x for x in v] if k == "ci" else v)) for k, v in r234.divergence_slope(dd_, sp, y).items()}
        se, G, _ = gb.jackknife(dd_, sp, y, "ob")
        e = gb.estimate(dd_, sp, y, which=("ob",))["ob"]
        most = s["ci"][0] if sign < 0 else s["ci"][1]
        M[lab] = {"slope": s["est"], "slope_ci": s["ci"], "largest_protection_over_iqr_pp": float(abs(most) * iqr) if most * sign > 0 else 0.0,
                  "point_protection_over_iqr_pp": float(sign * s["est"] * iqr), "mean_divergence_pp": float(100 * e),
                  "mean_divergence_ci": summ(100 * e, 100 * se, G)["ci"]}
    out["c_margins"] = M
    return out


# ----------------------------------------------------------------------------- R3
def r3(df_all, d_ed, xc, sp, rng):
    out = {}
    pub_pay = json.loads((OUT / "pay_and_work_measurement_2026_11_24.json").read_text())["W1_pay"]
    for lab, keep in (("all_20", set(range(1, 21))), ("no_war_14", set(range(1, 21)) - EXPOSED), ("no_tigray_16", set(range(1, 21)) - TIGRAY)):
        o = {}
        sub = df_all[df_all.site.isin(keep)]
        for y in ("neet", "work12"):
            dd = gb.prepare(sub, sp, y)
            se, G, _ = gb.jackknife(dd, sp, y, "ob")
            e = gb.estimate(dd, sp, y, which=("ob",))["ob"]
            o[f"Delta_{y}"] = {**summ(100 * e, 100 * se, G), "n_yc": int((dd.yc == 1).sum())}
        # men's bounds
        spm = gb.Spec("main", [c for c in sp.xcols if c != "female"])
        dn = gb.prepare(sub, sp, "neet"); men = dn[dn.female == 0]
        cells = e4.cells()
        OC22 = cells["OC22"][(cells["OC22"].female == 0) & cells["OC22"].site.isin(keep)]
        OC29 = cells["OC29"][(cells["OC29"].female == 0) & cells["OC29"].site.isin(keep)]
        sites = sorted(set(men.site) & set(OC22.site) & set(OC29.site))
        o["men_apc"] = apc_block(men, spm, OC22, OC29, sites, A_U)
        # job loss men 22 -> 29
        pe = panel_22_29("Ethiopia"); pe = pe[pe.site.isin(keep) & (pe.female == 0) & (pe.work22 == 1)]
        jl = jk_df(pe, lambda z: 100 * (z.work29 == 0).mean())
        o["job_loss_men_22_29"] = {**jl, "n": int(len(pe))}
        # pay (ed.build sample)
        e_ = d_ed[d_ed.site.isin(keep) & d_ed.learn.notna()].copy()
        def adj(z):
            sites_ = sorted(z.site.unique()); X = gb.design(z, xc, sites_)
            ocm = (z.yc == 0).to_numpy()
            b = np.linalg.lstsq(X[ocm], z.learn.to_numpy(float)[ocm], rcond=None)[0]
            return z.learn.to_numpy(float)[~ocm].mean() - (X @ b)[~ocm].mean()
        o["pay_log_gap"] = {"raw": jk_df(e_, lambda z: z[z.yc == 1].learn.mean() - z[z.yc == 0].learn.mean()),
                            "adjusted": jk_df(e_, adj), "n": [int((e_.yc == 0).sum()), int((e_.yc == 1).sum())]}
        if lab == "all_20":
            o["pay_gate"] = {"computed": o["pay_log_gap"]["adjusted"]["est"], "published": pub_pay["adjusted_ob"]["est"]}
            assert abs(o["pay_gate"]["computed"] - o["pay_gate"]["published"]) < 1e-9, o["pay_gate"]
        # slopes
        dsl = gb.prepare(sub, sp, "neet")
        for y in ("neet", "work12"):
            s = r234.divergence_slope(dsl, sp, y)
            o[f"slope_{y}"] = {k: (100 * v if isinstance(v, float) else ([100 * x for x in v] if k == "ci" else v)) for k, v in s.items() if k != "p"}
        dne = dsl[dsl.enrolled == 0].copy()
        s = r234.divergence_slope(dne, sp, "neet")
        o["slope_neet_not_enrolled"] = {k: (100 * v if isinstance(v, float) else ([100 * x for x in v] if k == "ci" else v)) for k, v in s.items() if k != "p"}
        # maths contrast
        z = r239.add_cells(d_ed[d_ed.site.isin(keep)].copy())
        o["maths_contrast_high_grade"] = r239.pp(cw.jk(z, lambda q: r239.contrast(q, xc, "neet")))
        o["maths_contrast_low_grade"] = r239.pp(cw.jk(z, lambda q: ed.e1_net(q, xc, "neet", lambda w: (w.hg == 0) & (w.hm == 1)) - ed.e1_net(q, xc, "neet", lambda w: (w.hg == 0) & (w.hm == 0))))
        # gate
        dd = d_ed[d_ed.site.isin(keep)].dropna(subset=["enrolled"]).copy()
        o["shapley"] = g192.shapley_decomp(dd, xc, rng, B=499)
        wg = d_ed[d_ed.site.isin(keep)]
        o["waiting_group_share_pct"] = {("YC" if c else "OC"): float(100 * (g.band22 == "G12 reached").mean()) for c, g in wg.dropna(subset=["band22"]).groupby("yc")}
        out[lab] = o
    # job-loss comparators (full samples)
    for c in ("India", "Peru"):
        p = panel_22_29(c); p = p[(p.female == 0) & (p.work22 == 1)]
        out[f"job_loss_men_22_29_{c}"] = jk_df(p, lambda z: 100 * (z.work29 == 0).mean())
    for lab in ("no_war_14", "no_tigray_16"):
        for c in ("India", "Peru"):
            out[lab][f"job_loss_minus_{c}"] = diff_indep(out[lab]["job_loss_men_22_29"], out[f"job_loss_men_22_29_{c}"])
    return out


# ----------------------------------------------------------------------------- R4
def r4(df_all, sp, rng):
    d = gb.prepare(df_all, sp, "neet")
    def resid(z):
        sites = sorted(z.site.unique()); X = gb.design(z, sp.xcols, sites)
        ocm = (z.yc == 0).to_numpy()
        b = np.linalg.lstsq(X[ocm], z.neet.to_numpy(float)[ocm], rcond=None)[0]
        return z.neet.to_numpy(float) - X @ b
    def grp_means(z, expo):
        r = resid(z); yc = (z.yc == 1).to_numpy(); ex = z.site.isin(expo).to_numpy()
        return 100 * r[yc & ex].mean(), 100 * r[yc & ~ex].mean(), 100 * r[yc].mean()
    out = {}
    for lab, expo in (("exposed_6", EXPOSED), ("tigray_4", TIGRAY)):
        a, b, t = grp_means(d, expo)
        n_ex = int(((d.yc == 1) & d.site.isin(expo)).sum()); n_all = int((d.yc == 1).sum())
        sites = sorted(d.site.unique())
        def f_ex(s): z = d if s is None else d[d.site != s]; return grp_means(z, expo)[0]
        def f_ot(s): z = d if s is None else d[d.site != s]; return grp_means(z, expo)[1]
        def f_ct(s): z = d if s is None else d[d.site != s]; g = grp_means(z, expo); return g[0] - g[1]
        ex_ = summ(*jk_reps([s for s in sites], f_ex)[:2], len(sites))
        ot_ = summ(*jk_reps(sites, f_ot)[:2], len(sites))
        ct_ = summ(*jk_reps(sites, f_ct)[:2], len(sites))
        # randomisation: permute the exposure label over sites (same number of exposed sites)
        r = resid(d); yc = (d.yc == 1).to_numpy(); st = d.site.to_numpy()
        perm = []
        for _ in range(9_999):
            pick = set(rng.choice(sites, len(expo), replace=False))
            ex = np.isin(st, list(pick))
            perm.append(100 * (r[yc & ex].mean() - r[yc & ~ex].mean()))
        out[lab] = {"exposed_mean_resid_pp": ex_, "other_mean_resid_pp": ot_, "contrast_person_weighted": ct_,
                    "contrast_ri_p": float((np.abs(perm) >= abs(a - b)).mean()), "headline_pp": t,
                    "weighted_average_check": (n_ex * a + (n_all - n_ex) * b) / n_all, "n_yc_exposed": n_ex, "n_yc_all": n_all,
                    "share_of_headline_from_group": n_ex * a / (n_all * t)}
    out["headline_check"] = out["exposed_6"]["headline_pp"]
    return out


def main():
    warnings.filterwarnings("ignore")
    rng = np.random.default_rng(SEED)
    sp = gc.main_spec("Ethiopia")
    df = gb.build("Ethiopia")
    d = gb.prepare(df, sp, "neet")
    d_ed, xc = ed.build()
    res = {"prespecified_in_docstring": True, "post_hoc": True, "A_U_scaled": A_U}
    res["R4_war_site_arithmetic"] = r4(df, sp, rng)
    print("R4 done", flush=True)
    res["R1_period_bounds"] = r1(d, sp)
    print("R1 done", flush=True)
    res["R2_insurance_margins"] = r2(d, sp)
    print("R2 done", flush=True)
    res["R3_outside_war_sites"] = r3(df, d_ed, xc, sp, rng)
    print("R3 done", flush=True)
    (OUT / "third_review_core_2026_11_30.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float)[:12000])


if __name__ == "__main__":
    main()
