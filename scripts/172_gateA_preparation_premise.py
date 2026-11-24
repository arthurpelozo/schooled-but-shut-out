"""Gate A8 + model checks M3 (credential dilution) and exam timing, Ethiopia.

A8: is the YC really better prepared at 15 than the OC?  Evidence:
  (a) equated maths (7483) at 12 and at 15 for both cohorts: a valid skill scale should
      not show the OC falling from 12 to 15;
  (b) PPVT (vocabulary, IRT, comparable within language) at 15: OC R3 vs YC R5;
  (c) maths at 15 within strata of grade attained at 15 (are gains skill or grade?);
  (d) differential test-missingness by cohort.
M3 (H8 credential dilution): skill at 15 of those who completed Grade 12 by 22, OC vs YC.
Exam timing (T3 groundwork): YC grade in school year 2019/20 (2012 E.C.: Grade 10 exam
abolished, mass promotion) and the year of the first Grade 12 enrolment.
Aggregates only.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YL = ROOT / "data_raw/restricted/young_lives/extracted"
CON = YL / "9543/UKDA-9543-stata/stata/stata13/ethiopia_constructed_r1r7.dta"
IRT = YL / "7483/UKDA-7483-stata/stata/stata13"
EH = YL / "9538/UKDA-9538-stata/stata/stata13/ethiopia_r7/et_r7_yc_educationhistory_arch.dta"
OUT = ROOT / "results"


def cid(code) -> str:
    return "ET" + str(int(code)).zfill(6)


def ms(s):
    s = s.dropna()
    return {"n": int(len(s)), "mean": round(float(s.mean()), 1), "sd": round(float(s.std()), 1),
            "p10": round(float(s.quantile(.1)), 1), "p50": round(float(s.quantile(.5)), 1), "p90": round(float(s.quantile(.9)), 1)}


def main() -> None:
    out = {}
    con = pd.read_stata(CON, convert_categoricals=False)
    con = con[con.inround == 1]
    math = pd.read_stata(IRT / "all_countries_math_irt_scores.dta", convert_categoricals=False)
    math = math[math.country == 1]
    ppvt = pd.read_stata(IRT / "all_countries_ppvt_irt_scores.dta", convert_categoricals=False)
    ppvt = ppvt[ppvt.country == 1]

    # (a) maths by cohort x age
    age = {(0, 2): 12, (0, 3): 15, (0, 4): 19, (1, 3): 8, (1, 4): 12, (1, 5): 15}
    out["A8a_math_by_cohort_age"] = {f"{'YC' if yc else 'OC'}_age{age[(yc, r)]}_R{r}": ms(g.math)
                                     for (yc, r), g in math.groupby(["yc", "round"]) if (yc, r) in age}
    # (b) PPVT at 15 by language (IRT comparable within language only)
    p15 = pd.concat([ppvt[(ppvt.yc == 0) & (ppvt["round"] == 3)], ppvt[(ppvt.yc == 1) & (ppvt["round"] == 5)]])
    out["A8b_ppvt_age15_by_language"] = {f"lang{int(l)}_{'YC' if yc else 'OC'}": ms(g.theta_eap)
                                         for (l, yc), g in p15.groupby(["language", "yc"])}
    p12 = pd.concat([ppvt[(ppvt.yc == 0) & (ppvt["round"] == 2)], ppvt[(ppvt.yc == 1) & (ppvt["round"] == 4)]])
    out["A8b_ppvt_age12_by_language"] = {f"lang{int(l)}_{'YC' if yc else 'OC'}": ms(g.theta_eap)
                                         for (l, yc), g in p12.groupby(["language", "yc"])}
    # (c) maths at 15 within grade strata at 15
    c15 = pd.concat([con[(con.yc == 0) & (con["round"] == 3)], con[(con.yc == 1) & (con["round"] == 5)]])[
        ["childid", "yc", "hghschoolgrade", "enrol", "clustid", "chsex"]]
    m15 = pd.concat([math[(math.yc == 0) & (math["round"] == 3)], math[(math.yc == 1) & (math["round"] == 5)]])[["childid", "math"]]
    c15 = c15.merge(m15, on="childid", how="left")
    c15["grade15"] = c15.hghschoolgrade.where(c15.hghschoolgrade.between(0, 12))
    c15["gband"] = pd.cut(c15.grade15, [-1, 4, 6, 8, 12], labels=["0-4", "5-6", "7-8", "9+"])
    out["A8c_grade15_distribution"] = {("YC" if yc else "OC"): g.gband.value_counts(normalize=True).round(3).sort_index().astype(float).to_dict()
                                       for yc, g in c15.groupby("yc")}
    out["A8c_math15_within_grade_band"] = {f"{b}_{'YC' if yc else 'OC'}": ms(g.math) for (b, yc), g in c15.groupby(["gband", "yc"], observed=True)}
    # reweight OC to YC grade distribution: does the YC maths gain survive holding grade fixed?
    w = c15.dropna(subset=["math", "gband"])
    shares = w[w.yc == 1].gband.value_counts(normalize=True)
    oc = w[w.yc == 0]
    ocw = oc.gband.map(shares / oc.gband.value_counts(normalize=True)).astype(float)
    out["A8c_math15_gap_raw_and_grade_reweighted"] = {
        "YC_mean": round(float(w[w.yc == 1].math.mean()), 1), "OC_mean": round(float(oc.math.mean()), 1),
        "OC_mean_reweighted_to_YC_grades": round(float(np.average(oc.math, weights=ocw)), 1)}
    # (d) missingness
    out["A8d_math15_missing_share"] = c15.groupby("yc").math.apply(lambda s: round(float(s.isna().mean()), 3)).rename({0: "OC", 1: "YC"}).to_dict()

    # M3: completed Grade 12 by 22 (constructed highest grade at 22) and skill at 15 of completers
    c22 = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]])[["childid", "yc", "hghschoolgrade"]]
    c22 = c22.rename(columns={"hghschoolgrade": "grade22"}).merge(c15[["childid", "math", "grade15"]], on="childid", how="left")
    g = c22.grade22
    c22["g12_strict"] = (g == 12).astype(float).where(g.notna() & (g < 77))
    c22["g12_or_post"] = (g.between(12, 16)).astype(float).where(g.notna() & (g < 77))
    out["M3_grade22_value_counts_top"] = {("YC" if yc else "OC"): gg.grade22.value_counts().sort_index().loc[lambda s: s.index >= 10].astype(int).to_dict()
                                          for yc, gg in c22.groupby("yc")}
    out["M3_share_completed_g12"] = {("YC" if yc else "OC"): {"strict_eq12": round(100 * gg.g12_strict.mean(), 1), "12_to_16": round(100 * gg.g12_or_post.mean(), 1)}
                                     for yc, gg in c22.groupby("yc")}
    comp = c22[c22.g12_or_post == 1]
    noncomp = c22[c22.g12_or_post == 0]
    out["M3_math15_of_completers"] = {("YC" if yc else "OC"): ms(gg.math) for yc, gg in comp.groupby("yc")}
    out["M3_math15_of_noncompleters"] = {("YC" if yc else "OC"): ms(gg.math) for yc, gg in noncomp.groupby("yc")}
    # rank-based: completer threshold as a percentile of each cohort's own maths-at-15 distribution
    thr = {}
    for yc, gg in c22.dropna(subset=["math", "g12_or_post"]).groupby("yc"):
        pct = gg.math.rank(pct=True)
        thr["YC" if yc else "OC"] = {"completer_mean_pctile": round(float(pct[gg.g12_or_post == 1].mean()), 3),
                                     "completer_p10_pctile": round(float(pct[gg.g12_or_post == 1].quantile(.1)), 3)}
    out["M3_completer_position_in_own_cohort"] = thr

    # exam timing from YC education history
    e = pd.read_stata(EH, convert_categoricals=False)
    e["childid"] = e.childcode.map(cid)
    gr = e.pivot_table(index="childid", columns="year", values="educrsr7", aggfunc="first")
    g19 = gr.get(2019)
    out["T3_YC_programme_in_2019_20"] = (g19.where(g19 < 77).map(lambda v: "none" if v == 0 else (f"G{int(v)}" if 1 <= v <= 12 else ("post-sec" if v >= 13 and v != 100 else "pre"))).value_counts(normalize=True).round(3).to_dict())
    first12 = e[e.educrsr7 == 12].groupby("childid").year.min()
    out["T3_YC_first_year_in_G12"] = first12.value_counts().sort_index().astype(int).to_dict()
    out["T3_YC_share_ever_G12_in_history"] = round(float(e.childid.drop_duplicates().isin(first12.index).mean()), 3)
    tert = e[e.educrsr7.between(21, 48) & ~e.educrsr7.isin([28, 29, 41, 77, 79, 88])]
    out["T3_YC_post_secondary_first_year"] = tert.groupby("childid").year.min().value_counts().sort_index().astype(int).to_dict()
    after12 = first12.reset_index().rename(columns={"year": "y12"})
    nxt = e.merge(after12, on="childid")
    nxt = nxt[nxt.year == nxt.y12 + 1]
    lab = lambda v: "none" if v == 0 else ("G12 again" if v == 12 else ("univ" if 32 <= v <= 48 and v != 41 else ("TVET/teacher" if 13 <= v <= 31 else "other")))
    out["T3_YC_status_year_after_first_G12_by_cohort_of_G12"] = {
        int(y): nxt[nxt.y12 == y].educrsr7.map(lab).value_counts(normalize=True).round(3).to_dict()
        for y in sorted(nxt.y12.unique()) if (nxt.y12 == y).sum() >= 20}
    (OUT / "gateA8_preparation_premise_ethiopia_2026_11_19.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
