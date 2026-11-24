"""Expected vs realised, channel by channel (ANALYSIS_LOG #50). PRE-SPECIFIED BEFORE COMPUTING (20 Nov 2026).

Idea: for each group, compare what the OC model EXPECTED with what HAPPENED, state by
state, and use for each group the data that speaks to its own mechanism (exam data for G12 reachers,
labour data for the rest, time-use data for the least schooled).

States at 22 (mutually exclusive, exhaustive):
  POST   enrolled and ever in post-secondary (TVET or university)
  OTHER  enrolled, never in post-secondary (still in school, catching up)
  WORK   not enrolled, worked in the last 12 months
  NEET   not enrolled, not working
Each state gets its own OC LPM (main spec, site FE). The outcomes sum to 1 and share X, so the OC
predictions sum to 1 and the four netted E1s sum EXACTLY to 0 in every cell (asserted). Any contrast
therefore decomposes additively: Delta_NEET = -(Delta_POST + Delta_OTHER + Delta_WORK).

Q1  Is A16 (maths protects among the more schooled) the job QUEUE (P2) or the exam GATE (P4)?
    Maths contrast (top minus bottom half, within the high-grade half, netted) for each state.
    Gate reading if the NEET protection is offset mainly by POST (more maths -> post-secondary).
    Queue reading if it is offset mainly by WORK.
    Gate-specific data: among those who reached the end of G12, the maths gradient (top minus bottom
    half) of (i) ever post-secondary and (ii) G12 course/exam failure, YC minus OC
    ('did the gate become more selective on maths?').
    Queue-specific data: among those NOT enrolled at 22, the maths contrast in P(work | not enrolled),
    netted (selected sample; reported with that caveat).
Q3  Why were the least schooled (grade 0-4 at 15) barely hit? The same four-state decomposition by grade
    band at 15. 'Late enrolment' reading: OTHER up, WORK down, NEET flat. 'Farm buffer' reading: WORK flat.
    Independent time-use data (constructed, same module in R5 and R7, a typical day): hours in paid work
    (hwork), family farm/business tasks (htask), chores (hchore), school + study (hschool + hstudy).
    E1 on hours by grade band, netted. Unlike the farm item, this measure has no wording drift (C11).
Q5  Women's cohort-vs-period split (A3d assumed P_women = P_men). Breakdown framing: the ratio
    P_women / P_men at which the women's cohort component reaches 0, from the 197 bounds.
Site jackknife t(19). Aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import warnings
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
g2 = load("g2", "192_gateC_completion.py")
cw = load("cw", "198_causal_why.py")
ed = load("ed", "203_education_storyline.py")
OUT = gb.OUT
STATES = ["POST", "OTHER", "WORK", "NEET"]
HOURS = ["hwork", "htask", "hchore", "hschool_study"]


def prep():
    d, xc = ed.build()
    d = d.dropna(subset=["enrolled", "work12", "ever_tert"]).copy()
    d["POST"] = ((d.enrolled == 1) & (d.ever_tert == 1)).astype(float)
    d["OTHER"] = ((d.enrolled == 1) & (d.ever_tert == 0)).astype(float)
    d["WORK"] = ((d.enrolled == 0) & (d.work12 == 1)).astype(float)
    d["NEET_s"] = ((d.enrolled == 0) & (d.work12 == 0)).astype(float)
    assert np.allclose(d[["POST", "OTHER", "WORK", "NEET_s"]].sum(axis=1), 1.0)
    assert np.allclose(d.NEET_s, d.neet), "state NEET must equal the official NEET"
    med = d.groupby("yc").grade15.transform("median")
    d["hg"] = (d.grade15 >= med).astype(int); d["hm"] = (d.math_pct >= 0.5).astype(int)
    d["gband"] = pd.cut(d.grade15, [-1, 4, 6, 8, 13], labels=["0-4", "5-6", "7-8", "9+"]).astype(str)
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round", "hwork", "htask", "hchore", "hschool", "hstudy"])
    t = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]])
    t = t.assign(hschool_study=t.hschool + t.hstudy)[["childid"] + HOURS]
    for h in HOURS:
        t[h] = t[h].where(t[h].between(0, 24))
    return d.merge(t, on="childid", how="left"), xc


def res_all(dd, xc, y):
    oc = (dd.yc == 0).to_numpy()
    return dd[y].to_numpy(float) - g2.fit_lpm(dd, xc, y, oc), oc


def cell_net(dd, xc, y, m):
    r, oc = res_all(dd, xc, y)
    keep = ~np.isnan(r)
    return r[~oc & m & keep].mean() - r[oc & m & keep].mean()


def decomp(dd, xc, mask_a, mask_b, ys):
    return {y: cell_net(dd, xc, y, mask_a(dd)) - cell_net(dd, xc, y, mask_b(dd)) for y in ys}


def q1(d, xc):
    ys = ["POST", "OTHER", "WORK", "NEET_s"]
    hi1 = lambda z: ((z.hg == 1) & (z.hm == 1)).to_numpy(); hi0 = lambda z: ((z.hg == 1) & (z.hm == 0)).to_numpy()
    est = decomp(d, xc, hi1, hi0, ys)
    assert abs(sum(est.values())) < 1e-9, f"state contrasts must sum to 0, got {sum(est.values())}"
    out = {"maths_contrast_high_grade_by_state": {y: cw.jk(d, lambda z, y=y: decomp(z, xc, hi1, hi0, [y])[y]) for y in ys},
           "identity_sum_check": float(sum(est.values()))}
    lo1 = lambda z: ((z.hg == 0) & (z.hm == 1)).to_numpy(); lo0 = lambda z: ((z.hg == 0) & (z.hm == 0)).to_numpy()
    out["maths_contrast_low_grade_by_state"] = {y: cw.jk(d, lambda z, y=y: decomp(z, xc, lo1, lo0, [y])[y]) for y in ys}
    out["expected_vs_realised_high_grade"] = {}
    for lab, m in (("high_maths", hi1), ("low_maths", hi0)):
        row = {}
        for y in ys:
            r, oc = res_all(d, xc, y); mm = m(d) & ~oc
            actual = d[y].to_numpy(float)[mm].mean(); expected = actual - r[mm].mean()
            row[y] = {"YC_actual_pct": float(100 * actual), "OC_model_expected_pct": float(100 * expected)}
        out["expected_vs_realised_high_grade"][lab] = row
    g = d[d.reach_g12 == 1].copy()
    def grad(z, v):
        o = []
        for c in (0, 1):
            h = z[z.yc == c]
            o.append(h[h.hm == 1][v].mean() - h[h.hm == 0][v].mean())
        return o[1] - o[0]
    out["gate_G12_reachers"] = {"n": {"OC": int((g.yc == 0).sum()), "YC": int((g.yc == 1).sum())},
                                "maths_gradient_tertiary_YC_minus_OC": cw.jk(g, lambda z: grad(z, "ever_tert")),
                                "maths_gradient_fail_YC_minus_OC": cw.jk(g, lambda z: grad(z, "g12_fail")),
                                "raw_pct": {f"{'YC' if c else 'OC'}_{'hiM' if m else 'loM'}": {"tert": float(100 * g[(g.yc == c) & (g.hm == m)].ever_tert.mean()), "fail": float(100 * g[(g.yc == c) & (g.hm == m)].g12_fail.mean()),
                                                                                              "n": int(((g.yc == c) & (g.hm == m)).sum())} for c in (0, 1) for m in (0, 1)}}
    ne = d[d.enrolled == 0].copy()
    out["queue_not_enrolled_work_maths_contrast_high_grade"] = cw.jk(ne, lambda z: cell_net(z, xc, "work12", hi1(z)) - cell_net(z, xc, "work12", hi0(z)))
    out["queue_not_enrolled_n"] = {"OC": int((ne.yc == 0).sum()), "YC": int((ne.yc == 1).sum())}
    return out


def q3(d, xc):
    ys = ["POST", "OTHER", "WORK", "NEET_s"]
    out = {"by_band": {}, "hours_by_band": {}, "hours_coverage_pct": {c: float(100 * d[d.yc == c].hwork.notna().mean()) for c in (0, 1)}}
    for b in ["0-4", "5-6", "7-8", "9+"]:
        m = lambda z, b=b: (z.gband == b).to_numpy()
        out["by_band"][b] = {"n_yc": int(((d.yc == 1) & (d.gband == b)).sum()), **{y: cw.jk(d, lambda z, y=y, m=m: cell_net(z, xc, y, m(z))) for y in ys}}
        dh = d.dropna(subset=HOURS)
        out["hours_by_band"][b] = {"n_yc": int(((dh.yc == 1) & (dh.gband == b)).sum()),
                                   **{h: {**cw.jk(dh, lambda z, h=h, m=m: cell_net(z, xc, h, m(z)) / 100.0), "unit": "hours/day (est_pp/100... see note)"} for h in HOURS},
                                   "raw_hours": {f"{'YC' if c else 'OC'}": {h: float(dh[(dh.yc == c) & (dh.gband == b)][h].mean()) for h in HOURS} for c in (0, 1)}}
    out["note_hours_units"] = "cw.jk multiplies by 100; dividing by 100 inside makes est_pp and ci_pp equal to hours/day"
    gb04 = d[(d.yc == 1) & (d.gband == "0-4") & (d.enrolled == 1)]
    out["grade04_YC_enrolled_attainment_at22"] = {"n": int(len(gb04)), "grade22_distribution": gb04.grade22.value_counts().sort_index().to_dict()}
    return out


def q5():
    e4 = json.loads((OUT / "E4_bounds_2026_11_20.json").read_text())
    D22w = e4["observed_pp"]["D22_women"][0]; P_lo, P_hi = e4["men"]["period_P_bounds_pp"]
    return {"D22_women_pp": D22w, "P_men_bounds_pp": [P_lo, P_hi],
            "ratio_Pw_over_Pm_at_which_women_cohort_component_is_zero": [D22w / P_hi, D22w / P_lo],
            "reading": "the women's cohort component is <= 0 whenever the women's period effect is at least this fraction of the men's"}


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d, xc = prep()
    res = {"prespecified_in_docstring": True, "Q1_queue_vs_gate": q1(d, xc), "Q3_least_schooled": q3(d, xc), "Q5_women_split": q5()}
    (OUT / "expected_vs_realised_channels_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
