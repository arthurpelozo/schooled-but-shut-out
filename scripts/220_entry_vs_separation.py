"""Entry vs separation: did the shock shut youth out of a first job, or destroy jobs they had? (ANALYSIS_LOG #66)
PRE-SPECIFIED BEFORE COMPUTING (21 Nov 2026). Feasibility checked on variable lists only (#64).

Motivation: national aggregates show a modest contraction (ESPS 7-day employment 58 -> 56%, 2019 ->
2022; urban employment flat 2020 -> 2022; B36, B49), while YL youth diverged sharply. A hiring freeze
(entrants shut out, incumbents keep jobs) would reconcile the two.

Pre-shock state at about 19 (point-in-time concepts in both cohorts):
  OC  Round 4 (2013, age 19, in person): W19 = worked >= 1 hour in the last week in any activity
      (et_r4_occh_labourforce WRKWEER4, asked of those with 12-month work); enrolled = constructed
      enrol (round 4).
  YC  COVID phone call 2 (Aug-Oct 2020): W19 = 'was working just before the COVID-19 crisis began'
      (work_bf_cov, i.e. about Dec 2019 - Feb 2020, age about 18.5-19); enrolled = enrol2020
      (enrolled at some point in 2020, covering the pre-COVID months).
  S19 = not W19 and enrolled; N19 = neither.
Outcome: official NEET at 22 (Gate B sample: R5 for the OC, R7 in person for the YC).
Analyses (site jackknife t(19)):
  D1 (primary) raw decomposition of the NEET gap YC - OC = sum_s Pbar_s * dR_s + sum_s dP_s * Rbar_s,
     R_s = P(NEET22 | s19). Separation channel = Pbar_W * dR_W; entry channels = Pbar_S * dR_S
     (school leavers who did not find work) and Pbar_N * dR_N; composition = sum_s dP_s * Rbar_s.
  D2 netted E1 by pre-shock state (YC residual minus OC residual within the state, C14), and each
     state's contribution to the YC E1 (YC share x YC mean residual).
  D3 descriptive: among YC NEET at 22, the share who worked at any observed point in 2020-21
     (pre-COVID, call 2, 3 or 5) vs never.
Predictions and readings (stated in advance):
  Hiring freeze: entry channels > separation channel in D1, and E1 larger in S19/N19 than in W19 (D2).
  Job destruction: separation channel dominant and E1 largest in W19.
  Both: report shares; no single reading forced.
Caveats stated in advance: the two pre-shock measures are both point-in-time but come from different
instruments (in person vs phone recall); YC enrolment ('at some point in 2020') is broader than the OC's
current enrolment, which moves youth from N19 to S19 in the YC (composition term not interpretable);
the YC state is taken just before COVID, i.e. 3.5-4 years before 22, vs 3 years for the OC.
Aggregates only.
"""
import importlib.util
import json
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YL = ROOT / "data_raw/restricted/young_lives/extracted"


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


m214 = load("m214", "214_expected_vs_realised_channels.py")
cw = m214.cw; gb = m214.gb
OUT = m214.OUT
CALL = YL / "9070/UKDA-9070-stata/stata/stata13/ethiopia_constructed_call.dta"
R4LF = YL / "7931/UKDA-7931-stata/stata/stata13/r4_oc/ethiopia/oc_ch/et_r4_occh_labourforce.dta"
STATES = ("W19", "S19", "N19")


def pre_shock():
    lf = pd.read_stata(R4LF, convert_categoricals=False)
    assert set(lf.WRKIDR4.dropna().unique()) <= {1, 2, 3}
    lf["childid"] = lf.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6))
    w4 = lf.groupby("childid").WRKWEER4.apply(lambda s: float((s == 1).any())).rename("w19").reset_index()
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round", "enrol", "inround"])
    e4 = con[(con.yc == 0) & (con["round"] == 4) & (con.inround == 1)][["childid", "enrol"]]
    e4 = e4.assign(e19=(e4.enrol == 1).astype(float).where(e4.enrol.isin([0, 1])))[["childid", "e19"]]
    oc = e4.merge(w4, on="childid", how="left")
    oc["w19"] = oc.w19.fillna(0.0)  # no labour-force row means no 12-month work, hence no last-week work
    c = pd.read_stata(CALL, convert_categoricals=False)
    c2 = c[(c.yc == 1) & (c.call == 2) & (c.incall == 1)][["childid", "work_bf_cov", "enrol2020"]]
    yc = c2.rename(columns={"work_bf_cov": "w19", "enrol2020": "e19"})
    # D3 helper: any work observed in 2020-21 for the YC
    calls = c[(c.yc == 1) & (c.incall == 1) & c.call.isin([2, 3, 5])]
    anyw = calls.groupby("childid").work_week.max().rename("work_any_call").reset_index()
    yc = yc.merge(anyw, on="childid", how="left")
    s = pd.concat([oc.assign(yc=0), yc.assign(yc=1)], ignore_index=True)
    s["state19"] = np.select([s.w19 == 1, (s.w19 == 0) & (s.e19 == 1), (s.w19 == 0) & (s.e19 == 0)], ["W19", "S19", "N19"], "missing")
    return s


def decomp_raw(z):
    out = {}
    P = {c: z[z.yc == c].state19.value_counts(normalize=True) for c in (0, 1)}
    R = {c: z[z.yc == c].groupby("state19").neet.mean() for c in (0, 1)}
    for s in STATES:
        Pb = (P[0].get(s, 0) + P[1].get(s, 0)) / 2; Rb = (R[0].get(s, np.nan) + R[1].get(s, np.nan)) / 2
        out[f"within_{s}"] = Pb * (R[1].get(s, np.nan) - R[0].get(s, np.nan))
        out[f"comp_{s}"] = (P[1].get(s, 0) - P[0].get(s, 0)) * Rb
    out["gap"] = z[z.yc == 1].neet.mean() - z[z.yc == 0].neet.mean()
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d, xc = m214.prep()
    s = pre_shock()
    n0 = len(d)
    d = d.merge(s[["childid", "state19", "work_any_call"]], on="childid", how="left")
    assert len(d) == n0
    res = {"prespecified_in_docstring": True,
           "coverage": {f"{'YC' if c else 'OC'}": {"n_gateB": int((d.yc == c).sum()), "with_state19": int(((d.yc == c) & d.state19.isin(STATES)).sum())} for c in (0, 1)}}
    z = d[d.state19.isin(STATES)].copy()
    res["state19_shares_pct"] = {f"{'YC' if c else 'OC'}": {k: float(100 * v) for k, v in z[z.yc == c].state19.value_counts(normalize=True).items()} for c in (0, 1)}
    res["neet22_by_state19_pct"] = {f"{'YC' if c else 'OC'}": {k: float(100 * v) for k, v in z[z.yc == c].groupby("state19").neet.mean().items()} for c in (0, 1)}
    point = decomp_raw(z)
    assert abs(sum(v for k, v in point.items() if k != "gap") - point["gap"]) < 1e-12, "decomposition must add up"
    res["D1_raw_decomposition_pp"] = {k: cw.jk(z, lambda q, k=k: decomp_raw(q)[k]) for k in point}
    res["D1_channels_point_pp"] = {"separation": 100 * point["within_W19"], "entry_from_school": 100 * point["within_S19"],
                                   "entry_from_idle": 100 * point["within_N19"], "composition": 100 * sum(point[f"comp_{s}"] for s in STATES), "gap": 100 * point["gap"]}
    res["D2_E1_by_state19"] = {}
    for st in STATES:
        m = lambda q, st=st: (q.state19 == st).to_numpy()
        r, oc = m214.res_all(z, xc, "neet")
        contrib = float(100 * (r[~oc & m(z)].sum() / (~oc).sum()))
        res["D2_E1_by_state19"][st] = {"netted_E1": cw.jk(z, lambda q, m=m: m214.cell_net(q, xc, "neet", m(q))), "YC_contribution_to_E1_pp": contrib,
                                       "n_yc": int(((z.yc == 1) & (z.state19 == st)).sum()), "n_oc": int(((z.yc == 0) & (z.state19 == st)).sum())}
    r, oc = m214.res_all(z, xc, "neet")
    res["D2_E1_overall_same_sample_pp"] = float(100 * r[~oc].mean())
    yn = z[(z.yc == 1) & (z.neet == 1)]
    res["D3_YC_NEET22_work_history"] = {"n": int(len(yn)), "worked_preCOVID_pct": float(100 * (yn.state19 == "W19").mean()),
                                        "worked_any_call_2020_21_pct": float(100 * (yn.work_any_call == 1).mean()),
                                        "never_observed_working_pct": float(100 * ((yn.state19 != "W19") & (yn.work_any_call != 1)).mean())}
    (OUT / "entry_vs_separation_2026_11_21.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: res[k] for k in ("coverage", "state19_shares_pct", "neet22_by_state19_pct", "D1_channels_point_pp", "D2_E1_overall_same_sample_pp", "D3_YC_NEET22_work_history")}, indent=1))
    for k, v in res["D1_raw_decomposition_pp"].items():
        print(f"D1 {k:12s} {v['est_pp']:+6.2f} [{v['ci_pp'][0]:+.2f}, {v['ci_pp'][1]:+.2f}] p {v['p_t']:.3f}")
    for st, v in res["D2_E1_by_state19"].items():
        e = v["netted_E1"]; print(f"D2 {st}: netted E1 {e['est_pp']:+.1f} [{e['ci_pp'][0]:+.1f}, {e['ci_pp'][1]:+.1f}] p {e['p_t']:.3f}; YC contribution {v['YC_contribution_to_E1_pp']:+.2f}; n YC {v['n_yc']} OC {v['n_oc']}")


if __name__ == "__main__":
    main()
