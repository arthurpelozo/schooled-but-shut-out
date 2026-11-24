"""Is 'schooling moves workers into the sectors that collapse' true in other countries? (ANALYSIS_LOG #44)
PRE-SPECIFIED AFTER A STRUCTURE-ONLY LOOK AT THE FILE (counts of codes, countries, years).

Data: ILOSTAT EMP_TEMP_SEX_ECO_EDU_NB_A, employment (thousands, ages 15+, both sexes) by broad sector
(agriculture / industry / services) x aggregate education (less than basic / basic / intermediate /
advanced); WDI GDP-per-capita growth shortfall dev(c,t) as in script 204 (the same definition and
code path). Not youth-specific: no age breakdown exists in this table.
Panel: one source per country (most annual TOTAL x TOTAL observations, BA first); consecutive years;
the 3 sectors must sum to the sector total within 2% for each education level and year (or the
country-year is dropped).
Exposure measure (shift-share by education level e):
  pred(c,e,t) = sum_s w(c,e,s,t-1) * g(c,s,t)^(-e),
  where w is e's sector share at t-1 and g^(-e) is the log growth of sector s employment among the
  OTHER education levels (leave-own-education-out, so pred is not mechanically e's own growth).
E1  Does exposure differ by education in downturns? gap(c,t) = pred(ADV) - pred(BAS). Regress gap on
    dev with country FE (CR1 by country). 'Schooling moves workers into collapsing sectors' => in
    downturns (dev < 0) the gap is negative, i.e. a POSITIVE slope on dev. Same for INT - BAS.
E2  Does exposure explain differential employment changes across education levels? Within
    country-year: actual dlog emp(c,e,t) on pred(c,e,t) with country-year FE (absorbs the aggregate
    shock) -> slope beta (CR1 by country).
E3  Sector allocation by education (the static fact): mean agriculture / industry / services share by
    education level, by income group.
Samples: all; low + lower-middle; upper-middle; high income. Holm over the 4 samples for E1 (ADV-BAS).
Caveats: all ages, not youth; employment counts, not NEET; broad sectors only (3), so 'non-farm
own-account' cannot be isolated; national education aggregates differ.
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
EDU = {"EDU_AGGREGATE_LTB": "ltb", "EDU_AGGREGATE_BAS": "basic", "EDU_AGGREGATE_INT": "intermediate", "EDU_AGGREGATE_ADV": "advanced"}
SEC = {"ECO_SECTOR_AGR": "agr", "ECO_SECTOR_IND": "ind", "ECO_SECTOR_SER": "ser"}
SUM_TOL = 0.02


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


cc = load("cc", "204_crosscountry_education_insurance.py")


def panel():
    u = pd.read_csv(O / "ilostat/EMP_TEMP_SEX_ECO_EDU_NB_A_broadsector_all_2000plus.csv")
    tot = u[(u.classif1 == "ECO_SECTOR_TOTAL") & (u.classif2 == "EDU_AGGREGATE_TOTAL")]
    cnt = tot.groupby(["ref_area", "source"]).size().rename("n").reset_index(); cnt["is_ba"] = cnt.source.str.startswith("BA")
    best = cnt.sort_values(["ref_area", "n", "is_ba", "source"], ascending=[True, False, False, True]).drop_duplicates("ref_area")
    u = u.merge(best[["ref_area", "source"]], on=["ref_area", "source"])
    u = u[u.classif2.isin(EDU) & u.classif1.isin(list(SEC) + ["ECO_SECTOR_TOTAL"])].assign(edu=lambda z: z.classif2.map(EDU), year=lambda z: z.time.astype(int))
    assert not u.duplicated(["ref_area", "edu", "classif1", "year"]).any()
    w = u.pivot_table(index=["ref_area", "edu", "year"], columns="classif1", values="obs_value").reset_index()
    w = w.dropna(subset=list(SEC) + ["ECO_SECTOR_TOTAL"])
    w["sum_ok"] = (w[list(SEC)].sum(axis=1) / w.ECO_SECTOR_TOTAL - 1).abs() <= SUM_TOL
    w = w[w.sum_ok & (w[list(SEC)] > 0).all(axis=1)].rename(columns={**SEC, "ECO_SECTOR_TOTAL": "tot"})
    return w


def build():
    w = panel()
    rows = []
    for (c, t), g in w.groupby(["ref_area", "year"]):
        prev = w[(w.ref_area == c) & (w.year == t - 1)]
        if prev.empty:
            continue
        cur = g.set_index("edu"); pre = prev.set_index("edu")
        common = sorted(set(cur.index) & set(pre.index))
        if not {"basic", "advanced"} <= set(common):
            continue
        for e in common:
            others = [o for o in common if o != e]
            gs = {s: np.log(cur.loc[others, s].sum()) - np.log(pre.loc[others, s].sum()) for s in ("agr", "ind", "ser")}
            sh = {s: pre.loc[e, s] / pre.loc[e, ["agr", "ind", "ser"]].sum() for s in ("agr", "ind", "ser")}
            rows.append({"ref_area": c, "year": t, "edu": e, "pred": sum(sh[s] * gs[s] for s in gs),
                         "actual": np.log(cur.loc[e, "tot"]) - np.log(pre.loc[e, "tot"]), **{f"sh_{s}": sh[s] for s in sh}})
    d = pd.DataFrame(rows)
    g = pd.read_csv(O / "wdi/gdppc_growth_zip/API_NY.GDP.PCAP.KD.ZG_DS2_en_csv_v2_138.csv", skiprows=4)
    gl = g.melt(id_vars=["Country Code"], value_vars=[c for c in g.columns if c.isdigit()], var_name="year", value_name="g").assign(year=lambda z: z.year.astype(int)).sort_values(["Country Code", "year"])
    gl["dev"] = gl.g - gl.groupby("Country Code").g.transform(lambda s: s.shift(1).rolling(cc.PRIOR_YEARS, min_periods=cc.MIN_PRIOR).mean())
    meta = pd.read_csv(O / "wdi/gdppc_growth_zip/Metadata_Country_API_NY.GDP.PCAP.KD.ZG_DS2_en_csv_v2_138.csv")
    d = d.merge(gl.rename(columns={"Country Code": "ref_area"})[["ref_area", "year", "dev"]], on=["ref_area", "year"], how="left").merge(
        meta[["Country Code", "IncomeGroup"]].rename(columns={"Country Code": "ref_area"}), on="ref_area", how="left")
    return d


def cr1_fe(y, x, groups, fe):
    """OLS of y on x with fixed effects 'fe' (absorbed by demeaning), CR1 by 'groups'."""
    df = pd.DataFrame({"y": y, "x": x, "g": groups, "fe": fe}).dropna()
    df["yd"] = df.y - df.groupby("fe").y.transform("mean"); df["xd"] = df.x - df.groupby("fe").x.transform("mean")
    b = np.sum(df.xd * df.yd) / np.sum(df.xd ** 2); e = df.yd - b * df.xd
    sc = (df.xd * e).groupby(df.g).sum(); G = len(sc); n = len(df); k = 1 + df.fe.nunique()
    V = (G / (G - 1)) * ((n - 1) / max(n - k, 1)) * np.sum(sc ** 2) / np.sum(df.xd ** 2) ** 2
    se = np.sqrt(V); q = stats.t.ppf(0.975, G - 1)
    return {"b": float(b), "ci": [float(b - q * se), float(b + q * se)], "p": float(2 * stats.t.sf(abs(b / se), G - 1)), "G": int(G), "n": int(n)}


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d = build()
    groups = {"all": d, "low_and_lower_middle": d[d.IncomeGroup.isin(["Low income", "Lower middle income"])],
              "upper_middle": d[d.IncomeGroup == "Upper middle income"], "high": d[d.IncomeGroup == "High income"]}
    res = {"prespecified_in_docstring": True, "coverage": {k: {"countries": int(v.ref_area.nunique()), "country_years": int(v[["ref_area", "year"]].drop_duplicates().shape[0])} for k, v in groups.items()}}
    pv = {}
    for k, v in groups.items():
        p = v.pivot_table(index=["ref_area", "year"], columns="edu", values="pred").reset_index().merge(v[["ref_area", "year", "dev"]].drop_duplicates(), on=["ref_area", "year"])
        row = {}
        for hi, lab in (("advanced", "ADV_minus_BAS"), ("intermediate", "INT_minus_BAS")):
            pp = p.dropna(subset=[hi, "basic", "dev"])
            row[f"E1_gap_{lab}_on_dev"] = cr1_fe(pp[hi] - pp.basic, pp.dev, pp.ref_area, pp.ref_area)
            coll = pp[pp.dev <= cc.COLLAPSE_PP]
            row[f"E1_mean_gap_{lab}_collapse_years_pct"] = {"mean": float(100 * (coll[hi] - coll.basic).mean()) if len(coll) else None, "n": int(len(coll))}
        pv[k] = row["E1_gap_ADV_minus_BAS_on_dev"]["p"]
        vv = v.dropna(subset=["pred", "actual"])
        row["E2_actual_on_pred_countryyear_FE"] = cr1_fe(vv.actual, vv.pred, vv.ref_area, vv.ref_area + "_" + vv.year.astype(str))
        row["E3_sector_shares_pct"] = {e: {s: float(100 * v[v.edu == e][f"sh_{s}"].mean()) for s in ("agr", "ind", "ser")} for e in ("ltb", "basic", "intermediate", "advanced") if (v.edu == e).any()}
        res[k] = row
    ks = sorted(pv, key=pv.get); adj = {}; run = 0
    for i, k in enumerate(ks):
        run = max(run, min(1.0, (len(ks) - i) * pv[k])); adj[k] = run
    res["holm_E1_ADV_minus_BAS"] = adj
    eth = d[d.ref_area == "ETH"]
    res["Ethiopia_rows"] = int(len(eth))
    (OUT / "crosscountry_sector_exposure_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
