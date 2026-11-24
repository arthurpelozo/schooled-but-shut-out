"""AUDIT (ANALYSIS_LOG #48): recompute every group contrast that did not net the OC same-group residual (rule C14).
Not a new analysis: same estimands, samples and inference as the original scripts. Only the netting changes.
  E1_raw(g)   = mean_YC(g) of the residual (the original numbers)
  E1_net(g)   = mean_YC(g) - mean_OC(g) of the residual (the correct estimand when g is not a dummy in X)
Contrasts audited:
  192 C-1  maths tercile at 15; grade band at 15        (NEET)
  192 C-2  decile of OC-predicted P(ever tertiary)      (NEET)
  198 S1   grade band at 15                              (NEET; and E1_cf = E1 - STE)
  198 S4   livestock group at 15                         (NEET)
  200 P2   grade band at 15, E1_cf_p2                    (NEET)
Groups that are dummies in X (sex, urban15) have a zero OC residual by construction and are listed as a check.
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
gc = load("gc", "190_gateC_mechanisms.py")
g2 = load("g2", "192_gateC_completion.py")
cw = load("cw", "198_causal_why.py")
OUT = gb.OUT


def res_vec(dd, xc, y):
    oc = (dd.yc == 0).to_numpy()
    return dd[y].to_numpy(float) - g2.fit_lpm(dd, xc, y, oc), oc


def raw(dd, xc, y, gcol, g):
    r, oc = res_vec(dd, xc, y); m = (dd[gcol] == g).to_numpy()
    return r[~oc & m].mean()


def net(dd, xc, y, gcol, g):
    r, oc = res_vec(dd, xc, y); m = (dd[gcol] == g).to_numpy()
    return r[~oc & m].mean() - r[oc & m].mean()


def ocres(dd, xc, y, gcol, g):
    r, oc = res_vec(dd, xc, y); m = (dd[gcol] == g).to_numpy()
    return r[oc & m].mean()


def table(d, xc, y, gcol, groups):
    out = {}
    for g in groups:
        if ((d.yc == 1) & (d[gcol] == g)).sum() < 20:
            continue
        out[str(g)] = {"n_yc": int(((d.yc == 1) & (d[gcol] == g)).sum()), "n_oc": int(((d.yc == 0) & (d[gcol] == g)).sum()),
                       "E1_raw": cw.jk(d, lambda z, g=g: raw(z, xc, y, gcol, g)),
                       "OC_same_group_residual": cw.jk(d, lambda z, g=g: ocres(z, xc, y, gcol, g)),
                       "E1_net": cw.jk(d, lambda z, g=g: net(z, xc, y, gcol, g))}
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    df = gc.education_flags(gb.build("Ethiopia"))
    d = gb.prepare(df, sp, "neet").copy()
    d["mterc"] = d.groupby("yc").math_pct.transform(lambda s: pd.qcut(s, 3, labels=["low", "mid", "high"])).astype(str)
    d["gband"] = pd.cut(d.grade15, cw.GBANDS, labels=cw.GBAND_LABELS).astype(str)
    res = {"rule": "C14: net the OC same-group residual"}
    res["C1_maths_tercile"] = table(d, xc, "neet", "mterc", ["low", "mid", "high"])
    res["C1_grade_band"] = table(d, xc, "neet", "gband", cw.GBAND_LABELS)
    res["C1_trend_high_minus_low_tercile"] = {"raw": cw.jk(d, lambda z: raw(z, xc, "neet", "mterc", "high") - raw(z, xc, "neet", "mterc", "low")),
                                              "net": cw.jk(d, lambda z: net(z, xc, "neet", "mterc", "high") - net(z, xc, "neet", "mterc", "low"))}
    dt = d.dropna(subset=["ever_tert"]).copy()
    pt = g2.fit_lpm(dt, xc, "ever_tert", (dt.yc == 0).to_numpy())
    dt["dec"] = pd.Series(pt, index=dt.index).groupby(dt.yc).transform(lambda s: pd.qcut(s.rank(method="first"), 10, labels=False))
    res["C2_tertiary_decile"] = table(dt, xc, "neet", "dec", list(range(10)))
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round", "aniany"])
    l15 = pd.concat([con[(con.yc == 0) & (con["round"] == 3)], con[(con.yc == 1) & (con["round"] == 5)]])[["childid", "aniany"]]
    dl = d.merge(l15, on="childid", how="left").dropna(subset=["aniany"])
    dl["lgroup"] = np.where(dl.urban15 == 1, "urban", np.where(dl.aniany == 1, "rural_livestock", "rural_no_livestock"))
    res["S4_livestock_group"] = table(dl, xc, "neet", "lgroup", ["urban", "rural_livestock", "rural_no_livestock"])
    res["check_dummy_groups_zero_OC_residual"] = {g: cw.jk(d, lambda z, g=g: ocres(z, xc, "neet", "female", g))["est_pp"] for g in (0.0, 1.0)}
    # 198 S1 / 200 P2: E1_cf by grade band, netted (STE is YC-only, so E1_cf_net = E1_net - STE)
    cf = cw.counterfactual_vars("Ethiopia", "yc")[["childid", "work_cf", "neet_cf"]]
    dc = d.merge(cf, on="childid", how="left"); dc = dc[(dc.yc == 0) | dc.neet_cf.notna()].copy()
    dc["ste_p2"] = np.where(dc.yc == 1, np.where(dc.neet == 1, dc.work_cf, 0.0), np.nan)
    dc["ste_pre"] = np.where(dc.yc == 1, dc.neet - dc.neet_cf, np.nan)
    s1 = {}
    for g in cw.GBAND_LABELS:
        s1[g] = {"E1_raw": cw.jk(dc, lambda z, g=g: raw(z, xc, "neet", "gband", g)),
                 "E1_net": cw.jk(dc, lambda z, g=g: net(z, xc, "neet", "gband", g)),
                 "STE_prespecified": cw.jk(dc, lambda z, g=g: z[(z.yc == 1) & (z.gband == g)].ste_pre.mean()),
                 "STE_p2_posthoc": cw.jk(dc, lambda z, g=g: z[(z.yc == 1) & (z.gband == g)].ste_p2.mean()),
                 "E1cf_p2_net": cw.jk(dc, lambda z, g=g: net(z, xc, "neet", "gband", g) - z[(z.yc == 1) & (z.gband == g)].ste_p2.mean())}
    res["S1_P2_grade_band_cf_sample"] = s1
    (OUT / "audit_netting_fixes_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
