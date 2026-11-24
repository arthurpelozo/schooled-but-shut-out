"""Education storyline analyses (ANALYSIS_LOG #37). PRE-SPECIFIED HERE BEFORE COMPUTING (20 Nov 2026).
Questions: (Q1) does more schooling protect youth when labour demand collapses? (Q2) do the returns
to an education expansion depend on labour demand? Ethiopia; the main spec and E1 machinery of Gate B.
Every group contrast nets the OC same-group residual (rule C14). Site jackknife t(19).

E-1  PAYOFF SCHEDULE AND ITS COMPRESSION. Attainment band at 22 (hierarchical): university (ever_univ)
     > TVET only (ever post-secondary, not university) > reached the end of G12, no post-secondary >
     G9-11 > G8 or less. Highest grade from constructed hghschoolgrade at R5 (OC) / R7 (YC), with
     education_flags as in Gate C. Outcomes:
       NEET; salaried (regular salaried employment as main activity, all observed youth);
       log real monthly earnings (paid employees, 2016 Birr, the 198 S3 construction).
     Premium_k = mean(outcome | band k) - mean(outcome | G8 or less), within cohort. Compression =
     Premium_YC - Premium_OC (DiD), for k in {G12 reached, TVET, university}, and pooled 'G12 or more'
     vs 'G8 or less' (the primary contrast). Holm across the 3 outcomes for the primary contrast.
     Composition changed between cohorts (A8 dilution), so the same with the pre-determined
     preparation gradient is also reported: within-cohort OLS of the outcome on grade15 and math_pct
     (+ the other main-spec X, site FE); cohort difference in the two slopes.
#1   TVET vs ACADEMIC TRACK: E1 (NEET) by attainment band at 22, netting the OC same-band residual.
     Prediction if TVET is employment-oriented insurance: E1(TVET) < E1(G12 reached, no post-secondary).
     Descriptive (bands are post-15 and endogenous): band shares and mean maths percentile by band and
     cohort are reported.
E-2  DOES SCHOOLING RAISE EXPOSURE? Exposure index e_i = OC-fitted P(main activity is non-farm
     self-employment or irregular non-farm wage work | X15, site FE), i.e. what an observably
     identical 2016 22-year-old would have done. Quintiles cut on the OC distribution. E1 (NEET, and
     work12) by quintile, netted; linear trend across quintiles (jackknife). Also mean e_i by grade
     band at 15 in the OC (does schooling raise exposure?). Prediction: e_i rises with schooling;
     NEET E1 rises (work E1 falls) with e_i. Holm over the 2 trends.
#2   LEARNING vs YEARS: 2x2 cells by high maths (math_pct >= 0.5, within cohort) and high grade
     (grade15 >= the cohort's median grade15). E1 (NEET) per cell, netted. Contrasts: maths
     effect within each grade half; grade effect within each maths half (4 tests, Holm).
     Prediction under 'learning protects, years do not': negative maths contrasts, null grade contrasts.
#3   YOUNG WOMEN AND FAMILY FORMATION. (a) E1 on partnered (ever married or cohabited) and on
     mother at 22, by sex. (b) Hazard of first union / first birth at ages 19-22 (YC: about 2020-23,
     the shock window; OC: about 2013-16) among those without one by 19, raw and E1-type. (c) YC
     women: among mothers at 22, first birth before vs after leaving full-time education (education
     history year grid; child's birth year = YL birth year + birth_age); and the post-hoc work-channel
     STE among NEET mothers. Prediction 'demand collapse pushed women into early family formation':
     (a) > 0 and (b) higher hazard. Alternative 'mothers excluded from a shrunken labour market': (a)
     about 0 while the NEET divergence of mothers is large (F1: +23.1). Secular decline in early
     marriage in Ethiopia is a stated confounder for (a) and (b) (it biases them downward).
Reads restricted microdata; writes aggregates only. Deterministic.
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
BANDS = ["G8 or less", "G9-11", "G12 reached", "TVET only", "university"]
EXPOSED = ["nonfarm_self", "irregular_wage"]


def holm(pv):
    ks = sorted(pv, key=pv.get); adj = {}; run = 0.0
    for i, k in enumerate(ks):
        run = max(run, min(1.0, (len(ks) - i) * pv[k])); adj[k] = run
    return adj


def jk(d, fun):
    r = cw.jk(d, fun)
    return r


def resid(dd, xc, y):
    oc = (dd.yc == 0).to_numpy()
    p = g2.fit_lpm(dd, xc, y, oc)
    return dd[y].to_numpy(float) - p, oc


def e1_net(dd, xc, y, mask_fn):
    r, oc = resid(dd, xc, y)
    m = mask_fn(dd).to_numpy() & ~np.isnan(r)
    return r[~oc & m].mean() - r[oc & m].mean()


def wages_person():
    """Person-level real monthly earnings, the same construction as 198 S3 (checked against its JSON)."""
    defl = cw.deflator_2016_to_2023()
    cid = lambda x: "ET" + str(int(x)).zfill(6)
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False, columns=["CHILDCODE", "ACTMSTR5"])
    a5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"].parent / "et_r5_occh_activity.dta", convert_categoricals=False)
    mr = a5.merge(r5, on="CHILDCODE"); mr = mr[mr.ACTR5 == mr.ACTMSTR5].drop_duplicates("CHILDCODE")
    days5 = mr.ACTDYMTR5.where(mr.ACTDYMTR5.between(1, 31)); hrs5 = mr.ACTHRSR5.where(mr.ACTHRSR5.between(1, 24))
    mult5 = np.select([mr.HWPAIDR5 == k for k in (1, 2, 3, 4, 5)], [hrs5 * days5, days5, cw.WEEKS_PER_MONTH, 1.0, 1 / 12], np.nan)
    e5 = pd.DataFrame({"childid": mr.CHILDCODE.map(cid), "emp": mr.ACTOWNR5.isin(cw.EMPLOYEE_CODES) & mr.PYMRECR5.isin(cw.CASH_CODES),
                       "earn": mr.ERNCSHR5.where(mr.ERNCSHR5 > 0) * mult5})
    r7 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False,
                       columns=["childid", "employer12r7", "frmpymtn12r7", "ntearncsh12r7", "prdpymnt12r7", "wrkdys12r7", "wrkwks12r7", "wrkhrs12r7"])
    days7 = r7.wrkdys12r7.where(r7.wrkdys12r7.between(1, 7)) * r7.wrkwks12r7.where(r7.wrkwks12r7.between(1, 5))
    hrs7 = r7.wrkhrs12r7.where(r7.wrkhrs12r7.between(1, 24)); p = r7.prdpymnt12r7
    mult7 = np.select([p == k for k in (1, 2, 3, 4, 5, 7)], [hrs7 * days7, days7, cw.WEEKS_PER_MONTH, 1.0, 1 / 12, cw.FORTNIGHTS_PER_MONTH], np.nan)
    e7 = pd.DataFrame({"childid": r7.childid, "emp": r7.employer12r7.isin(cw.EMPLOYEE_CODES) & r7.frmpymtn12r7.isin(cw.CASH_CODES),
                       "earn": r7.ntearncsh12r7.where(r7.ntearncsh12r7 > 0) * mult7 / defl})
    return pd.concat([e5, e7], ignore_index=True)


def build():
    df = gc.education_flags(gb.build("Ethiopia"))
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    d = gb.prepare(df, sp, "neet").copy()
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False,
                        columns=["childid", "yc", "round", "hghschoolgrade", "marrcohab", "marrcohab_age", "birth", "birth_age", "dint", "agemon"])
    c22 = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]])
    c22 = c22.rename(columns={"hghschoolgrade": "hgs22"})[["childid", "hgs22", "marrcohab", "marrcohab_age", "birth", "birth_age", "agemon"]]
    d = d.merge(c22, on="childid", how="left")
    d["grade22"] = gb.years(d.hgs22)
    d["band22"] = np.select([d.ever_univ == 1, d.ever_tert == 1, d.reach_g12 == 1, d.grade22.between(9, 11)],
                            ["university", "TVET only", "G12 reached", "G9-11"], "G8 or less")
    d.loc[d.ever_tert.isna() | d.grade22.isna(), "band22"] = np.nan
    sec = cw.ethiopia_sector_codes(); d = d.merge(sec, on="childid", how="left")
    d["sector"] = np.where(d.work12 == 1, d.act_type.map(cw.CODE2SECTOR), "not_working")
    d["salaried"] = ((d.work12 == 1) & (d.sector == "salaried")).astype(float)
    d["exposed_job"] = ((d.work12 == 1) & d.sector.isin(EXPOSED)).astype(float)
    w = wages_person(); d = d.merge(w, on="childid", how="left")
    d["learn"] = np.log(d.earn.where((d.emp == True) & (d.work12 == 1) & (d.earn > 0)))
    d["partnered"] = (d.marrcohab == 1).astype(float).where(d.marrcohab.isin([0, 1]))
    d["mother_or_father"] = (d.birth == 1).astype(float).where(d.birth.isin([0, 1]))
    return d, xc


def e1_payoff(d, xc):
    out = {"schedule_pct": {}, "premia": {}}
    for y, lab in (("neet", "NEET"), ("salaried", "salaried"), ("learn", "log_wage")):
        for c in (0, 1):
            g = d[(d.yc == c) & d.band22.notna()]
            out["schedule_pct"][f"{lab}_{'YC' if c else 'OC'}"] = {b: {"n": int(g[(g.band22 == b) & g[y].notna()].shape[0]),
                                                                     "mean": float((1 if y == 'learn' else 100) * g[g.band22 == b][y].mean()) if g[(g.band22 == b) & g[y].notna()].shape[0] >= 10 else None}
                                                                 for b in BANDS}
    def prem(dd, y, top):
        vals = []
        for c in (0, 1):
            g = dd[(dd.yc == c)]
            vals.append(g[g.band22.isin(top)][y].mean() - g[g.band22 == "G8 or less"][y].mean())
        return vals[1] - vals[0]
    pv = {}
    for y, lab in (("neet", "NEET"), ("salaried", "salaried"), ("learn", "log_wage")):
        dd = d.dropna(subset=["band22", y]) if y != "learn" else d.dropna(subset=["band22"]).loc[lambda z: z.learn.notna()]
        res = {}
        for name, top in (("G12_or_more_primary", ["G12 reached", "TVET only", "university"]), ("G12_reached", ["G12 reached"]),
                          ("TVET_only", ["TVET only"]), ("university", ["university"])):
            ok = all(((dd.yc == c) & dd.band22.isin(top)).sum() >= 10 for c in (0, 1))
            if not ok:
                res[name] = "n < 10 in a cohort"; continue
            r = jk(dd, lambda z, y=y, top=top: prem(z, y, top))
            if y == "learn":
                r = {k: (v / 100 if k in ("est_pp", "se_pp") else ([x / 100 for x in v] if k == "ci_pp" else v)) for k, v in r.items()}; r["unit"] = "log points"
            res[name] = r
        out["premia"][f"{lab}_compression_YC_minus_OC"] = res
        pv[lab] = res["G12_or_more_primary"]["p_t"]
    out["holm_primary"] = holm(pv)
    # pre-determined preparation gradients (within cohort OLS, site FE), cohort difference
    grad = {}
    for y, lab in (("neet", "NEET"), ("salaried", "salaried"), ("learn", "log_wage")):
        dd = d.dropna(subset=[y])
        def slopes(z, y=y):
            out_ = []
            for c in (0, 1):
                g = z[z.yc == c]; sites = sorted(g.site.unique())
                X = gb.design(g, xc, sites); b = np.linalg.lstsq(X, g[y].to_numpy(float), rcond=None)[0]
                out_.append([b[1 + xc.index("grade15")], b[1 + xc.index("math_pct")]])
            o = np.array(out_); return np.concatenate([o[0], o[1], o[1] - o[0]])
        est = slopes(dd); sites = sorted(dd.site.unique())
        th = np.array([slopes(dd[dd.site != s]) for s in sites]); G = len(sites)
        se = np.sqrt((G - 1) / G * np.sum((th - th.mean(axis=0)) ** 2, axis=0))
        names = ["OC_grade", "OC_maths", "YC_grade", "YC_maths", "diff_grade", "diff_maths"]
        grad[lab] = {n: {"est": float(est[i]), "se": float(se[i]), "p_t": float(2 * stats.t.sf(abs(est[i] / se[i]), G - 1))} for i, n in enumerate(names)}
    out["preparation_gradients"] = grad
    return out


def tvet(d, xc):
    dd = d.dropna(subset=["band22"])
    out = {"shares_pct": {}, "maths_pct_mean": {}, "E1_neet_by_band": {}}
    for c in (0, 1):
        g = dd[dd.yc == c]
        out["shares_pct"]["YC" if c else "OC"] = {b: float(100 * (g.band22 == b).mean()) for b in BANDS}
        out["maths_pct_mean"]["YC" if c else "OC"] = {b: float(g[g.band22 == b].math_pct.mean()) for b in BANDS}
    for b in BANDS:
        out["E1_neet_by_band"][b] = {**jk(dd, lambda z, b=b: e1_net(z, xc, "neet", lambda q: q.band22 == b)), "n_yc": int(((dd.yc == 1) & (dd.band22 == b)).sum())}
    out["TVET_minus_G12reached"] = jk(dd, lambda z: e1_net(z, xc, "neet", lambda q: q.band22 == "TVET only") - e1_net(z, xc, "neet", lambda q: q.band22 == "G12 reached"))
    out["university_minus_G12reached"] = jk(dd, lambda z: e1_net(z, xc, "neet", lambda q: q.band22 == "university") - e1_net(z, xc, "neet", lambda q: q.band22 == "G12 reached"))
    return out


def exposure(d, xc):
    oc = (d.yc == 0).to_numpy()
    e = g2.fit_lpm(d, xc, "exposed_job", oc)
    d = d.assign(e_idx=e)
    cuts = np.quantile(d.loc[oc, "e_idx"], [0.2, 0.4, 0.6, 0.8])
    d["equint"] = np.digitize(d.e_idx, cuts)
    out = {"oc_exposed_share_pct": float(100 * d[oc].exposed_job.mean()), "quintile_cuts": [float(c) for c in cuts],
           "mean_e_by_grade15_band_OC": {}, "mean_e_by_grade15_band_YC": {}, "yc_share_by_quintile_pct": {}}
    gband = pd.cut(d.grade15, cw.GBANDS, labels=cw.GBAND_LABELS).astype(str)
    for c, key in ((0, "mean_e_by_grade15_band_OC"), (1, "mean_e_by_grade15_band_YC")):
        out[key] = {g: float(100 * d[(d.yc == c) & (gband == g)].e_idx.mean()) for g in cw.GBAND_LABELS}
    out["yc_share_by_quintile_pct"] = {int(q): float(100 * ((d.yc == 1) & (d.equint == q)).sum() / (d.yc == 1).sum()) for q in range(5)}
    pv = {}
    for y in ("neet", "work12"):
        out[f"E1_{y}_by_quintile"] = {int(q): jk(d, lambda z, q=q, y=y: e1_net(z, xc, y, lambda w: w.equint == q)) for q in range(5)}
        def trend(z, y=y):
            v = np.array([e1_net(z, xc, y, lambda w, q=q: w.equint == q) for q in range(5)])
            x = np.arange(5) - 2.0
            return np.sum(x * v) / np.sum(x * x)
        out[f"trend_{y}_pp_per_quintile"] = jk(d, trend); pv[y] = out[f"trend_{y}_pp_per_quintile"]["p_t"]
    out["holm"] = holm(pv)
    # e_idx is fitted on the same OC rows (not leave-one-site-out); reported as such
    out["note"] = "exposure fitted on OC rows of the full sample; site jackknife refits the outcome model only"
    return out


def learning_vs_years(d, xc):
    med = d.groupby("yc").grade15.transform("median")
    d = d.assign(hm=(d.math_pct >= 0.5).astype(int), hg=(d.grade15 >= med).astype(int))
    out = {"cohort_median_grade15": {"OC": float(d[d.yc == 0].grade15.median()), "YC": float(d[d.yc == 1].grade15.median())}, "cells": {}}
    for hg in (0, 1):
        for hm in (0, 1):
            key = f"grade_{'hi' if hg else 'lo'}_maths_{'hi' if hm else 'lo'}"
            out["cells"][key] = {**jk(d, lambda z, hg=hg, hm=hm: e1_net(z, xc, "neet", lambda w: (w.hg == hg) & (w.hm == hm))),
                                 "n_yc": int(((d.yc == 1) & (d.hg == hg) & (d.hm == hm)).sum())}
    pv = {}
    def contrast(z, fix, val, vary):
        a = e1_net(z, xc, "neet", lambda w: (w[fix] == val) & (w[vary] == 1))
        b = e1_net(z, xc, "neet", lambda w: (w[fix] == val) & (w[vary] == 0))
        return a - b
    for fix, vary, lab in (("hg", "hm", "maths"), ("hm", "hg", "grade")):
        for val in (0, 1):
            k = f"{lab}_effect_within_{'hi' if val else 'lo'}_{'grade' if fix == 'hg' else 'maths'}"
            out[k] = jk(d, lambda z, fix=fix, val=val, vary=vary: contrast(z, fix, val, vary)); pv[k] = out[k]["p_t"]
    out["holm"] = holm(pv)
    return out


def family(d, xc):
    out = {}
    for y in ("partnered", "mother_or_father"):
        dd = d.dropna(subset=[y])
        out[f"E1_{y}"] = {s: {**jk(dd, lambda z, k=k, y=y: e1_net(z, xc, y, lambda w: w.female == k)),
                              "raw_OC_pct": float(100 * dd[(dd.yc == 0) & (dd.female == k)][y].mean()),
                              "raw_YC_pct": float(100 * dd[(dd.yc == 1) & (dd.female == k)][y].mean())} for s, k in (("women", 1.0), ("men", 0.0))}
    # hazard at 19-22 among those without the event by 19 (event age < 19 excluded from the risk set)
    for ev, age in (("partnered", "marrcohab_age"), ("mother_or_father", "birth_age")):
        dd = d.dropna(subset=[ev]).copy()
        bad = (dd[ev] == 1) & dd[age].isna()
        dd = dd[~bad]
        risk = (dd[ev] == 0) | (dd[age] >= 19)
        dd = dd[risk].copy(); dd["h"] = ((dd[ev] == 1) & (dd[age] >= 19)).astype(float)
        out[f"hazard_19_22_{ev}"] = {"dropped_event_without_age": int(bad.sum()),
                                     **{s: {**jk(dd, lambda z, k=k: e1_net(z, xc, "h", lambda w: w.female == k)),
                                            "raw_OC_pct": float(100 * dd[(dd.yc == 0) & (dd.female == k)].h.mean()),
                                            "raw_YC_pct": float(100 * dd[(dd.yc == 1) & (dd.female == k)].h.mean())} for s, k in (("women", 1.0), ("men", 0.0))}}
    # (c) YC women: order of first birth and leaving education
    e = pd.read_stata(gb.B7 / "ethiopia_r7/et_r7_yc_educationhistory_arch.dta", convert_categoricals=False)
    e["childid"] = e.childcode.map(lambda x: "ET" + str(int(x)).zfill(6))
    enrolled = e[(e.educrsr7 > 0) & ~e.educrsr7.isin([28, 29, 77, 79, 88])]
    last = enrolled.groupby("childid").year.max()
    w = d[(d.yc == 1) & (d.female == 1)].copy()
    dob = pd.to_datetime(w.dint, errors="coerce") - pd.to_timedelta(w.agemon * 30.4375, unit="D")
    w["birth_year_child"] = dob.dt.year + w.birth_age
    w["left_year"] = w.childid.map(last + 1)
    m = w[(w.mother_or_father == 1) & w.birth_age.notna()]
    order = np.select([m.enrolled == 1, m.left_year.isna(), m.birth_year_child < m.left_year, m.birth_year_child >= m.left_year],
                      ["still enrolled", "no enrolment 2016-23", "birth before leaving", "birth in/after leaving year"], "unknown")
    out["c_order_YC_mothers"] = {"n": int(len(m)), "pct": (100 * pd.Series(order).value_counts(normalize=True)).round(1).to_dict(),
                                 "first_birth_in_2020_23_pct": float(100 * m.birth_year_child.between(2020, 2023).mean()),
                                 "neet_pct": float(100 * m.neet.mean())}
    cf = cw.counterfactual_vars("Ethiopia", "yc")[["childid", "work_cf"]]
    nm = w[(w.neet == 1)].merge(cf, on="childid", how="left").dropna(subset=["work_cf"])
    out["c_NEET_women_would_have_worked_pct"] = {"mothers_or_partnered": float(100 * nm[(nm.mother_or_father == 1) | (nm.partnered == 1)].work_cf.mean()),
                                                 "no_partner_no_child": float(100 * nm[(nm.mother_or_father != 1) & (nm.partnered != 1)].work_cf.mean()),
                                                 "n": {"mothers_or_partnered": int(((nm.mother_or_father == 1) | (nm.partnered == 1)).sum()),
                                                       "no_partner_no_child": int(((nm.mother_or_father != 1) & (nm.partnered != 1)).sum())}}
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d, xc = build()
    # regression check: wage construction identical to 198 S3
    s3 = json.loads((OUT / "causal_why_2026_11_20.json").read_text())["S3_price_quantity_Ethiopia"]
    for c, key in ((0, "OC22_2016"), (1, "YC22_2023_in_2016_Birr")):
        full = gb.build("Ethiopia"); full = full[(full.yc == c) & (full.observed22 == 1)][["childid", "work12"]].merge(wages_person(), on="childid", how="left")
        lw = np.log(full.earn.where((full.emp == True) & (full.work12 == 1) & (full.earn > 0))).dropna()
        assert len(lw) == s3[key]["n_with_earnings"] and abs(np.exp(lw.median()) - s3[key]["median_monthly"]) < 1e-6, f"wage construction differs from 198 for {key}"
    res = {"prespecified_in_docstring": True, "wage_construction_matches_198": True,
           "E1_payoff_compression": e1_payoff(d, xc), "T1_tvet_vs_academic": tvet(d, xc), "E2_exposure": exposure(d, xc),
           "L2_learning_vs_years": learning_vs_years(d, xc), "F3_family_formation": family(d, xc)}
    (OUT / "education_storyline_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
