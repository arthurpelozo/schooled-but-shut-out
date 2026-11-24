"""Reproducible versions of checks first run inline (ANALYSIS_LOG #37, #40, #43, #45; saved for #48).
C1  YL: G12-only stratum (YC) by first-G12 class year; characteristics of its NEET (want and plan to return,
    would have worked, female share). [#37]
C2  ESPS-5 replication of the published report: household non-farm enterprise ownership (27%; urban 48%),
    employment age 7+ incl. temporarily absent (56%; men about 7 in 10; women under half). [#40]
C3  ESS3 vs ESPS-5 comparability: at-work employment 7+ and 20-24 in each wave, household interview months,
    and the ILO LFS benchmark (20-24 employment 77.6 in 2013 -> 59.9 in 2021). [#43]
C4  Nigeria: interview months, missing weights by interview result, W4 NEET level vs ILO 2019 (32.5). [#45]
Aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import warnings
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
W5 = ROOT / "data_raw/restricted/lsms_esps5/extracted_w5"
W3 = ROOT / "data_raw/restricted/lsms_ess3/extracted_w3/Household"


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def c1():
    ed = load("ed", "203_education_storyline.py"); gb = ed.gb; cw = ed.cw
    d, _ = ed.build()
    g = d[(d.yc == 1) & (d.band22 == "G12 reached")]
    g = g.merge(cw.counterfactual_vars("Ethiopia", "yc")[["childid", "work_cf"]], on="childid", how="left")
    g = g.merge(pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False, columns=["childid", "rtnedur7", "ablrtnedur7"]), on="childid", how="left")
    out = {"n": int(len(g)), "neet_pct": float(100 * g.neet.mean()), "by_first_G12_year": {}}
    for y, h in g.groupby(g.g12_class.fillna(-1)):
        out["by_first_G12_year"][str(int(y))] = {"n": int(len(h)), "neet_pct": float(100 * h.neet.mean()), "g12_fail_pct": float(100 * h.g12_fail.mean())}
    nn = g[g.neet == 1]
    out["NEET"] = {"n": int(len(nn)), "would_have_worked_pct": float(100 * nn.work_cf.mean()), "wants_return_pct": float(100 * (nn.rtnedur7 == 1).mean()),
                   "able_to_return_pct_of_wanting": float(100 * (nn[nn.rtnedur7 == 1].ablrtnedur7 == 1).mean()), "female_pct": float(100 * nn.female.mean())}
    out["stratum_share_pct"] = {"OC": float(100 * (d[d.yc == 0].band22 == "G12 reached").mean()), "YC": float(100 * (d[d.yc == 1].band22 == "G12 reached").mean())}
    return out


def c2():
    r = pd.read_stata(W5 / "sect1_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "saq14", "pw_w5", "s1q02"])
    l = pd.read_stata(W5 / "sect4_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "s4q00", "s4q05", "s4q08", "s4q10", "s4q12", "s4q17"])
    d = l.merge(r, on=["household_id", "individual_id"], how="left"); d = d[d.s4q00 == 1]
    d["emp"] = ((d[["s4q05", "s4q08", "s4q10", "s4q12"]] == 1).any(axis=1) | (d.s4q17 == 1)).astype(float)
    w = lambda g: float(100 * np.average(g.emp, weights=g.pw_w5))
    h = pd.read_stata(W5 / "sect12a_hh_w5.dta", convert_categoricals=False)
    h["nfe"] = (h[[c for c in h.columns if c.startswith("s12aq01_")]] == 1).any(axis=1).astype(float)
    return {"employment_7plus_pct": w(d), "by_sex": {s: w(d[d.s1q02 == k]) for s, k in (("men", 1), ("women", 2))}, "report_employment": 56,
            "nfe_ownership_pct": float(100 * np.average(h.nfe, weights=h.pw_w5)), "nfe_urban_pct": float(100 * np.average(h[h.saq14 == 2].nfe, weights=h[h.saq14 == 2].pw_w5)),
            "report_nfe": 27, "report_nfe_urban": 48}


def c3():
    r = pd.read_stata(W3 / "sect1_hh_w3.dta", convert_categoricals=False, columns=["household_id2", "individual_id2", "hh_s1q04a"])
    l = pd.read_stata(W3 / "sect4_hh_w3.dta", convert_categoricals=False, columns=["household_id2", "individual_id2", "hh_s4q01", "hh_s4q04", "hh_s4q05", "hh_s4q06", "hh_s4q07", "pw_w3"])
    d = l.merge(r, on=["household_id2", "individual_id2"], how="left"); d = d[d.hh_s4q01 == "X"]
    d["emp"] = (d[["hh_s4q04", "hh_s4q05", "hh_s4q06", "hh_s4q07"]].fillna(0) > 0).any(axis=1).astype(float)
    r5 = pd.read_stata(W5 / "sect1_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "s1q03a"])
    l5 = pd.read_stata(W5 / "sect4_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "s4q00", "s4q05", "s4q08", "s4q10", "s4q12", "pw_w5"])
    d5 = l5.merge(r5, on=["household_id", "individual_id"]); d5 = d5[d5.s4q00 == 1]
    d5["emp"] = (d5[["s4q05", "s4q08", "s4q10", "s4q12"]] == 1).any(axis=1).astype(float)
    cov = pd.read_stata(W3 / "sect_cover_hh_w3.dta", convert_categoricals=False, columns=["hh_saq13_b"])
    a, b = d[d.hh_s1q04a.between(20, 24)], d5[d5.s1q03a.between(20, 24)]
    return {"ESS3_atwork_7plus_pct": float(100 * np.average(d.emp, weights=d.pw_w3)), "ESS3_atwork_20_24_pct": float(100 * np.average(a.emp, weights=a.pw_w3)),
            "ESPS5_atwork_20_24_pct": float(100 * np.average(b.emp, weights=b.pw_w5)), "ILO_LFS_20_24": {"2013": 77.6, "2021": 59.9},
            "ESS3_interview_month_EC": cov.hh_saq13_b.value_counts().sort_index().to_dict(), "ESPS5_household_visit": "Apr-Jun 2022 (BID Table 4.1)"}


def c4():
    n = load("n", "209_nigeria_external_test.py")
    out = {}
    for w, f, wc in ((4, "w4/secta_harvestw4.dta", "wt_wave4"), (5, "w5/secta_harvestw5.dta", "wt_cross_wave5")):
        hh = n.rd(n.B / f, ["hhid", wc, "interview_result", "InterviewStart"])
        out[f"W{w}"] = {"households": int(len(hh)), "weight_missing": int(hh[wc].isna().sum()),
                        "weight_missing_all_incomplete": bool((hh[hh[wc].isna()].interview_result != 1).all()),
                        "interview_months": {str(k): int(v) for k, v in pd.to_datetime(hh.InterviewStart, errors="coerce").dt.to_period("M").value_counts().sort_index().items()}}
    r = json.loads((OUT / "nigeria_external_test_2026_11_20.json").read_text())
    out["W4_NEET_20_24_pct"] = r["age20_24"]["neet7_all"]["2018/19"]["pct"]; out["ILO_2019_NEET_20_24"] = 32.5
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    res = {"C1_YL_G12only": c1(), "C2_ESPS5_replication": c2(), "C3_ESS3_ESPS5_comparability": c3(), "C4_Nigeria_checks": c4()}
    (OUT / "documented_checks_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float)[:3000])


if __name__ == "__main__":
    main()
