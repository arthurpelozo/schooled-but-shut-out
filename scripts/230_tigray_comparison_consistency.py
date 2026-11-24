"""Tigray DiD: same comparison group in the post-war change and in the pre-war placebo (ANALYSIS_LOG #76; written 24 Nov
2026 BEFORE it was run). Post-hoc consistency check of registry entry B60.

Problem found while drafting: B60 pairs the 2016 -> 2024-25 difference-in-differences for women aged 20-24 (Tigray minus
the rest, +16.6; script 226 R9) with a 2011 -> 2016 placebo (+0.8; script 228 W5). The two use different comparison
groups: R9's 'rest' excludes Tigray AND the top-tercile-exposure Amhara zones; W5's 'rest' is every zone outside Tigray.
A placebo only supports a DiD if both use the same comparison group.

Check. Women and men aged 20-24; outcomes NEET and 12-month work; survey-design (PSU) standard errors with the script 224
estimator; same sample as 226/228 (zones matched to ACLED; former-SNNP zones without exposure data excluded). For each of
two comparison groups, (a) all zones outside Tigray and (b) all zones outside Tigray and the Amhara top-tercile zones,
report Tigray minus comparison for 2011 -> 2016 (placebo) and 2016 -> 2024-25 (post-war).
Gate: the script must first reproduce R9 (+16.6, group b, 2016 -> 2024-25) and W5 (+0.77, group a, 2011 -> 2016) to 0.01pp.

Readings, stated before running:
- If, for women's NEET, the placebo with group (b) is small (|est| < 1 SE and < 5pp), B60 stands as stated, now with a
  matched placebo.
- If it is not small, B60 is restated using the comparison group whose placebo is flat, and the post-war difference is
  reported for that group.
- Work (the channel named in R9b) gets the same treatment; a non-flat work placebo is reported as a caveat, not hidden.
Licensed microdata: aggregates only are written.
"""
import importlib.util
import json
import warnings
from pathlib import Path

import numpy as np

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
    expo, _ = m225.load_exposure(z)
    cz, _ = m225.cluster_units(z, geoms)
    D = {}
    for key in ROUNDS:
        d, _ = m224.load(key)
        d = d.drop(columns=["region"]).merge(cz[key][["cluster", "unit", "region"]], on="cluster", how="inner")
        d = d.merge(expo[["E_top"]], left_on="unit", right_index=True, how="left")
        D[key] = d[d.unit != "SNNP_MISSING"].copy()
    amh_top = set(expo.index[expo.E_top == 1]) & set(D["ET2024"].loc[D["ET2024"].region == "ET03", "unit"])
    groups = {"a_all_outside_tigray": lambda d: d.unit != "TIGRAY_POOL",
              "b_outside_tigray_and_amhara_top": lambda d: (d.unit != "TIGRAY_POOL") & ~d.unit.isin(amh_top)}

    res = {"prespecified_in_docstring": True, "amhara_top_units": sorted(amh_top)}
    for y in ("neet", "work12"):
        for sx, nm in ((1, "women"), (0, "men")):
            for gname, gfun in groups.items():
                lv = {}
                for k in ROUNDS:
                    d = D[k]
                    m = (d.female == sx) & d.age.between(20, 24)
                    est, cov = m224.svy(d, y, [(m & (d.unit == "TIGRAY_POOL")).to_numpy(), (m & gfun(d)).to_numpy()])
                    lv[k] = (est, cov)
                out = {"levels_tigray_pct": [100 * lv[k][0][0] for k in ROUNDS],
                       "levels_comparison_pct": [100 * lv[k][0][1] for k in ROUNDS]}
                for a, b, lab in (("ET2011", "ET2016", "placebo_2011_2016"), ("ET2016", "ET2024", "postwar_2016_2024")):
                    e = (lv[b][0][0] - lv[a][0][0]) - (lv[b][0][1] - lv[a][0][1])
                    v = sum(lv[k][1][0, 0] + lv[k][1][1, 1] - 2 * lv[k][1][0, 1] for k in (a, b))
                    out[lab] = m224.test(e, np.sqrt(v))
                res[f"{y}_{nm}_20_24_{gname}"] = out

    # gate: reproduce the two published numbers
    r9 = res["neet_women_20_24_b_outside_tigray_and_amhara_top"]["postwar_2016_2024"]["est_pp"]
    w5 = res["neet_women_20_24_a_all_outside_tigray"]["placebo_2011_2016"]["est_pp"]
    prev226 = json.loads((OUT / "dhs_conflict_revision_diagnostics_2026_11_23.json").read_text())
    prev228 = json.loads((OUT / "why_differ_from_literature_2026_11_23.json").read_text())
    t226 = prev226["R9_YL_reconciliation_NEET_20_24"]["women_tigray_minus_rest"]["est_pp"]
    t228 = prev228["W5_pretrend_battlefield"]["neet_20_24_women_tigray_minus_rest_change_2011_2016"]["est_pp"]
    res["gate_reproduces_R9_and_W5"] = {"R9": [r9, t226], "W5": [w5, t228],
                                        "pass": bool(abs(r9 - t226) < 0.01 and abs(w5 - t228) < 0.01)}
    assert res["gate_reproduces_R9_and_W5"]["pass"], res["gate_reproduces_R9_and_W5"]

    (OUT / "tigray_comparison_consistency_2026_11_24.json").write_text(json.dumps(res, indent=1, default=float))
    for k, v in res.items():
        if isinstance(v, dict) and "placebo_2011_2016" in v:
            p, q = v["placebo_2011_2016"], v["postwar_2016_2024"]
            print(f"{k:52s} placebo {p['est_pp']:+6.1f} (se {p['se_pp']:4.1f}, p {p['p']:.3f})   "
                  f"post-war {q['est_pp']:+6.1f} (se {q['se_pp']:4.1f}, p {q['p']:.3f})")
    print("gate:", res["gate_reproduces_R9_and_W5"])


if __name__ == "__main__":
    main()
