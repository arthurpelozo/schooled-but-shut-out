"""Falsification tests for the numeracy contrast, and a test of credential dilution (ANALYSIS_LOG #85; written 24 Nov 2026
BEFORE any of these estimates was computed). Post hoc relative to the original design: requested in the pre-submission
review. The contrast (script 203 L2): among young people at or above their cohort's median grade at 15, the divergence
of those in the top half of maths at 15 minus that of those in the bottom half, each netted against the older cohort's
same cell; Ethiopia, NEET: -9.9 points (Holm p 0.030). Main specification, site jackknife, t(G-1).

F1. Comparison countries: the same contrast in India and Peru. With no Ethiopia-specific shock it should be near zero.
F2. Within sites: the contrast estimated from regressions of the residual on the maths indicator with site fixed effects,
    within the high-grade half, by cohort (younger minus older cohort coefficient).
F3. Mathematics against vocabulary: the receptive-vocabulary contrast built the same way (top half of the within-
    language vocabulary score, script 213), the difference between the two contrasts on the common sample, and the
    maths contrast holding the vocabulary half fixed (residual on both indicators, within the high-grade half).
F4. Outside the gate: the contrast among young people who never reached the end of grade 12, and excluding the waiting
    group (corrected flags, #81). Low-maths, high-grade young people are the most likely to fail the reformed exam and
    wait, so if the contrast is the gate it should shrink here.
F5. The same contrast for 12-month work (sign reversed: protection is positive).
Readings, stated before running: the numeracy result is supported if the contrast is near zero in India and Peru, keeps
its size within sites and outside the gate, and exceeds the vocabulary contrast. It is weakened if it appears in India
or Peru as well, or vanishes outside the gate.

L. Dilution (the explanation the paper proposes): within each cohort, OLS of the outcome at 22 on the main specification
   with site fixed effects; the coefficients on grade at 15 and on the maths rank at 15, each scaled to one standard
   deviation of the regressor in the pooled sample; outcomes 12-month work, NEET and the log real pay of paid employees.
   Statistic: the cohort change in each coefficient and the difference between the two changes. Dilution predicts that
   the protective value of a grade fell while that of maths held. Also within the high-grade half.
Licensed microdata: aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import warnings

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
g2 = load("g2", "192_gateC_completion.py")
cw = load("cw", "198_causal_why.py")
ed = load("ed", "203_education_storyline.py")


def pp(r, f=100):
    if "est_pp" in r:  # cw.jk already reports percentage points
        return {"est": r["est_pp"], "se": r["se_pp"], "ci": r["ci_pp"], "p": r["p_t"], "G": r["G"]}
    return {k: (f * v if k in ("est", "se") else ([f * x for x in v] if k == "ci" else v)) for k, v in r.items()}


def add_cells(d):
    med = d.groupby("yc").grade15.transform("median")
    d = d.assign(hm=(d.math_pct >= 0.5).astype(int), hg=(d.grade15 >= med).astype(int))
    if "ppvt_z" in d:
        d["hp"] = (d.ppvt_z >= d.groupby("yc").ppvt_z.transform("median")).astype(int).where(d.ppvt_z.notna())
    return d


def contrast(z, xc, y, ind="hm", within=None):
    """E1_net(high grade, ind=1) - E1_net(high grade, ind=0)."""
    w = z if within is None else z[within(z)]
    a = ed.e1_net(w, xc, y, lambda q: (q.hg == 1) & (q[ind] == 1))
    b = ed.e1_net(w, xc, y, lambda q: (q.hg == 1) & (q[ind] == 0))
    return a - b


def within_site(z, xc, y, ind="hm", extra=None):
    r, oc = ed.resid(z, xc, y)
    z = z.assign(r=r)
    coefs = []
    for c in (1, 0):
        g = z[(z.yc == c) & (z.hg == 1)].dropna(subset=["r", ind] + ([extra] if extra else []))
        sites = sorted(g.site.unique())
        cols = [np.ones(len(g)), g[ind].to_numpy(float)] + ([g[extra].to_numpy(float)] if extra else [])
        S = (g.site.to_numpy()[:, None] == np.array(sites)[None, 1:]).astype(float)
        X = np.column_stack(cols + [S])
        coefs.append(np.linalg.lstsq(X, g.r.to_numpy(float), rcond=None)[0][1])
    return coefs[0] - coefs[1]


def gradients(d, xc, y):
    sd = {v: float(d[v].std()) for v in ("grade15", "math_pct")}
    def f(z):
        o = []
        for c in (0, 1):
            g = z[z.yc == c].dropna(subset=[y]); sites = sorted(g.site.unique())
            X = gb.design(g, xc, sites); b = np.linalg.lstsq(X, g[y].to_numpy(float), rcond=None)[0]
            o.append([b[1 + xc.index("grade15")] * sd["grade15"], b[1 + xc.index("math_pct")] * sd["math_pct"]])
        o = np.array(o)
        dg, dm = o[1, 0] - o[0, 0], o[1, 1] - o[0, 1]
        return np.array([o[0, 0], o[0, 1], o[1, 0], o[1, 1], dg, dm, dg - dm])
    est = f(d); sites = sorted(d.site.unique())
    th = np.array([f(d[d.site != s]) for s in sites]); G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean(axis=0)) ** 2, axis=0))
    from scipy import stats
    q = stats.t.ppf(0.975, G - 1)
    names = ["OC_grade_per_sd", "OC_maths_per_sd", "YC_grade_per_sd", "YC_maths_per_sd", "change_grade", "change_maths", "change_grade_minus_change_maths"]
    return {n: {"est": float(est[i]), "se": float(se[i]), "ci": [float(est[i] - q * se[i]), float(est[i] + q * se[i])],
                "p": float(2 * stats.t.sf(abs(est[i] / se[i]), G - 1))} for i, n in enumerate(names)}, sd


def main():
    warnings.filterwarnings("ignore")
    res = {"prespecified_in_docstring": True, "post_hoc": True}
    d, xc = ed.build()
    d = add_cells(d)
    eth = pp(cw.jk(d, lambda z: contrast(z, xc, "neet")))
    pub = json.loads((OUT / "education_storyline_2026_11_20.json").read_text())["L2_learning_vs_years"]["maths_effect_within_hi_grade"]["est_pp"]
    res["gate_reproduces_203_L2"] = {"computed": eth["est"], "published": pub, "pass": bool(abs(eth["est"] - pub) < 1e-6)}
    assert res["gate_reproduces_203_L2"]["pass"], res["gate_reproduces_203_L2"]
    res["Ethiopia_neet"] = eth
    # F1
    F1 = {}
    for c in ("India", "Peru"):
        dc = gb.build(c); sp = gc.main_spec(c); xcc = sp.xcols
        dc = add_cells(gb.prepare(dc, sp, "neet").copy())
        if dc[dc.yc == 0].grade15.isna().all():
            F1[c] = {"not_computable": "the older cohort has no grade completed at 15 (Round 3), the reason its model omits grade"}
            continue
        F1[c] = {**pp(cw.jk(dc, lambda z: contrast(z, xcc, "neet"))), "n_yc_hi_grade": int(((dc.yc == 1) & (dc.hg == 1)).sum())}
        F1[c]["work12"] = pp(cw.jk(dc.dropna(subset=["work12"]), lambda z: contrast(z, xcc, "work12")))
    res["F1_comparison_countries"] = F1
    # F2
    res["F2_within_site"] = pp(cw.jk(d, lambda z: within_site(z, xc, "neet")))
    # F3
    dp = d[d.hp.notna()].copy()
    res["F3_common_sample_n"] = int(len(dp))
    res["F3_maths_common_sample"] = pp(cw.jk(dp, lambda z: contrast(z, xc, "neet")))
    res["F3_vocab"] = pp(cw.jk(dp, lambda z: contrast(z, xc, "neet", ind="hp")))
    res["F3_maths_minus_vocab"] = pp(cw.jk(dp, lambda z: contrast(z, xc, "neet") - contrast(z, xc, "neet", ind="hp")))
    res["F3_maths_holding_vocab_within_site"] = pp(cw.jk(dp, lambda z: within_site(z, xc, "neet", extra="hp")))
    # F4
    res["F4_never_reached_g12"] = pp(cw.jk(d, lambda z: contrast(z, xc, "neet", within=lambda q: q.reach_g12 == 0)))
    wait = (d.reach_g12 == 1) & (d.ever_tert == 0)
    d["wait"] = wait.astype(int)
    res["F4_excluding_waiting_group"] = pp(cw.jk(d, lambda z: contrast(z, xc, "neet", within=lambda q: q.wait == 0)))
    res["F4_shares_pct"] = {"high_grade_low_maths_in_waiting_group": float(100 * d[(d.yc == 1) & (d.hg == 1) & (d.hm == 0)].wait.mean()),
                            "high_grade_high_maths_in_waiting_group": float(100 * d[(d.yc == 1) & (d.hg == 1) & (d.hm == 1)].wait.mean())}
    # F5
    res["F5_work12"] = pp(cw.jk(d.dropna(subset=["work12"]), lambda z: contrast(z, xc, "work12")))
    # L
    L = {}
    for y in ("work12", "neet", "learn"):
        f = 1 if y == "learn" else 100
        g, sd = gradients(d, xc, y)
        L[y] = {k: pp(v, f) for k, v in g.items()}
        gh, _ = gradients(d[d.hg == 1], xc, y)
        L[f"{y}_high_grade_half"] = {k: pp(v, f) for k, v in gh.items()}
    L["sd_of_regressors"] = sd
    L["units"] = "work12 and NEET: percentage points per pooled SD; learn: log points per pooled SD"
    res["L_dilution_gradients"] = L
    (OUT / "numeracy_falsification_2026_11_24.json").write_text(json.dumps(res, indent=1, default=float))

    def s(r):
        return f"{r['est']:+.2f} [{r['ci'][0]:+.2f}, {r['ci'][1]:+.2f}] p={r['p']:.3f}" if "p" in r else f"{r['est']:+.2f} [{r['ci'][0]:+.2f}, {r['ci'][1]:+.2f}]"
    print("gate", res["gate_reproduces_203_L2"])
    print("Ethiopia NEET", s(eth))
    for c in F1:
        print(c, F1[c]) if "not_computable" in F1[c] else print(c, "NEET", s(F1[c]), "| work", s(F1[c]["work12"]), "| n", F1[c]["n_yc_hi_grade"])
    for k in ("F2_within_site", "F3_maths_common_sample", "F3_vocab", "F3_maths_minus_vocab", "F3_maths_holding_vocab_within_site", "F4_never_reached_g12", "F4_excluding_waiting_group", "F5_work12"):
        print(k, s(res[k]))
    print("F4 shares", res["F4_shares_pct"])
    for y in ("work12", "neet", "learn", "work12_high_grade_half", "neet_high_grade_half", "learn_high_grade_half"):
        print("L", y, {k: s(v) for k, v in L[y].items()})


if __name__ == "__main__":
    main()
