"""Causal 'why' (ANALYSIS_LOG #31). PRE-SPECIFIED HERE BEFORE ANY OF THESE NUMBERS WERE COMPUTED (20 Nov 2026).

Design change recorded first (deviation D22): the national shift-share (Bartik) design planned in the
strengthening plan is DEMOTED to an appendix item. Reasons, all known before running it:
  (i) ILOSTAT sector employment 2013 -> 2021 may straddle the 19th-ICLS work definition, which moves
      agriculture and contributing family work by definition;
  (ii) WDI real value added grew in every sector 2016 -> 2023 (agriculture +42%, manufacturing +82%,
      services +69%), so a value-added shock vector has almost no cross-sector contrast;
  (iii) with about 6 sector shocks the BHJ effective number of shocks is tiny.
R7 contains a better instrument for the same question. Questionnaire section 9.3.2, 'Subjective
Treatment Effect', is asked of everyone interviewed in person. It asks whether the respondent would
have done any paid or unpaid work in the past 12 months "if COVID-19 and the conflict had not
happened" (Ethiopia; India and Peru: COVID-19 only), which activity and sector, and what they would
be doing instead (studying / housewife / care / volunteering / other).

S1  SUBJECTIVE COUNTERFACTUAL NEET (primary).
    work_cf  = stewrkdr7 (1 yes, 0 no; 77/88 -> missing).
    study_cf = (steactnowrkr7 == 1), defined only when work_cf == 0 (questionnaire routing Q.30).
    neet_cf  = (work_cf == 0) & (study_cf == 0); neet_cf = 0 whenever work_cf == 1.
    Variant V1 (work channel only): neet_cf_w = (work_cf == 0) & (actual enrolled == 0).
    Variant V2 (missing as actual): 77/88 -> neet_cf = actual neet.
    Estimands on the Gate-B E1 sample (main spec, OC reference, site FE; YC rows with neet_cf observed):
      E1     = mean_YC(neet    - p_OC(X))   (recomputed on the same restricted YC rows)
      E1_cf  = mean_YC(neet_cf - p_OC(X))   = residual divergence after removing what respondents
                                              attribute to COVID-19 + conflict
      STE    = E1 - E1_cf = mean_YC(neet - neet_cf)
    Inference: R1-site jackknife, t(19) (as Gates B/C). Equivalence margin for E1_cf: +/-4pp (about half of
    E1 = 7.9), with a TOST at 5% (two one-sided 95% bounds).
    Pre-specified readings:
      (a) STE > 0 significant and E1_cf equivalent to 0 -> respondents' own counterfactuals account for
          the divergence (convergent with the E4 period bounds; different identifying assumption).
      (b) STE ~ 0 -> respondents do not attribute their status to COVID/conflict; the divergence must come
          from other period factors (inflation, exam reform, labour demand not perceived as shock-driven),
          a cohort effect, or adaptive counterfactual reporting.
      (c) Intermediate -> partial attribution, reported as a share of E1.
    Heterogeneity (pre-specified groups, the same as Gate C): sex; grade band at 15 (0-4/5-6/7-8/9+);
    urban vs rural at 15. Report E1_g, STE_g and E1_cf_g, plus the weighted correlation of STE_g with E1_g
    across the 8 groups (descriptive; not a test).
    Benchmarks: India and Peru YC (COVID-only question): same estimands. OC at 29 in 2023 (all three):
    STE only (no E1 reference exists at 29).
    Attribution-bias diagnostics: share of actual NEET who say they would have worked; share of actual
    workers who say they would NOT have worked; by country.
    Subjective sector counterfactual: type of work that would have been done (stetypwrk2r7 for actual
    non-workers; stetypwrk1r7 for workers doing a different activity; actual typwrk12r7 otherwise).

S2  SECTOR DECOMPOSITION OF THE WORK DIVERGENCE (Ethiopia). Main activity type at 22: R5 ACTMSTR5 (OC)
    and R7 typwrk12r7 (YC), grouped as farm self-employed {1-4,7,21,22}, agricultural wage {5,6},
    non-farm self-employed {8-11}, irregular non-farm wage {12}, regular salaried {13}, domestic {19},
    other {15,20}, and 'worker, code missing'. s_k = 1{work12 & group k}. E1_k uses the same OC LPM, so
    sum_k E1_k = E1(work12) exactly. Caveat (A5): the farm wording differs between R5 and R7.
    Compared with the subjective sector counterfactual: STE_k = s_k - s_k^cf.

S3  PRICE-QUANTITY DIAGNOSTIC (Ethiopia; demand shift vs supply shift). Real monthly cash earnings of
    non-household employees in their main activity at 22 (R5: ACTOWNR5 in {1,3,4,5}, PYMRECR5 in {1,3};
    R7: employer12r7 in {1,3,4,5}, frmpymtn12r7 in {1,3}). Monthly conversion: hour x hours/day x
    days/month; day x days/month (R5 ACTDYMTR5; R7 wrkdys12r7 x wrkwks12r7); week x 4.33; month x 1;
    fortnight x 2.17; year / 12; piece and other excluded. R7 is deflated to 2016 Birr by the chain-linked
    WDI CPI 2017-2023 (deflator 3.88, D21). Prediction: a labour-demand contraction lowers both employment
    and real wages. A supply contraction (queueing or higher reservation wages) lowers employment and
    raises wages. Selection: when employment falls, the remaining employees are plausibly positively
    selected, which biases the observed wage change upward, so a decline is conservative. Lee (2009)
    bounds on the mean log-wage gap assume monotone selection.

S4  LIVELIHOOD BUFFER / NET-BUYER TEST (Ethiopia). Household owned any livestock at 15 (constructed
    `aniany`, OC R3 / YC R5): rural with livestock, rural without, urban. Prediction (food-price
    inflation hurts net buyers, the household farm absorbs labour): E1(rural, no livestock) >
    E1(rural, livestock). Contrast with a jackknife CI. STE by the same groups.

S5  SHOCK TIMELINE (descriptive, all countries, R7 in-person YC and OC). Section 2.2 grid: household
    reported job loss / food-price increase / input-price increase, by year. Ethiopia columns are
    Ethiopian-calendar years EC 2009-2017 (EC year Y begins in Sept of Gregorian Y+7); India and Peru are
    Gregorian 2016-2024. Ethiopia: share attributed to the conflict (Q.1). Section 17.1 conflict module
    (Ethiopia): unable to work, food shortage, education interrupted; year first experienced
    (1-4 = EC 2013-2016).
Reads restricted microdata; writes aggregates only. Deterministic (no random draws).
"""
from pathlib import Path
import importlib.util
import json
import warnings
import numpy as np
import pandas as pd
import pyreadstat
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
g2 = load("g2", "192_gateC_completion.py")
OUT = gb.OUT
CPI = pd.read_csv(ROOT / "data_raw/open_source/wdi/wdi_selected_2010_2024.csv")
WEEKS_PER_MONTH, FORTNIGHTS_PER_MONTH = 4.33, 2.17
EQUIV_MARGIN_PP = 4.0
EMPLOYEE_CODES = [1, 3, 4, 5]
CASH_CODES = [1, 3]
SECTORS = {"farm_self": [1, 2, 3, 4, 7, 21, 22], "agri_wage": [5, 6], "nonfarm_self": [8, 9, 10, 11],
           "irregular_wage": [12], "salaried": [13], "domestic": [19], "other": [15, 20]}
CODE2SECTOR = {c: k for k, v in SECTORS.items() for c in v}
GBANDS = [-1, 4, 6, 8, 13]
GBAND_LABELS = ["0-4", "5-6", "7-8", "9+"]


# ----------------------------------------------------------------------------- inference helpers
def jk(d, fun):
    """R1-site delete-one jackknife; t(G-1). Returns pp."""
    sites = sorted(d.site.unique())
    est = fun(d)
    th = np.array([fun(d[d.site != s]) for s in sites]); G = len(sites)
    assert np.all(np.isfinite(th)), "jackknife replicate not finite"
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2)); q = stats.t.ppf(0.975, G - 1)
    return {"est_pp": float(100 * est), "se_pp": float(100 * se), "ci_pp": [float(100 * (est - q * se)), float(100 * (est + q * se))],
            "p_t": float(2 * stats.t.sf(abs(est / se), G - 1)) if se > 0 else None, "G": G}


def tost(r, margin_pp, G):
    """Equivalence test of r['est_pp'] within +/- margin (two one-sided t tests, df = G-1)."""
    t_lo = (r["est_pp"] + margin_pp) / r["se_pp"]; t_hi = (margin_pp - r["est_pp"]) / r["se_pp"]
    p = max(stats.t.sf(t_lo, G - 1), stats.t.sf(t_hi, G - 1))
    q = stats.t.ppf(0.95, G - 1)
    return {"margin_pp": margin_pp, "p_tost": float(p), "ci90_pp": [r["est_pp"] - q * r["se_pp"], r["est_pp"] + q * r["se_pp"]], "equivalent_at_5pct": bool(p < 0.05)}


def resid_mean(dd, xc, y_oc, y_yc, mask_fn=None):
    """Mean over YC rows of (y_yc - p), p from the OC LPM of y_oc on the main spec with site FE."""
    oc = (dd.yc == 0).to_numpy()
    assert not dd.loc[oc, y_oc].isna().any(), f"{y_oc} missing in the OC reference sample"
    p = g2.fit_lpm(dd, xc, y_oc, oc)
    r = dd[y_yc].to_numpy(float) - p
    m = ~oc & ~np.isnan(r)
    if mask_fn is not None:
        m &= mask_fn(dd).to_numpy()
    assert m.sum() > 0
    return r[m].mean()


# ----------------------------------------------------------------------------- data
def r7_path(country, cohort):
    p = gb.COUNTRY[country]["r7"]
    return p.parent / p.name.replace("ycch", f"{cohort}ch")


def counterfactual_vars(country, cohort):
    f = r7_path(country, cohort)
    cols = ["childid", "stewrkdr7", "steactnowrkr7", "stesmactr7", "stetypwrk1r7", "stetypwrk2r7", "typwrk12r7", "curredur7",
            "lst12frmr7", "lst12nhsr7", "lst12bsnr7"]
    r = pd.read_stata(f, convert_categoricals=False, columns=cols)
    o = pd.DataFrame({"childid": r.childid})
    o["work_cf"] = r.stewrkdr7.where(r.stewrkdr7.isin([0, 1])).astype(float)
    o["study_cf"] = np.where(o.work_cf == 0, (r.steactnowrkr7 == 1).astype(float), np.nan)
    o.loc[(o.work_cf == 0) & r.steactnowrkr7.isna(), "study_cf"] = np.nan
    o["neet_cf"] = np.where(o.work_cf == 1, 0.0, np.where(o.work_cf == 0, 1.0 - o.study_cf, np.nan))
    o["steact"] = r.steactnowrkr7
    # counterfactual activity type, for workers and non-workers alike
    worked = (r[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1)
    cf_type = np.where(o.work_cf != 1, np.nan,
                       np.where(~worked, r.stetypwrk2r7,
                                np.where(r.stesmactr7 == 0, r.stetypwrk1r7, np.where(r.stesmactr7 == 1, r.typwrk12r7, np.nan))))
    o["cf_sector"] = pd.Series(cf_type).map(CODE2SECTOR).where(pd.Series(cf_type).notna())
    o.loc[(o.work_cf == 1) & o.cf_sector.isna(), "cf_sector"] = "code_missing"
    o["act_type12"] = r.typwrk12r7
    o["curredur7"] = r.curredur7
    o["work12_file"] = worked.astype(float)
    return o


def ethiopia_sector_codes():
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False, columns=["CHILDCODE", "ACTMSTR5"])
    s5 = pd.DataFrame({"childid": r5.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6)), "act_type": r5.ACTMSTR5})
    r7 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False, columns=["childid", "typwrk12r7"])
    s7 = pd.DataFrame({"childid": r7.childid, "act_type": r7.typwrk12r7})
    s = pd.concat([s5, s7], ignore_index=True)
    assert not s.childid.duplicated().any(), "OC and YC child ids must not overlap"
    return s


# ----------------------------------------------------------------------------- S1
def s1_country(country):
    df = gb.build(country)
    sp = gc.main_spec(country); xc = sp.xcols
    d = gb.prepare(df, sp, "neet")
    cf = counterfactual_vars(country, "yc")
    d = d.merge(cf[["childid", "work_cf", "study_cf", "neet_cf", "steact", "cf_sector"]], on="childid", how="left")
    yc = d.yc == 1
    out = {"n_oc": int((~yc).sum()), "n_yc_E1_sample": int(yc.sum()), "n_yc_cf_observed": int((yc & d.neet_cf.notna()).sum()),
           "yc_work_cf_missing_or_NA": int((yc & d.work_cf.isna()).sum())}
    d["cf_ok"] = np.where(yc, d.neet_cf.notna(), True)
    dc = d[d.cf_ok].copy()
    dc["neet_cf_w"] = np.where(dc.yc == 1, ((dc.work_cf == 0) & (dc.enrolled == 0)).astype(float), np.nan)
    dc["ste_i"] = dc.neet - dc.neet_cf
    out["yc_rates_pct"] = {k: float(100 * dc[dc.yc == 1][k].mean()) for k in ("neet", "neet_cf", "neet_cf_w", "work12", "work_cf", "enrolled")}
    out["yc_study_cf_among_work_cf0_pct"] = float(100 * dc[(dc.yc == 1) & (dc.work_cf == 0)].study_cf.mean())
    # transitions actual -> counterfactual (YC)
    y1 = dc[dc.yc == 1]
    act = np.select([y1.neet == 1, (y1.work12 == 1) & (y1.enrolled == 1), y1.work12 == 1], ["NEET", "work+study", "work only"], "study only")
    cfs = np.select([y1.work_cf == 1, y1.study_cf == 1], ["would work", "would study (no work)"], "would be NEET")
    out["transition_actual_to_cf_counts"] = pd.crosstab(act, cfs).to_dict()
    out["attribution_diag_pct"] = {"NEET_saying_would_have_worked": float(100 * y1[y1.neet == 1].work_cf.mean()),
                                   "workers_saying_would_NOT_have_worked": float(100 * (1 - y1[y1.work12 == 1].work_cf.mean())),
                                   "workers_saying_would_not_work_and_study_instead": float(100 * ((y1.work12 == 1) & (y1.work_cf == 0) & (y1.study_cf == 1)).sum() / (y1.work12 == 1).sum())}
    # main estimands
    e1 = jk(dc, lambda dd: resid_mean(dd, xc, "neet", "neet"))
    e1cf = jk(dc, lambda dd: resid_mean(dd, xc, "neet", "neet_cf"))
    e1cfw = jk(dc, lambda dd: resid_mean(dd, xc, "neet", "neet_cf_w"))
    ste = jk(dc, lambda dd: dd[dd.yc == 1].ste_i.mean())
    out["E1_same_rows"] = e1
    out["E1_cf"] = {**e1cf, "tost": tost(e1cf, EQUIV_MARGIN_PP, e1cf["G"])}
    out["E1_cf_V1_work_channel_only"] = {**e1cfw, "tost": tost(e1cfw, EQUIV_MARGIN_PP, e1cfw["G"])}
    out["STE_neet"] = ste
    out["STE_share_of_E1"] = float(ste["est_pp"] / e1["est_pp"]) if abs(e1["est_pp"]) > 1e-9 else None
    # V2: missing counterfactual -> actual
    d2 = d.copy(); d2["neet_cf2"] = np.where(d2.yc == 1, d2.neet_cf.fillna(d2.neet), np.nan)
    out["E1_cf_V2_missing_as_actual"] = jk(d2, lambda dd: resid_mean(dd, xc, "neet", "neet_cf2"))
    out["E1_full_sample_check"] = jk(d, lambda dd: resid_mean(dd, xc, "neet", "neet"))
    # heterogeneity
    dc["gband"] = pd.cut(dc.grade15, GBANDS, labels=GBAND_LABELS).astype(str) if "grade15" in dc else "all"
    groups = {"men": lambda z: z.female == 0, "women": lambda z: z.female == 1,
              "urban15": lambda z: z.urban15 == 1, "rural15": lambda z: z.urban15 == 0}
    if "grade15" in xc:
        for g in GBAND_LABELS:
            groups[f"grade15_{g}"] = (lambda z, g=g: z.gband == g)
    het = {}
    for gname, fn in groups.items():
        n = int(((dc.yc == 1) & fn(dc)).sum())
        if n < 40:
            het[gname] = {"n_yc": n, "skipped": "n < 40"}
            continue
        het[gname] = {"n_yc": n,
                      "E1": jk(dc, lambda dd, fn=fn: resid_mean(dd, xc, "neet", "neet", fn)),
                      "E1_cf": jk(dc, lambda dd, fn=fn: resid_mean(dd, xc, "neet", "neet_cf", fn)),
                      "STE": jk(dc, lambda dd, fn=fn: dd[(dd.yc == 1) & fn(dd)].ste_i.mean())}
    out["heterogeneity"] = het
    rows = [(v["E1"]["est_pp"], v["STE"]["est_pp"], v["n_yc"]) for v in het.values() if "E1" in v]
    if len(rows) >= 3:
        a = np.array(rows)
        w = a[:, 2] / a[:, 2].sum()
        mx, my = np.sum(w * a[:, 0]), np.sum(w * a[:, 1])
        out["het_weighted_corr_E1_STE"] = float(np.sum(w * (a[:, 0] - mx) * (a[:, 1] - my)) / np.sqrt(np.sum(w * (a[:, 0] - mx) ** 2) * np.sum(w * (a[:, 1] - my) ** 2)))
    # subjective sector counterfactual (YC) and actual sector
    if country == "Ethiopia":
        y1 = dc[dc.yc == 1]
        out["cf_sector_shares_pct_of_all_yc"] = (100 * y1.cf_sector.value_counts() / len(y1)).round(2).to_dict()
        out["cf_inactive_activity_pct_of_all_yc"] = (100 * y1[y1.work_cf == 0].steact.map({1: "study", 2: "housewife", 3: "care", 4: "volunteer", 5: "other"}).value_counts() / len(y1)).round(2).to_dict()
    return out, dc, xc


def oc29_ste(country):
    con = pd.read_stata(gb.CON / gb.COUNTRY[country]["con"], convert_categoricals=False)
    site1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
    a = con[(con.yc == 0) & (con["round"] == 7) & (con.inround == 1)][["childid", "enrol", "chsex"]]
    cf = counterfactual_vars(country, "oc")
    m = a.merge(cf, on="childid", how="inner").merge(site1, on="childid", how="left")
    if gb.COUNTRY[country]["fulltime"]:
        m["enrolled"] = (m.curredur7 == 1).astype(float).where(m.curredur7.isin([0, 1, 2, 3]))
    else:
        m["enrolled"] = (m.enrol == 1).astype(float).where(m.enrol.notna() & (m.enrol < 77))
    m["neet"] = ((m.work12_file == 0) & (m.enrolled == 0)).astype(float).where(m.enrolled.notna())
    m = m.dropna(subset=["neet", "neet_cf", "site"])
    m["site"] = m.site.astype(int)
    m["ste_i"] = m.neet - m.neet_cf
    return {"n": int(len(m)), "neet_pct": float(100 * m.neet.mean()), "neet_cf_pct": float(100 * m.neet_cf.mean()),
            "work12_pct": float(100 * m.work12_file.mean()), "work_cf_pct": float(100 * m.work_cf.mean()),
            "STE_neet": jk(m, lambda dd: dd.ste_i.mean()),
            "by_sex_STE_pp": {s: float(100 * m[m.chsex == k].ste_i.mean()) for s, k in (("men", 1), ("women", 2))}}


# ----------------------------------------------------------------------------- S2 sector decomposition
def s2_sectors(dc, xc):
    sec = ethiopia_sector_codes()
    d = dc.merge(sec, on="childid", how="left")
    d["sector"] = d.act_type.map(CODE2SECTOR)
    d.loc[(d.work12 == 1) & d.sector.isna(), "sector"] = "code_missing"
    d.loc[d.work12 != 1, "sector"] = "not_working"
    keys = list(SECTORS) + ["code_missing"]
    for k in keys:
        d[f"s_{k}"] = ((d.work12 == 1) & (d.sector == k)).astype(float)
    assert np.allclose(d[[f"s_{k}" for k in keys]].sum(axis=1), d.work12), "sector indicators must sum to work12"
    out = {"shares_pct": {}, "E1_by_sector": {}}
    for k in keys:
        out["shares_pct"][k] = {"OC22": float(100 * d[d.yc == 0][f"s_{k}"].mean()), "YC22": float(100 * d[d.yc == 1][f"s_{k}"].mean())}
        out["E1_by_sector"][k] = jk(d, lambda dd, k=k: resid_mean(dd, xc, f"s_{k}", f"s_{k}"))
    out["E1_work12_total"] = jk(d, lambda dd: resid_mean(dd, xc, "work12", "work12"))
    out["sum_of_sector_E1_pp"] = float(sum(v["est_pp"] for v in out["E1_by_sector"].values()))
    # subjective: actual minus counterfactual sector share, YC
    y1 = d[d.yc == 1]
    out["STE_by_sector_pp"] = {k: float(100 * (y1[f"s_{k}"].mean() - (y1.cf_sector == k).mean())) for k in keys}
    out["caveat"] = "farm wording differs R5 vs R7 (A5); R7 adds codes 21/22, grouped in farm_self"
    return out


# ----------------------------------------------------------------------------- S3 price-quantity
def deflator_2016_to_2023():
    eth = CPI[(CPI.indicator == "FP.CPI.TOTL.ZG") & (CPI.country == "ETH")].set_index("year").value
    return float(np.prod([1 + eth[y] / 100 for y in range(2017, 2024)]))


def s3_wages(df_obs):
    defl = deflator_2016_to_2023()
    cid = lambda x: "ET" + str(int(x)).zfill(6)
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False, columns=["CHILDCODE", "ACTMSTR5"])
    a5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"].parent / "et_r5_occh_activity.dta", convert_categoricals=False)
    mr = a5.merge(r5, on="CHILDCODE")
    mr = mr[mr.ACTR5 == mr.ACTMSTR5].drop_duplicates("CHILDCODE")
    days5 = mr.ACTDYMTR5.where(mr.ACTDYMTR5.between(1, 31)); hrs5 = mr.ACTHRSR5.where(mr.ACTHRSR5.between(1, 24))
    mult5 = np.select([mr.HWPAIDR5 == 1, mr.HWPAIDR5 == 2, mr.HWPAIDR5 == 3, mr.HWPAIDR5 == 4, mr.HWPAIDR5 == 5],
                      [hrs5 * days5, days5, WEEKS_PER_MONTH, 1.0, 1 / 12], np.nan)
    e5 = pd.DataFrame({"childid": mr.CHILDCODE.map(cid), "employee": mr.ACTOWNR5.isin(EMPLOYEE_CODES),
                       "cash": mr.PYMRECR5.isin(CASH_CODES), "earn": mr.ERNCSHR5.where(mr.ERNCSHR5 > 0) * mult5, "period": mr.HWPAIDR5})
    r7 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False,
                       columns=["childid", "employer12r7", "frmpymtn12r7", "ntearncsh12r7", "prdpymnt12r7", "wrkdys12r7", "wrkwks12r7", "wrkhrs12r7"])
    days7 = r7.wrkdys12r7.where(r7.wrkdys12r7.between(1, 7)) * r7.wrkwks12r7.where(r7.wrkwks12r7.between(1, 5))
    hrs7 = r7.wrkhrs12r7.where(r7.wrkhrs12r7.between(1, 24))
    p = r7.prdpymnt12r7
    mult7 = np.select([p == 1, p == 2, p == 3, p == 4, p == 5, p == 7], [hrs7 * days7, days7, WEEKS_PER_MONTH, 1.0, 1 / 12, FORTNIGHTS_PER_MONTH], np.nan)
    e7 = pd.DataFrame({"childid": r7.childid, "employee": r7.employer12r7.isin(EMPLOYEE_CODES), "cash": r7.frmpymtn12r7.isin(CASH_CODES),
                       "earn": r7.ntearncsh12r7.where(r7.ntearncsh12r7 > 0) * mult7 / defl, "period": p})
    out = {"deflator": defl, "assumptions": {"weeks_per_month": WEEKS_PER_MONTH, "fortnights_per_month": FORTNIGHTS_PER_MONTH}}
    cells = {}
    for yc, e in ((0, e5), (1, e7)):
        base = df_obs[(df_obs.yc == yc) & (df_obs.observed22 == 1)][["childid", "site", "female", "work12"]]
        m = base.merge(e, on="childid", how="left")
        m["paid_employee"] = (m.employee.fillna(False) & m.cash.fillna(False) & (m.work12 == 1)).astype(float)
        m["learn"] = np.log(m.earn.where((m.paid_employee == 1) & (m.earn > 0)))
        cells[yc] = m
        lab = "OC22_2016" if yc == 0 else "YC22_2023_in_2016_Birr"
        w = m[m.learn.notna()]
        out[lab] = {"n_observed": int(len(m)), "paid_employee_share_pct": float(100 * m.paid_employee.mean()),
                    "n_with_earnings": int(len(w)), "median_monthly": float(np.exp(w.learn.median())),
                    "p25": float(np.exp(w.learn.quantile(.25))), "p75": float(np.exp(w.learn.quantile(.75))),
                    "pay_period_mix": w.period.value_counts(normalize=True).round(3).to_dict(),
                    "median_by_sex": {s: float(np.exp(w[w.female == k].learn.median())) for s, k in (("men", 0), ("women", 1)) if (w.female == k).sum() >= 15}}
    both = pd.concat([cells[0].assign(yc=0), cells[1].assign(yc=1)], ignore_index=True)
    out["employee_share_gap_pp"] = jk(both, lambda dd: dd[dd.yc == 1].paid_employee.mean() - dd[dd.yc == 0].paid_employee.mean())
    def lgap(dd):
        a, b = dd[(dd.yc == 0)].learn.dropna(), dd[(dd.yc == 1)].learn.dropna()
        return b.mean() - a.mean()
    g = jk(both, lgap)
    out["mean_log_wage_gap"] = {k: (v / 100 if k in ("est_pp", "se_pp") else ([x / 100 for x in v] if k == "ci_pp" else v)) for k, v in g.items()}
    out["mean_log_wage_gap"]["note"] = "log points (est_pp/100); YC minus OC, 2016 Birr"
    # Lee bounds: trim the group with the higher employee share
    s0, s1 = cells[0].paid_employee.mean(), cells[1].paid_employee.mean()
    hi, lo = (0, 1) if s0 > s1 else (1, 0)
    ptrim = (max(s0, s1) - min(s0, s1)) / max(s0, s1)
    wh = np.sort(cells[hi].learn.dropna().to_numpy()); k = int(np.floor(ptrim * len(wh)))
    lower_mean_hi, upper_mean_hi = wh[: len(wh) - k].mean(), wh[k:].mean()
    wl = cells[lo].learn.dropna().mean()
    if hi == 0:  # OC trimmed; gap = YC - OC
        bounds = [wl - upper_mean_hi, wl - lower_mean_hi]
    else:
        bounds = [lower_mean_hi - wl, upper_mean_hi - wl]
    out["lee_bounds_log_gap_YC_minus_OC"] = {"trim_fraction": float(ptrim), "trimmed_group": "OC" if hi == 0 else "YC", "bounds": [float(b) for b in bounds]}
    return out


# ----------------------------------------------------------------------------- S4 livelihood
def s4_livelihood(dc, xc):
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round", "aniany"])
    l15 = pd.concat([con[(con.yc == 0) & (con["round"] == 3)], con[(con.yc == 1) & (con["round"] == 5)]])[["childid", "aniany"]]
    d = dc.merge(l15, on="childid", how="left")
    d["livestock15"] = (d.aniany == 1).astype(float).where(d.aniany.isin([0, 1]))
    out = {"missing_livestock15": int(d.livestock15.isna().sum())}
    d = d.dropna(subset=["livestock15"])
    d["lgroup"] = np.where(d.urban15 == 1, "urban", np.where(d.livestock15 == 1, "rural_livestock", "rural_no_livestock"))
    out["shares_pct"] = {f"{g}_{'YC' if y else 'OC'}": float(100 * ((d.lgroup == g) & (d.yc == y)).sum() / (d.yc == y).sum())
                         for g in ("urban", "rural_livestock", "rural_no_livestock") for y in (0, 1)}
    out["urban_livestock_share_pct"] = {("YC" if y else "OC"): float(100 * d[(d.urban15 == 1) & (d.yc == y)].livestock15.mean()) for y in (0, 1)}
    for g in ("urban", "rural_livestock", "rural_no_livestock"):
        fn = lambda z, g=g: z.lgroup == g
        out[g] = {"n_yc": int(((d.yc == 1) & fn(d)).sum()), "E1": jk(d, lambda dd, fn=fn: resid_mean(dd, xc, "neet", "neet", fn)),
                  "STE": jk(d, lambda dd, fn=fn: dd[(dd.yc == 1) & fn(dd)].ste_i.mean())}
    out["contrast_rural_nolivestock_minus_livestock_E1"] = jk(d, lambda dd: resid_mean(dd, xc, "neet", "neet", lambda z: z.lgroup == "rural_no_livestock")
                                                                - resid_mean(dd, xc, "neet", "neet", lambda z: z.lgroup == "rural_livestock"))
    return out


# ----------------------------------------------------------------------------- S5 timeline
def s5_timeline():
    out = {}
    shocks = {"job_loss": "shkjblossr7", "food_price_up": "shkincfdr7", "input_price_up": "shkincprcr7"}
    for country in ("Ethiopia", "India", "Peru"):
        for cohort in ("yc", "oc"):
            f = r7_path(country, cohort)
            _, meta = pyreadstat.read_dta(f, metadataonly=True)
            lab = dict(zip(meta.column_names, meta.column_labels))
            first = lab["shkjblossyrr7_1"]
            expect = "2009" if country == "Ethiopia" else "2016"
            assert expect in first, f"year column 1 label unexpected for {country}: {first}"
            res = {}
            for name, v in shocks.items():
                yrs = [c for c in meta.column_names if c.startswith(v.replace("r7", "yrr7_"))]
                cols = [v] + yrs + ([v.replace("r7", "cnfr7")] if v.replace("r7", "cnfr7") in meta.column_names else [])
                r = pd.read_stata(f, convert_categoricals=False, columns=cols)
                valid = r[v].isin([0, 1]); N = int(valid.sum())
                by_year = {}
                for c in yrs:
                    k = int(c.split("_")[-1])
                    key = (f"EC{2008 + k}(~{2015 + k}/{str(2016 + k)[2:]})" if country == "Ethiopia" else str(2015 + k))
                    by_year[key] = float(100 * ((r[v] == 1) & (r[c] == 1)).sum() / N)
                cn = v.replace("r7", "cnfr7")
                res[name] = {"N": N, "ever_pct": float(100 * (r[v] == 1).sum() / N), "by_year_pct_of_all": by_year,
                             **({"conflict_attributed_pct_of_shocked": float(100 * (r[cn] == 1).sum() / max(1, (r[v] == 1).sum()))} if cn in r else {})}
            out[f"{country}_{cohort}"] = res
    # Ethiopia conflict module 17.1
    for cohort in ("yc", "oc"):
        r = pd.read_stata(r7_path("Ethiopia", cohort), convert_categoricals=False,
                          columns=["unwrkr7", "unwrkyr", "fdshrtgr7", "fdshrtgyr", "eduintr7", "eduintyr"])
        res = {}
        for item, yr in (("unwrkr7", "unwrkyr"), ("fdshrtgr7", "fdshrtgyr"), ("eduintr7", "eduintyr")):
            valid = r[item].isin([0, 1])
            res[item] = {"N": int(valid.sum()), "yes_pct": float(100 * (r[item] == 1).sum() / valid.sum()),
                         "first_year_pct_of_yes": {f"EC{2012 + int(k)}": float(100 * v) for k, v in r.loc[r[item] == 1, yr].value_counts(normalize=True).sort_index().items() if k in (1, 2, 3, 4)}}
        out[f"Ethiopia_{cohort}_conflict_module"] = res
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    res = {"prespecified_in_docstring": True, "deviation": "D22 shift-share demoted to appendix (see docstring)"}
    dc_eth, xc_eth = None, None
    for country in ("Ethiopia", "India", "Peru"):
        o, dc, xc = s1_country(country)
        res[f"S1_{country}_YC"] = o
        res[f"S1_{country}_OC29"] = oc29_ste(country)
        if country == "Ethiopia":
            dc_eth, xc_eth = dc, xc
    res["S2_sector_decomposition_Ethiopia"] = s2_sectors(dc_eth, xc_eth)
    res["S3_price_quantity_Ethiopia"] = s3_wages(gb.build("Ethiopia"))
    res["S4_livelihood_Ethiopia"] = s4_livelihood(dc_eth, xc_eth)
    res["S5_shock_timeline"] = s5_timeline()
    (OUT / "causal_why_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
