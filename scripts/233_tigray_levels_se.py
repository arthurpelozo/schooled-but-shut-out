"""Figure input: Tigray and the rest of Ethiopia, levels with survey-design standard errors (ANALYSIS_LOG #78; written
24 Nov 2026 BEFORE it was run). Descriptive; no new estimand or test.

Levels for 2011, 2016 and 2024-25, Tigray vs all other zones in the analysis sample (former-SNNP zones without exposure
data excluded, as in 225-230):
  - women aged 20-24: NEET and 12-month work (individual recodes; script 224 loader and estimator);
  - children aged 8-14 (usual residents): years of schooling completed, hv108 < 90 (household roster, as in 228 W6).
Standard errors: Taylor linearisation within strata (script 224 svy), PSU = cluster.
Gate: the levels must reproduce 230 (women, comparison group a) and 228 W6 (children) to 1e-6.
Licensed microdata: aggregates only.
"""
import importlib.util
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
spec = importlib.util.spec_from_file_location("m226", ROOT / "scripts/226_conflict_revision_diagnostics.py")
m226 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m226)
m225, m224 = m226.m225, m226.m224
ROUNDS = ("ET2011", "ET2016", "ET2024")


def main():
    warnings.filterwarnings("ignore")
    z, geoms = m225.load_zones()
    cz, _ = m225.cluster_units(z, geoms)
    res = {"prespecified_in_docstring": True}
    for y in ("neet", "work12"):
        out = {}
        for k in ROUNDS:
            d, _ = m224.load(k)
            d = d.drop(columns=["region"]).merge(cz[k][["cluster", "unit", "region"]], on="cluster", how="inner")
            d = d[d.unit != "SNNP_MISSING"]
            m = (d.female == 1) & d.age.between(20, 24)
            est, cov = m224.svy(d, y, [(m & (d.unit == "TIGRAY_POOL")).to_numpy(), (m & (d.unit != "TIGRAY_POOL")).to_numpy()])
            out[k] = {"tigray": 100 * est[0], "tigray_se": 100 * np.sqrt(cov[0, 0]), "rest": 100 * est[1], "rest_se": 100 * np.sqrt(cov[1, 1])}
        res[f"{y}_women_20_24"] = out
    ch = {}
    for k in ROUNDS:
        r = m226.roster(k, cz)
        h = pd.read_stata(m226.find(m225.GE[k], "PR"), columns=["hv001", "hv002", "hvidx", "hv021", "hv022", "hv108"],
                          convert_categoricals=False).rename(columns={"hv001": "cluster", "hv002": "hh", "hvidx": "line"})
        n0 = len(r)
        r = r.merge(h, on=["cluster", "hh", "line"], how="left")
        assert len(r) == n0
        r = r[(r.hv102 == 1) & r.hv105.between(8, 14) & (r.unit != "SNNP_MISSING")].copy()
        r["years"] = r.hv108.where(r.hv108 < 90).astype(float)
        r["psu"], r["strata"] = r.hv021, r.hv022
        est, cov = m224.svy(r, "years", [(r.unit == "TIGRAY_POOL").to_numpy(), (r.unit != "TIGRAY_POOL").to_numpy()], wcol="wh")
        ch[k] = {"tigray": float(est[0]), "tigray_se": float(np.sqrt(cov[0, 0])), "rest": float(est[1]), "rest_se": float(np.sqrt(cov[1, 1]))}
    res["years_children_8_14"] = ch

    t230 = json.loads((OUT / "tigray_comparison_consistency_2026_11_24.json").read_text())
    w6 = json.loads((OUT / "why_differ_from_literature_2026_11_23.json").read_text())["W6_children_years_levels"]
    for y in ("neet", "work12"):
        ref = t230[f"{y}_women_20_24_a_all_outside_tigray"]
        for i, k in enumerate(ROUNDS):
            assert abs(res[f"{y}_women_20_24"][k]["tigray"] - ref["levels_tigray_pct"][i]) < 1e-6, (y, k)
            assert abs(res[f"{y}_women_20_24"][k]["rest"] - ref["levels_comparison_pct"][i]) < 1e-6, (y, k)
    for k in ROUNDS:
        assert abs(ch[k]["tigray"] - w6[k]["tigray"]) < 1e-6 and abs(ch[k]["rest"] - w6[k]["rest"]) < 1e-6, (k, ch[k], w6[k])
    res["gate"] = "levels reproduce 230 and 228 W6"
    (OUT / "tigray_levels_se_2026_11_24.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float)[:1500])


if __name__ == "__main__":
    main()
