"""E4 bounded (Fosse & Winship 2019 Demography; Gowen, Fosse & Winship 2023 Soc. Sci.).

Within Ethiopia, with the additive APC model (no age x period interaction; McKenzie 2006,
Fannon & Nielsen 2018), the three observed cells give two equations:
    D22 := Y(YC, 22, 2023) - Y(OC, 22, 2016) = C + P      (C = YC-OC cohort effect, P = 2016->2023 period effect)
    DOC := Y(OC, 29, 2023) - Y(OC, 22, 2016) = A + P      (A = 22->29 age effect)
One free parameter (the canonical solution line): P = DOC - A, C = D22 - DOC + A.
Bounding assumptions, stated before computing:
  MEN   (B1) A <= Ethiopia's own pre-shock 19->22 NEET change for men (+0.2pp), i.e. NEET does not rise
             with age 22->29 by more than it rose 19->22 in normal times. Cross-checked with India (-5.4) and Peru (-0.9).
        (B2) A >= -5.4pp (the most negative 22->29 male profile observed, India).
  WOMEN (B3) P_women = P_men (equal period effect across sexes; Gowen-Fosse-Winship cross-strata assumption),
             so A_women = DOC_women - P_men (an Ethiopia-specific childcare age effect, reported).
The same bounds are applied to the conditional divergence E1 (Gate B, B-10) in place of D22.
Uncertainty: site jackknife for D22 and DOC (R1 baseline sites; t(19)); assumption bounds are fixed.
Outputs: aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
s170 = load("s170", "170_gateA_official_outcomes.py")
OUT = gb.OUT
# pp, Ethiopia men 19->22 pre-shock change (script 191: +0.2 over three years of age). Changed on 30 Nov 2026 (ANALYSIS_LOG
# #91, third pre-submission review): scaled linearly to the seven-year span 22 -> 29 (x 7/3), the convention used for the
# national synthetic-cohort profile (x 7/5, script 238). Before: 0.2 unscaled. More conservative for the period claim.
A_UPPER_MEN_3YR = 0.2
A_UPPER_MEN = A_UPPER_MEN_3YR * 7 / 3
A_LOWER_MEN = -5.4    # pp, India men 22->29 (script 190 E4a / 193 F2)


def cells():
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    site1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
    out = {}
    for g, m in (("OC22", s170.attach(s170.r5_oc(), 0, 5, con)), ("YC22", s170.attach(s170.r7("yc"), 1, 7, con)), ("OC29", s170.attach(s170.r7("oc"), 0, 7, con))):
        m = m[m.phone != 1].copy()
        m["neet"] = s170.classify(m, "none").neet
        m = m.drop(columns=[c for c in ("site",) if c in m]).merge(site1, on="childid", how="left")
        out[g] = m[["childid", "site", "female", "neet"]].dropna()
    return out


def mean_jk(df_a, df_b, sex):
    """difference of means (b - a) for one sex, with a site jackknife (sites dropped from both cells)."""
    a, b = df_a[df_a.female == sex], df_b[df_b.female == sex]
    est = 100 * (b.neet.mean() - a.neet.mean())
    sites = sorted(set(a.site) | set(b.site))
    th = np.array([100 * (b[b.site != s].neet.mean() - a[a.site != s].neet.mean()) for s in sites]); G = len(sites)
    se = float(np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2)))
    return float(est), se, G


def main():
    c = cells()
    q = stats.t.ppf(0.975, 19)
    res = {"assumptions": {"B1_A_men_upper_pp": A_UPPER_MEN, "B2_A_men_lower_pp": A_LOWER_MEN, "B3": "P_women = P_men",
                           "model": "additive APC; period effect common to ages 22 and 29"}}
    D22m, se22m, _ = mean_jk(c["OC22"], c["YC22"], 0.0); DOCm, seOm, _ = mean_jk(c["OC22"], c["OC29"], 0.0)
    D22f, se22f, _ = mean_jk(c["OC22"], c["YC22"], 1.0); DOCf, seOf, _ = mean_jk(c["OC22"], c["OC29"], 1.0)
    res["observed_pp"] = {"D22_men": [D22m, se22m], "DOC_men": [DOCm, seOm], "D22_women": [D22f, se22f], "DOC_women": [DOCf, seOf]}
    # men: P in [DOC - A_upper, DOC - A_lower]; C = D22 - P
    P_m = [DOCm - A_UPPER_MEN, DOCm - A_LOWER_MEN]
    C_m = [D22m - P_m[1], D22m - P_m[0]]
    res["men"] = {"period_P_bounds_pp": P_m, "period_lower_bound_95_low": DOCm - A_UPPER_MEN - q * seOm,
                  "cohort_C_bounds_pp": C_m, "period_share_of_D22": [P_m[0] / D22m, P_m[1] / D22m]}
    # women: P_f = P_m (interval), C_f = D22f - P_f, A_f = DOCf - P_f
    res["women"] = {"period_P_bounds_pp": P_m, "cohort_C_bounds_pp": [D22f - P_m[1], D22f - P_m[0]],
                    "implied_age_effect_A_bounds_pp": [DOCf - P_m[1], DOCf - P_m[0]], "period_share_of_D22": [P_m[0] / D22f, P_m[1] / D22f]}
    # conditional divergence E1 (Gate B, Romano-Wolf family B-10)
    b10 = json.loads((OUT / "gateB_completion_2026_11_20.json").read_text())["Ethiopia"]["B10_secondary_family_RW"]
    e1 = {(r["outcome"], r["group"]): r["E1_pp"] for r in b10}
    for sex, key in (("men", ("neet", "men")), ("women", ("neet", "women"))):
        E = e1[key]
        res[f"{sex}_conditional"] = {"E1_pp": E, "cohort_component_bounds_pp": [E - P_m[1], E - P_m[0]], "period_share_bounds": [P_m[0] / E, P_m[1] / E]}
    (OUT / "E4_bounds_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
