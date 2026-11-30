"""Does education's protection against aggregate shocks shrink where work is informal? (ANALYSIS_LOG #93; written 30 Nov
2026 BEFORE any estimate below was computed.) Post hoc relative to the original design: proposed in the third
pre-submission review as the test of the paper's general reading (where entry work is rationed and mostly informal, an
aggregate fall in demand reaches every schooling level). Extends script 204 (same panel, same shock, same estimator).

Data: the script 204 panel (ILOSTAT youth unemployment 15-24 by aggregate education; WDI growth shortfall dev(c,t)), and
ILOSTAT EMP_TEMP_SEX_STE_NB_A (employment by status, both sexes; file in data_raw/open_source/ilostat). Moderator:
OA_c, the country's own-account share of employment (ICSE-93 code 3 over the ICSE-93 total), averaged over 2000-2010
(the first half of the panel); if no year in 2000-2010, the earliest available year. Countries without the moderator
drop out. OA_c is centred at the sample mean of the panel's countries and scaled per 10 points.
Model: du(c,e,t) = a_c + sum_e b_e dev(c,t) 1[e] + sum_e g_e dev(c,t) OA_c 1[e] + error, country fixed effects, CR1 by
country, t(G-1). Statistic: the interaction contrast (g_ADV - g_BAS), the change in education's protection (b_ADV - b_BAS)
per 10 points of own-account share; and the protection contrast at the 10th and 90th percentiles of OA_c.
Prediction (stated before running): negative interaction contrast, i.e. protection by education shrinks as the
own-account share rises, reaching zero at the own-account shares of low-income countries (Ethiopia about 40-50 percent).
Robustness: OA_c averaged over all available years; the log-change outcome of script 204.
Caveat stated in advance: unemployment, not NEET; the own-account share proxies for informality and for income level,
so the interaction cannot separate them; a version that also interacts dev with log GDP per capita (2010, WDI file on
disk if available; otherwise not run) is reported if it can be built from data on disk.
Aggregates only (public data). Deterministic.
"""
from pathlib import Path
import importlib.util
import json
import warnings

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
O = ROOT / "data_raw/open_source"
OUT = ROOT / "results"
LEVELS = ["basic", "intermediate", "advanced"]


def load_204():
    s = importlib.util.spec_from_file_location("m204", ROOT / "scripts" / "204_crosscountry_education_insurance.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def own_account(window=(2000, 2010)):
    s = pd.read_csv(O / "ilostat/EMP_TEMP_SEX_STE_NB_A_all.csv")
    s = s[s.classif1.isin(["STE_ICSE93_3", "STE_ICSE93_TOTAL"])]
    w = s.pivot_table(index=["ref_area", "source", "time"], columns="classif1", values="obs_value").dropna()
    w = w[w.STE_ICSE93_TOTAL > 0]
    w["oa"] = 100 * w.STE_ICSE93_3 / w.STE_ICSE93_TOTAL
    w = w.reset_index()
    out = {}
    for c, g in w.groupby("ref_area"):
        if window is None:
            out[c] = float(g.oa.mean())
            continue
        h = g[g.time.between(*window)]
        out[c] = float(h.oa.mean()) if len(h) else float(g.sort_values("time").oa.iloc[0])
    return pd.Series(out, name="oa")


def fit(d, y, mod_cols):
    """country FE; slopes b_e (dev x 1[e]) and g_e^k (dev x M_k x 1[e]) for each moderator k; CR1 by country."""
    d = d[d.edu.isin(LEVELS)].dropna(subset=[y] + mod_cols).copy()
    countries = sorted(d.ref_area.unique()); G = len(countries)
    cols, names = [], []
    for e in LEVELS:
        cols.append((d.edu == e).to_numpy(float) * d.dev.to_numpy()); names.append(("b", e, None))
    for k in mod_cols:
        for e in LEVELS:
            cols.append((d.edu == e).to_numpy(float) * d.dev.to_numpy() * d[k].to_numpy()); names.append(("g", e, k))
    C = (d.ref_area.to_numpy()[:, None] == np.array(countries)[None, :]).astype(float)
    X = np.column_stack(cols + [C]); yv = d[y].to_numpy(float)
    b = np.linalg.lstsq(X, yv, rcond=None)[0]; e_ = yv - X @ b
    XtX_inv = np.linalg.pinv(X.T @ X); k_ = X.shape[1]; n = len(yv)
    meat = np.zeros((k_, k_))
    for c in countries:
        m = (d.ref_area == c).to_numpy(); s = X[m].T @ e_[m]; meat += np.outer(s, s)
    V = XtX_inv @ meat @ XtX_inv * (G / (G - 1)) * ((n - 1) / (n - k_))
    q = stats.t.ppf(0.975, G - 1)
    def contrast(w):
        w = np.asarray(w, float); est = float(w @ b[:len(w)]); se = float(np.sqrt(w @ V[:len(w), :len(w)] @ w))
        return {"est": est, "ci": [est - q * se, est + q * se], "p": float(2 * stats.t.sf(abs(est / se), G - 1)) if se > 0 else None}
    idx = {nm: i for i, nm in enumerate(names)}
    L = len(names)
    out = {"G": G, "n": n}
    w = np.zeros(L); w[idx[("b", "advanced", None)]] = 1; w[idx[("b", "basic", None)]] = -1
    out["protection_ADV_minus_BAS_at_mean"] = contrast(w)
    for k in mod_cols:
        w = np.zeros(L); w[idx[("g", "advanced", k)]] = 1; w[idx[("g", "basic", k)]] = -1
        out[f"interaction_ADV_minus_BAS_{k}"] = contrast(w)
    return out, idx, b, V, q, L


def main():
    warnings.filterwarnings("ignore")
    m204 = load_204()
    d = m204.load()
    res = {"prespecified_in_docstring": True, "post_hoc": True}
    for lab, win in (("oa_2000_2010", (2000, 2010)), ("oa_all_years", None)):
        oa = own_account(win)
        dd = d.merge(oa, left_on="ref_area", right_index=True, how="inner")
        cs = dd.drop_duplicates("ref_area").oa
        mean = float(cs.mean())
        dd["oa10"] = (dd.oa - mean) / 10
        r = {"countries": int(dd.ref_area.nunique()), "oa_mean": mean, "oa_p10_p50_p90": [float(x) for x in np.percentile(cs, [10, 50, 90])],
             "countries_dropped_no_moderator": int(d.ref_area.nunique() - dd.ref_area.nunique())}
        for y in ("du", "dlogu"):
            out, idx, b, V, q, L = fit(dd, y, ["oa10"])
            for pc, val in zip(("p10", "p90"), np.percentile(cs, [10, 90])):
                w = np.zeros(L)
                w[idx[("b", "advanced", None)]] = 1; w[idx[("b", "basic", None)]] = -1
                w[idx[("g", "advanced", "oa10")]] = (val - mean) / 10; w[idx[("g", "basic", "oa10")]] = -(val - mean) / 10
                est = float(w @ b[:L]); se = float(np.sqrt(w @ V[:L, :L] @ w))
                out[f"protection_ADV_minus_BAS_at_{pc}"] = {"oa": float(val), "est": est, "ci": [est - q * se, est + q * se]}
            r[y] = out
        res[lab] = r
    eth = own_account((2000, 2010)).get("ETH")
    res["ethiopia_oa_2000_2010"] = eth
    (OUT / "informality_interaction_2026_11_30.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
