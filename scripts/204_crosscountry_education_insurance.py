"""ED-3: does education insure youth against aggregate demand shocks across countries? (ANALYSIS_LOG #38)
PRE-SPECIFIED HERE AFTER INSPECTING ONLY THE FILE STRUCTURE (codes, sources, coverage), NOT ANY RESULTS.

Data (open; provenance in SOURCE.md):
  ILOSTAT UNE_DEAP_SEX_AGE_EDU_RT_A: unemployment rate, ages 15-24, both sexes, by aggregate education
  level (EDU_AGGREGATE_LTB less than basic / BAS basic / INT intermediate / ADV advanced), 2000-2025.
  WDI NY.GDP.PCAP.KD.ZG: GDP per capita growth (%), with the WDI country income group.
Panel construction:
  - One source per country: the source with the most annual observations of the youth TOTAL rate
    (ties: the BA labour-force-survey prefix first, then alphabetical). No splicing across sources.
  - Outcome: du(c,e,t) = u(c,e,t) - u(c,e,t-1), pp; consecutive years within the chosen source only.
  - Shock: dev(c,t) = g(c,t) - mean(g(c,t-5..t-1)), the growth shortfall vs the country's own prior
    5-year mean (pp); at least 3 of the 5 prior years required.
Estimand: Okun-type youth response by education, du(c,e,t) = a_c + b_e * dev(c,t) + error (country FE),
  pooled over e with e-specific slopes; SEs clustered by country (CR1, df = G-1).
  Insurance contrast: b_ADV - b_BAS (primary) and b_INT - b_BAS. Education insures if b_ADV is less
  negative than b_BAS (contrast > 0).
  Samples: (i) all countries; (ii) low + lower-middle income (WDI group; Ethiopia's group);
  (iii) upper-middle; (iv) high income. Holm over the 4 samples for the primary contrast.
  Episode check: mean du by education in 'collapse' years (dev <= -4pp) vs other years, LMIC sample.
  Relative version: d log(u) (uses only u > 0), for scale differences across education levels.
Predictions: high-income literature (cyclicality falls with education) -> contrast > 0 in (iv). The
  Ethiopian pattern (divergence at every attainment level; TVET did not insure) -> contrast about 0 in (ii).
Caveats stated in advance: unemployment, not NEET (in poor countries open unemployment is partly a
  'luxury' of the better-off and educated, who can afford to search, while the less educated move into
  informal work); education aggregates differ across national systems; LMIC surveys are sparse and
  irregular, so (ii) may be thin. Ethiopia has no consecutive years (2013, 2021) and is not in the panel.
Aggregates only (public data). Deterministic.
"""
from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
O = ROOT / "data_raw/open_source"
OUT = ROOT / "results"
LEVELS = {"EDU_AGGREGATE_BAS": "basic", "EDU_AGGREGATE_INT": "intermediate", "EDU_AGGREGATE_ADV": "advanced", "EDU_AGGREGATE_LTB": "less_than_basic"}
PRIOR_YEARS, MIN_PRIOR = 5, 3
COLLAPSE_PP = -4.0


def load():
    u = pd.read_csv(O / "ilostat/UNE_DEAP_SEX_AGE_EDU_RT_A_Y15-24_all_2000plus.csv")
    assert (u.sex == "SEX_T").all() and (u.classif1 == "AGE_YTHADULT_Y15-24").all()
    tot = u[u.classif2 == "EDU_AGGREGATE_TOTAL"]
    cnt = tot.groupby(["ref_area", "source"]).size().rename("n").reset_index()
    cnt["is_ba"] = cnt.source.str.startswith("BA")
    best = cnt.sort_values(["ref_area", "n", "is_ba", "source"], ascending=[True, False, False, True]).drop_duplicates("ref_area")
    u = u.merge(best[["ref_area", "source"]], on=["ref_area", "source"])
    u = u[u.classif2.isin(LEVELS)].assign(edu=lambda z: z.classif2.map(LEVELS), year=lambda z: z.time.astype(int))
    assert not u.duplicated(["ref_area", "edu", "year"]).any()
    u = u.sort_values(["ref_area", "edu", "year"])
    u["prev_year"] = u.groupby(["ref_area", "edu"]).year.shift(); u["prev_u"] = u.groupby(["ref_area", "edu"]).obs_value.shift()
    u = u[u.prev_year == u.year - 1].copy()
    u["du"] = u.obs_value - u.prev_u
    u["dlogu"] = np.where((u.obs_value > 0) & (u.prev_u > 0), np.log(u.obs_value.where(u.obs_value > 0)) - np.log(u.prev_u.where(u.prev_u > 0)), np.nan)
    g = pd.read_csv(O / "wdi/gdppc_growth_zip/API_NY.GDP.PCAP.KD.ZG_DS2_en_csv_v2_138.csv", skiprows=4)
    gl = g.melt(id_vars=["Country Code"], value_vars=[c for c in g.columns if c.isdigit()], var_name="year", value_name="g").assign(year=lambda z: z.year.astype(int))
    gl = gl.sort_values(["Country Code", "year"])
    roll = gl.groupby("Country Code").g.transform(lambda s: s.shift(1).rolling(PRIOR_YEARS, min_periods=MIN_PRIOR).mean())
    gl["dev"] = gl.g - roll
    meta = pd.read_csv(O / "wdi/gdppc_growth_zip/Metadata_Country_API_NY.GDP.PCAP.KD.ZG_DS2_en_csv_v2_138.csv")
    d = u.merge(gl.rename(columns={"Country Code": "ref_area"}), on=["ref_area", "year"], how="inner").merge(
        meta[["Country Code", "IncomeGroup"]].rename(columns={"Country Code": "ref_area"}), on="ref_area", how="left")
    return d.dropna(subset=["dev", "du"])


def fe_slopes(d, y, levels):
    """du = a_c + sum_e b_e * dev * 1[e]; FE by country-education? Country FE only (pre-specified). CR1 by country."""
    d = d[d.edu.isin(levels)].dropna(subset=[y]).copy()
    countries = sorted(d.ref_area.unique()); G = len(countries)
    Xe = np.column_stack([(d.edu == e).to_numpy(float) * d.dev.to_numpy() for e in levels])
    C = (d.ref_area.to_numpy()[:, None] == np.array(countries)[None, :]).astype(float)
    X = np.column_stack([Xe, C]); yv = d[y].to_numpy(float)
    b = np.linalg.lstsq(X, yv, rcond=None)[0]; e = yv - X @ b
    XtX_inv = np.linalg.pinv(X.T @ X); k = X.shape[1]; n = len(yv)
    meat = np.zeros((k, k))
    for c in countries:
        m = (d.ref_area == c).to_numpy(); s = X[m].T @ e[m]; meat += np.outer(s, s)
    V = XtX_inv @ meat @ XtX_inv * (G / (G - 1)) * ((n - 1) / (n - k))
    return b[:len(levels)], V[:len(levels), :len(levels)], G, n


def summarise(d, y, sample_name):
    levels = ["basic", "intermediate", "advanced"]
    b, V, G, n = fe_slopes(d, y, levels)
    q = stats.t.ppf(0.975, G - 1)
    out = {"G_countries": G, "n_obs": n, "slopes": {}}
    for i, lv in enumerate(levels):
        se = np.sqrt(V[i, i]); out["slopes"][lv] = {"b": float(b[i]), "ci": [float(b[i] - q * se), float(b[i] + q * se)], "p": float(2 * stats.t.sf(abs(b[i] / se), G - 1))}
    for a, lab in ((2, "ADV_minus_BAS"), (1, "INT_minus_BAS")):
        c = b[a] - b[0]; se = np.sqrt(V[a, a] + V[0, 0] - 2 * V[a, 0])
        out[lab] = {"est": float(c), "ci": [float(c - q * se), float(c + q * se)], "p": float(2 * stats.t.sf(abs(c / se), G - 1))}
    return out


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    d = load()
    groups = {"all": d, "low_and_lower_middle": d[d.IncomeGroup.isin(["Low income", "Lower middle income"])],
              "upper_middle": d[d.IncomeGroup == "Upper middle income"], "high": d[d.IncomeGroup == "High income"]}
    res = {"prespecified_in_docstring": True, "assumptions": {"prior_years": PRIOR_YEARS, "min_prior": MIN_PRIOR, "collapse_pp": COLLAPSE_PP},
           "coverage": {k: {"countries": int(v.ref_area.nunique()), "country_years": int(v[["ref_area", "year"]].drop_duplicates().shape[0])} for k, v in groups.items()}}
    pv = {}
    for k, v in groups.items():
        res[f"pp_{k}"] = summarise(v, "du", k); pv[k] = res[f"pp_{k}"]["ADV_minus_BAS"]["p"]
        res[f"log_{k}"] = summarise(v, "dlogu", k)
    ks = sorted(pv, key=pv.get); adj = {}; run = 0
    for i, k in enumerate(ks):
        run = max(run, min(1.0, (len(ks) - i) * pv[k])); adj[k] = run
    res["holm_primary_ADV_minus_BAS"] = adj
    lm = groups["low_and_lower_middle"]
    res["episodes_LMIC"] = {lab: {e: {"mean_du_pp": float(h[h.edu == e].du.mean()), "n": int((h.edu == e).sum())} for e in ("basic", "intermediate", "advanced")}
                            for lab, h in (("collapse_dev_le_-4", lm[lm.dev <= COLLAPSE_PP]), ("other", lm[lm.dev > COLLAPSE_PP]))}
    res["levels_LMIC_mean_u_pct"] = {e: float(lm[lm.edu == e].obs_value.mean()) for e in ("less_than_basic", "basic", "intermediate", "advanced")}
    (OUT / "crosscountry_education_insurance_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
