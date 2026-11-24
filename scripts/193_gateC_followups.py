"""Gate C follow-ups triggered by challenges to script 192 output (ANALYSIS_LOG entries 13-14).

F1 (fixes C-6) Group-specific divergence by family status at 22 must be measured RELATIVE to the
   OC's in-sample residual for the same group: the OC model omits partner/child status (it is
   post-15), so partnered women have positive residuals in BOTH cohorts. Estimand:
   mean_resid(YC, group) - mean_resid(OC, group), jackknife over sites.
F2 OC at 22 vs OC at 29 by sex: official NEET, last-week employment, NEET reason components;
   YC at 22 by sex for comparison. Challenges the 'period labour-demand' reading of E4.
F3 Formal hump test for T2/C-2: YC NEET residual regressed on the within-YC rank of OC-predicted
   P(ever tertiary) and its square (jackknife); hump = negative quadratic term with an interior peak.
F4 (fixes C-7) Written contract among employees of non-household employers (private company,
   private individual/other household, public sector, public works): R5 main activity employer
   (ACTOWNR5 of the ACTMSTR5 row) vs R7 last-week employer (employer7r7). Hours are NOT compared:
   R5 roster (days per month x hours per day) and R7 last-week module are different instruments.
F5 Holm across the Gate C confirmatory family EXCLUDING placebo tests (the pre-war placebo was
   wrongly included in script 192's family).
Aggregates only.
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
s170 = load("s170", "170_gateA_official_outcomes.py")
OUT = gb.OUT
EMPLOYEE_CODES = {1, 3, 4, 5}


def jk_stat(d, fun):
    sites = sorted(d.site.unique())
    est = fun(d)
    th = np.array([fun(d[d.site != s]) for s in sites]); G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))
    q = stats.t.ppf(0.975, G - 1)
    return {"est_pp": float(100 * est), "se_pp": float(100 * se), "ci_pp": [float(100 * (est - q * se)), float(100 * (est + q * se))],
            "p_t": float(2 * stats.t.sf(abs(est / se), G - 1)) if se > 0 else None}


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    res = {}
    df = gb.build("Ethiopia")
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    df = gc.education_flags(df)
    d = gb.prepare(df, sp, "neet")
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    fam = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]])[["childid", "marrcohab", "birth"]]
    d = d.merge(fam, on="childid", how="left")
    d["famgrp"] = np.where(d.female == 0, "men", np.where((d.marrcohab == 1) | (d.birth == 1), "women partner or child", "women no partner no child"))

    # F1
    def grp_div(dd, g):
        oc = (dd.yc == 0).to_numpy()
        p = g2.fit_lpm(dd, xc, "neet", oc)
        r = dd.neet.to_numpy(float) - p
        m = (dd.famgrp == g).to_numpy()
        return r[m & ~oc].mean() - r[m & oc].mean()
    f1 = {}
    for g in ("men", "women no partner no child", "women partner or child"):
        f1[g] = {**jk_stat(d, lambda dd, g=g: grp_div(dd, g)),
                 "n_oc": int(((d.famgrp == g) & (d.yc == 0)).sum()), "n_yc": int(((d.famgrp == g) & (d.yc == 1)).sum()),
                 "raw_neet_oc_pct": float(100 * d[(d.famgrp == g) & (d.yc == 0)].neet.mean()),
                 "raw_neet_yc_pct": float(100 * d[(d.famgrp == g) & (d.yc == 1)].neet.mean())}
    res["F1_family_group_divergence_relative_to_OC_group"] = f1

    # F2 OC22 vs OC29 (and YC22) by sex
    lab = {1: "housewife/childcare", 2: "student", 3: "disabled/illness", 4: "disabled/illness", 5: "waiting", 6: "waiting", 7: "waiting", 8: "other", 9: "other"}
    groups = {"OC22": s170.attach(s170.r5_oc(), 0, 5, con), "YC22": s170.attach(s170.r7("yc"), 1, 7, con), "OC29": s170.attach(s170.r7("oc"), 0, 7, con)}
    f2 = {}
    for gname, m in groups.items():
        m = m[m.phone != 1]
        cl = s170.classify(m, "none")
        for sex, f in (("men", 0.0), ("women", 1.0)):
            mm, cc = m[m.female == f], cl[m.female == f]
            ne = mm[cc.neet == 1]
            looked = ne.looked_lastweek.fillna(0) == 1
            rs = ne.notlook_reason.map(lab).fillna("missing").where(~looked, "searched last week")
            rate = float(cc.neet.mean())
            f2[f"{gname}_{sex}"] = {"n": int(cc.neet.notna().sum()), "neet_pct": 100 * rate, "work12_pct": float(100 * mm.work12.mean()),
                                    "emp_lastweek_pct": float(100 * mm.work_lastweek.mean()),
                                    "components_pp": {k: float(100 * rate * v) for k, v in rs.value_counts(normalize=True).items()}}
    res["F2_by_sex_OC22_YC22_OC29"] = f2

    # F3 hump test
    oc = (d.yc == 0).to_numpy()
    d = d.dropna(subset=["ever_tert"]).copy()
    oc = (d.yc == 0).to_numpy()
    d["p_tert"] = g2.fit_lpm(d, xc, "ever_tert", oc)
    def quad(dd):
        o = (dd.yc == 0).to_numpy()
        p = g2.fit_lpm(dd, xc, "neet", o)
        r = dd.neet.to_numpy(float)[~o] - p[~o]
        z = pd.Series(dd.p_tert.to_numpy()[~o]).rank(pct=True).to_numpy() - 0.5
        X = np.column_stack([np.ones_like(z), z, z ** 2])
        return np.linalg.lstsq(X, r, rcond=None)[0]
    b = quad(d)
    sites = sorted(d.site.unique())
    th = np.array([quad(d[d.site != s]) for s in sites]); G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean(axis=0)) ** 2, axis=0))
    peak = 0.5 - b[1] / (2 * b[2]) if b[2] != 0 else None
    res["F3_hump_test"] = {"linear_pp": float(100 * b[1]), "quad_pp": float(100 * b[2]), "quad_se_pp": float(100 * se[2]),
                           "quad_p_t": float(2 * stats.t.sf(abs(b[2] / se[2]), G - 1)), "peak_at_rank": float(peak) if peak is not None else None,
                           "reading": "hump requires quad < 0 with peak in (0,1)"}

    # F4 contract among non-household employees
    cid = lambda x: "ET" + str(int(x)).zfill(6)
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False)
    a5 = pd.read_stata(gb.B5 / "ethiopia_r5/etoc_ch_anon/et_r5_occh_activity.dta", convert_categoricals=False)
    # ACTMSTR5 records the activity TYPE (ACTR5 code) of the main activity, not the roster row id;
    # first-version bug matched on ACTIDR5 and returned n = 0. If two rows share the type, take the first.
    mainrow = a5.merge(r5[["CHILDCODE", "ACTMSTR5", "WRTCNTR5"]], on="CHILDCODE")
    mainrow = mainrow[mainrow.ACTR5 == mainrow.ACTMSTR5].drop_duplicates("CHILDCODE")[["CHILDCODE", "ACTOWNR5", "WRTCNTR5"]]
    e5 = mainrow[mainrow.ACTOWNR5.isin(EMPLOYEE_CODES) & mainrow.WRTCNTR5.isin([0, 1])]
    y7 = pd.read_stata(gb.B7 / "ethiopia_r7/et_r7_ycch_arch.dta", convert_categoricals=False)
    e7 = y7[y7.employer7r7.isin(EMPLOYEE_CODES) & y7.cntrctwk7r7.isin([0, 1])]
    o7 = pd.read_stata(gb.B7 / "ethiopia_r7/et_r7_occh_arch.dta", convert_categoricals=False)
    eo7 = o7[o7.employer7r7.isin(EMPLOYEE_CODES) & o7.cntrctwk7r7.isin([0, 1])] if "employer7r7" in o7 else None
    res["F4_written_contract_non_household_employees"] = {
        "OC22_2016": {"n": int(len(e5)), "contract_pct": float(100 * (e5.WRTCNTR5 == 1).mean()),
                      "employer_mix": e5.ACTOWNR5.value_counts(normalize=True).round(3).to_dict()},
        "YC22_2023": {"n": int(len(e7)), "contract_pct": float(100 * (e7.cntrctwk7r7 == 1).mean()),
                      "employer_mix": e7.employer7r7.value_counts(normalize=True).round(3).to_dict()},
        "OC29_2023": ({"n": int(len(eo7)), "contract_pct": float(100 * (eo7.cntrctwk7r7 == 1).mean())} if eo7 is not None else "not available"),
        "caveat": "R5 refers to the main activity (most time) in the last 12 months; R7 to the last-week activity. Different reference periods; contract share is the comparable concept."}

    # F6 OC NEET at 29 by enrolment status at 22, by sex, all three countries (school-exit vs period)
    f6 = {}
    for country, cfg in gb.COUNTRY.items():
        c = pd.read_stata(gb.CON / cfg["con"], convert_categoricals=False)
        oc22 = gb.build(country)
        oc22 = oc22[(oc22.yc == 0) & (oc22.observed22 == 1)][["childid", "enrolled", "work12", "female"]].rename(columns={"enrolled": "enr22", "work12": "work22"})
        o = pd.read_stata(cfg["r7"].parent / cfg["r7"].name.replace("ycch", "occh"), convert_categoricals=False)
        w29 = pd.DataFrame({"childid": o.childid, "work29": (o[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float)})
        if cfg["fulltime"]:
            w29["enr29"] = (o[cfg["fulltime"][1]] == 1).astype(float).where(o[cfg["fulltime"][1]].isin([0, 1, 2, 3]))
        c29 = c[(c.yc == 0) & (c["round"] == 7) & (c.inround == 1)][["childid", "enrol"] + (["in_phone_r7"] if "in_phone_r7" in c else [])].merge(w29, on="childid")
        if "in_phone_r7" in c29:
            c29 = c29[c29.in_phone_r7 != 1]
        if "enr29" not in c29:
            c29["enr29"] = (c29.enrol == 1).astype(float).where(c29.enrol.notna() & (c29.enrol < 77))
        c29["neet29"] = ((c29.work29 == 0) & (c29.enr29 == 0)).astype(float).where(c29.work29.notna() & c29.enr29.notna())
        p = oc22.merge(c29[["childid", "neet29", "work29"]], on="childid").dropna(subset=["neet29", "enr22"])
        for sex, f in (("men", 0.0), ("women", 1.0)):
            q = p[p.female == f]
            f6[f"{country}_{sex}"] = {
                "n_panel": int(len(q)), "share_enrolled_at_22": float(q.enr22.mean()),
                "neet29_if_enrolled_at_22_pct": float(100 * q[q.enr22 == 1].neet29.mean()) if (q.enr22 == 1).any() else None,
                "neet29_if_not_enrolled_at_22_pct": float(100 * q[q.enr22 == 0].neet29.mean()) if (q.enr22 == 0).any() else None,
                "nonwork29_if_working_at_22_pct": float(100 * (1 - q[q.work22 == 1].work29.mean())) if (q.work22 == 1).any() else None,
                "neet29_pct": float(100 * q.neet29.mean())}
    res["F6_OC_NEET29_by_status_at_22"] = f6

    # F7 E1 among YC who never reached G12, by highest grade at 22 (<= 8 vs 9-11): secondary-dropout fingerprint (H3)
    g22 = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]])[["childid", "hghschoolgrade"]].rename(columns={"hghschoolgrade": "grade22"})
    d7 = d.merge(g22, on="childid", how="left")
    d7["g22band"] = np.select([d7.reach_g12 == 1, d7.grade22.between(9, 11)], ["reached G12", "G9-11, not G12"], "G8 or less")
    def band_div(dd, g):
        o = (dd.yc == 0).to_numpy()
        p = g2.fit_lpm(dd, xc, "neet", o)
        r = dd.neet.to_numpy(float) - p
        m = (dd.g22band == g).to_numpy()
        return r[m & ~o].mean() - r[m & o].mean()
    res["F7_divergence_by_attainment_at_22_relative_to_OC_same_band"] = {
        g: {**jk_stat(d7, lambda dd, g=g: band_div(dd, g)), "n_oc": int(((d7.g22band == g) & (d7.yc == 0)).sum()), "n_yc": int(((d7.g22band == g) & (d7.yc == 1)).sum()),
            "raw_neet_oc_pct": float(100 * d7[(d7.g22band == g) & (d7.yc == 0)].neet.mean()), "raw_neet_yc_pct": float(100 * d7[(d7.g22band == g) & (d7.yc == 1)].neet.mean())}
        for g in ("G8 or less", "G9-11, not G12", "reached G12")}
    res["F7_note"] = "Attainment at 22 is post-15 (a mediator); this is a descriptive location of the divergence, not a causal split."

    # F5 Holm without placebos
    g192 = json.loads((OUT / "gateC_completion_2026_11_20.json").read_text())["C13_holm_family"]
    fam_p = {k: v["p_raw"] for k, v in g192.items() if "placebo" not in k}
    items = sorted(fam_p.items(), key=lambda kv: kv[1]); m = len(items); running = 0.0; holm = {}
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p)); holm[k] = {"p_raw": p, "p_holm": running}
    res["F5_holm_without_placebos"] = {"m": m, "tests": holm}
    (OUT / "gateC_followups_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
