"""Age profile from 22 to 29 before the shocks, the national period effect, and older-cohort attrition (ANALYSIS_LOG #84;
written 24 Nov 2026 BEFORE any of these estimates was computed). Post hoc relative to the original design: requested in
the pre-submission review (required analysis 3). In the paper's additive age-period-cohort algebra (script 197), the
cohort component of the men's divergence is C = Delta - D_OC + A, with Delta = 7.0 and D_OC = 8.8, so C > 0 only if the
age effect A (the change in men's NEET from 22 to 29 without the shocks) exceeds 1.8 points. The upper bound used so far,
+0.2, is the Young Lives men's change from 19 to 22. Here A is estimated from Ethiopian national data before the shocks.

Measures. NEET needs school attendance, which the DHS household roster records only up to age 24; at older ages the paper
uses not working in the last 12 months ('non-work'), which equals NEET when almost no one attends school. So the young
cell uses NEET at 21-23 and the older cell non-work. Design-based standard errors (script 224 svy); surveys independent.
A. Men's age effect before the shocks.
   (i) Synthetic cohort, DHS 2011 -> 2016 (5 years): non-work at 26-28 in 2016 minus NEET at 21-23 in 2011, the same
       birth cohorts. It equals A(5 years) + P(2011-16). The period change 2011-16 is estimated at fixed ages (NEET at
       21-23; non-work at 26-28) and reported; under P(2011-16) = 0, which the flat 2011-16 trend in men's NEET supports,
       the synthetic change is the age effect. Scaled by 7/5 for 22 -> 29 (linear profile).
   (ii) Cross-section, DHS 2016 and 2011: non-work at 28-30 minus NEET at 21-23 in the same survey (7 years of age,
       different cohorts): A + cohort differences. Older cohorts had less schooling; reported as a second estimate.
   Reading: if both estimates are below 1.8, the men's period attribution holds under an Ethiopian pre-shock profile;
   if either exceeds 1.8, the cohort component cannot be signed.
B. National period effect for men. Synthetic cohort 2016 -> 2024-25 (8.5 years): non-work at 29-32 in 2024-25 minus NEET
   at 21-23 in 2016 = A(8.5 years) + P. With A from A(i) scaled by 8.5/5, P_national = synthetic change - A. Compared with
   the Young Lives bound P in [8.6, 14.2]. Also the fixed-age changes 2016 -> 2024-25: men's NEET at 21-23 and non-work at
   26-28 and 28-30. Reading: a P_national well below the Young Lives interval means the Young Lives sites (poorer, more
   rural, two in Tigray) were hit harder than the country, and the bounds are local, not national.
C. Age-period interaction. The algebra assumes one period effect for ages 22 and 29. C = Delta - D_OC + A - (P22 - P29):
   if the shock raised NEET more at 22 than at 29, the reported C overstates the cohort component (conservative); if more
   at 29, the reverse. Evidence: national fixed-age changes 2016 -> 2024-25 at 21-23 (NEET) versus 28-30 (non-work), men.
D. Older-cohort men's attrition between 22 and 29 (Young Lives). Men interviewed in person at 22 with NEET observed, the
   share also observed at 29; D_OC on the balanced panel; bounds with attritors' NEET at 29 set to 0, to 1 and to their
   value at 22; D_OC for men not enrolled at 22. Site jackknife, t(19). The cohort component under each D_OC.
E. Women: the same DHS age profile for women (A i and ii), which gives a women's cohort component that does not rest on
   the assumption that women and men share the period effect: C_women = 8.8 - 31.3 + A_women.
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
DELTA = {"men": 7.019673934779835, "women": 8.7833442758693}   # script 181 B10 (pp)


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


m224 = load("m224", "224_dhs_national_validation.py")
gb = load("gb", "180_gateB_divergence.py")
e4 = load("e4", "197_E4_bounds.py")


def cell(d, sex, ages, y):
    m = ((d.female == sex) & d.age.between(*ages)).to_numpy()
    est, cov = m224.svy(d, y, [m])
    n = int((m & d[y].notna().to_numpy()).sum())
    return float(100 * est[0]), float(100 * np.sqrt(cov[0, 0])), n


def diff(b, a):
    e = b[0] - a[0]; se = float(np.hypot(b[1], a[1]))
    return {"est_pp": e, "se_pp": se, "ci_pp": [e - 1.96 * se, e + 1.96 * se], "p": float(2 * stats.norm.sf(abs(e / se))) if se > 0 else None,
            "cells": {"from": a, "to": b}}


def scale(r, f):
    return {**r, "est_pp": r["est_pp"] * f, "se_pp": r["se_pp"] * f, "ci_pp": [x * f for x in r["ci_pp"]], "scaled_by": f}


def dhs_parts():
    D = {}
    for k in ("ET2011", "ET2016", "ET2024"):
        d = m224.load(k)[0]
        d["nonwork"] = (1 - d.work12).where(d.work12.notna())
        D[k] = d
    out = {}
    for sex, lab in ((0, "men"), (1, "women")):
        Y = lambda k, ages, y: cell(D[k], sex, ages, y)
        o = {}
        syn = diff(Y("ET2016", (26, 28), "nonwork"), Y("ET2011", (21, 23), "neet"))
        o["A_i_synthetic_2011_2016_5yr"] = syn
        o["A_i_scaled_to_7yr"] = scale(syn, 7 / 5)
        o["P_2011_2016_fixed_age"] = {"neet_21_23": diff(Y("ET2016", (21, 23), "neet"), Y("ET2011", (21, 23), "neet")),
                                      "nonwork_26_28": diff(Y("ET2016", (26, 28), "nonwork"), Y("ET2011", (26, 28), "nonwork"))}
        o["A_ii_cross_section_7yr"] = {k: diff(Y(k, (28, 30), "nonwork"), Y(k, (21, 23), "neet")) for k in ("ET2011", "ET2016")}
        syn2 = diff(Y("ET2024", (29, 32), "nonwork"), Y("ET2016", (21, 23), "neet"))
        A85 = syn["est_pp"] * 8.5 / 5
        o["B_synthetic_2016_2024_8p5yr"] = syn2
        o["B_P_national"] = {"est_pp": syn2["est_pp"] - A85, "se_pp": float(np.hypot(syn2["se_pp"], syn["se_pp"] * 8.5 / 5)), "A_8p5yr_used": A85}
        o["B_P_national"]["ci_pp"] = [o["B_P_national"]["est_pp"] - 1.96 * o["B_P_national"]["se_pp"], o["B_P_national"]["est_pp"] + 1.96 * o["B_P_national"]["se_pp"]]
        o["C_fixed_age_2016_2024"] = {"neet_21_23": diff(Y("ET2024", (21, 23), "neet"), Y("ET2016", (21, 23), "neet")),
                                      "nonwork_26_28": diff(Y("ET2024", (26, 28), "nonwork"), Y("ET2016", (26, 28), "nonwork")),
                                      "nonwork_28_30": diff(Y("ET2024", (28, 30), "nonwork"), Y("ET2016", (28, 30), "nonwork"))}
        out[lab] = o
    return out


def yl_attrition():
    global con7, TIGRAY
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    con7 = con[(con.yc == 0) & (con["round"] == 7)]
    w1 = pd.read_stata(gb.YL / "8358/UKDA-8358-stata/stata/stata11/ethiopia_wave_1.dta", convert_categoricals=False, columns=["SITE", "REGION_SITE"]).drop_duplicates()
    s1 = con[con["round"] == 1][["childid", "clustid"]].drop_duplicates()
    tig_sites = set(w1[(w1.SITE <= 20) & w1.REGION_SITE.str.startswith("TI")].SITE.astype(int))
    TIGRAY = {s: (s in tig_sites) for s in range(1, 21)}
    c = e4.cells()
    df = gb.build("Ethiopia")
    enr = df[(df.yc == 0) & (df.observed22 == 1)][["childid", "enrolled"]]
    a, b = c["OC22"], c["OC29"]
    out = {}
    for sex, lab in ((0.0, "men"), (1.0, "women")):
        A_, B_ = a[a.female == sex], b[b.female == sex]
        pan = A_.merge(B_[["childid", "neet"]].rename(columns={"neet": "neet29"}), on="childid", how="left").merge(enr, on="childid", how="left")
        att = pan.neet29.isna()
        o = {"n_at_22": int(len(A_)), "n_at_29": int(len(B_)), "n_panel": int((~att).sum()), "attrition_rate_pct": float(100 * att.mean()),
             "neet22_pct_attritors": float(100 * pan[att].neet.mean()), "neet22_pct_stayers": float(100 * pan[~att].neet.mean())}

        def jk(frame, f):
            sites = sorted(frame.site.unique()); full = f(frame)
            th = np.array([f(frame[frame.site != s]) for s in sites]); G = len(sites)
            se = float(np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))); q = stats.t.ppf(0.975, G - 1)
            return {"est_pp": float(full), "se_pp": se, "ci_pp": [float(full - q * se), float(full + q * se)]}
        o["D_OC_cross_sections"] = jk(pd.concat([A_.assign(t=0), B_.assign(t=1)]), lambda z: 100 * (z[z.t == 1].neet.mean() - z[z.t == 0].neet.mean()))
        o["D_OC_balanced_panel"] = jk(pan[~att], lambda z: 100 * (z.neet29.mean() - z.neet.mean()))
        for tag, fill in (("attritors_neet29_0", 0.0), ("attritors_neet29_1", 1.0), ("attritors_neet29_eq_22", None)):
            p2 = pan.copy(); p2["neet29"] = p2.neet29.where(~att, p2.neet if fill is None else fill)
            o[f"D_OC_{tag}"] = jk(p2, lambda z: 100 * (z.neet29.mean() - z.neet.mean()))
        ne = pan[pan.enrolled == 0]
        o["D_OC_not_enrolled_at_22_panel"] = jk(ne[ne.neet29.notna()], lambda z: 100 * (z.neet29.mean() - z.neet.mean()))
        # added after the first run (#84): why men are missing at 29, the attritors' NEET rate at 29 at which the cohort
        # component turns positive, and the change excluding the two Tigray sites
        st = con7[["childid", "status", "inround", "in_phone_r7"]]
        pa = pan[att][["childid"]].merge(st, on="childid", how="left")
        o["attritors_by_reason"] = {"phone_interview": int((pa.in_phone_r7 == 1).sum()), "abroad": int((pa.status == 3).sum()), "died": int((pa.status == 2).sum()),
                                    "other_not_interviewed": int(((pa.in_phone_r7 != 1) & ~pa.status.isin([2, 3])).sum())}
        n, na = len(pan), int(att.sum())
        base = pan[~att].neet29.sum() / n - pan.neet.mean()          # D_OC(q) = base + (na/n) q
        slope = na / n
        o["D_OC_attritor_rate_line"] = {"intercept_pp": float(100 * base), "slope_pp_per_unit_q": float(100 * slope), "stayers_neet29_pct": float(100 * pan[~att].neet29.mean())}
        if lab == "men":
            for A in (0.2, 0.1, 0.2 * 7 / 3):   # 0.2 x 7/3: the scaled upper bound adopted on 30 Nov 2026 (#91)
                q_star = ((DELTA["men"] + A) / 100 - base) / slope   # C = Delta - D_OC + A = 0
                o[f"breakdown_attritor_neet29_rate_for_C0_A{round(A, 3)}"] = float(100 * q_star)
        pan["tigray"] = pan.site.map(TIGRAY).fillna(False)
        for tg, nm in ((True, "tigray_sites"), (False, "other_sites")):
            sub = pan[(pan.tigray == tg) & ~att]
            o[f"D_OC_panel_{nm}"] = {"est_pp": float(100 * (sub.neet29.mean() - sub.neet.mean())), "n": int(len(sub)), "sites": int(sub.site.nunique())}
        out[lab] = o
    return out


def main():
    warnings.filterwarnings("ignore")
    res = {"prespecified_in_docstring": True, "post_hoc": True, "Delta_pp": DELTA}
    res["YL_attrition"] = yl_attrition()
    res["DHS"] = dhs_parts()
    m = res["DHS"]["men"]
    A_cands = {"A_i_synthetic_scaled_7yr": m["A_i_scaled_to_7yr"]["est_pp"], "A_ii_cross_section_2016": m["A_ii_cross_section_7yr"]["ET2016"]["est_pp"],
               "A_ii_cross_section_2011": m["A_ii_cross_section_7yr"]["ET2011"]["est_pp"], "YL_19_22_upper_bound_used": 0.2}
    Dm = res["YL_attrition"]["men"]
    D_cands = {k: Dm[k]["est_pp"] for k in ("D_OC_cross_sections", "D_OC_balanced_panel", "D_OC_attritors_neet29_0", "D_OC_attritors_neet29_1", "D_OC_attritors_neet29_eq_22")}
    res["men_cohort_component_C"] = {f"{dk}|{ak}": DELTA["men"] - dv + av for dk, dv in D_cands.items() for ak, av in A_cands.items()}
    res["men_breakdown_A_by_D_OC"] = {dk: dv - DELTA["men"] for dk, dv in D_cands.items()}
    w = res["DHS"]["women"]
    Dw = res["YL_attrition"]["women"]["D_OC_cross_sections"]["est_pp"]
    res["women_cohort_component_C"] = {"A_i_synthetic_scaled_7yr": DELTA["women"] - Dw + w["A_i_scaled_to_7yr"]["est_pp"],
                                       "A_ii_cross_section_2016": DELTA["women"] - Dw + w["A_ii_cross_section_7yr"]["ET2016"]["est_pp"],
                                       "D_OC_women": Dw, "A_women_ci_synthetic_7yr": w["A_i_scaled_to_7yr"]["ci_pp"]}
    (OUT / "age_profile_attrition_2026_11_24.json").write_text(json.dumps(res, indent=1, default=float))

    def f(r):
        return f"{r['est_pp']:+.1f} [{r['ci_pp'][0]:+.1f}, {r['ci_pp'][1]:+.1f}]"
    for lab in ("men", "women"):
        o = res["DHS"][lab]
        print(lab.upper(), "A(i) 5yr", f(o["A_i_synthetic_2011_2016_5yr"]), "| scaled 7yr", f(o["A_i_scaled_to_7yr"]),
              "| P11-16 neet21-23", f(o["P_2011_2016_fixed_age"]["neet_21_23"]), "nonwork26-28", f(o["P_2011_2016_fixed_age"]["nonwork_26_28"]))
        print("   A(ii) 2011", f(o["A_ii_cross_section_7yr"]["ET2011"]), "2016", f(o["A_ii_cross_section_7yr"]["ET2016"]))
        print("   B synthetic 16-24", f(o["B_synthetic_2016_2024_8p5yr"]), "P_national", f(o["B_P_national"]))
        print("   C fixed-age 16-24:", {k: f(v) for k, v in o["C_fixed_age_2016_2024"].items()})
        a = res["YL_attrition"][lab]
        print("   YL attrition:", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in a.items() if not k.startswith("D_OC")})
        print("   D_OC:", {k: (f(v) if "ci_pp" in v else v) for k, v in a.items() if k.startswith("D_OC")})
        print("   attrition extras:", {k: v for k, v in a.items() if k.startswith(("attritors_by", "breakdown"))})
    print("men C:", {k: round(v, 2) for k, v in res["men_cohort_component_C"].items()})
    print("women C:", res["women_cohort_component_C"])


if __name__ == "__main__":
    main()
