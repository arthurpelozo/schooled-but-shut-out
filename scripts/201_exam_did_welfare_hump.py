"""Loose ends W-10, W-11, W-12 (ANALYSIS_LOG #34). PRE-SPECIFIED HERE BEFORE COMPUTING (20 Nov 2026).

W-10 EXAM REFORM, ADJACENT-GRADE DiD (Ethiopia). Uses the C-3 on-track mapping: G12 class =
     2016 + 11 - grade15 (grade completed at 15). Grade 6 -> class 2021 (sat the first reformed,
     university-campus exam in Oct 2022); grade 7 -> class 2020 (sat the delayed, pre-reform exam in
     2021). The OC at 15 (2009) had the same grade-to-exam timing under the old regime, so differencing
     against the OC removes fixed grade differences and the one-year difference in time since the
     exam (right-censoring at 22).
       DiD = [rbar_YC(g6) - rbar_OC(g6)] - [rbar_YC(g7) - rbar_OC(g7)]
     where r is the residual from the OC LPM of y on the main spec with site FE (the same-group OC
     residual is netted, per the F1 correction). Main cut 6 vs 7; band cut {5,6} vs {7,8}. Placebo
     cut 7 vs 8: both classes on track to pre-reform exams, so the DiD should be about 0 if the reform
     is the mechanism.
     Outcomes: ever tertiary by 22 (primary), NEET, enrolled at 22, reached the end of G12
     (progression check: the exam cannot affect reaching G12). Holm over the 4 outcomes for the main
     cut. ITT: progression is not always on track; the share whose first G12 year equals the
     predicted class is reported.
     Prediction if the reform cut tertiary entry: DiD(ever_tert) < 0 in the main cut, about 0 in the
     placebo cut.
W-11 WELFARE COST OF NEET (descriptive; association, not causal).
     YC at 22, 2023 (all three countries): PHQ-8 count (binary items, 0-8; all 8 valid required);
     PSS-10 (0-40; positive items reverse-coded: strcnfdppr7, strgngyrr7, strctrlirr7, strontpr7);
     Cantril ladder (1-9).
     (a) NEET gap within the YC: OLS of the outcome on NEET + main spec + site FE; site jackknife.
     (b) Ethiopia: displaced NEET (would have worked absent COVID or the conflict) vs other NEET; raw
         difference with a jackknife.
     (c) Ladder at 22 across cohorts (R5 LADNOWR5 vs R7 ladderr7, same 1-9 wording): E1-type residual
         (OC model) and the NEET-ladder gap in each cohort.
W-12 HUMP OUTSIDE ETHIOPIA (confirmation on data the F3 test did not use). Ever tertiary is not
     harmonised for India and Peru, so the ranking variable is the rank of OC-predicted P(enrolled at
     22 | X15) (pre-specified here). Ethiopia is re-run with this ranking to check comparability with
     F3b. Statistic: the YC minus OC quadratic coefficient of the NEET residual on the centred rank
     (F3b form); site jackknife. Prediction: a negative quadratic (hump) in Ethiopia only.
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
PSS_POSITIVE = ["strcnfdppr7", "strgngyrr7", "strctrlirr7", "strontpr7"]
PSS_ALL = ["strunexpr7", "strcntrlr7", "strnrvsr7", "strcnfdppr7", "strgngyrr7", "strnocpr7", "strctrlirr7", "strontpr7", "strangrdr7", "strnovcmr7"]
PHQ = [f"phq8r7_{k}" for k in range(1, 9)]
LADDER_R5 = {"Ethiopia": "LADNOWR5", "India": "LADNOWR5", "Peru": "STNPRSR5"}


def jk_vec(d, fun):
    sites = sorted(d.site.unique())
    est = np.atleast_1d(fun(d)); th = np.array([np.atleast_1d(fun(d[d.site != s])) for s in sites]); G = len(sites)
    assert np.all(np.isfinite(th))
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean(axis=0)) ** 2, axis=0))
    return est, se, G


def fmt(est, se, G, scale=100.0):
    q = stats.t.ppf(0.975, G - 1)
    return {"est": float(scale * est), "ci": [float(scale * (est - q * se)), float(scale * (est + q * se))], "p_t": float(2 * stats.t.sf(abs(est / se), G - 1)) if se > 0 else None}


# ----------------------------------------------------------------------------- W-10
def did_fun(dd, xc, y, ga, gb_):
    oc = (dd.yc == 0).to_numpy()
    p = g2.fit_lpm(dd, xc, y, oc)
    r = dd[y].to_numpy(float) - p
    g = dd.grade15.to_numpy()
    def m(cohort_mask, grades):
        k = cohort_mask & np.isin(g, grades)
        assert k.sum() > 0
        return r[k].mean()
    return (m(~oc, ga) - m(oc, ga)) - (m(~oc, gb_) - m(oc, gb_))


def w10():
    df = gc.education_flags(gb.build("Ethiopia"))
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    out = {"cuts": {}}
    cuts = {"main_6_vs_7": ([6], [7]), "band_56_vs_78": ([5, 6], [7, 8]), "placebo_7_vs_8": ([7], [8])}
    pv = {}
    for y in ("ever_tert", "neet", "enrolled", "reach_g12"):
        d = gb.prepare(df, sp, y)
        for cname, (ga, gb_) in cuts.items():
            n = {f"{'YC' if c else 'OC'}_g{gs}": int(((d.yc == c) & d.grade15.isin(gr)).sum()) for c in (0, 1) for gs, gr in (("A", ga), ("B", gb_))}
            est, se, G = jk_vec(d, lambda dd: did_fun(dd, xc, y, ga, gb_))
            out["cuts"].setdefault(cname, {})[y] = {**fmt(est[0], se[0], G), "n": n,
                                                     "raw_means_pct": {f"{'YC' if c else 'OC'}_g{gs}": float(100 * d[(d.yc == c) & d.grade15.isin(gr)][y].mean()) for c in (0, 1) for gs, gr in (("A", ga), ("B", gb_))}}
            if cname == "main_6_vs_7":
                pv[y] = out["cuts"][cname][y]["p_t"]
    keys = sorted(pv, key=pv.get); adj = {}; run = 0
    for i, k in enumerate(keys):
        run = max(run, min(1.0, (len(keys) - i) * pv[k])); adj[k] = run
    out["holm_main_cut"] = adj
    y7 = df[(df.yc == 1) & df.grade15.isin([6, 7]) & df.g12_class.notna()]
    out["on_track_share_pct"] = {f"g{g}": float(100 * (y7[y7.grade15 == g].g12_class == 2016 + 11 - g).mean()) for g in (6, 7)}
    out["reached_g12_any_year_pct"] = {f"g{g}": float(100 * df[(df.yc == 1) & (df.grade15 == g) & (df.observed22 == 1)].g12_class.notna().mean()) for g in (6, 7)}
    return out


# ----------------------------------------------------------------------------- W-11
def welfare_vars(country, cohort):
    f = cw.r7_path(country, cohort)
    r = pd.read_stata(f, convert_categoricals=False, columns=["childid", "ladderr7"] + PHQ + PSS_ALL)
    o = pd.DataFrame({"childid": r.childid})
    ph = r[PHQ].where(r[PHQ].isin([0, 1]))
    o["phq8"] = ph.sum(axis=1).where(ph.notna().all(axis=1))
    ps = r[PSS_ALL].where(r[PSS_ALL].isin([0, 1, 2, 3, 4]))
    for c in PSS_POSITIVE:
        ps[c] = 4 - ps[c]
    o["pss10"] = ps.sum(axis=1).where(ps.notna().all(axis=1))
    lad = r.ladderr7.where(r.ladderr7.between(1, 9))
    assert set(lad.dropna().unique()) <= set(range(1, 10)), "ladder outside 1-9"
    o["ladder"] = lad
    return o


def ols_coef_neet(dd, xc, y):
    sites = sorted(dd.site.unique())
    X = np.column_stack([gb.design(dd, xc, sites), dd.neet.to_numpy(float)])
    b = np.linalg.lstsq(X, dd[y].to_numpy(float), rcond=None)[0]
    return b[-1]


def w11():
    out = {}
    for country in ("Ethiopia", "India", "Peru"):
        df = gb.build(country)
        sp = gc.main_spec(country); xc = sp.xcols
        d = gb.prepare(df, sp, "neet")
        y = d[d.yc == 1].merge(welfare_vars(country, "yc"), on="childid", how="left")
        res = {}
        for v in ("phq8", "pss10", "ladder"):
            yy = y.dropna(subset=[v])
            est, se, G = jk_vec(yy, lambda dd, v=v: ols_coef_neet(dd, xc, v))
            res[v] = {"n": int(len(yy)), "mean_NEET": float(yy[yy.neet == 1][v].mean()), "mean_notNEET": float(yy[yy.neet == 0][v].mean()),
                      "sd_all": float(yy[v].std()), "adj_NEET_gap": fmt(est[0], se[0], G, scale=1.0)}
        if country == "Ethiopia":
            cf = cw.counterfactual_vars("Ethiopia", "yc")[["childid", "work_cf"]]
            n = y[y.neet == 1].merge(cf, on="childid", how="left").dropna(subset=["work_cf"])
            disp = {}
            for v in ("phq8", "pss10", "ladder"):
                nn = n.dropna(subset=[v])
                est, se, G = jk_vec(nn, lambda dd, v=v: dd[dd.work_cf == 1][v].mean() - dd[dd.work_cf == 0][v].mean())
                disp[v] = {"n_displaced": int((nn.work_cf == 1).sum()), "n_other_NEET": int((nn.work_cf == 0).sum()), "displaced_minus_other": fmt(est[0], se[0], G, scale=1.0)}
            res["displaced_vs_other_NEET"] = disp
        # ladder across cohorts at 22
        lv = LADDER_R5[country]  # same question wording; Peru uses a different variable name
        r5 = pd.read_stata(gb.COUNTRY[country]["r5"], convert_categoricals=False, columns=["CHILDCODE", lv])
        l5 = pd.DataFrame({"childid": r5.CHILDCODE.map(lambda x: gb.COUNTRY[country]["pre"] + str(int(x)).zfill(6)), "ladder": r5[lv].where(r5[lv].between(1, 9))})
        l7 = welfare_vars(country, "yc")[["childid", "ladder"]]
        dl = d.merge(pd.concat([l5, l7]), on="childid", how="left").dropna(subset=["ladder"])
        est, se, G = jk_vec(dl, lambda dd: cw.resid_mean(dd, xc, "ladder", "ladder"))
        gap = {}
        for c in (0, 1):
            dc_ = dl[dl.yc == c]
            e2, s2, G2 = jk_vec(dc_, lambda dd: ols_coef_neet(dd, xc, "ladder"))
            gap["OC22" if c == 0 else "YC22"] = fmt(e2[0], s2[0], G2, scale=1.0)
        res["ladder_cross_cohort"] = {"n_oc": int((dl.yc == 0).sum()), "n_yc": int((dl.yc == 1).sum()), "mean_OC22": float(dl[dl.yc == 0].ladder.mean()),
                                      "mean_YC22": float(dl[dl.yc == 1].ladder.mean()), "E1_ladder_steps": fmt(est[0], se[0], G, scale=1.0), "NEET_gap_by_cohort": gap}
        out[country] = res
    return out


# ----------------------------------------------------------------------------- W-12
def hump_coefs(dd, xc):
    o = (dd.yc == 0).to_numpy()
    pe = g2.fit_lpm(dd, xc, "enrolled", o)
    p = g2.fit_lpm(dd, xc, "neet", o)
    r = dd.neet.to_numpy(float) - p
    out = []
    for mask in (~o, o):
        z = pd.Series(pe[mask]).rank(pct=True).to_numpy() - 0.5
        X = np.column_stack([np.ones_like(z), z, z ** 2])
        out.append(np.linalg.lstsq(X, r[mask], rcond=None)[0][2])
    return np.array([out[0], out[1], out[0] - out[1]])


def w12():
    out = {}
    for country in ("Ethiopia", "India", "Peru"):
        df = gb.build(country)
        sp = gc.main_spec(country); xc = sp.xcols
        d = gb.prepare(df, sp, "neet").dropna(subset=["enrolled"])
        est, se, G = jk_vec(d, lambda dd: hump_coefs(dd, xc))
        out[country] = {k: fmt(est[j], se[j], G) for j, k in enumerate(("YC_quad_pp", "OC_quad_pp", "YC_minus_OC_quad_pp"))}
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    res = {"prespecified_in_docstring": True, "W10_exam_adjacent_grade_DiD": w10(), "W11_welfare": w11(), "W12_hump_outside_Ethiopia": w12()}
    (OUT / "exam_did_welfare_hump_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
