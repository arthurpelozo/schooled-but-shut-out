"""Nigeria external test, GHS-Panel W4 (2018/19) vs W5 (2023/24) (ANALYSIS_LOG #45). PRE-SPECIFIED BEFORE COMPUTING (20 Nov 2026).

Question: outside Ethiopia, (Q1) does schooling insure youth against an aggregate shock, and (exposure)
does schooling move youth into the work that contracts? Nigeria 2018/19 -> 2023/24 spans COVID-19 and
the 2023 fuel-subsidy removal, naira devaluation and inflation.
Comparability audit (done first):
  - ILOSTAT's Nigeria LFS series breaks in 2022 (NEET 20-24: 32.5 in 2019 -> 15.6 in 2023; employment
    51 -> 71). No national benchmark for CHANGE exists. The 2019 ILO level (NEET 20-24 = 32.5%) is used
    only as a level check for W4.
  - GHS-Panel W5 uses the ICLS-19-style labour module with extra probes (s4aq15/16). Harmonised to the
    W4 core items:
      W4 (sect3a_harvest): wage s3q4, household farm s3q5, own account or household business s3q6,
        has a job to return to s3q8a.
      W5 (sect4a_harvest): wage s4aq4, operate/help non-farm business s4aq6/s4aq8, work/help farm
        s4aq10/s4aq11, absent s4aq22a/s4aq22b.
    Probes are excluded (included only as a robustness check). Apprenticeship is excluded in both.
  - Same visit and season: post-harvest, Jan 2019 vs Feb-Mar 2024. Education module sect2_harvest in
    both waves (same level codes).
  - 'Awaiting admission' is NOT comparable: the W4 reason refers to 2017/18 non-attendance, the W5
    reason to current non-attendance. Not used.
Sample: completed household interviews (interview_result == 1); members aged 20-24 by the PLANTING-visit age (W4 Jul-Sep 2018; W5 Jul-Sep 2023) and present in
the post-harvest labour and education modules; cross-section household weights (wt_wave4;
wt_cross_wave5); clusters = state x LGA x EA. The waves share panel households, so treating them as
independent is conservative for differences.
Definitions:
  work7 = any core item or temporarily absent; farm7, nonfarm7 the corresponding core items;
  enrolled = currently attending (s2aq13a / s2q11); NEET7 = not work7 and not enrolled.
  Education band (highest level completed): none (never attended, 0-3, 51-52, 61-64) | primary (11-16)
  | junior secondary (21-23, 33) | senior secondary incomplete (24-25) | senior secondary complete, no
  post-secondary (26-28, 321) | post-secondary (31, 34, 35, 41, 43, 322, 411, 412, 421-424).
NG1 (Q1, insurance): NEET7 and work7 by band in both waves; change with a 95% CI. Under an aggregate
    shock with no insurance from schooling: NEET rises in every band, not only the least educated.
NG2 (exposure): (a) W4 non-farm share of the employed by band (allocation; slope across bands); (b)
    change in farm7 and nonfarm7 rates (all 20-24); (c) shift-share predicted change in work7 by band =
    s_g,farm x rho_farm + s_g,nonfarm x rho_nonfarm, with rho the proportional change of each activity
    for all 20-24, compared with the actual change. Exposure is supported if more-schooled bands are
    more non-farm AND non-farm work fell more than farm work AND the predicted loss rises with schooling.
NG3 Descriptive: NEET of senior-secondary completers without post-secondary vs other bands, both waves.
Robustness: ages 21-23; W5 probes included.
Aggregates only; licensed data never written out.
"""
from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd
import pyreadstat
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "data_raw/restricted/lsms_nga_ghsp"
OUT = ROOT / "results"
BANDS = ["none", "primary", "junior sec", "senior sec incomplete", "senior sec complete, no post-sec", "post-secondary"]


def rd(path, cols):
    try:
        return pd.read_stata(path, convert_categoricals=False, columns=cols)
    except UnicodeDecodeError:
        d, _ = pyreadstat.read_dta(str(path), usecols=cols, encoding="latin1")
        return d


def band(ever, lvl):
    c = lvl
    out = np.select([ever == 2, c.isin([0, 1, 2, 3, 51, 52, 61, 62, 63, 64]), c.between(11, 16), c.isin([21, 22, 23, 33]), c.isin([24, 25]),
                     c.isin([26, 27, 28, 321]), c.isin([31, 34, 35, 41, 43, 322, 411, 412, 421, 422, 423, 424])],
                    ["none", "none", "primary", "junior sec", "senior sec incomplete", "senior sec complete, no post-sec", "post-secondary"], "missing")
    return pd.Series(out, index=c.index).replace("missing", np.nan)


def wave(w):
    k = ["hhid", "indiv"]
    if w == 4:
        age = rd(B / "w4/sect1_plantingw4.dta", k + ["s1q6"]).rename(columns={"s1q6": "age"})
        hh = rd(B / "w4/secta_harvestw4.dta", ["hhid", "wt_wave4", "state", "lga", "ea", "interview_result"]).rename(columns={"wt_wave4": "w"})
        e = rd(B / "w4/sect2_harvestw4.dta", k + ["s2aq6", "s2aq9", "s2aq13a"]).rename(columns={"s2aq6": "ever", "s2aq9": "lvl", "s2aq13a": "att"})
        l = rd(B / "w4/sect3a_harvestw4.dta", k + ["s3q1", "s3q4", "s3q5", "s3q6", "s3q8a"])
        l["farm7"] = (l.s3q5 == 1).astype(float); l["nonfarm7"] = ((l.s3q4 == 1) | (l.s3q6 == 1)).astype(float)
        l["absent"] = (l.s3q8a == 1).astype(float); l["probe"] = 0.0; l["elig"] = l.s3q1 == 1
    else:
        age = rd(B / "w5/sect1_plantingw5.dta", k + ["s1q6"]).rename(columns={"s1q6": "age"})
        hh = rd(B / "w5/secta_harvestw5.dta", ["hhid", "wt_cross_wave5", "state", "lga", "ea", "interview_result"]).rename(columns={"wt_cross_wave5": "w"})
        e = rd(B / "w5/sect2_harvestw5.dta", k + ["s2q6", "s2q9", "s2q11"]).rename(columns={"s2q6": "ever", "s2q9": "lvl", "s2q11": "att"})
        l = rd(B / "w5/sect4a_harvestw5.dta", k + ["s4aq1", "s4aq4", "s4aq6", "s4aq8", "s4aq10", "s4aq11", "s4aq15", "s4aq16", "s4aq22a", "s4aq22b"])
        l["farm7"] = ((l.s4aq10 == 1) | (l.s4aq11 == 1)).astype(float); l["nonfarm7"] = ((l.s4aq4 == 1) | (l.s4aq6 == 1) | (l.s4aq8 == 1)).astype(float)
        l["absent"] = ((l.s4aq22a == 1) | (l.s4aq22b == 1)).astype(float); l["probe"] = ((l.s4aq15 == 1) | (l.s4aq16 == 1)).astype(float); l["elig"] = l.s4aq1 == 1
    hh = hh[hh.interview_result == 1].drop(columns="interview_result")  # completed household interviews only (all unweighted households are incomplete)
    d = l[l.elig][k + ["farm7", "nonfarm7", "absent", "probe"]].merge(e, on=k, how="inner").merge(age, on=k, how="left").merge(hh, on="hhid", how="inner")
    assert d.w.notna().all(), "missing cross-section weight"
    d["wave"] = "2018/19" if w == 4 else "2023/24"
    d["cl"] = d.state.astype(str) + "_" + d.lga.astype(str) + "_" + d.ea.astype(str)
    d["work7"] = ((d.farm7 == 1) | (d.nonfarm7 == 1) | (d.absent == 1)).astype(float)
    d["work7_probe"] = ((d.work7 == 1) | (d.probe == 1)).astype(float)
    d["enrolled"] = (d.att == 1).astype(float).where(d.att.isin([1, 2]))
    d.loc[d.ever == 2, "enrolled"] = 0.0
    d["neet7"] = ((d.work7 == 0) & (d.enrolled == 0)).astype(float).where(d.enrolled.notna())
    d["neet7_probe"] = ((d.work7_probe == 0) & (d.enrolled == 0)).astype(float).where(d.enrolled.notna())
    d["band"] = band(d.ever, d.lvl)
    return d


def wm(g, y):
    g = g.dropna(subset=[y]); w = g.w.to_numpy(float); v = g[y].to_numpy(float)
    if len(g) == 0:
        return {"pct": None, "se": None, "n": 0}
    m = np.sum(w * v) / np.sum(w); s = pd.Series(w * (v - m)).groupby(g.cl.to_numpy()).sum().to_numpy(); G = len(s)
    if len(g) < 30 or G < 10:
        return {"pct": float(100 * m), "se": None, "n": int(len(g)), "note": "too small for inference"}
    return {"pct": float(100 * m), "se": float(100 * np.sqrt(G / (G - 1) * np.sum(s ** 2)) / np.sum(w)), "n": int(len(g)), "clusters": int(G)}


def diff(a, b):
    if a.get("se") is None or b.get("se") is None:
        return {"diff_pp": None}
    dd = b["pct"] - a["pct"]; se = np.sqrt(a["se"] ** 2 + b["se"] ** 2)
    return {"diff_pp": float(dd), "ci": [float(dd - 1.96 * se), float(dd + 1.96 * se)], "p": float(2 * stats.norm.sf(abs(dd / se)))}


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d = pd.concat([wave(4), wave(5)], ignore_index=True)
    res = {"prespecified_in_docstring": True, "ilo_level_check_2019_NEET_20_24": 32.5}
    for lab, lo, hi in (("age20_24", 20, 24), ("age21_23", 21, 23)):
        y = d[d.age.between(lo, hi)]
        a, b = y[y.wave == "2018/19"], y[y.wave == "2023/24"]
        out = {"n": {"2018/19": int(len(a)), "2023/24": int(len(b))}, "band_missing": {"2018/19": int(a.band.isna().sum()), "2023/24": int(b.band.isna().sum())}}
        out["band_share_pct"] = {bd: {"2018/19": float(100 * np.average(a.band == bd, weights=a.w)), "2023/24": float(100 * np.average(b.band == bd, weights=b.w))} for bd in BANDS}
        for v in ("neet7", "work7", "neet7_probe", "farm7", "nonfarm7", "enrolled"):
            out[f"{v}_all"] = {"2018/19": wm(a, v), "2023/24": wm(b, v), "change": diff(wm(a, v), wm(b, v))}
        out["NG1_by_band"] = {bd: {v: {"2018/19": wm(a[a.band == bd], v), "2023/24": wm(b[b.band == bd], v), "change": diff(wm(a[a.band == bd], v), wm(b[b.band == bd], v))}
                                   for v in ("neet7", "work7", "enrolled")} for bd in BANDS}
        emp = a[a.work7 == 1]
        alloc = {bd: wm(emp[emp.band == bd], "nonfarm7") for bd in BANDS}
        out["NG2a_W4_nonfarm_share_of_employed_by_band"] = alloc
        rate = lambda g, v: np.average(g[v], weights=g.w)
        rho = {v: (rate(b, v) - rate(a, v)) / rate(a, v) for v in ("farm7", "nonfarm7")}
        out["NG2b_proportional_change"] = {k: float(v) for k, v in rho.items()}
        pred = {}
        for bd in BANDS:
            g = a[a.band == bd]
            if len(g) < 30:
                continue
            pred[bd] = {"predicted_work_change_pp": float(100 * (rate(g, "farm7") * rho["farm7"] + rate(g, "nonfarm7") * rho["nonfarm7"])),
                        "actual_work_change_pp": out["NG1_by_band"][bd]["work7"]["change"].get("diff_pp")}
        out["NG2c_shift_share"] = pred
        res[lab] = out
    (OUT / "nigeria_external_test_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
