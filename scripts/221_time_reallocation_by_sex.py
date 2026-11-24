"""Where did the time go? Full time-budget reallocation at 22, by sex (ANALYSIS_LOG #67).
PRE-SPECIFIED BEFORE COMPUTING (21 Nov 2026). Extends B43 (chores rose in every grade band) for the gender box.

Data: constructed YL time use, a typical day (hours), the same module in R5 (OC at 22) and R7 (YC at 22):
  hsleep, hcare (caring for household members), hchore (household chores), htask (domestic/farm/family
  tasks), hwork (paid work), hschool, hstudy, hplay (leisure). Values outside 0-24 set to missing; the
  analysis sample has all eight observed. The eight categories should sum to about 24 (checked).
Estimand: netted E1 (YC actual minus OC-model expectation, main spec, site FE) for each category, by sex.
  Sex is in X, so the OC same-group residual is zero by construction (C14 holds trivially).
Tests (Holm over G1 and G2):
  G1  women's E1 on unpaid care work (hchore + hcare) minus men's.  Gendered-substitution prediction: > 0.
  G2  women's E1 on productive work (hwork + htask).                 Prediction: < 0.
Readings (stated in advance):
  G1 > 0 and G2 < 0: women's lost productive time went into unpaid domestic work, more than men's.
  G1 about 0: chores rose for both sexes alike (a household-level change, not a gendered substitution).
Also reported: all eight categories by sex (E1, hours/day) and the raw time budgets.
Site jackknife t(19); jk reports x100, so each function divides by 100 to return hours/day.
Aggregates only.
"""
import importlib.util
import json
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


m214 = load("m214", "214_expected_vs_realised_channels.py")
cw = m214.cw; gb = m214.gb
OUT = m214.OUT
CATS = ["hsleep", "hcare", "hchore", "htask", "hwork", "hschool", "hstudy", "hplay"]


def holm(pv):
    ks = sorted(pv, key=pv.get); adj = {}; run = 0
    for i, k in enumerate(ks):
        run = max(run, min(1.0, (len(ks) - i) * pv[k])); adj[k] = run
    return adj


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d, xc = m214.prep()
    d = d.drop(columns=[c for c in ("hwork", "htask", "hchore", "hschool_study") if c in d.columns])
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round"] + CATS)
    t = pd.concat([con[(con.yc == 0) & (con["round"] == 5)], con[(con.yc == 1) & (con["round"] == 7)]])[["childid"] + CATS]
    for c in CATS:
        t[c] = t[c].where(t[c].between(0, 24))
    d = d.merge(t, on="childid", how="left").dropna(subset=CATS).copy()
    d["unpaid_care"] = d.hchore + d.hcare
    d["productive"] = d.hwork + d.htask
    tot = d[CATS].sum(axis=1)
    res = {"prespecified_in_docstring": True, "n": {f"{'YC' if c else 'OC'}_{'women' if f else 'men'}": int(((d.yc == c) & (d.female == f)).sum()) for c in (0, 1) for f in (0, 1)},
           "time_budget_total_hours": {"mean": float(tot.mean()), "p5": float(tot.quantile(.05)), "p95": float(tot.quantile(.95))}}
    fem = lambda z: (z.female == 1).to_numpy(); men = lambda z: (z.female == 0).to_numpy()
    e1h = lambda y, m: (lambda z: m214.cell_net(z, xc, y, m(z)) / 100.0)
    res["E1_hours_by_sex"] = {lab: {y: cw.jk(d, e1h(y, m)) for y in CATS + ["unpaid_care", "productive"]} for lab, m in (("women", fem), ("men", men))}
    G1 = cw.jk(d, lambda z: (m214.cell_net(z, xc, "unpaid_care", fem(z)) - m214.cell_net(z, xc, "unpaid_care", men(z))) / 100.0)
    G2 = res["E1_hours_by_sex"]["women"]["productive"]
    res["G1_women_minus_men_unpaid_care"] = G1; res["G2_women_productive"] = G2
    res["holm"] = holm({"G1": G1["p_t"], "G2": G2["p_t"]})
    res["raw_hours"] = {f"{'YC' if c else 'OC'}_{'women' if f else 'men'}": {y: float(d[(d.yc == c) & (d.female == f)][y].mean()) for y in CATS} for c in (0, 1) for f in (0, 1)}
    res["note_units"] = "est_pp and ci_pp are hours/day (jk scales by 100; each function divides by 100)"
    (OUT / "time_reallocation_by_sex_2026_11_21.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: res[k] for k in ("n", "time_budget_total_hours", "holm")}, indent=1))
    for lab in ("women", "men"):
        print(lab + ": " + "; ".join(f"{y} {v['est_pp']:+.2f} (p {v['p_t']:.3f})" for y, v in res["E1_hours_by_sex"][lab].items()))
    print(f"G1 women-men unpaid care {G1['est_pp']:+.2f} [{G1['ci_pp'][0]:+.2f}, {G1['ci_pp'][1]:+.2f}] p {G1['p_t']:.3f}; G2 women productive {G2['est_pp']:+.2f} [{G2['ci_pp'][0]:+.2f}, {G2['ci_pp'][1]:+.2f}] p {G2['p_t']:.3f}")


if __name__ == "__main__":
    main()
