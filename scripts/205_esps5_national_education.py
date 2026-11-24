"""ED-7 (partial): national cross-section, LSMS-ISA ESPS-5 2021/22 (ANALYSIS_LOG #40).
PRE-SPECIFIED HERE BEFORE ANY YOUTH RESULT WAS COMPUTED (20 Nov 2026). Done so far: the replication only.
ESS4 2018/19 microdata are not available, so there is no panel change; this tests whether
the Young Lives education patterns hold in a nationally representative sample (excluding Tigray and
insecure EAs).

Replication check (done before this file): household non-farm enterprise ownership 26.8% (report 27%),
urban 47.7% (48%). Employment age 7+: 57.4% with temporarily absent included (report 56%); men 68.2
('seven out of ten'), women 46.7 ('less than half'). Definitions follow those checks.

Definitions:
  employed7 = worked in the last 7 days (s4q05 farm, s4q08 own account or household business, s4q10
              casual, s4q12 paid) OR temporarily absent with an activity to return to (s4q17 == 1).
              s4q33 is 12-month WAGE employment (7-day workers answer 'no'), so 12-month any-work NEET
              cannot be built. Hence the ILO 7-day NEET, compared with Young Lives' LAST-WEEK NEET.
  enrolled  = currently attending school in 2021/22 (s2q07 == 1).
  NEET7     = not employed7 and not enrolled.
  Education band (s2q06; never attended s2q04 == 2 -> 'none'):
    none: never attended, 0, 93-98 | G1-8: 1-8 | G9-11: 9-11, 21-23 | G12 complete, no post-secondary:
    12, 24 | TVET/certificate/diploma: 13, 14, 17, 25-30 | college/university: 15, 16, 18-20, 31-35 |
    99 -> missing.
Population: current members aged 20-24 (main) and 21-23 (the Young Lives age band, robustness), with
  section-4 interview (s4q00 == 1). Weights pw_w5. SEs: cluster-robust by EA (weighted OLS on band
  dummies, CR1).
N1  NEET7 by education band (and by sex). Prediction (national replication of A17): the highest NEET
    is in 'G12 complete, no post-secondary'.
N2  The education queue: among 20-24 NEET with G12 and no post-secondary, the main reason for not
    being in school (s2q08; 2 = awaiting admission) and plans to attend next year (s2q19, where asked).
N3  Demand vs supply among NEET, by band: searched in the last 4 weeks (s4q24); wants work (s4q27);
    available (s4q29); main reason for not searching (s4q28: 5 = no jobs in area, 6 = no jobs matching
    skills; 8 = studies; 9 = family responsibilities).
N4  Own-account / household-business work (s4q08) by age group (15-19, 20-24, 25-29, 30-49, 50+),
    urban and rural: is youth work less own-account than adult work? (Descriptive cross-section.)
N5  Young Lives comparison: YC at 22 (2023) last-week NEET by the closest bands (from script 203's
    band22), shape only (YL is a pro-poor sample).
N6  Descriptive: NEET7 at 20-24 in Amhara and Afar (conflict-affected 2021-22) vs other regions.
    Confounded by region; no causal reading.
Aggregates only; licensed data are never written out.
"""
from pathlib import Path
import importlib.util
import json
import warnings
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data_raw/restricted/lsms_esps5/extracted_w5"
OUT = ROOT / "results"
BANDS = ["none", "G1-8", "G9-11", "G12 no post-sec", "TVET/cert/diploma", "college/university"]


def band(s2q04, s2q06):
    c = s2q06
    out = np.select([s2q04 == 2, c.isin([0, 93, 94, 95, 96, 98]), c.between(1, 8), c.between(9, 11) | c.isin([21, 22, 23]),
                     c.isin([12, 24]), c.isin([13, 14, 17, 25, 26, 27, 28, 29, 30]), c.isin([15, 16, 18, 19, 20, 31, 32, 33, 34, 35])],
                    ["none", "none", "G1-8", "G9-11", "G12 no post-sec", "TVET/cert/diploma", "college/university"], "missing")
    return pd.Series(out, index=c.index).replace("missing", np.nan)


def build():
    r = pd.read_stata(D / "sect1_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "ea_id", "saq01", "saq14", "pw_w5", "s1q02", "s1q03a", "s1q05"])
    e = pd.read_stata(D / "sect2_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "s2q04", "s2q06", "s2q07", "s2q08", "s2q19"])
    l = pd.read_stata(D / "sect4_hh_w5.dta", convert_categoricals=False,
                      columns=["household_id", "individual_id", "s4q00", "s4q05", "s4q08", "s4q10", "s4q12", "s4q17", "s4q24", "s4q27", "s4q28", "s4q29"])
    d = l.merge(r, on=["household_id", "individual_id"], how="left").merge(e, on=["household_id", "individual_id"], how="left")
    d = d[d.s4q00 == 1].copy()
    assert d.pw_w5.notna().all() and d.s1q03a.notna().all()
    d["employed7"] = ((d[["s4q05", "s4q08", "s4q10", "s4q12"]] == 1).any(axis=1) | (d.s4q17 == 1)).astype(float)
    d["enrolled"] = (d.s2q07 == 1).astype(float).where(d.s2q07.isin([1, 2]))
    d.loc[d.s2q04 == 2, "enrolled"] = 0.0  # AUDIT FIX X7 (ANALYSIS_LOG #48): never-attended youth are not enrolled (the item is asked only of the ever-attended)
    d["neet7"] = ((d.employed7 == 0) & (d.enrolled == 0)).astype(float).where(d.enrolled.notna())
    d["band"] = band(d.s2q04, d.s2q06)
    d["female"] = (d.s1q02 == 2).astype(float)
    d["urban"] = (d.saq14 == 2).astype(float)
    d["ownacct"] = (d.s4q08 == 1).astype(float)
    return d


def wmean_ci(g, y):
    """Weighted mean with EA-clustered SE (CR1 on an intercept-only WLS)."""
    g = g.dropna(subset=[y]); w = g.pw_w5.to_numpy(float); yv = g[y].to_numpy(float)
    m = np.sum(w * yv) / np.sum(w); e = yv - m
    s = pd.Series(w * e).groupby(g.ea_id.to_numpy()).sum().to_numpy(); G = len(s)
    if len(g) < 30 or G < 10:  # small-cell rule (pre-specified >= 30 obs; clusters added after a 1-cluster cell crashed the SE)
        return {"pct": float(100 * m) if len(g) else None, "ci": None, "n": int(len(g)), "clusters": int(G), "note": "too small for inference"}
    se = np.sqrt(G / (G - 1) * np.sum(s ** 2)) / np.sum(w)
    q = stats.norm.ppf(0.975)
    return {"pct": float(100 * m), "ci": [float(100 * (m - q * se)), float(100 * (m + q * se))], "n": int(len(g)), "clusters": int(G)}


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d = build()
    res = {"prespecified_in_docstring": True}
    for lab, lo, hi in (("age20_24", 20, 24), ("age21_23", 21, 23)):
        y = d[d.s1q03a.between(lo, hi)]
        res[f"N1_{lab}"] = {"band_missing": int(y.band.isna().sum()), "all": wmean_ci(y, "neet7"),
                            "band_share_pct": {b: float(100 * np.average(y.band == b, weights=y.pw_w5)) for b in BANDS},
                            "by_band": {b: wmean_ci(y[y.band == b], "neet7") for b in BANDS if (y.band == b).sum() >= 30},
                            "by_band_women": {b: wmean_ci(y[(y.band == b) & (y.female == 1)], "neet7") for b in BANDS if ((y.band == b) & (y.female == 1)).sum() >= 30},
                            "by_band_men": {b: wmean_ci(y[(y.band == b) & (y.female == 0)], "neet7") for b in BANDS if ((y.band == b) & (y.female == 0)).sum() >= 30}}
    y = d[d.s1q03a.between(20, 24)]
    q = y[(y.band == "G12 no post-sec") & (y.neet7 == 1)]
    lab8 = {1: "had enough schooling", 2: "awaiting admission", 3: "no school/teachers", 4: "no time/interest", 5: "lack of money", 6: "marital obligation",
            7: "sickness", 8: "disability", 11: "too old", 12: "domestic obligation", 13: "conflict", 14: "other", 15: "pregnancy", 17: "communal", 18: "COVID worry"}
    res["N2_G12_no_postsec_NEET"] = {"n": int(len(q)), "reason_not_in_school_wpct": {lab8.get(int(k), str(k)): float(100 * v) for k, v in q.groupby("s2q08").pw_w5.sum().div(q.pw_w5.sum()).items()},
                                     "plans_attend_next_year_asked_n": int(q.s2q19.notna().sum()),
                                     "plans_attend_next_year_wpct": float(100 * np.average(q.s2q19.dropna() == 1, weights=q.loc[q.s2q19.notna(), "pw_w5"])) if q.s2q19.notna().sum() >= 10 else None}
    lab28 = {1: "waiting results of search", 2: "awaiting recall", 3: "waiting season", 4: "waiting to start job/business", 5: "no jobs in area", 6: "no jobs matching skills",
             7: "too young/old", 8: "in studies/training", 9: "family responsibilities", 10: "own-use agriculture", 11: "illness/disability", 12: "retired/other income", 13: "other"}
    n3 = {}
    for b in BANDS + ["all"]:
        g = y[(y.neet7 == 1) & ((y.band == b) if b != "all" else True)]
        if len(g) < 30:
            continue
        rs = g.dropna(subset=["s4q28"])
        n3[b] = {"n": int(len(g)), "searched_4wk_wpct": float(100 * np.average(g.s4q24 == 1, weights=g.pw_w5)),
                 "wants_work_wpct": float(100 * np.average(g.s4q27 == 1, weights=g.pw_w5)) if g.s4q27.notna().any() else None,
                 "available_wpct": float(100 * np.average(g.s4q29 == 1, weights=g.pw_w5)) if g.s4q29.notna().any() else None,
                 "reason_not_searching_wpct": {lab28.get(int(k), str(k)): float(100 * v) for k, v in rs.groupby("s4q28").pw_w5.sum().div(rs.pw_w5.sum()).items()} if len(rs) >= 20 else None}
    res["N3_NEET_search_and_reasons_20_24"] = n3
    d["agegrp"] = pd.cut(d.s1q03a, [14, 19, 24, 29, 49, 200], labels=["15-19", "20-24", "25-29", "30-49", "50+"]).astype(str)
    res["N4_ownaccount_by_age"] = {f"{a}_{'urban' if u else 'rural'}": {"ownacct_pct_of_all": wmean_ci(d[(d.agegrp == a) & (d.urban == u)], "ownacct")["pct"],
                                                                     "ownacct_pct_of_employed": wmean_ci(d[(d.agegrp == a) & (d.urban == u) & (d.employed7 == 1)], "ownacct")["pct"]}
                                   for a in ["15-19", "20-24", "25-29", "30-49", "50+"] for u in (0, 1)}
    res["N6_region_20_24"] = {"Amhara_Afar": wmean_ci(y[y.saq01.isin([2, 3])], "neet7"), "other_regions": wmean_ci(y[~y.saq01.isin([2, 3])], "neet7")}
    # N5 Young Lives comparison (last-week NEET, YC 22, bands from script 203)
    s = importlib.util.spec_from_file_location("ed", ROOT / "scripts/203_education_storyline.py"); ed = importlib.util.module_from_spec(s); s.loader.exec_module(ed)
    s1 = importlib.util.spec_from_file_location("s170", ROOT / "scripts/170_gateA_official_outcomes.py"); s170 = importlib.util.module_from_spec(s1); s1.loader.exec_module(s170)
    yl, _ = ed.build()
    lw = s170.r7("yc")[["childid", "work_lastweek"]]
    yl = yl[yl.yc == 1].merge(lw, on="childid", how="left")
    yl["neet_lw"] = ((yl.work_lastweek == 0) & (yl.enrolled == 0)).astype(float).where(yl.work_lastweek.notna())
    m = {"G8 or less": "G1-8 (+none)", "G9-11": "G9-11", "G12 reached": "G12 no post-sec", "TVET only": "TVET/cert/diploma", "university": "college/university"}
    res["N5_YoungLives_YC22_lastweek_NEET_pct"] = {m[b]: {"pct": float(100 * yl[yl.band22 == b].neet_lw.mean()), "n": int(yl[(yl.band22 == b)].neet_lw.notna().sum())} for b in m}
    (OUT / "esps5_national_education_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
