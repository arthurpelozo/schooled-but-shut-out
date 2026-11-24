"""Pre-drafting robustness of the headline results (audit section 5; ANALYSIS_LOG #49).
PRE-SPECIFIED HERE BEFORE COMPUTING (20 Nov 2026).
Decision rule (stated in advance): a headline is ROBUST if every variant keeps its sign and the
primary variant's 95% CI excludes 0; FRAGILE if any variant flips sign or more than half lose
significance; otherwise QUALIFIED. All variants are reported.

R1  A16 'learning protects among the more schooled' (main: maths effect within the high-grade half =
    -9.9, netted, 2x2 within-cohort medians).
    (a) within EXACT grade at 15, inside the high-grade half:
        contrast_g = [rYC(g, hiM) - rYC(g, loM)] - [rOC(g, hiM) - rOC(g, loM)],
        averaged over grades weighted by YC n (grades kept only if every one of the 4 cells has n >= 5).
    (b) continuous: within each cohort, OLS of the NEET residual on math_pct, grade15 (both centred), and
        their product. Statistic: YC minus OC product coefficient. Prediction: negative (maths protects
        more at higher grades).
    (c) maths terciles x grade halves: top minus bottom maths tercile within the high-grade half (netted).
    (d) PPVT (within-language z) in place of maths: 2x2 by cohort medians, maths effect -> PPVT effect.
R2  X5 thin OC support at grade 9+ (n = 23). E1 with grade15 entered as dummies (0-4 pooled, then 5, 6, 7, 8,
    9+ pooled) instead of linearly; and E1 excluding everyone with grade15 >= 9.
R3  A21 national waiting stratum (ESS3 2015/16 -> ESPS-5 2021/22, excluding Tigray).
    Ages 19-25 and 21-23 in addition to 20-24.
    G12-only coding: main {12, 24} vs strict {12} (excluding NC 12th).
    'Awaiting admission' denominators: corrected (all youth; main) vs ever-attended only (sensitivity).
    A regression check first reproduces 207's main 20-24 figures exactly.
R4  A12 real-wage fall (main: mean log real monthly earnings gap -0.25).
    (a) excluding the 6 ambiguous R5 main-activity rows;
    (b) hourly real earnings (monthly / monthly hours);
    (c) winsorised at the 1st/99th percentiles within cohort;
    (d) median gap (log points) with a site-jackknife SE;
    (e) men and women separately.
Site jackknife t(19) for YL; EA-clustered for the national surveys. Aggregates only.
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
ed = load("ed", "203_education_storyline.py")
nc = load("nc", "207_ess3_vs_esps5_national_change.py")
OUT = gb.OUT


def resid(dd, xc, y="neet"):
    oc = (dd.yc == 0).to_numpy()
    return dd[y].to_numpy(float) - g2.fit_lpm(dd, xc, y, oc), oc


def cellnet(dd, xc, m):
    r, oc = resid(dd, xc)
    return r[~oc & m].mean() - r[oc & m].mean()


# ----------------------------------------------------------------------------- R1
def r1(d, xc):
    med = d.groupby("yc").grade15.transform("median")
    d = d.assign(hg=(d.grade15 >= med).astype(int), hm=(d.math_pct >= 0.5).astype(int))
    out = {}
    out["main_reproduced"] = cw.jk(d, lambda z: cellnet(z, xc, ((z.hg == 1) & (z.hm == 1)).to_numpy()) - cellnet(z, xc, ((z.hg == 1) & (z.hm == 0)).to_numpy()))
    hi = d[d.hg == 1]
    counts = hi.groupby(["grade15", "yc", "hm"]).size().unstack(["yc", "hm"]).fillna(0)
    keep = [g for g in counts.index if (counts.loc[g] >= 5).all() and counts.loc[g].shape[0] == 4]
    out["a_grades_kept"] = [float(g) for g in keep]; out["a_cell_counts"] = {str(g): {f"yc{int(k[0])}_hm{int(k[1])}": int(v) for k, v in counts.loc[g].items()} for g in counts.index}
    def within_grade(z):
        r, oc = resid(z, xc); vals, wts = [], []
        for g in keep:
            m = (z.hg == 1).to_numpy() & (z.grade15 == g).to_numpy(); hm = z.hm.to_numpy() == 1
            if min(((~oc) & m & hm).sum(), ((~oc) & m & ~hm).sum(), (oc & m & hm).sum(), (oc & m & ~hm).sum()) == 0:
                continue
            c = (r[~oc & m & hm].mean() - r[~oc & m & ~hm].mean()) - (r[oc & m & hm].mean() - r[oc & m & ~hm].mean())
            vals.append(c); wts.append(((~oc) & m).sum())
        return float(np.average(vals, weights=wts))
    out["a_within_exact_grade"] = cw.jk(d, within_grade)
    def interaction(z):
        r, oc = resid(z, xc); co = []
        for msk in (~oc, oc):
            mp = z.math_pct.to_numpy()[msk] - 0.5; gr = z.grade15.to_numpy()[msk]; gr = gr - gr.mean()
            X = np.column_stack([np.ones(msk.sum()), mp, gr, mp * gr])
            co.append(np.linalg.lstsq(X, r[msk], rcond=None)[0][3])
        return co[0] - co[1]
    out["b_interaction_YC_minus_OC_per_grade_per_unit_rank"] = cw.jk(d, interaction)
    terc = d.groupby("yc").math_pct.transform(lambda s: pd.qcut(s, 3, labels=False))
    d3 = d.assign(mt=terc)
    out["c_top_minus_bottom_tercile_high_grade"] = cw.jk(d3, lambda z: cellnet(z, xc, ((z.hg == 1) & (z.mt == 2)).to_numpy()) - cellnet(z, xc, ((z.hg == 1) & (z.mt == 0)).to_numpy()))
    out["c_top_minus_bottom_tercile_low_grade"] = cw.jk(d3, lambda z: cellnet(z, xc, ((z.hg == 0) & (z.mt == 2)).to_numpy()) - cellnet(z, xc, ((z.hg == 0) & (z.mt == 0)).to_numpy()))
    dp = d.dropna(subset=["ppvt_z"]).copy()
    dp["hp"] = (dp.ppvt_z >= dp.groupby("yc").ppvt_z.transform("median")).astype(int)
    out["d_ppvt_effect_high_grade"] = cw.jk(dp, lambda z: cellnet(z, xc, ((z.hg == 1) & (z.hp == 1)).to_numpy()) - cellnet(z, xc, ((z.hg == 1) & (z.hp == 0)).to_numpy()))
    out["d_ppvt_effect_low_grade"] = cw.jk(dp, lambda z: cellnet(z, xc, ((z.hg == 0) & (z.hp == 1)).to_numpy()) - cellnet(z, xc, ((z.hg == 0) & (z.hp == 0)).to_numpy()))
    out["d_n_ppvt"] = int(len(dp))
    return out


# ----------------------------------------------------------------------------- R2
def r2(d, xc):
    gcat = pd.cut(d.grade15, [-1, 4, 5, 6, 7, 8, 13], labels=["0-4", "5", "6", "7", "8", "9+"]).astype(str)
    dd = d.assign(gcat=gcat)
    xd = [c for c in xc if c != "grade15"]
    for lv in ["5", "6", "7", "8", "9+"]:
        dd[f"g_{lv}"] = (dd.gcat == lv).astype(float); xd.append(f"g_{lv}")
    out = {"oc_n_by_gcat": dd[dd.yc == 0].gcat.value_counts().to_dict(),
           "E1_linear_grade_main": cw.jk(d, lambda z: cw.resid_mean(z, xc, "neet", "neet")),
           "E1_grade_dummies": cw.jk(dd, lambda z: cw.resid_mean(z, xd, "neet", "neet"))}
    dx = d[d.grade15 < 9]
    out["E1_excluding_grade9plus"] = cw.jk(dx, lambda z: cw.resid_mean(z, xc, "neet", "neet"))
    out["n_excluded"] = int((d.grade15 >= 9).sum())
    return out


# ----------------------------------------------------------------------------- R3
def r3():
    base = pd.concat([nc.wave3(), nc.wave5()], ignore_index=True)
    base = base[base.region != nc.TIGRAY]
    # raw highest-grade codes for the coding variant (same row filters as 207)
    r3_ = pd.read_stata(nc.W3 / "sect4_hh_w3.dta", convert_categoricals=False, columns=["household_id2", "individual_id2", "hh_s4q01"])
    e3 = pd.read_stata(nc.W3 / "sect2_hh_w3.dta", convert_categoricals=False, columns=["household_id2", "individual_id2", "hh_s2q05"])
    g3 = r3_.merge(pd.read_stata(nc.W3 / "sect1_hh_w3.dta", convert_categoricals=False, columns=["household_id2", "individual_id2"]), on=["household_id2", "individual_id2"], how="inner").merge(e3, on=["household_id2", "individual_id2"], how="left")
    g3 = g3[g3.hh_s4q01 == "X"].hh_s2q05.to_numpy()
    r5_ = pd.read_stata(nc.W5 / "sect4_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "s4q00"])
    e5 = pd.read_stata(nc.W5 / "sect2_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id", "s2q06"])
    g5 = r5_.merge(pd.read_stata(nc.W5 / "sect1_hh_w5.dta", convert_categoricals=False, columns=["household_id", "individual_id"]), on=["household_id", "individual_id"], how="inner").merge(e5, on=["household_id", "individual_id"], how="left")
    g5 = g5[g5.s4q00 == 1].s2q06.to_numpy()
    full = pd.concat([nc.wave3(), nc.wave5()], ignore_index=True)
    assert len(full) == len(g3) + len(g5), "row alignment with 207 failed"
    full["grade_code"] = np.concatenate([g3, g5])
    full = full[full.region != nc.TIGRAY]
    full["b_main"] = (full.band == "G12 no post-sec").astype(float).where(full.band.notna())
    full["b_strict"] = ((full.band == "G12 no post-sec") & (full.grade_code == 12)).astype(float).where(full.band.notna())
    full["awaiting_ever"] = full.awaiting.where(full.band != "none")
    ref = json.loads((OUT / "ess3_vs_esps5_national_change_2026_11_20.json").read_text())["age20_24"]["V1_band_shares"]["G12 no post-sec"]
    out = {}
    for lab, lo, hi in (("age20_24", 20, 24), ("age19_25", 19, 25), ("age21_23", 21, 23)):
        y = full[full.age.between(lo, hi)]; a, b = y[y.wave == "2015/16"], y[y.wave == "2021/22"]
        row = {}
        for v in ("b_main", "b_strict", "awaiting", "awaiting_ever"):
            row[v] = {"2015/16": nc.wm(a, v), "2021/22": nc.wm(b, v), "change": nc.diff(nc.wm(a, v), nc.wm(b, v))}
        out[lab] = row
    chk = out["age20_24"]["b_main"]["change"]["diff_pp"]
    assert abs(chk - ref["change"]["diff_pp"]) < 1e-9, f"regression check vs 207 failed: {chk} vs {ref['change']['diff_pp']}"
    out["regression_check_vs_207"] = "passed"
    return out


# ----------------------------------------------------------------------------- R4
def r4():
    cid = lambda x: "ET" + str(int(x)).zfill(6)
    w = ed.wages_person()
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False, columns=["CHILDCODE", "ACTMSTR5"])
    a5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"].parent / "et_r5_occh_activity.dta", convert_categoricals=False)
    mm = a5.merge(r5, on="CHILDCODE"); mm = mm[mm.ACTR5 == mm.ACTMSTR5]
    amb = set(mm.groupby("CHILDCODE").filter(lambda g: len(g) > 1 and (g.ACTOWNR5.nunique() > 1 or g.ERNCSHR5.nunique() > 1)).CHILDCODE.map(cid))
    first = mm.drop_duplicates("CHILDCODE")
    h5 = pd.DataFrame({"childid": first.CHILDCODE.map(cid), "hours_m": first.ACTHRSR5.where(first.ACTHRSR5.between(1, 24)) * first.ACTDYMTR5.where(first.ACTDYMTR5.between(1, 31))})
    r7 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False, columns=["childid", "wrkdys12r7", "wrkwks12r7", "wrkhrs12r7"])
    h7 = pd.DataFrame({"childid": r7.childid, "hours_m": r7.wrkhrs12r7.where(r7.wrkhrs12r7.between(1, 24)) * r7.wrkdys12r7.where(r7.wrkdys12r7.between(1, 7)) * r7.wrkwks12r7.where(r7.wrkwks12r7.between(1, 5))})
    full = gb.build("Ethiopia"); full = full[full.observed22 == 1][["childid", "site", "female", "work12", "yc"]]
    d = full.merge(w, on="childid", how="left").merge(pd.concat([h5, h7]), on="childid", how="left")
    d["learn"] = np.log(d.earn.where((d.emp == True) & (d.work12 == 1) & (d.earn > 0)))
    d["lhour"] = np.log((d.earn / d.hours_m).where((d.emp == True) & (d.work12 == 1) & (d.earn > 0) & (d.hours_m > 0)))
    lo_hi = d.groupby("yc").learn.quantile([0.01, 0.99]).unstack()
    d["learn_w"] = d.learn.clip(lower=d.yc.map(lo_hi[0.01]), upper=d.yc.map(lo_hi[0.99]))
    def gap(z, v, stat="mean", mask=None):
        z = z if mask is None else z[mask(z)]
        a, b = z[z.yc == 0][v].dropna(), z[z.yc == 1][v].dropna()
        return (b.mean() - a.mean()) if stat == "mean" else (b.median() - a.median())
    lp = lambda r: {k: (v / 100 if k in ("est_pp", "se_pp") else ([x / 100 for x in v] if k == "ci_pp" else v)) for k, v in r.items()}
    out = {"n_ambiguous_excluded": len(amb),
           "main_reproduced": lp(cw.jk(d, lambda z: gap(z, "learn"))),
           "a_excl_ambiguous": lp(cw.jk(d[~d.childid.isin(amb)], lambda z: gap(z, "learn"))),
           "b_hourly": lp(cw.jk(d, lambda z: gap(z, "lhour"))),
           "c_winsorised": lp(cw.jk(d, lambda z: gap(z, "learn_w"))),
           "d_median": lp(cw.jk(d, lambda z: gap(z, "learn", "median"))),
           "e_men": lp(cw.jk(d, lambda z: gap(z, "learn", mask=lambda q: q.female == 0))),
           "e_women": lp(cw.jk(d, lambda z: gap(z, "learn", mask=lambda q: q.female == 1))),
           "n_hourly": {"OC": int(d[d.yc == 0].lhour.notna().sum()), "YC": int(d[d.yc == 1].lhour.notna().sum())}}
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    d = gb.prepare(gb.build("Ethiopia"), sp, "neet").copy()
    res = {"prespecified_in_docstring": True, "R1_learning_vs_years": r1(d, xc), "R2_thin_support": r2(d, xc), "R3_national_waiting": r3(), "R4_wages": r4()}
    (OUT / "robustness_headlines_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
