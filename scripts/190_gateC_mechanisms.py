"""Gate C: where and why (RESEARCH_DESIGN §6, LITERATURE_AND_MODEL model v2; deviations D1-D20).

Primary sample/specification = Gate B main (script 180): official 12-month NEET, R1 baseline sites,
within-cohort maths percentile etc. Ethiopia is the focal country; India and Peru are used
for the cross-country age profile (E4).

Modules
  E4a  cohort vs period: OC 22->29 change vs cross-country age profile, by sex; ILOSTAT benchmark.
  E4b  calendar co-movement: employment by COVID phone call (2020-21), both cohorts, Ethiopia.
  C2   pipeline (ITT primary, D4): divergence by tercile of OC-predicted P(reach end of G12 | X15);
       link-specific divergences: reach G12; tertiary entry | reached G12; NEET | not enrolled at 22;
       T1 accounting bound (share of the YC NEET residual among those who never reached G12).
  T3   exam timing inside the YC: tertiary entry and self-reported G12 failure by G12 class
       (<=2020 pre-reform vs >=2021 reformed exam), holding X15 and site fixed.
  M2   wealth gradient of NEET by cohort, within urban and rural.
  H4'  NEET women at 22: partner/child status by cohort.
  T6   conflict-exposed sites (Tigray R1 sites + Amhara phone-interview sites): YC divergence at 22
       vs a pre-war placebo (YC employment change pre-COVID -> call 2, Aug-Oct 2020), RI over sites.
  CF   outside-the-panel confounder: 2020 head-teacher survey (UKDS 9007) site-level COVID learning
       support, crosswalk site 1-20 == R1 clustid 1-20 verified by region before use.
Inference: leave-one-site-out jackknife with t(G-1); RI (all C(20, k) draws sampled, 9,999).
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
spec = importlib.util.spec_from_file_location("gb", ROOT / "scripts/180_gateB_divergence.py")
gb = importlib.util.module_from_spec(spec); spec.loader.exec_module(gb)
YL = gb.YL
OUT = gb.OUT
SEED, NPERM = 20261121, 9999
CALL = YL / "9070/UKDA-9070-stata/stata/stata13/ethiopia_constructed_call.dta"
HT = YL / "9007/UKDA-9007-stata/stata/stata13/ethiopia_head_teachers_survey_2020_anon.dta"
E5 = gb.B5 / "ethiopia_r5/etoc_ch_anon/et_r5_occh_educationhistoryindexchild.dta"
E7 = gb.B7 / "ethiopia_r7/et_r7_yc_educationhistory_arch.dta"
UNIV = set(range(32, 41)) | set(range(43, 49))
TERT = UNIV | set(range(13, 28)) | {30, 31}


def main_spec(country):
    g15 = ["grade15"] if gb.COUNTRY[country]["grade15"] else []
    return gb.Spec("main", ["math_pct", "enrol15", "wi15", "female", "urban15", "caredu15"] + g15)


def oc_fit_predict(d, xcols, y, sites=None):
    """Fit the OC LPM (site FE) on rows with yc == 0; return predictions for all rows."""
    sites = sorted(d.site.unique()) if sites is None else sites
    X = gb.design(d, xcols, sites)
    oc = (d.yc == 0).to_numpy()
    b = np.linalg.lstsq(X[oc], d[y].to_numpy(float)[oc], rcond=None)[0]
    return X @ b


def jk_mean_diff(d, value_col, G_col="site"):
    """Jackknife (leave-one-site-out) SE for the mean of value_col over YC rows."""
    sites = sorted(d[G_col].unique())
    th = np.array([d[(d[G_col] != s)][value_col].mean() for s in sites])
    G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))
    est = d[value_col].mean()
    q = stats.t.ppf(0.975, G - 1)
    return {"est": float(est), "se": float(se), "ci": [float(est - q * se), float(est + q * se)], "n": int(len(d)), "G": G}


def link_divergence(d, xcols, y, subset_mask):
    """YC actual - OC-model prediction within a subset (conditional link); jackknife over sites refits."""
    s = d[subset_mask].dropna(subset=xcols + [y])
    shared = sorted(set(s[s.yc == 0].site) & set(s[s.yc == 1].site))
    s = s[s.site.isin(shared)]
    def est(dd):
        p = oc_fit_predict(dd, xcols, y, sorted(dd.site.unique()))
        yc = (dd.yc == 1).to_numpy()
        return dd[y].to_numpy(float)[yc].mean() - p[yc].mean()
    e = est(s)
    th = np.array([est(s[s.site != g]) for g in shared])
    G = len(shared)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))
    q = stats.t.ppf(0.975, G - 1)
    return {"divergence": float(e), "se": float(se), "ci": [float(e - q * se), float(e + q * se)],
            "oc_mean": float(s[s.yc == 0][y].mean()), "yc_mean": float(s[s.yc == 1][y].mean()),
            "n_oc": int((s.yc == 0).sum()), "n_yc": int((s.yc == 1).sum()), "G": G}


def ri_diff(site_vals: pd.Series, exposed: set, rng):
    """Difference in site means, exposed minus others, with randomisation inference over site labels."""
    v = site_vals.dropna()
    lab = v.index.isin(exposed)
    obs = v[lab].mean() - v[~lab].mean()
    k = lab.sum()
    perm = []
    for _ in range(NPERM):
        idx = rng.permutation(len(v))[:k]
        m = np.zeros(len(v), bool); m[idx] = True
        perm.append(v[m].mean() - v[~m].mean())
    return {"diff": float(obs), "ri_p": float((np.abs(perm) >= abs(obs)).mean()), "n_exposed": int(k), "n_sites": int(len(v))}


def education_flags(df):
    """reached end of G12 by 22 (codes 1,2,7 / R5 1,2 or highest grade 12), ever tertiary, first G12 class, G12 failure.

    Correction of 24 Nov 2026 (ANALYSIS_LOG #81, found in review): the Round 5 education history of the older cohort
    covers only the four school years before the interview (about 2012/13-2015/16, ages 18-21), so older-cohort members
    who finished grade 12 before 2012/13 were not flagged (58 university entrants had no grade-12 flag; 40 of the 51
    missed had highest grade 12 already in Round 4). The 'highest grade 12' clause also read the grade at 15 (the
    column passed in by gb.build), not at 22. Fixed: 'highest grade 12' now uses the constructed highest grade completed
    at the age-22 round (Round 5 for the older cohort, Round 7 for the younger). The younger cohort is unaffected (its
    Round 7 history covers 2016-2023 and already flags everyone with highest grade 12). University entry is not used as
    a proxy, because some older-cohort entrants came through TVET without grade 12.
    """
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round", "hghschoolgrade"])
    hg22 = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]]).set_index("childid").hghschoolgrade
    e5 = pd.read_stata(E5, convert_categoricals=False)
    e5 = pd.DataFrame({"childid": e5.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6)), "code": e5.EDGRADER5, "comp": e5.CMPGRDR5, "year": np.nan})
    e7 = pd.read_stata(E7, convert_categoricals=False)
    e7 = pd.DataFrame({"childid": e7.childcode.map(lambda x: "ET" + str(int(x)).zfill(6)), "code": e7.educrsr7, "comp": e7.cmplcrsr7, "year": e7.year})
    out = df.copy()
    for yc, e, endcodes in ((0, e5, [1, 2]), (1, e7, [1, 2, 7])):
        g12_end = set(e[(e.code == 12) & e.comp.isin(endcodes)].childid)
        tert = set(e[e.code.isin(TERT)].childid)
        univ = set(e[e.code.isin(UNIV)].childid)
        fail = set(e[(e.code == 12) & (e.comp == 2)].childid)
        m = out.yc == yc
        hg = out.loc[m, "childid"].map(hg22) == 12
        out.loc[m, "reach_g12"] = (hg | out.loc[m, "childid"].isin(g12_end)).astype(float)
        out.loc[m, "ever_tert"] = out.loc[m, "childid"].isin(tert).astype(float)
        out.loc[m, "ever_univ"] = out.loc[m, "childid"].isin(univ).astype(float)
        out.loc[m, "g12_fail"] = out.loc[m, "childid"].isin(fail).astype(float)
    first = e7[e7.code == 12].groupby("childid").year.min()
    out["g12_class"] = out.childid.map(first)
    # education-history variables are R22 information: keep only for those observed at 22
    out.loc[out.observed22 != 1, ["reach_g12", "ever_tert", "ever_univ", "g12_fail"]] = np.nan
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    rng = np.random.default_rng(SEED)
    res = {}

    # ---------------- E4a cohort vs period (official NEET by sex; all countries)
    e4 = {}
    for country in gb.COUNTRY:
        df = gb.build(country)
        con = pd.read_stata(gb.CON / gb.COUNTRY[country]["con"], convert_categoricals=False)
        r7oc = gb.COUNTRY[country]["r7"].parent / gb.COUNTRY[country]["r7"].name.replace("ycch", "occh")
        o = pd.read_stata(r7oc, convert_categoricals=False)
        w29 = pd.DataFrame({"childid": o.childid, "work12": (o[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float)})
        if gb.COUNTRY[country]["fulltime"]:
            w29["enr"] = (o[gb.COUNTRY[country]["fulltime"][1]] == 1).astype(float).where(o[gb.COUNTRY[country]["fulltime"][1]].isin([0, 1, 2, 3]))
        c29 = con[(con.yc == 0) & (con["round"] == 7) & (con.inround == 1)][["childid", "enrol", "chsex"] + (["in_phone_r7"] if "in_phone_r7" in con else [])]
        c29 = c29.merge(w29, on="childid", how="left")
        if "in_phone_r7" in c29:
            c29 = c29[c29.in_phone_r7 != 1]
        if "enr" not in c29:
            c29["enr"] = (c29.enrol == 1).astype(float).where(c29.enrol.notna() & (c29.enrol < 77))
        c29["neet"] = ((c29.work12 == 0) & (c29.enr == 0)).astype(float).where(c29.work12.notna() & c29.enr.notna())
        c29["female"] = (c29.chsex == 2).astype(float)
        obs = df[df.observed22 == 1]
        row = {}
        for sex, f in (("all", None), ("female", 1.0), ("male", 0.0)):
            a = obs if f is None else obs[obs.female == f]
            b = c29 if f is None else c29[c29.female == f]
            row[sex] = {"OC22": 100 * a[a.yc == 0].neet.mean(), "YC22": 100 * a[a.yc == 1].neet.mean(), "OC29": 100 * b.neet.mean()}
        e4[country] = row
    prof = {sex: np.mean([e4[c][sex]["OC29"] - e4[c][sex]["OC22"] for c in ("India", "Peru")]) for sex in ("all", "female", "male")}
    e4["cross_country_age_profile_22to29_IN_PE_mean"] = prof
    e4["Ethiopia_period_shift_at_29_assuming_common_age_profile"] = {s: e4["Ethiopia"][s]["OC29"] - e4["Ethiopia"][s]["OC22"] - prof[s] for s in prof}
    e4["Ethiopia_raw_change_at_22"] = {s: e4["Ethiopia"][s]["YC22"] - e4["Ethiopia"][s]["OC22"] for s in prof}
    e4["ILOSTAT_ETH_youth15_24_NEET"] = {"2013": 10.482, "2021": 17.529, "male_2013": 5.663, "male_2021": 9.869, "female_2013": 15.127, "female_2021": 24.875}
    res["E4a"] = e4

    # ---------------- Ethiopia data for the remaining modules
    df = gb.build("Ethiopia")
    sp = main_spec("Ethiopia")
    df = education_flags(df)
    d = gb.prepare(df, sp, "neet")
    p_neet = oc_fit_predict(d, sp.xcols, "neet")
    d = d.assign(pred_neet=p_neet, resid=d.neet - p_neet)
    yc = d[d.yc == 1]

    # ---------------- E4b calendar co-movement (phone calls)
    c = pd.read_stata(CALL, convert_categoricals=False)
    c = c[c.incall == 1]
    pre = c[c.call == 2][["childid", "yc", "work_bf_cov"]].rename(columns={"work_bf_cov": "work_pre"})
    traj = {}
    for (cy, call), g in c.groupby(["yc", "call"]):
        traj.setdefault("YC" if cy else "OC", {})[int(call)] = round(100 * g.work_week.mean(), 1) if g.work_week.notna().any() else None
    for cy, g in pre.groupby("yc"):
        traj["YC" if cy else "OC"]["pre_covid_(Dec19-Feb20)"] = round(100 * g.work_pre.mean(), 1)
    res["E4b_employment_last_week_by_call_pct"] = traj

    # ---------------- C2 pipeline (ITT primary)
    dd = df[df.observed22 == 1].dropna(subset=sp.xcols + ["reach_g12"]).copy()
    dd = dd[dd.site.isin(set(d.site))]
    dd["p_g12"] = oc_fit_predict(dd, sp.xcols, "reach_g12")
    d = d.merge(dd[["childid", "p_g12"]], on="childid", how="left")
    yc = d[d.yc == 1].copy()
    oc_cut = np.nanpercentile(d[d.yc == 0].p_g12, [33.3, 66.7])
    yc["p_g12_tercile"] = np.digitize(yc.p_g12, oc_cut)
    terc = {}
    for t, g in yc.groupby("p_g12_tercile"):
        terc[["low", "mid", "high"][int(t)]] = {**jk_mean_diff(g, "resid"), "mean_p_g12": float(g.p_g12.mean()),
                                               "yc_neet": float(g.neet.mean()), "share_reached_g12": float(g.reach_g12.mean())}
    res["C2_T2_NEET_divergence_by_OC_predicted_P_reach_G12_tercile"] = terc
    links = {"L1_reach_end_of_G12": link_divergence(df[df.observed22 == 1], sp.xcols, "reach_g12", df[df.observed22 == 1].reach_g12.notna()),
             "L2_ever_tertiary_given_reached_G12": link_divergence(df, sp.xcols, "ever_tert", df.reach_g12 == 1),
             "L2b_ever_university_given_reached_G12": link_divergence(df, sp.xcols, "ever_univ", df.reach_g12 == 1),
             "L3_NEET_given_not_enrolled_at_22": link_divergence(df, sp.xcols, "neet", (df.observed22 == 1) & (df.enrolled == 0)),
             "L3b_NEET_given_not_enrolled_and_never_reached_G12": link_divergence(df, sp.xcols, "neet", (df.observed22 == 1) & (df.enrolled == 0) & (df.reach_g12 == 0)),
             "L3c_NEET_given_not_enrolled_and_reached_G12": link_divergence(df, sp.xcols, "neet", (df.observed22 == 1) & (df.enrolled == 0) & (df.reach_g12 == 1))}
    res["C2_link_divergences"] = links
    tot = yc.resid.sum()
    res["C2_T1_accounting"] = {"share_of_YC_NEET_residual_among_never_reached_G12": float(yc[yc.reach_g12 == 0].resid.sum() / tot),
                               "share_YC_never_reached_G12": float((yc.reach_g12 == 0).mean()),
                               "mean_resid_never_reached": float(yc[yc.reach_g12 == 0].resid.mean()),
                               "mean_resid_reached": float(yc[yc.reach_g12 == 1].resid.mean())}

    # ---------------- T3 exam timing inside the YC (reached G12), holding X15 and site fixed
    r = df[(df.yc == 1) & (df.reach_g12 == 1) & df.g12_class.notna()].dropna(subset=sp.xcols).copy()
    r = r[r.g12_class.between(2018, 2022)]
    r["post"] = (r.g12_class >= 2021).astype(float)
    t3 = {"by_class": {int(k): {"n": int(len(g)), "ever_univ": float(g.ever_univ.mean()), "ever_tert": float(g.ever_tert.mean()),
                                "g12_fail": float(g.g12_fail.mean()), "mean_math_pct": float(g.math_pct.mean())}
                       for k, g in r.groupby("g12_class")}}
    for y in ("ever_univ", "ever_tert", "g12_fail"):
        for label, xc in (("raw", ["post"]), ("adjusted_X15", ["post"] + sp.xcols)):
            sites = sorted(r.site.unique())
            X = gb.design(r, xc, sites)
            b = np.linalg.lstsq(X, r[y].to_numpy(float), rcond=None)[0][1]
            th = []
            for s in sites:
                k = r.site != s
                Xs = gb.design(r[k], xc, sorted(r[k].site.unique()))
                th.append(np.linalg.lstsq(Xs, r[k][y].to_numpy(float), rcond=None)[0][1])
            th = np.array(th); G = len(sites)
            se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))
            t3[f"{y}_{label}_post_minus_pre"] = {"coef": float(b), "se": float(se), "p_t": float(2 * stats.t.sf(abs(b / se), G - 1)), "n": int(len(r))}
    res["T3_exam_timing_YC"] = t3

    # ---------------- M2 wealth gradient of NEET by cohort, urban/rural
    m2 = {}
    for area, a in (("urban", d[d.urban15 == 1]), ("rural", d[d.urban15 == 0])):
        for cy, g in a.groupby("yc"):
            X = gb.design(g, ["wi15", "female"], sorted(g.site.unique()))
            m2[f"{area}_{'YC' if cy else 'OC'}"] = {"slope_neet_per_0.1_wealth_pp": float(10 * np.linalg.lstsq(X, g.neet.to_numpy(float), rcond=None)[0][1]), "n": int(len(g))}
    res["M2_wealth_gradient"] = m2

    # ---------------- H4' NEET women: partner / child status
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    fam = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]])[["childid", "marrcohab", "birth"]]
    w = d[(d.female == 1)].merge(fam, on="childid", how="left")
    h4 = {}
    for cy, g in w.groupby("yc"):
        lab = "YC" if cy else "OC"
        nn = g[g.neet == 1]
        h4[lab] = {"neet_women_pct": float(100 * g.neet.mean()), "n_neet": int(len(nn)),
                   "share_partnered_among_neet": float((nn.marrcohab == 1).mean()), "share_with_child_among_neet": float((nn.birth == 1).mean()),
                   "neet_rate_no_partner_no_child_pct": float(100 * g[(g.marrcohab != 1) & (g.birth != 1)].neet.mean()),
                   "neet_rate_partner_or_child_pct": float(100 * g[(g.marrcohab == 1) | (g.birth == 1)].neet.mean()),
                   "share_women_partner_or_child": float(((g.marrcohab == 1) | (g.birth == 1)).mean())}
    res["H4prime_women"] = h4

    # ---------------- T6 conflict exposure: divergence at 22 vs pre-war placebo
    r1 = con[con["round"] == 1][["childid", "region", "clustid"]].rename(columns={"clustid": "site"})
    site_region = r1.groupby("site").region.agg(lambda s: s.mode().iloc[0])
    ph = con[(con.yc == 1) & (con["round"] == 7) & (con.inround == 1)][["childid", "in_phone_r7"]].merge(r1, on="childid")
    phone_share = ph.groupby("site").in_phone_r7.mean()
    tigray = set(site_region[site_region == 1].index.astype(int))
    amhara_phone = set(phone_share[phone_share > 0.5].index.astype(int))
    exposed = tigray | amhara_phone
    site_resid = yc.groupby("site").resid.mean()
    cp = c[(c.yc == 1) & (c.call == 2)][["childid", "work_week", "work_bf_cov"]].merge(r1, on="childid")
    cp["chg"] = cp.work_week - cp.work_bf_cov
    site_pre = cp.groupby("site").chg.mean()
    res["T6_conflict"] = {"exposed_sites": sorted(map(int, exposed)), "tigray_sites": sorted(map(int, tigray)), "amhara_phone_sites": sorted(map(int, amhara_phone)),
                          "divergence_at_22_resid_site_means": ri_diff(site_resid, exposed, rng),
                          "prewar_placebo_YC_work_change_preCOVID_to_call2": ri_diff(site_pre, exposed, rng),
                          "note": "Amhara phone sites' R7 residuals exclude phone interviews (official rule), so exposure is under-measured there."}

    # ---------------- CF head-teacher COVID support (outside-the-panel confounder), crosswalk verified by region
    ht = pd.read_stata(HT, convert_categoricals=False)
    w1 = pd.read_stata(YL / "8358/UKDA-8358-stata/stata/stata11/ethiopia_wave_1.dta", convert_categoricals=False, columns=["SITE", "REGION_SITE"]).drop_duplicates()
    code2region = {"AA": 14, "AM": 3, "OR": 4, "SN": 7, "TI": 1}
    w1["yl_region"] = w1.REGION_SITE.str.extract(r"^([A-Z]+)")[0].map(code2region)
    chk = w1[w1.SITE <= 20].set_index("SITE").yl_region
    match = {int(s): bool(chk.get(s) == site_region.get(s)) for s in range(1, 21)}
    res["CF_crosswalk_region_match_sites_1_20"] = {"all_match": all(match.values()), "mismatches": [s for s, v in match.items() if not v]}
    if all(match.values()):
        # support_perc is banded: -99 = no support offered (0% reached); 1 = 0%; 2 = 1-25; 3 = 26-50; 4 = 51-75; 5 = 76-99; 6 = 100.
        band_mid = {-99: 0.0, 1: 0.0, 2: 12.5, 3: 38.0, 4: 63.0, 5: 87.5, 6: 100.0}
        assert set(ht.support_perc.dropna().unique()) <= set(band_mid), "unexpected support_perc code"
        ht = ht.assign(support_perc=ht.support_perc.map(band_mid))
        hs = ht[ht.siteid <= 20].groupby("siteid").agg(support_perc=("support_perc", "mean"), support_any=("support_any", "mean"), n_schools=("schlid", "size"))
        x = hs.support_perc.reindex(site_resid.index)
        ok = x.notna() & site_resid.notna()
        xv, yv = x[ok].to_numpy(float), site_resid[ok].to_numpy(float)
        bslope = np.polyfit(xv, yv, 1)[0]
        perm = np.array([np.polyfit(rng.permutation(xv), yv, 1)[0] for _ in range(NPERM)])
        res["CF_headteacher_support_vs_site_divergence"] = {"slope_resid_per_10pp_contacted": float(10 * bslope), "ri_p": float((np.abs(perm) >= abs(bslope)).mean()),
                                                            "n_sites": int(ok.sum()), "support_perc_summary": hs.support_perc.describe().round(1).to_dict()}
    (OUT / "gateC_results_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
