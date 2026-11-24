"""Gate A completion: A2 (education statistics), A3 (India/Peru official outcomes), A4 (sites),
A7 (interview months), A10 (attrition taxonomy), and a T3 right-censoring check.

Official targets (YL Round 7 Work & Family / Education factsheets, March-June 2025, Annex 1):
  Ethiopia NEET OC22 7, YC22 16, OC29 25.5 (A1 already passed in script 170; reproduced here as a regression test).
  India    NEET OC22 20.8, OC29 19.0, YC22 20.9; employed last week OC29 75.6, YC22 53.2;
           YC22 work only 50 / work+study 13 / study only 16; OC22 work only 58 / work+study 11.
  Peru     NEET OC22 9.0, OC29 7.5, YC22 6.4; employed last week OC29 83.6, YC22 67.6;
           YC22 51/32/10/6; OC22 55/27/9/9.
  Ethiopia education at 22 (OC 2016 -> YC 2023): Grade 12 completed 18.9 -> 25.7;
           ever university 17.6 -> 13.6; ever vocational/technical 18.3 -> 14.8.
Definitions follow script 170 (12-month work items, constructed enrol, no training rule,
Ethiopian R7 phone interviews excluded). Aggregates only.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import pyreadstat

ROOT = Path(__file__).resolve().parents[1]
YL = ROOT / "data_raw/restricted/young_lives/extracted"
B5 = YL / "8357/UKDA-8357-stata/stata/stata13"
B7 = YL / "9538/UKDA-9538-stata/stata/stata13"
CON = YL / "9543/UKDA-9543-stata/stata/stata13"
OUT = ROOT / "results"
TOL = 1.5  # pp, pre-registered in RESEARCH_DESIGN §4

CFG = {
    "Ethiopia": {"prefix": "ET", "con": "ethiopia_constructed_r1r7.dta",
                 "r5": B5 / "ethiopia_r5/etoc_ch_anon/et_r5_occh_olderchild.dta",
                 "r5_work12": ["WRMM12R5", "WRNO12R5", "WROW12R5"],
                 "r7": B7 / "ethiopia_r7", "r7p": "et", "phone": True},
    "India": {"prefix": "IN", "con": "india_constructed_r1r7.dta",
              "r5": B5 / "india_r5/inoc_ch_anon/in_r5_occh_olderchild.dta",
              "r5_work12": ["WRMM12R5", "WRNO12R5", "WROW12R5"],
              "r7": B7 / "india_r7", "r7p": "in", "phone": False},
    "Peru": {"prefix": "PE", "con": "peru_constructed_r1r7.dta",
             "r5": B5 / "peru_r5/pe_oc_ch_anon/pe_r5_occh_olderchild.dta",
             "r5_work12": ["W12MEMR5", "W12NOMR5", "W12OWNR5"],
             "r7": B7 / "peru_r7", "r7p": "pe", "phone": False},
}
TARGET = {
    "Ethiopia": {"neet_OC22": 7, "neet_YC22": 16, "neet_OC29": 25.5, "emp_lastweek_YC22": 54, "emp_lastweek_OC29": 64},
    "India": {"neet_OC22": 20.8, "neet_OC29": 19.0, "neet_YC22": 20.9, "emp_lastweek_OC29": 75.6, "emp_lastweek_YC22": 53.2,
              "work_only_YC22": 50, "work_study_YC22": 13, "study_only_YC22": 16, "work_only_OC22": 58, "work_study_OC22": 11},
    "Peru": {"neet_OC22": 9.0, "neet_OC29": 7.5, "neet_YC22": 6.4, "emp_lastweek_OC29": 83.6, "emp_lastweek_YC22": 67.6,
             "work_only_YC22": 51, "work_study_YC22": 32, "study_only_YC22": 10, "work_only_OC22": 55, "work_study_OC22": 27,
             "study_only_OC22": 9},
}


def work_r5(cfg) -> pd.DataFrame:
    d = pd.read_stata(cfg["r5"], convert_categoricals=False)
    for c in cfg["r5_work12"] + ["CHILDCODE"]:
        assert c in d.columns, (cfg["r5"], c)
    o = pd.DataFrame({"childid": d.CHILDCODE.map(lambda x: cfg["prefix"] + str(int(x)).zfill(6))})
    o["work12"] = (d[cfg["r5_work12"]] == 1).any(axis=1).astype(float)
    o["phone"] = 0.0
    return o


def work_r7(cfg, cohort) -> pd.DataFrame:
    files = [(cfg["r7"] / f"{cfg['r7p']}_r7_{cohort}ch_arch.dta", 0.0)]
    if cfg["phone"]:
        files.append((cfg["r7"] / f"{cfg['r7p']}_r7_{cohort}ch_phone_arch.dta", 1.0))
    frames = []
    for f, ph in files:
        d = pd.read_stata(f, convert_categoricals=False)
        o = pd.DataFrame({"childid": d.childid})
        o["work12"] = (d[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float)
        wk = [c for c in ("lstwkfrmr7", "lstwknhsr7", "lstwkbsnr7") if c in d]
        cj = (d.curjbr7 == 1) if "curjbr7" in d else False
        o["work_lastweek"] = ((d[wk] == 1).any(axis=1) | cj).astype(float)
        o["phone"] = ph
        frames.append(o)
    return pd.concat(frames, ignore_index=True)


def outcomes(country) -> tuple[dict, dict]:
    cfg = CFG[country]
    con = pd.read_stata(CON / cfg["con"], convert_categoricals=False)
    res, flow = {}, {}
    for g, (yc, rnd, src) in {"OC22": (0, 5, "r5"), "YC22": (1, 7, "yc"), "OC29": (0, 7, "oc")}.items():
        w = work_r5(cfg) if src == "r5" else work_r7(cfg, src)
        c = con[(con.yc == yc) & (con["round"] == rnd) & (con.inround == 1)][["childid", "enrol"]]
        m = c.merge(w, on="childid", how="left")
        flow[g] = {"inround": len(m), "no_work_record": int(m.work12.isna().sum()), "phone": int((m.phone == 1).sum())}
        m = m[m.phone != 1]
        s = (m.enrol == 1).astype(float).where(m.enrol.notna() & (m.enrol < 77))
        v = m.work12.notna() & s.notna()
        wk, s = m.work12[v], s[v]
        res[g] = {"n": int(v.sum()), "neet": 100 * ((wk == 0) & (s == 0)).mean(), "work_only": 100 * ((wk == 1) & (s == 0)).mean(),
                  "work_study": 100 * ((wk == 1) & (s == 1)).mean(), "study_only": 100 * ((wk == 0) & (s == 1)).mean()}
        if "work_lastweek" in m:
            res[g]["emp_lastweek"] = 100 * m.work_lastweek[v].mean()
    return res, flow


def check(country, res) -> list:
    rows = []
    for k, target in TARGET[country].items():
        stat, g = k.rsplit("_", 1)
        ours = res[g][stat]
        rows.append({"country": country, "statistic": k, "ours": round(ours, 1), "official": target,
                     "gap": round(ours - target, 1), "pass": abs(ours - target) <= TOL})
    return rows


def sites_attrition_months(country) -> dict:
    cfg = CFG[country]
    con = pd.read_stata(CON / cfg["con"], convert_categoricals=False)
    _, meta = pyreadstat.read_dta(CON / cfg["con"], metadataonly=True)
    out = {}
    base = con[con["round"] == 1][["childid", "yc", "clustid"]].rename(columns={"clustid": "site_r1"})
    out["A4_baseline_sites"] = {f"{'YC' if yc else 'OC'}": int(g.site_r1.nunique()) for yc, g in base.groupby("yc")}
    for yc, r15, r22 in ((0, 3, 5), (1, 5, 7)):
        lab = "YC" if yc else "OC"
        later = con[(con.yc == yc) & (con.inround == 1) & con["round"].isin([r15, r22])][["childid", "round", "clustid"]]
        later = later.merge(base[base.yc == yc], on="childid")
        out[f"A4_{lab}_distinct_clustid_codes_r15_r22"] = {int(r): int(g.clustid.nunique()) for r, g in later.groupby("round")}
        out[f"A4_{lab}_share_clustid_differs_from_r1"] = {int(r): round(float((g.clustid != g.site_r1).mean()), 3) for r, g in later.groupby("round")}
        st = con[(con.yc == yc) & (con["round"] == r22)]
        n1 = int((con[(con.yc == yc) & (con["round"] == 1)]).childid.nunique())
        lab_s = meta.variable_value_labels.get("status", {})
        out[f"A10_{lab}_status_at_22_of_R1"] = {"R1_n": n1, **{lab_s.get(k, str(k)): int(v) for k, v in st.status.value_counts().sort_index().items()},
                                                "not_in_file": n1 - int(st.childid.nunique())}
        di = pd.to_datetime(con[(con.yc == yc) & (con["round"] == r22) & (con.inround == 1)].dint, errors="coerce")
        out[f"A7_{lab}_interview_month_at_22"] = di.dt.month.value_counts(normalize=True).sort_index().round(3).to_dict()
        out[f"A7_{lab}_interview_years_at_22"] = di.dt.year.value_counts().sort_index().astype(int).to_dict()
    return out


def education_ethiopia() -> dict:
    con = pd.read_stata(CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    _, m5 = pyreadstat.read_dta(B5 / "ethiopia_r5/etoc_ch_anon/et_r5_occh_educationhistoryindexchild.dta", metadataonly=True)
    _, m7 = pyreadstat.read_dta(B7 / "ethiopia_r7/et_r7_yc_educationhistory_arch.dta", metadataonly=True)
    l5, l7 = m5.variable_value_labels.get("EDGRADER5", {}), m7.variable_value_labels["educrsr7"]
    shared = {k for k in l5 if k in l7}
    mismatch = [k for k in shared if l5[k].strip().lower()[:25] != l7[k].strip().lower()[:25]]
    e5 = pd.read_stata(B5 / "ethiopia_r5/etoc_ch_anon/et_r5_occh_educationhistoryindexchild.dta", convert_categoricals=False)
    e5 = pd.DataFrame({"childid": e5.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6)), "code": e5.EDGRADER5})
    e7 = pd.read_stata(B7 / "ethiopia_r7/et_r7_yc_educationhistory_arch.dta", convert_categoricals=False)
    e7 = pd.DataFrame({"childid": e7.childcode.map(lambda x: "ET" + str(int(x)).zfill(6)), "code": e7.educrsr7})
    univ = set(range(32, 41)) | set(range(43, 49))
    tvet = set(range(13, 28)) | {30, 31}
    out = {"label_codes_shared": len(shared), "label_mismatches_first25chars": mismatch[:10]}
    oc_r7 = set(con[(con.yc == 0) & (con["round"] == 7) & (con.inround == 1)].childid)
    for lab, yc, rnd, e in (("OC22", 0, 5, e5), ("YC22", 1, 7, e7)):
        c = con[(con.yc == yc) & (con["round"] == rnd) & (con.inround == 1)][["childid", "hghschoolgrade"]].copy()
        ever_u = set(e[e.code.isin(univ)].childid)
        ever_t = set(e[e.code.isin(tvet)].childid)
        c["g12"] = (c.hghschoolgrade == 12).astype(float)
        c["univ"] = c.childid.isin(ever_u).astype(float)
        c["tvet"] = c.childid.isin(ever_t).astype(float)
        c["g12_or_tertiary"] = ((c.g12 == 1) | (c.univ == 1)).astype(float)
        samples = {"all": c}
        if yc == 0:
            samples["also_in_R7"] = c[c.childid.isin(oc_r7)]
        out[lab] = {k: {"n": len(s), **{v: round(100 * s[v].mean(), 1) for v in ("g12", "g12_or_tertiary", "univ", "tvet")}}
                    for k, s in samples.items()}
    out["official"] = {"g12": [18.9, 25.7], "univ": [17.6, 13.6], "tvet": [18.3, 14.8]}
    return out


def censoring_ethiopia() -> dict:
    """University share in the year after first G12, by R7 interview date (before/after 1 Dec 2023)."""
    con = pd.read_stata(CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    di = con[(con.yc == 1) & (con["round"] == 7) & (con.inround == 1)][["childid", "dint"]]
    e = pd.read_stata(B7 / "ethiopia_r7/et_r7_yc_educationhistory_arch.dta", convert_categoricals=False)
    e["childid"] = e.childcode.map(lambda x: "ET" + str(int(x)).zfill(6))
    f12 = e[e.educrsr7 == 12].groupby("childid").year.min().rename("y12").reset_index()
    univ = set(range(32, 41)) | set(range(43, 49))
    ever_u_after = e.merge(f12, on="childid")
    ever_u_after = ever_u_after[(ever_u_after.year > ever_u_after.y12) & ever_u_after.educrsr7.isin(univ)].childid.unique()
    f12["univ_any_later"] = f12.childid.isin(ever_u_after).astype(float)
    f12 = f12.merge(di, on="childid", how="left")
    f12["late_interview"] = (pd.to_datetime(f12.dint) >= "2023-12-01").astype(float)
    out = {}
    for y, g in f12.groupby("y12"):
        if len(g) < 20:
            continue
        out[int(y)] = {"n": len(g), "univ_any_later_pct": round(100 * g.univ_any_later.mean(), 1),
                       "by_interview": {("from_Dec2023" if k == 1 else "before_Dec2023"): {"n": len(h), "univ_pct": round(100 * h.univ_any_later.mean(), 1)}
                                        for k, h in g.groupby("late_interview")}}
    return out


def main() -> None:
    allchecks, report = [], {}
    for country in CFG:
        res, flow = outcomes(country)
        allchecks += check(country, res)
        report[country] = {"outcomes": {g: {k: round(v, 1) for k, v in d.items()} for g, d in res.items()}, "flow": flow,
                           **sites_attrition_months(country)}
    report["Ethiopia"]["A2_education"] = education_ethiopia()
    report["Ethiopia"]["T3_censoring"] = censoring_ethiopia()
    chk = pd.DataFrame(allchecks)
    tag = "2026_11_20"
    chk.to_csv(OUT / f"gateA_replication_check_all_{tag}.csv", index=False)
    (OUT / f"gateA_completion_{tag}.json").write_text(json.dumps(report, indent=1, default=str))
    pd.set_option("display.width", 200)
    print(chk.to_string(index=False))
    print(json.dumps(report, indent=1, default=str))


if __name__ == "__main__":
    main()
