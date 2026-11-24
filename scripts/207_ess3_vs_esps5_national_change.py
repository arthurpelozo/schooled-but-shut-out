"""National before/after, ESS3 2015/16 vs ESPS-5 2021/22 (ANALYSIS_LOG #43). PRE-SPECIFIED BEFORE COMPUTING (20 Nov 2026).

Comparability audit (done first, documented here):
  - Work is NOT comparable across the waves.
    ESS3 asks hours by activity in the last 7 days; ESPS-5 uses yes/no screens.
    ESS3 household interviews were in Feb-Mar 2016 (dry season); ESPS-5 urban and household visits were
    in Apr-Jun 2022.
    At-work employment at 20-24: ESS3 46.4%, ESPS-5 54.5%. This RISES, the opposite of ILOSTAT LFS
    (77.6% in 2013 -> 59.9% in 2021), and both are far below the LFS levels.
    So no employment or NEET change is interpreted; the labour figures are reported only as a check.
  - Education IS comparable: identical code lists (highest grade 0-35, 93-99), the same 'currently
    attending' question, and the same reason list for not attending (2 = awaiting admission).
Sample: household members aged 20-24 (robustness 21-23), both waves, EXCLUDING Tigray (not covered by
ESPS-5). Weights pw_w3 / pw_w5. EA-clustered SEs; waves are independent samples, so SE_diff =
sqrt(se1^2 + se2^2).
Education bands as in 205: none | G1-8 | G9-11 | G12 complete, no post-secondary | TVET/certificate/
diploma | college/university.
V1  Band shares, 2015/16 vs 2021/22. Prediction P4(i) (later, harsher gate): the share in 'G12
    complete, no post-secondary' RISES.
V2  The waiting stock: share of all 20-24 not attending school AND giving 'awaiting admission' as the
    reason; the same among G12-only. Prediction: it rises.
V3  Currently attending school (enrolment) at 20-24, by band.
V4  (Check only, not interpreted) at-work employment and NEET by band in both waves.
Aggregates only; licensed data never written out.
"""
from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
W3 = ROOT / "data_raw/restricted/lsms_ess3/extracted_w3/Household"
W5 = ROOT / "data_raw/restricted/lsms_esps5/extracted_w5"
OUT = ROOT / "results"
BANDS = ["none", "G1-8", "G9-11", "G12 no post-sec", "TVET/cert/diploma", "college/university"]
TIGRAY = 1


def band(ever, grade, never_code):
    c = grade
    out = np.select([ever == never_code, c.isin([0, 93, 94, 95, 96, 98]), c.between(1, 8), c.between(9, 11) | c.isin([21, 22, 23]),
                     c.isin([12, 24]), c.isin([13, 14, 17, 25, 26, 27, 28, 29, 30]), c.isin([15, 16, 18, 19, 20, 31, 32, 33, 34, 35])],
                    ["none", "none", "G1-8", "G9-11", "G12 no post-sec", "TVET/cert/diploma", "college/university"], "missing")
    return pd.Series(out, index=c.index).replace("missing", np.nan)


def wave3():
    r = pd.read_stata(W3 / "sect1_hh_w3.dta", convert_categoricals=False, columns=["household_id2", "individual_id2", "hh_s1q03", "hh_s1q04a", "saq01"])
    e = pd.read_stata(W3 / "sect2_hh_w3.dta", convert_categoricals=False, columns=["household_id2", "individual_id2", "hh_s2q03", "hh_s2q05", "hh_s2q06", "hh_s2q07"])
    l = pd.read_stata(W3 / "sect4_hh_w3.dta", convert_categoricals=False, columns=["household_id2", "individual_id2", "hh_s4q01", "hh_s4q04", "hh_s4q05", "hh_s4q06", "hh_s4q07", "pw_w3", "ea_id2"])
    d = l.merge(r, on=["household_id2", "individual_id2"], how="inner").merge(e, on=["household_id2", "individual_id2"], how="left")
    d = d[d.hh_s4q01 == "X"]
    o = pd.DataFrame({"wave": "2015/16", "w": d.pw_w3, "ea": d.ea_id2.astype(str), "age": d.hh_s1q04a, "region": d.saq01, "female": (d.hh_s1q03 == 2).astype(float)})
    o["band"] = band(d.hh_s2q03, d.hh_s2q05, 2)
    o["enrolled"] = (d.hh_s2q06 == 1).astype(float).where(d.hh_s2q06.isin([1, 2]))
    o["awaiting"] = ((d.hh_s2q06 == 2) & (d.hh_s2q07 == 2)).astype(float).where(d.hh_s2q06.isin([1, 2]))
    o.loc[d.hh_s2q03.to_numpy() == 2, ["enrolled", "awaiting"]] = 0.0  # AUDIT FIX X7: never attended -> not enrolled, not awaiting (kept in denominators)
    o["atwork"] = (d[["hh_s4q04", "hh_s4q05", "hh_s4q06", "hh_s4q07"]].fillna(0) > 0).any(axis=1).astype(float)
    return o


def wave5():
    r = pd.read_stata(W5 / "sect1_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "s1q02", "s1q03a", "saq01", "ea_id"])
    e = pd.read_stata(W5 / "sect2_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "s2q04", "s2q06", "s2q07", "s2q08"])
    l = pd.read_stata(W5 / "sect4_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "s4q00", "s4q05", "s4q08", "s4q10", "s4q12", "pw_w5"])
    d = l.merge(r, on=["household_id", "individual_id"], how="inner").merge(e, on=["household_id", "individual_id"], how="left")
    d = d[d.s4q00 == 1]
    o = pd.DataFrame({"wave": "2021/22", "w": d.pw_w5, "ea": d.ea_id.astype(str), "age": d.s1q03a, "region": d.saq01, "female": (d.s1q02 == 2).astype(float)})
    o["band"] = band(d.s2q04, d.s2q06, 2)
    o["enrolled"] = (d.s2q07 == 1).astype(float).where(d.s2q07.isin([1, 2]))
    o["awaiting"] = ((d.s2q07 == 2) & (d.s2q08 == 2)).astype(float).where(d.s2q07.isin([1, 2]))
    o.loc[d.s2q04.to_numpy() == 2, ["enrolled", "awaiting"]] = 0.0  # AUDIT FIX X7
    o["atwork"] = (d[["s4q05", "s4q08", "s4q10", "s4q12"]] == 1).any(axis=1).astype(float)
    return o


def wm(g, y):
    g = g.dropna(subset=[y]); w = g.w.to_numpy(float); v = g[y].to_numpy(float)
    m = np.sum(w * v) / np.sum(w); s = pd.Series(w * (v - m)).groupby(g.ea.to_numpy()).sum().to_numpy(); G = len(s)
    if len(g) < 30 or G < 10:
        return {"pct": float(100 * m) if len(g) else None, "se": None, "n": int(len(g)), "note": "too small for inference"}
    se = np.sqrt(G / (G - 1) * np.sum(s ** 2)) / np.sum(w)
    return {"pct": float(100 * m), "se": float(100 * se), "n": int(len(g)), "clusters": int(G)}


def diff(a, b):
    if a.get("se") is None or b.get("se") is None:
        return {"diff_pp": None, "note": "too small"}
    dd = b["pct"] - a["pct"]; se = np.sqrt(a["se"] ** 2 + b["se"] ** 2)
    return {"diff_pp": float(dd), "ci": [float(dd - 1.96 * se), float(dd + 1.96 * se)], "p": float(2 * stats.norm.sf(abs(dd / se)))}


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d = pd.concat([wave3(), wave5()], ignore_index=True)
    d = d[d.region != TIGRAY]
    for b in BANDS:
        d[f"b_{b}"] = (d.band == b).astype(float).where(d.band.notna())
    d["neet"] = ((d.atwork == 0) & (d.enrolled == 0)).astype(float).where(d.enrolled.notna())
    res = {"prespecified_in_docstring": True, "comparability": "education comparable; work NOT comparable (instrument and season)"}
    for lab, lo, hi in (("age20_24", 20, 24), ("age21_23", 21, 23)):
        y = d[d.age.between(lo, hi)]
        a, b = y[y.wave == "2015/16"], y[y.wave == "2021/22"]
        out = {"n": {"2015/16": int(len(a)), "2021/22": int(len(b))}, "band_missing": {"2015/16": int(a.band.isna().sum()), "2021/22": int(b.band.isna().sum())}}
        out["V1_band_shares"] = {bd: {"2015/16": wm(a, f"b_{bd}"), "2021/22": wm(b, f"b_{bd}"), "change": diff(wm(a, f"b_{bd}"), wm(b, f"b_{bd}"))} for bd in BANDS}
        out["V2_awaiting_admission_all"] = {"2015/16": wm(a, "awaiting"), "2021/22": wm(b, "awaiting"), "change": diff(wm(a, "awaiting"), wm(b, "awaiting"))}
        ga, gb_ = a[a.band == "G12 no post-sec"], b[b.band == "G12 no post-sec"]
        out["V2_awaiting_admission_G12only"] = {"2015/16": wm(ga, "awaiting"), "2021/22": wm(gb_, "awaiting"), "change": diff(wm(ga, "awaiting"), wm(gb_, "awaiting"))}
        out["V3_enrolled"] = {"all": {"2015/16": wm(a, "enrolled"), "2021/22": wm(b, "enrolled")},
                              **{bd: {"2015/16": wm(a[a.band == bd], "enrolled"), "2021/22": wm(b[b.band == bd], "enrolled")} for bd in BANDS}}
        out["V4_CHECK_ONLY_not_comparable"] = {"atwork": {"2015/16": wm(a, "atwork"), "2021/22": wm(b, "atwork")},
                                               "neet": {"2015/16": wm(a, "neet"), "2021/22": wm(b, "neet")},
                                               "neet_by_band": {bd: {"2015/16": wm(a[a.band == bd], "neet"), "2021/22": wm(b[b.band == bd], "neet")} for bd in BANDS}}
        res[lab] = out
    (OUT / "ess3_vs_esps5_national_change_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
