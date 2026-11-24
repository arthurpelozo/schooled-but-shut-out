"""Bumping down the job ladder: a direct test of the gate-queue spillover G1/A23 (ANALYSIS_LOG #65).
PRE-SPECIFIED BEFORE COMPUTING (21 Nov 2026). Feasibility was checked on counts only (#64).

Claim under test (A23): the tightened exit gate pushed high achievers into a shrinking job queue,
bumping low achievers into NEET. A23 shows WHO works. Reder (1955) and Devereux (2002) imply more:
in a slack market employers raise hiring standards, so better-qualified workers take jobs that
less-qualified workers would otherwise hold. This script asks WHICH jobs the displaced high achievers
took, and which jobs the low achievers lost.

Sample: Ethiopia, the more-schooled half at 15 (grade15 >= cohort median), as in 214 Q1.
States at 22 (exhaustive, 214 definitions with WORK split by job tier):
  POST, OTHER (enrolled), WORK_SAL (not enrolled, main activity regular salaried employment),
  WORK_OTH (not enrolled, any other work: farm, non-farm self-employment, irregular or agricultural
  wage, domestic, other), NEET. One OC LPM per state (main spec, site FE); netted E1s sum to 0 in every
  cell (asserted). Maths halves within cohort (math_pct >= 0.5).
Tests (Holm over T1 and T2):
  T1 (primary)  maths contrast (high minus low maths) of the netted E1 for WORK_SAL.
                Bumping prediction: T1 > 0 (high achievers gained top-tier jobs relative to expectation,
                low achievers lost them).
  T2            netted E1 for WORK_OTH among high-maths youth. Downgrading prediction: T2 > 0 (displaced
                high achievers took lower-tier work beyond expectation).
Readings (stated in advance):
  T1 > 0 significant: bumping at the top of the ladder (the good jobs moved to high achievers).
  T1 about 0 and T2 > 0: the displaced high achievers filled lower-tier work, competing with low
     achievers there (bumping at the bottom, downgrading).
  T1 about 0 and T2 about 0: a queue without downgrading; A23 stays a 'who works' result.
Secondary, conditional on working (selected sample; descriptive):
  S1 P(salaried | WORK) by cohort x maths half, and its maths gradient, YC minus OC.
  S2 job-ladder index: each job tier's mean maths percentile among OC workers (more-schooled half);
     the mean index of YC vs OC workers by maths half (do high achievers now hold jobs typical of
     lower achievers?).
Also reported: the full 5-state expected-vs-realised table for both maths halves.
Site jackknife t(19). Aggregates only.

POST-HOC (added after the first run, labelled in the JSON):
  PH1 S2 is not a valid job-quality ladder: in the OC, salaried workers have a LOWER mean maths
      percentile (0.54) than non-farm self-employed workers (0.58), and two small tiers rank highest,
      so the index does not order job quality. S2 is reported but not interpreted.
  PH2 Descriptive split of WORK_OTH into its tiers (expected vs realised, no tests), to see which
      lower-tier work the displaced high achievers took.
  PH3 (added after PH2 was seen; forking-paths caveat applies) netted maths contrast with jackknife for
      the two tiers PH2 points to: non-farm self-employment and family-farm work. Reported as
      post-hoc intervals, not as tests of a pre-specified hypothesis.
"""
import importlib.util
import json
import warnings
from pathlib import Path
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


m214 = load("m214", "214_expected_vs_realised_channels.py")
cw = m214.cw
OUT = m214.OUT
STATES = ["POST", "OTHER", "WORK_SAL", "WORK_OTH", "NEET_s"]


def holm(pv):
    ks = sorted(pv, key=pv.get); adj = {}; run = 0
    for i, k in enumerate(ks):
        run = max(run, min(1.0, (len(ks) - i) * pv[k])); adj[k] = run
    return adj


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d, xc = m214.prep()
    d["WORK_SAL"] = ((d.WORK == 1) & (d.sector == "salaried")).astype(float)
    d["WORK_OTH"] = ((d.WORK == 1) & (d.sector != "salaried")).astype(float)
    assert np.allclose(d[STATES].sum(axis=1), 1.0), "states must be exhaustive"
    hi1 = lambda z: ((z.hg == 1) & (z.hm == 1)).to_numpy()
    hi0 = lambda z: ((z.hg == 1) & (z.hm == 0)).to_numpy()
    est = m214.decomp(d, xc, hi1, hi0, STATES)
    assert abs(sum(est.values())) < 1e-9, "state contrasts must sum to 0"
    res = {"prespecified_in_docstring": True,
           "n_more_schooled": {f"{'YC' if c else 'OC'}_{'hiM' if m else 'loM'}": int(((d.yc == c) & (d.hg == 1) & (d.hm == m)).sum()) for c in (0, 1) for m in (0, 1)},
           "work_sector_missing": int(((d.WORK == 1) & d.sector.isna()).sum())}
    # maths contrast by state (T1 is WORK_SAL)
    res["maths_contrast_by_state"] = {y: cw.jk(d, lambda z, y=y: m214.decomp(z, xc, hi1, hi0, [y])[y]) for y in STATES}
    # netted E1 by state for each maths half (T2 is high-maths WORK_OTH)
    res["E1_by_state"] = {lab: {y: cw.jk(d, lambda z, y=y, m=m: m214.cell_net(z, xc, y, m(z))) for y in STATES}
                          for lab, m in (("high_maths", hi1), ("low_maths", hi0))}
    # expected vs realised table
    tab = {}
    for lab, m in (("high_maths", hi1), ("low_maths", hi0)):
        row = {}
        for y in STATES:
            r, oc = m214.res_all(d, xc, y); mm = m(d) & ~oc
            actual = d[y].to_numpy(float)[mm].mean(); row[y] = {"YC_actual_pct": float(100 * actual), "OC_model_expected_pct": float(100 * (actual - r[mm].mean()))}
        tab[lab] = row
    res["expected_vs_realised"] = tab
    T1 = res["maths_contrast_by_state"]["WORK_SAL"]; T2 = res["E1_by_state"]["high_maths"]["WORK_OTH"]
    res["holm"] = holm({"T1_WORK_SAL_maths_contrast": T1["p_t"], "T2_highmaths_WORK_OTH": T2["p_t"]})
    # secondary, conditional on working
    w = d[(d.hg == 1) & (d.WORK == 1)].copy()
    s1 = {f"{'YC' if c else 'OC'}_{'hiM' if m else 'loM'}": {"p_salaried_given_work_pct": float(100 * (w[(w.yc == c) & (w.hm == m)].sector == "salaried").mean()),
                                                           "n": int(((w.yc == c) & (w.hm == m)).sum())} for c in (0, 1) for m in (0, 1)}
    def grad_did(z):
        g = []
        for c in (0, 1):
            h = z[z.yc == c]
            g.append((h[h.hm == 1].sector == "salaried").mean() - (h[h.hm == 0].sector == "salaried").mean())
        return g[1] - g[0]
    res["S1_salaried_given_work"] = {"cells": s1, "maths_gradient_YC_minus_OC": cw.jk(w, grad_did)}
    idx = w[w.yc == 0].groupby("sector").math_pct.mean()
    w["ladder"] = w.sector.map(idx)
    def ladder_did(z):
        g = []
        for c in (0, 1):
            h = z[z.yc == c]
            g.append(h[h.hm == 1].ladder.mean() - h[h.hm == 0].ladder.mean())
        return g[1] - g[0]
    res["S2_job_ladder"] = {"index_OC_mean_maths_pct_by_tier": {k: float(v) for k, v in idx.items()},
                            "mean_index": {f"{'YC' if c else 'OC'}_{'hiM' if m else 'loM'}": float(w[(w.yc == c) & (w.hm == m)].ladder.mean()) for c in (0, 1) for m in (0, 1)},
                            "high_maths_YC_minus_OC": cw.jk(w, lambda z: z[(z.yc == 1) & (z.hm == 1)].ladder.mean() - z[(z.yc == 0) & (z.hm == 1)].ladder.mean()),
                            "maths_gap_YC_minus_OC": cw.jk(w, ladder_did),
                            "note": "index and differences are in maths-percentile units x100 (jk scales by 100)"}
    res["S2_job_ladder"]["POSTHOC_PH1_not_interpreted"] = "tiers are not ordered by quality (salaried 0.54 < non-farm self 0.58); see docstring"
    # PH2: detailed tiers within WORK_OTH, expected vs realised (descriptive)
    tiers = {"nonfarm_self": ["nonfarm_self"], "farm_self": ["farm_self"], "wage_irregular_or_agri": ["irregular_wage", "agri_wage"], "domestic_other": ["domestic", "other"]}
    for k, v in tiers.items():
        d[f"T_{k}"] = ((d.WORK == 1) & d.sector.isin(v)).astype(float)
    d["T_missing"] = ((d.WORK == 1) & d.sector.isna()).astype(float)
    tcols = [f"T_{k}" for k in tiers] + ["T_missing"]
    assert np.allclose(d[tcols].sum(axis=1), d.WORK_OTH), "tiers must add up to WORK_OTH"
    ph2 = {}
    for lab, m in (("high_maths", hi1), ("low_maths", hi0)):
        row = {}
        for y in tcols[:-1]:
            r, oc = m214.res_all(d, xc, y); mm = m(d) & ~oc
            actual = d[y].to_numpy(float)[mm].mean(); row[y[2:]] = [float(100 * (actual - r[mm].mean())), float(100 * actual)]
        ph2[lab] = row
    res["POSTHOC_PH2_WORK_OTH_tiers_expected_vs_realised_pct"] = ph2
    res["POSTHOC_PH3_maths_contrast_by_tier"] = {y[2:]: cw.jk(d, lambda z, y=y: m214.decomp(z, xc, hi1, hi0, [y])[y]) for y in ("T_nonfarm_self", "T_farm_self")}
    res["POSTHOC_PH3_E1_by_tier"] = {lab: {y[2:]: cw.jk(d, lambda z, y=y, m=m: m214.cell_net(z, xc, y, m(z))) for y in ("T_nonfarm_self", "T_farm_self")}
                                     for lab, m in (("high_maths", hi1), ("low_maths", hi0))}
    for k, v in res["POSTHOC_PH3_maths_contrast_by_tier"].items():
        print(f"PH3 maths contrast {k}: {v['est_pp']:+.1f} [{v['ci_pp'][0]:+.1f}, {v['ci_pp'][1]:+.1f}] p {v['p_t']:.3f}")
    for lab, row in res["POSTHOC_PH3_E1_by_tier"].items():
        print(f"PH3 E1 {lab}: " + "; ".join(f"{k} {v['est_pp']:+.1f} [{v['ci_pp'][0]:+.1f}, {v['ci_pp'][1]:+.1f}] p {v['p_t']:.3f}" for k, v in row.items()))
    print("PH2 expected -> realised:", json.dumps({lab: {k: f"{a:.1f}->{b:.1f}" for k, (a, b) in row.items()} for lab, row in ph2.items()}))
    (OUT / "bumping_job_ladder_2026_11_21.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: res[k] for k in ("n_more_schooled", "work_sector_missing", "holm")}, indent=1))
    for y in STATES:
        print(f"{y:9s} maths contrast {res['maths_contrast_by_state'][y]['est_pp']:+6.1f} (p {res['maths_contrast_by_state'][y]['p_t']:.3f}) | "
              f"E1 hiM {res['E1_by_state']['high_maths'][y]['est_pp']:+6.1f} (p {res['E1_by_state']['high_maths'][y]['p_t']:.3f}) | "
              f"E1 loM {res['E1_by_state']['low_maths'][y]['est_pp']:+6.1f} (p {res['E1_by_state']['low_maths'][y]['p_t']:.3f}) | "
              f"exp->real hiM {tab['high_maths'][y]['OC_model_expected_pct']:5.1f}->{tab['high_maths'][y]['YC_actual_pct']:5.1f} loM {tab['low_maths'][y]['OC_model_expected_pct']:5.1f}->{tab['low_maths'][y]['YC_actual_pct']:5.1f}")
    print("S1", json.dumps(res["S1_salaried_given_work"]))
    print("S2", json.dumps({k: res["S2_job_ladder"][k] for k in ("index_OC_mean_maths_pct_by_tier", "mean_index", "high_maths_YC_minus_OC", "maths_gap_YC_minus_OC")}))


if __name__ == "__main__":
    main()
