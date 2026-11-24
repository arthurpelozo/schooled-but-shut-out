"""Gate A1/A2 (Ethiopia): rebuild official Young Lives age-22 outcomes and replicate published figures.

Targets (YL Round 7 Ethiopia factsheets, March 2025; YL cohort profile, IJE 2026):
  NEET at 22: OC (2016) 7%, YC (2023) 16%; OC at 29 (2023) 25.5%.
  YC 2023 activity: working only 51, working and studying 14, studying only 18, NEET 16.
  Employed last week: YC 54%, OC at 29 64%.
  Women NEET 12 -> 24; men 2 -> 9.
Official definitions: work = >= 1 hour of labour-market work in the last 12 months
(household farm, for others, own account); study = enrolled in the current academic year;
NEET = not working, not in training, not enrolled. Round 7 phone interviews excluded.

The same harmonised items exist in R5 (OC) and R7:
  WRMM12R5/WRNO12R5/WROW12R5 <-> lst12frmr7/lst12nhsr7/lst12bsnr7.
Training is ambiguous (YL does not publish its training rule), so variants are reported.
Writes aggregates only.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YL = ROOT / "data_raw/restricted/young_lives/extracted"
CON = YL / "9543/UKDA-9543-stata/stata/stata13/ethiopia_constructed_r1r7.dta"
R5 = YL / "8357/UKDA-8357-stata/stata/stata13/ethiopia_r5/etoc_ch_anon"
R7 = YL / "9538/UKDA-9538-stata/stata/stata13/ethiopia_r7"
OUT = ROOT / "results"
TARGET = {"neet_OC22": 7, "neet_YC22": 16, "neet_OC29": 25.5, "emp_lastweek_YC22": 54, "emp_lastweek_OC29": 64,
          "work_only_YC22": 51, "work_study_YC22": 14, "study_only_YC22": 18,
          "neet_female_OC22": 12, "neet_female_YC22": 24, "neet_male_OC22": 2, "neet_male_YC22": 9}


def cid(code) -> str:
    return "ET" + str(int(code)).zfill(6)


def b(s):
    return s.where(s.isin([0, 1])).astype(float)


def r5_oc() -> pd.DataFrame:
    d = pd.read_stata(R5 / "et_r5_occh_olderchild.dta", convert_categoricals=False)
    t = pd.read_stata(R5 / "et_r5_occh_training.dta", convert_categoricals=False)
    o = pd.DataFrame({"childid": d.CHILDCODE.map(cid)})
    o["work12"] = (d[["WRMM12R5", "WRNO12R5", "WROW12R5"]] == 1).any(axis=1).astype(float)
    o["work_lastweek"] = (d[["WRKMEMR5", "WRKNOMR5", "WRKOWNR5"]] == 1).any(axis=1).astype(float)
    o["train_any_file"] = o.childid.isin(set(t.CHILDCODE.map(cid))).astype(float)
    o["train_q"] = b(d.TRAINGR5)
    o["notlook_reason"] = d.NOLKWKR5.where(d.NOLKWKR5 < 77)
    o["looked_lastweek"] = b(d.LOKWRKR5)
    o["phone"] = 0.0
    return o


def r7(cohort: str) -> pd.DataFrame:
    frames = []
    for f, phone in ((f"et_r7_{cohort}ch_arch.dta", 0.0), (f"et_r7_{cohort}ch_phone_arch.dta", 1.0)):
        d = pd.read_stata(R7 / f, convert_categoricals=False)
        o = pd.DataFrame({"childid": d.childid})
        twelve = [c for c in ("lst12frmr7", "lst12nhsr7", "lst12bsnr7") if c in d]
        week = [c for c in ("lstwkfrmr7", "lstwknhsr7", "lstwkbsnr7") if c in d]
        o["work12"] = (d[twelve] == 1).any(axis=1).astype(float) if twelve else np.nan
        lw = (d[week] == 1).any(axis=1) if week else pd.Series(False, index=d.index)
        cj = (d["curjbr7"] == 1) if "curjbr7" in d else pd.Series(False, index=d.index)
        o["work_lastweek"] = (lw | cj).astype(float) if week else np.nan
        o["notlook_reason"] = d.ynlkwrkr7.where(d.ynlkwrkr7 < 77) if "ynlkwrkr7" in d else np.nan
        o["looked_lastweek"] = b(d.lkwrklstwkr7) if "lkwrklstwkr7" in d else np.nan
        o["phone"] = phone
        frames.append(o)
    o = pd.concat(frames, ignore_index=True)
    tf = R7 / f"et_r7_{cohort}_training_arch.dta"
    t = pd.read_stata(tf, convert_categoricals=False)
    o["train_any_file"] = o.childid.isin(set(t.childcode.map(cid))).astype(float)
    o["train_q"] = np.nan
    return o


def attach(o: pd.DataFrame, yc: int, rnd: int, con: pd.DataFrame) -> pd.DataFrame:
    c = con[(con.yc == yc) & (con["round"] == rnd) & (con.inround == 1)][
        ["childid", "enrol", "chsex", "clustid", "region", "typesite", "agemon"]]
    m = c.merge(o, on="childid", how="left", indicator=True)
    m.attrs["unmatched_constructed"] = int((m._merge == "left_only").sum())
    m["enrolled"] = (m.enrol == 1).astype(float).where(m.enrol.notna() & (m.enrol < 77))
    m["female"] = (m.chsex == 2).astype(float)
    return m.drop(columns="_merge")


def classify(m: pd.DataFrame, train_rule: str) -> pd.DataFrame:
    tr = {"none": 0.0, "file": m.train_any_file.fillna(0)}[train_rule]
    w, s = m.work12, m.enrolled
    out = pd.DataFrame(index=m.index)
    out["work_only"] = ((w == 1) & (s == 0)).astype(float)
    out["work_study"] = ((w == 1) & (s == 1)).astype(float)
    out["study_only"] = ((w == 0) & (s == 1)).astype(float)
    out["neet"] = ((w == 0) & (s == 0) & (tr == 0)).astype(float)
    out["training_only"] = ((w == 0) & (s == 0) & (tr == 1)).astype(float)
    valid = w.notna() & s.notna()
    return out.where(valid)


def main() -> None:
    con = pd.read_stata(CON, convert_categoricals=False)
    groups = {"OC22": attach(r5_oc(), 0, 5, con), "YC22": attach(r7("yc"), 1, 7, con), "OC29": attach(r7("oc"), 0, 7, con)}
    rows, flow = [], {}
    for g, m in groups.items():
        flow[g] = {"constructed_inround": len(m), "unmatched": m.attrs["unmatched_constructed"],
                   "phone": int((m.phone == 1).sum()), "missing_work12": int(m.work12.isna().sum()),
                   "missing_enrol": int(m.enrolled.isna().sum())}
        for phone_rule in ("exclude_phone", "include_phone"):
            mm = m[m.phone != 1] if phone_rule == "exclude_phone" else m
            for train_rule in ("none", "file"):
                cl = classify(mm, train_rule)
                for sub, idx in (("all", mm.index), ("female", mm.index[mm.female == 1]), ("male", mm.index[mm.female == 0])):
                    r = {"group": g, "phone_rule": phone_rule, "train_rule": train_rule, "sub": sub, "n": int(cl.loc[idx].neet.notna().sum())}
                    r.update({k: round(100 * cl.loc[idx, k].mean(), 1) for k in cl.columns})
                    r["emp_lastweek"] = round(100 * mm.loc[idx, "work_lastweek"].mean(), 1)
                    r["work12"] = round(100 * mm.loc[idx, "work12"].mean(), 1)
                    rows.append(r)
    res = pd.DataFrame(rows)
    # replication check on the official rule (exclude phone); training rule chosen by fit, reported both
    chk = []
    for rule in ("none", "file"):
        q = res[(res.phone_rule == "exclude_phone") & (res.train_rule == rule)].set_index(["group", "sub"])
        got = {"neet_OC22": q.loc[("OC22", "all"), "neet"], "neet_YC22": q.loc[("YC22", "all"), "neet"],
               "neet_OC29": q.loc[("OC29", "all"), "neet"], "emp_lastweek_YC22": q.loc[("YC22", "all"), "emp_lastweek"],
               "emp_lastweek_OC29": q.loc[("OC29", "all"), "emp_lastweek"],
               "work_only_YC22": q.loc[("YC22", "all"), "work_only"], "work_study_YC22": q.loc[("YC22", "all"), "work_study"],
               "study_only_YC22": q.loc[("YC22", "all"), "study_only"],
               "neet_female_OC22": q.loc[("OC22", "female"), "neet"], "neet_female_YC22": q.loc[("YC22", "female"), "neet"],
               "neet_male_OC22": q.loc[("OC22", "male"), "neet"], "neet_male_YC22": q.loc[("YC22", "male"), "neet"]}
        for k, v in got.items():
            chk.append({"train_rule": rule, "statistic": k, "ours": v, "official": TARGET[k],
                        "gap": round(v - TARGET[k], 1), "pass_1.5pp": abs(v - TARGET[k]) <= 1.5})
    chk = pd.DataFrame(chk)
    # NEET composition by reason for not looking for work (official sample, train rule none)
    comp = []
    lab = {1: "housewife/childcare", 2: "student", 3: "disabled", 4: "illness", 5: "waiting employer response",
           6: "waiting recall", 7: "waiting busy season", 8: "other", 9: "no work matching qualifications"}
    for g, m in groups.items():
        mm = m[m.phone != 1]
        cl = classify(mm, "none")
        ne = mm[cl.neet == 1]
        looked = ne.looked_lastweek.fillna(0) == 1
        reasons = ne.notlook_reason.map(lab).fillna("missing")
        d = (reasons.where(~looked, "searched last week").value_counts(normalize=True) * 100).round(1).to_dict()
        for sex, sub in (("female", ne[ne.female == 1]), ("male", ne[ne.female == 0])):
            d[f"share_{sex}"] = round(100 * len(sub) / max(len(ne), 1), 1)
        comp.append({"group": g, "n_neet": len(ne), **d})
    comp = pd.DataFrame(comp)
    tag = "2026_11_19"
    res.to_csv(OUT / f"gateA_official_outcomes_ethiopia_{tag}.csv", index=False)
    chk.to_csv(OUT / f"gateA_replication_check_ethiopia_{tag}.csv", index=False)
    comp.to_csv(OUT / f"gateA_neet_composition_ethiopia_{tag}.csv", index=False)
    (OUT / f"gateA_flow_ethiopia_{tag}.json").write_text(json.dumps(flow, indent=1))
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(json.dumps(flow, indent=1))
    print(chk.to_string(index=False))
    print(res[res["sub"] == "all"].to_string(index=False))
    print(comp.to_string(index=False))


if __name__ == "__main__":
    main()
