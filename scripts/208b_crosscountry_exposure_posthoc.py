"""POST-HOC checks of script 208 (ANALYSIS_LOG #44), saved as a script for the reproducibility run (#48).
Originally run inline; now reproducible. Writes a SEPARATE file so that 208's own output stays as 208 produces it.
E1b  The E1 gap with TOTAL sector growth (common shock per sector, no leave-out) -> the corrected exposure test.
E2b  actual on predicted with country-year FE + country-education FE -> still negative, so E2 is invalid by
     construction (zero-sum reclassification across partitioned education groups).
"""
from pathlib import Path
import importlib.util
import json
import warnings
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
s = importlib.util.spec_from_file_location("x", ROOT / "scripts/208_crosscountry_sector_exposure.py")
x = importlib.util.module_from_spec(s); s.loader.exec_module(x)
GROUPS = {"all": None, "low_and_lower_middle": ["Low income", "Lower middle income"], "upper_middle": ["Upper middle income"], "high": ["High income"]}


def sub(df, k):
    return df if GROUPS[k] is None else df[df.IncomeGroup.isin(GROUPS[k])]


def twfe(v):
    df = v[["actual", "pred", "ref_area", "year", "edu"]].copy()
    df["cy"] = df.ref_area + "_" + df.year.astype(str); df["ce"] = df.ref_area + "_" + df.edu
    for c in ("actual", "pred"):
        z = df[c].astype(float).copy()
        for _ in range(500):
            z_old = z.copy(); z = z - z.groupby(df.cy).transform("mean"); z = z - z.groupby(df.ce).transform("mean")
            if np.max(np.abs(z - z_old)) < 1e-12:
                break
        else:
            raise RuntimeError("alternating projections did not converge")
        df[c + "_d"] = z
    b = np.sum(df.pred_d * df.actual_d) / np.sum(df.pred_d ** 2); e = df.actual_d - b * df.pred_d
    sc = (df.pred_d * e).groupby(df.ref_area).sum(); G = len(sc); se = np.sqrt(G / (G - 1) * np.sum(sc ** 2)) / np.sum(df.pred_d ** 2); q = stats.t.ppf(0.975, G - 1)
    return {"b": float(b), "ci": [float(b - q * se), float(b + q * se)], "p": float(2 * stats.t.sf(abs(b / se), G - 1)), "G": int(G), "n": int(len(df))}


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    w = x.panel()
    rows = []
    for (c, t), g in w.groupby(["ref_area", "year"]):
        prev = w[(w.ref_area == c) & (w.year == t - 1)]
        if prev.empty:
            continue
        cur = g.set_index("edu"); pre = prev.set_index("edu"); common = sorted(set(cur.index) & set(pre.index))
        if not {"basic", "advanced"} <= set(common):
            continue
        gs = {k: np.log(cur.loc[common, k].sum()) - np.log(pre.loc[common, k].sum()) for k in ("agr", "ind", "ser")}
        for e in ("basic", "intermediate", "advanced"):
            if e in common:
                sh = {k: pre.loc[e, k] / pre.loc[e, ["agr", "ind", "ser"]].sum() for k in gs}
                rows.append({"ref_area": c, "year": t, "edu": e, "pred_tot": sum(sh[k] * gs[k] for k in gs)})
    d = pd.DataFrame(rows)
    b = x.build()
    meta = b[["ref_area", "year", "dev", "IncomeGroup"]].drop_duplicates()
    p = d.pivot_table(index=["ref_area", "year"], columns="edu", values="pred_tot").reset_index().merge(meta, on=["ref_area", "year"])
    res = {"label": "POST-HOC (after 208); reproducible script version of the inline checks logged in #44"}
    for k in GROUPS:
        vv = sub(p, k).dropna(subset=["advanced", "basic", "dev"])
        r = x.cr1_fe(vv.advanced - vv.basic, vv.dev, vv.ref_area, vv.ref_area)
        coll = vv[vv.dev <= -4.0]
        res[f"E1b_{k}"] = {**r, "collapse_mean_gap_pct": float(100 * (coll.advanced - coll.basic).mean()) if len(coll) else None, "n_collapse": int(len(coll))}
        res[f"E2b_{k}"] = twfe(sub(b.dropna(subset=["pred", "actual"]), k))
    res["E2_validity_note"] = "E2 (actual on leave-out predicted) is invalid: partitioned education groups make reclassification noise zero-sum, giving a mechanically negative slope (b about -1.4 with country-year and country-education FE)."
    (OUT / "crosscountry_sector_exposure_posthoc_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: (v["b"], v["p"]) for k, v in res.items() if isinstance(v, dict)}, indent=0))


if __name__ == "__main__":
    main()
