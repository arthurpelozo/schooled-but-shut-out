"""Exposure re-test + two untested model implications (ANALYSIS_LOG #42). PRE-SPECIFIED BEFORE COMPUTING (20 Nov 2026).

Why the exposure re-test: B34 ('schooling did not move youth into the hit sector') rested on ONE
definition of the hit sector (non-farm self-employment + irregular wage), ONE schooling measure
(grade at 15) and an OC-predicted index. The claim is made concrete either way.
Pre-specified grid:
  Hit-sector definitions (main activity at 22; S2 sector codes):
    D1  non-farm self-employment (the A11 sector: -7.7 of -11.8)
    D2  every sector whose S2 divergence was negative: non-farm self, irregular wage, salaried, other
    D3  any non-farm work (farm-buffer framing: everything except farm self-employment and agricultural wage)
    D4  non-farm self + irregular wage (the original B34 definition)
  Schooling measures: (a) grade completed at 15 (pre-determined; bands 0-4 / 5-6 / 7-8 / 9+);
                      (b) attainment at 22 (G8 or less / G9-11 / post-secondary = TVET or university;
                          G12-only is YC-only, n_OC = 7, so excluded from OC shares and reported apart).
T1  Pre-shock allocation (OC at 22, 2016): share in D among ALL youth and among the employed, by
    schooling band; linear slope across band index (site jackknife, t(19)). 'Schooling moves youth into
    the hit sectors' => positive slope.
T2  Shift-share by schooling band: predicted work divergence_g = sum_k s_gk(OC) * rho_k, with rho_k =
    E1_k / s_k(OC), the proportional contraction of sector k (from 198 S2, fixed). Compared with the
    actual work12 divergence by band (OC same-band residual netted). Exposure explains the pattern if
    predicted and actual both become more negative with schooling.
T3  Individual-level: OC-predicted P(D | X15) quintiles; trend of the work12 and NEET divergence
    (as in 203 E-2, now for D1-D4).
Interpretation rule: the exposure channel counts as SUPPORTED only if T1 (employed share) and T2
(predicted loss) both rise with schooling under at least the A11 definition (D1) or the farm-buffer
definition (D3) and for both schooling measures; as PARTIAL if under one measure only; otherwise NOT
SUPPORTED. Cross-country evidence is in script 208.

P2-area  Maths protection where queues bind: the maths effect within the high-grade half (203 #2) computed
         separately for urban and rural youth at 15; difference urban minus rural (jackknife).
         Prediction: more negative in urban areas.
P4-iii   Waiting and local demand: among YC who reached the end of G12 without post-secondary (n = 154),
         waiting = NEET and wants to return to education (rtnedur7 == 1); also NEET alone. Site means vs
         OC-reported site job loss (199, stayers); WLS slope, RI with 99,999 permutations (seed 20261120).
         Prediction: positive. Low power stated in advance (about 8 youth per site).
Aggregates only.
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
g2 = load("g2", "192_gateC_completion.py")
cw = load("cw", "198_causal_why.py")
sx = load("sx", "199_site_exposure_and_validity.py")
ed = load("ed", "203_education_storyline.py")
OUT = gb.OUT
SEED, R_PERM = 20261120, 99_999
DEFS = {"D1_nonfarm_self": {"nonfarm_self"}, "D2_all_contracted": {"nonfarm_self", "irregular_wage", "salaried", "other"},
        "D3_any_nonfarm": {"nonfarm_self", "irregular_wage", "salaried", "other", "domestic"}, "D4_nonfarm_self_irregular": {"nonfarm_self", "irregular_wage"}}
WORK_SECTORS = ["farm_self", "agri_wage", "nonfarm_self", "irregular_wage", "salaried", "domestic", "other"]


def prep():
    d, xc = ed.build()
    d["sector"] = np.where(d.work12 == 1, d.sector.fillna("code_missing"), "not_working")
    d["gband15"] = pd.cut(d.grade15, cw.GBANDS, labels=cw.GBAND_LABELS).astype(str)
    d["aband22"] = d.band22.map({"G8 or less": "G8 or less", "G9-11": "G9-11", "TVET only": "post-secondary", "university": "post-secondary", "G12 reached": "G12 only"})
    for k, sset in DEFS.items():
        d[k] = (d.sector.isin(sset)).astype(float)
    for k in WORK_SECTORS:
        d[f"s_{k}"] = (d.sector == k).astype(float)
    return d, xc


def slope_over_bands(vals):
    x = np.arange(len(vals)) - (len(vals) - 1) / 2
    return float(np.sum(x * np.array(vals)) / np.sum(x * x))


def t1(d, bcol, bands):
    oc = d[d.yc == 0]
    out = {}
    for k in DEFS:
        def shares(z, emp_only):
            vals = []
            for b in bands:
                g = z[(z[bcol] == b) & ((z.work12 == 1) if emp_only else True)]
                vals.append(g[k].mean())
            return vals
        row = {}
        for emp_only, lab in ((False, "share_of_all"), (True, "share_of_employed")):
            row[lab] = {b: float(100 * v) for b, v in zip(bands, shares(oc, emp_only))}
            r = cw.jk(oc, lambda z, e=emp_only: slope_over_bands(shares(z, e)))
            row[f"slope_{lab}_pp_per_band"] = r
        out[k] = row
    out["n_OC_by_band"] = {b: int((oc[bcol] == b).sum()) for b in bands}
    return out


def t2(d, xc, bcol, bands):
    s2 = json.loads((OUT / "causal_why_2026_11_20.json").read_text())["S2_sector_decomposition_Ethiopia"]
    rho = {k: s2["E1_by_sector"][k]["est_pp"] / s2["shares_pct"][k]["OC22"] for k in WORK_SECTORS if s2["shares_pct"][k]["OC22"] > 0}
    oc = d[d.yc == 0]
    pred = {}
    for b in bands:
        g = oc[oc[bcol] == b]
        pred[b] = float(sum(100 * g[f"s_{k}"].mean() * rho[k] for k in rho))
    actual = {b: cw.jk(d, lambda z, b=b: ed.e1_net(z, xc, "work12", lambda w: w[bcol] == b)) for b in bands}
    return {"rho_proportional_contraction": rho, "predicted_work_divergence_pp": pred, "predicted_slope_pp_per_band": slope_over_bands([pred[b] for b in bands]),
            "actual_work_divergence": actual, "actual_slope_pp_per_band": cw.jk(d, lambda z: slope_over_bands([ed.e1_net(z, xc, "work12", lambda w, b=b: w[bcol] == b) for b in bands]))}


def t3(d, xc):
    out = {}
    oc = (d.yc == 0).to_numpy()
    for k in DEFS:
        e = g2.fit_lpm(d, xc, k, oc)
        dd = d.assign(eq_idx=np.digitize(e, np.quantile(e[oc], [0.2, 0.4, 0.6, 0.8])))
        res = {"mean_index_by_grade15_band_OC_pct": {g: float(100 * e[oc & (d.gband15 == g).to_numpy()].mean()) for g in cw.GBAND_LABELS}}
        for y in ("work12", "neet"):
            def trend(z, y=y):
                v = np.array([ed.e1_net(z, xc, y, lambda w, q=q: w.eq_idx == q) for q in range(5)])
                return float(np.sum((np.arange(5) - 2.0) * v) / 10.0)
            res[f"trend_{y}_pp_per_quintile"] = cw.jk(dd, trend)
        out[k] = res
    return out


def p2_area(d, xc):
    med = d.groupby("yc").grade15.transform("median")
    d = d.assign(hm=(d.math_pct >= 0.5).astype(int), hg=(d.grade15 >= med).astype(int))
    def maths_effect(z, area):
        a = ed.e1_net(z, xc, "neet", lambda w: (w.hg == 1) & (w.hm == 1) & (w.urban15 == area))
        b = ed.e1_net(z, xc, "neet", lambda w: (w.hg == 1) & (w.hm == 0) & (w.urban15 == area))
        return a - b
    out = {"n_yc_high_grade": {f"{'urban' if a else 'rural'}_maths_{'hi' if m else 'lo'}": int(((d.yc == 1) & (d.hg == 1) & (d.hm == m) & (d.urban15 == a)).sum()) for a in (0, 1) for m in (0, 1)}}
    out["maths_effect_within_high_grade_urban"] = cw.jk(d, lambda z: maths_effect(z, 1))
    out["maths_effect_within_high_grade_rural"] = cw.jk(d, lambda z: maths_effect(z, 0))
    out["urban_minus_rural"] = cw.jk(d, lambda z: maths_effect(z, 1) - maths_effect(z, 0))
    return out


def p4iii(d, rng):
    g = d[(d.yc == 1) & (d.band22 == "G12 reached")].copy()
    rtn = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False, columns=["childid", "rtnedur7"])
    g = g.merge(rtn, on="childid", how="left")
    g["waiting"] = ((g.neet == 1) & (g.rtnedur7 == 1)).astype(float)
    ex = sx.site_exposure("Ethiopia", True)
    s = g.groupby("site").agg(waiting=("waiting", "mean"), neet=("neet", "mean"), n=("neet", "size")).join(ex[["job"]], how="inner")
    out = {"n_youth": int(len(g)), "G_sites": int(len(s)), "youth_per_site_median": float(s.n.median()), "waiting_pct": float(100 * g.waiting.mean())}
    for y in ("waiting", "neet"):
        b, se, dof = sx.wls_slope(s[y].to_numpy(float), s.job.to_numpy(float), s.n.to_numpy(float))
        out[f"{y}_slope_pp_per_10pp_job_loss"] = {"est": float(100 * b * 0.1), "se": float(100 * se * 0.1), "p_hc2": float(2 * stats.t.sf(abs(b / se), dof)),
                                                  "p_ri": float(sx.ri_p(s[y].to_numpy(float), s.job.to_numpy(float), s.n.to_numpy(float), rng))}
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    rng = np.random.default_rng(SEED)
    d, xc = prep()
    res = {"prespecified_in_docstring": True}
    res["T1_grade15"] = t1(d, "gband15", cw.GBAND_LABELS)
    res["T1_attain22"] = t1(d, "aband22", ["G8 or less", "G9-11", "post-secondary"])
    res["T1_attain22_G12only_YC_share_in_D_pct"] = {k: float(100 * d[(d.yc == 1) & (d.aband22 == "G12 only")][k].mean()) for k in DEFS}
    res["T2_grade15"] = t2(d, xc, "gband15", cw.GBAND_LABELS)
    res["T2_attain22"] = t2(d, xc, "aband22", ["G8 or less", "G9-11", "post-secondary"])
    res["T3_index_quintiles"] = t3(d, xc)
    res["P2_area"] = p2_area(d, xc)
    res["P4iii_waiting_vs_site_job_loss"] = p4iii(d, rng)
    (OUT / "exposure_retest_model_checks_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
