"""Did schooling protect in the labour market, outside the examination gate? (ANALYSIS_LOG #83; written 24 Nov 2026
BEFORE any of these estimates was computed.) Post hoc relative to the original design: requested in the pre-submission
review (required analysis 2). The paper's insurance test is the slope of the NEET divergence in grade completed at 15
(+0.74 pp per grade, script 234). That slope mixes the labour market with the exam gate: the waiting group (reached the
end of grade 12, no post-secondary place) is concentrated among the more schooled and is partly NEET. Four checks, all
with the main specification and the site jackknife, t(G-1), of script 234; grade-12 flags as corrected in #81.

A. Never reached grade 12 by 22. Slope of the divergence in grade at 15, NEET and 12-month work, with the older cohort's
   model refitted on older-cohort members who never reached grade 12. The exit exam does not bind directly for them.
   Caveat stated before running: membership is an outcome. The younger cohort reached grade 12 more often, so its
   non-reachers are more negatively selected than the older cohort's at the same preparation; this biases the
   divergence up within the group and can bias the slope in either direction.
B. The waiting group neutralised. (i) Excluding the waiting group from both cohorts (model refitted). (ii) Keeping
   everyone and setting the younger-cohort waiting group's outcome to the older cohort's prediction (zero residual):
   what the slope would be had the group followed the older cohort's experience. (iii) Bounds: their NEET set to 0
   and work to 1 (the most protective case: all would have worked), and NEET set to 1 and work to 0.
C. A split that conditions on nothing after 15: the bottom two-thirds of the predicted probability of reaching grade 12
   (older-cohort linear probability model on preparation at 15, applied to both cohorts; cut at the pooled 2/3
   quantile). Slope of the divergence in grade at 15 within this group, NEET and work.
D. National: DHS change between 2016 and 2024-25 in the schooling gradient of 12-month work at ages 25-29, past the
   waiting ages: (12+ years minus 0-4 years) for men and women, with the 2011-2016 change as a pre-period check; design-
   based standard errors as in script 224.
Readings, stated before running: if the slopes in A-C stay near zero, with intervals that over the younger cohort's
interquartile range of grade at 15 (5 to 8) rule out protection larger than about half the 7.9-point divergence, and if
the DHS work gradient at 25-29 does not widen, the paper's claim holds for the labour market proper. If they turn clearly
negative for NEET (positive for work), schooling did protect in the labour market and the flat NEET slope reflects the
gate; the paper would then be reframed around years versus learning.
Licensed microdata: aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import warnings

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
rc = load("rc", "234_schooling_slopes_and_overlap.py")


def pp(r):
    return {k: (100 * v if isinstance(v, float) and k in ("est", "se") else ([100 * x for x in v] if k == "ci" else v)) for k, v in r.items()}


def slope_block(d, sp, label, iqr):
    out = {"n_oc": int((d.yc == 0).sum()), "n_yc": int((d.yc == 1).sum())}
    for y in ("neet", "work12"):
        r = pp(rc.divergence_slope(d, sp, y))
        prot = r["ci"][0] if y == "neet" else r["ci"][1]
        r["most_protective_slope_in_ci"] = prot
        r["implied_protection_over_iqr_pp"] = (-prot if y == "neet" else prot) * (iqr[1] - iqr[0])
        out[y] = r
    return out


def resid_slope_fixed(d, sp, y, yvals):
    """Slope of the divergence when the younger cohort's outcome is replaced by yvals (OC model unchanged)."""
    def stat(dd):
        m0 = rc.oc_fit(dd, sp, y)
        yy = yvals.loc[dd.index].to_numpy(float)
        r = yy - m0
        res = []
        for c in (1, 0):
            mk = (dd.yc == c).to_numpy()
            res.append(np.polyfit(dd.grade15.to_numpy(float)[mk], r[mk], 1)[0])
        return res[0] - res[1]
    return pp(rc.jk(d, stat))


def main():
    warnings.filterwarnings("ignore")
    sp = rc.main_spec()
    df = gc.education_flags(gb.build("Ethiopia"))
    d = gb.prepare(df, sp, "neet").copy()
    d["wait"] = ((d.reach_g12 == 1) & (d.ever_tert == 0)).astype(float)
    iqr = [float(x) for x in np.percentile(d[d.yc == 1].grade15, [25, 75])]
    res = {"prespecified_in_docstring": True, "post_hoc": True, "yc_grade15_iqr": iqr,
           "shares_pct": {"waiting_group": {c: float(100 * d[d.yc == k].wait.mean()) for c, k in (("OC", 0), ("YC", 1))},
                          "reached_g12": {c: float(100 * d[d.yc == k].reach_g12.mean()) for c, k in (("OC", 0), ("YC", 1))}}}
    full = slope_block(d, sp, "all", iqr)
    res["gate_full_sample_reproduces_234"] = {"neet_slope": full["neet"]["est"], "published": 0.7424053256431732,
                                               "pass": bool(abs(full["neet"]["est"] - 0.7424053256431732) < 1e-6)}
    assert res["gate_full_sample_reproduces_234"]["pass"], res["gate_full_sample_reproduces_234"]
    res["full_sample"] = full
    # A
    res["A_never_reached_g12"] = slope_block(d[d.reach_g12 == 0].copy(), sp, "never", iqr)
    # B
    res["B_excluding_waiting_group"] = slope_block(d[d.wait == 0].copy(), sp, "nowait", iqr)
    B2 = {}
    for y in ("neet", "work12"):
        m0 = pd.Series(rc.oc_fit(d, sp, y), index=d.index)
        ywait = d[y].where(~((d.yc == 1) & (d.wait == 1)), m0)
        B2[f"{y}_waiting_at_OC_prediction"] = resid_slope_fixed(d, sp, y, ywait)
        lo, hi = (0.0, 1.0) if y == "neet" else (1.0, 0.0)
        for lab, val in (("all_would_have_worked", lo), ("none_would_have_worked", hi)):
            yv = d[y].where(~((d.yc == 1) & (d.wait == 1)), val)
            B2[f"{y}_waiting_{lab}"] = resid_slope_fixed(d, sp, y, yv)
    res["B_waiting_group_scenarios"] = B2
    # C
    sites = sorted(d.site.unique())
    X = gb.design(d, sp.xcols, sites, sp.dummies)
    oc = (d.yc == 0).to_numpy()
    b = np.linalg.lstsq(X[oc], d.reach_g12.to_numpy(float)[oc], rcond=None)[0]
    d["p_g12"] = X @ b
    cut = float(np.quantile(d.p_g12, 2 / 3))
    low = d[d.p_g12 <= cut].copy()
    res["C_low_predicted_g12"] = {**slope_block(low, sp, "lowp", iqr), "cut_p_g12": cut,
                                  "share_reaching_g12_pct": {c: float(100 * low[low.yc == k].reach_g12.mean()) for c, k in (("OC", 0), ("YC", 1))}}
    # D: DHS work gradient at 25-29
    m224 = load("m224", "224_dhs_national_validation.py")
    D = {k: m224.load(k)[0] for k in ("ET2011", "ET2016", "ET2024")}
    tab = m224.cell_table(D, list(D), "work12", [0, 1], (25, 29), bands=m224.BANDS)
    Dd = {}
    for s, lab in ((0, "men"), (1, "women")):
        for a, bb, tag in (("ET2016", "ET2024", "2016_to_2024"), ("ET2011", "ET2016", "2011_to_2016")):
            e, v = m224.gradient_change(tab, a, bb, s)
            Dd[f"{lab}_{tag}_12plus_minus_0to4"] = m224.test(e, np.sqrt(v))
        Dd[f"{lab}_levels_pct"] = {k: {str(nm[1]): float(100 * tab[k]["est"][i]) for i, nm in enumerate(tab[k]["names"]) if nm[0] == s} for k in tab}
    res["D_dhs_work_gradient_25_29"] = Dd
    (OUT / "protection_outside_gate_2026_11_24.json").write_text(json.dumps(res, indent=1, default=float))
    for k in ("full_sample", "A_never_reached_g12", "B_excluding_waiting_group", "C_low_predicted_g12"):
        r = res[k]
        print(f"{k:28s} n {r['n_oc']}/{r['n_yc']} | NEET {r['neet']['est']:+.2f} [{r['neet']['ci'][0]:+.2f}, {r['neet']['ci'][1]:+.2f}] prot<= {r['neet']['implied_protection_over_iqr_pp']:.1f}"
              f" | work {r['work12']['est']:+.2f} [{r['work12']['ci'][0]:+.2f}, {r['work12']['ci'][1]:+.2f}] prot<= {r['work12']['implied_protection_over_iqr_pp']:.1f}")
    for k, v in B2.items():
        print(f"  B {k:40s} {v['est']:+.2f} [{v['ci'][0]:+.2f}, {v['ci'][1]:+.2f}]")
    print("C cut", cut, res["C_low_predicted_g12"]["share_reaching_g12_pct"])
    for k, v in Dd.items():
        print("  D", k, json.dumps(v) if "levels" in k else f"{v['est_pp']:+.1f} [{v['ci_pp'][0]:+.1f}, {v['ci_pp'][1]:+.1f}] p {v['p']:.3f}")


if __name__ == "__main__":
    main()
