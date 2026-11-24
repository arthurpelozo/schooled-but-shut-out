"""Pre-determined household exposure to the hit sector (ANALYSIS_LOG #36). PRE-SPECIFIED BEFORE COMPUTING (20 Nov 2026).

Motivation: A11 places the work divergence in non-farm own-account work. If the 2020-23 shock hit
household non-farm enterprises, youth whose household ran one when they were 15 (before the shock,
measured identically in both cohorts) should show a larger divergence. This is an individual-level,
within-site, pre-determined exposure; unlike the subjective STE it is not built from self-reports
made after the shock.

Exposure NFE15: the household productive-asset module at age 15 (OC: R3 2009, et_oc_householdlevel
asactr31-36; YC: R5 2016, et_r5_ychh_asset ASACTR5). The activity code list (1-31) is identical in
both rounds. Harmonisation: R5 records at most 3 assets and R3 at most 6, so only R3 slots 1-3 are
used (main); all 6 slots in a robustness check.
  NFE15 = 1 if any listed asset is used for a non-farm own-account activity:
          {2 barber, 3 beauty salon, 4 blacksmith, 9 entertainment, 12 food/drink preparation or
           restaurant, 14 handicrafts, 16 mechanic, 18 plumbing, 19 pottery, 21 tailor, 23 trading,
           24 transport, 25 weaving}
  Variant: add 7 (construction). Excluded: wage-type uses, farming, renting, other.
  Households with no asset record: NFE15 = 0 (the module lists assets owned; no record = none listed).
Estimands (OC same-group residual netted, rule C14):
  E1_g = rbar_YC(g) - rbar_OC(g), for g in {NFE15 = 1, NFE15 = 0}, from the OC LPM of y on the main spec
  with site FE.
  Contrast = E1(NFE=1) - E1(NFE=0). Outcomes: NEET (primary); non-farm self-employment s_nonfarm_self
  (A11 sector indicator); work12.
  Post-hoc STE work channel (A10b) by NFE15, descriptive.
Prediction under the 'shock to household enterprises' channel: contrast > 0 for NEET and < 0 for
non-farm self-employment. Inference: site jackknife t(19); Holm over the 3 outcomes.
Cannot rule out: NFE households differ in unobservables that interact with the period (urban
trading households also faced inflation, conflict-related market closures and so on). Hence this
tests the sector channel broadly, not one specific shock.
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
gc = load("gc", "190_gateC_mechanisms.py")
g2 = load("g2", "192_gateC_completion.py")
cw = load("cw", "198_causal_why.py")
OUT = gb.OUT
YL = gb.YL
NFE_CODES = [2, 3, 4, 9, 12, 14, 16, 18, 19, 21, 23, 24, 25]
NFE_CODES_VARIANT = NFE_CODES + [7]
R3_HH = YL / "6853/UKDA-6853-stata/stata/stata13/r3_oc/ethiopia/et_oc_householdlevel.dta"
R5_ASSET = YL / "8357/UKDA-8357-stata/stata/stata13/ethiopia_r5/etyc_hh_anon/et_r5_ychh_asset.dta"


def nfe15(codes, r3_slots):
    h3 = pd.read_stata(R3_HH, convert_categoricals=False)
    idcol = [c for c in h3.columns if c.lower() == "childid"]
    assert len(idcol) == 1, f"R3 id column not found: {[c for c in h3.columns if 'id' in c.lower()][:10]}"
    ids3 = h3[idcol[0]].astype(str)
    assert ids3.str.match(r"^ET\d{6}$").all(), "R3 child ids not in ETnnnnnn format"
    a3 = h3[[f"asactr3{k}" for k in r3_slots]]
    o3 = pd.DataFrame({"childid": ids3, "nfe15": a3.isin(codes).any(axis=1).astype(float)})
    a5 = pd.read_stata(R5_ASSET, convert_categoricals=False, columns=["CHILDCODE", "ASACTR5"])
    a5["childid"] = a5.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6))
    f5 = a5.groupby("childid").ASACTR5.apply(lambda s: float(s.isin(codes).any()))
    yc_ids = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round", "inround"])
    yc_ids = yc_ids[(yc_ids.yc == 1) & (yc_ids["round"] == 5) & (yc_ids.inround == 1)].childid
    o5 = pd.DataFrame({"childid": yc_ids.values}); o5["nfe15"] = o5.childid.map(f5).fillna(0.0)
    out = pd.concat([o3, o5], ignore_index=True)
    assert not out.childid.duplicated().any()
    return out


def e1_group(dd, xc, y, g):
    oc = (dd.yc == 0).to_numpy()
    p = g2.fit_lpm(dd, xc, y, oc)
    r = dd[y].to_numpy(float) - p
    m = (dd.nfe15 == g).to_numpy()
    return r[~oc & m].mean() - r[oc & m].mean()


def run(codes, r3_slots, d0, xc):
    d = d0.merge(nfe15(codes, r3_slots), on="childid", how="left")
    miss = int(d.nfe15.isna().sum())
    d = d.dropna(subset=["nfe15"])
    out = {"missing_nfe15": miss, "nfe15_share_pct": {"OC": float(100 * d[d.yc == 0].nfe15.mean()), "YC": float(100 * d[d.yc == 1].nfe15.mean())},
           "nfe15_urban_share_pct": {c: float(100 * d[(d.yc == k) & (d.nfe15 == 1)].urban15.mean()) for c, k in (("OC", 0), ("YC", 1))},
           "n": {f"{c}_nfe{g}": int(((d.yc == k) & (d.nfe15 == g)).sum()) for c, k in (("OC", 0), ("YC", 1)) for g in (0, 1)}}
    pv = {}
    for y in ("neet", "s_nonfarm_self", "work12"):
        row = {}
        for g in (1.0, 0.0):
            row[f"E1_nfe{int(g)}"] = cw.jk(d, lambda dd, g=g, y=y: e1_group(dd, xc, y, g))
        row["contrast_nfe1_minus_nfe0"] = cw.jk(d, lambda dd, y=y: e1_group(dd, xc, y, 1.0) - e1_group(dd, xc, y, 0.0))
        row["raw_pct"] = {f"{c}_nfe{int(g)}": float(100 * d[(d.yc == k) & (d.nfe15 == g)][y].mean()) for c, k in (("OC", 0), ("YC", 1)) for g in (0.0, 1.0)}
        out[y] = row; pv[y] = row["contrast_nfe1_minus_nfe0"]["p_t"]
    ks = sorted(pv, key=pv.get); adj = {}; run_ = 0
    for i, k in enumerate(ks):
        run_ = max(run_, min(1.0, (len(ks) - i) * pv[k])); adj[k] = run_
    out["holm_contrasts"] = adj
    y1 = d[(d.yc == 1) & d.work_cf.notna()]
    out["posthoc_STE_p2_by_nfe15_pp"] = {f"nfe{int(g)}": float(100 * ((y1.nfe15 == g) & (y1.neet == 1) & (y1.work_cf == 1)).sum() / (y1.nfe15 == g).sum()) for g in (0.0, 1.0)}
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    df = gb.build("Ethiopia")
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    d = gb.prepare(df, sp, "neet")
    sec = cw.ethiopia_sector_codes()
    d = d.merge(sec, on="childid", how="left")
    d["s_nonfarm_self"] = ((d.work12 == 1) & d.act_type.map(cw.CODE2SECTOR).eq("nonfarm_self")).astype(float)
    d = d.merge(cw.counterfactual_vars("Ethiopia", "yc")[["childid", "work_cf"]], on="childid", how="left")
    res = {"prespecified_in_docstring": True,
           "main_slots1to3": run(NFE_CODES, [1, 2, 3], d, xc),
           "robust_all6_R3_slots": run(NFE_CODES, [1, 2, 3, 4, 5, 6], d, xc),
           "variant_plus_construction": run(NFE_CODES_VARIANT, [1, 2, 3], d, xc)}
    (OUT / "household_enterprise_exposure_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    s = lambda x: f"{x['est_pp']:.1f} [{x['ci_pp'][0]:.1f},{x['ci_pp'][1]:.1f}] p={x['p_t']:.3f}"
    for k, v in res.items():
        if not isinstance(v, dict):
            continue
        print("=====", k, v["nfe15_share_pct"], v["nfe15_urban_share_pct"], v["n"], "missing", v["missing_nfe15"])
        for y in ("neet", "s_nonfarm_self", "work12"):
            print(f"  {y:15s} E1 nfe1 {s(v[y]['E1_nfe1'])} | nfe0 {s(v[y]['E1_nfe0'])} | contrast {s(v[y]['contrast_nfe1_minus_nfe0'])}", {kk: round(vv, 1) for kk, vv in v[y]["raw_pct"].items()})
        print("  holm", v["holm_contrasts"], "STE_p2", v["posthoc_STE_p2_by_nfe15_pp"])


if __name__ == "__main__":
    main()
