"""Why do the zone-level DHS conflict results differ from the literature? (ANALYSIS_LOG #73; post-hoc to #72, written
BEFORE these checks were run, 23 Nov 2026.) The literature (Shemyakina 2011; Bertoni et al. 2019; Endale et al. 2025;
Abay et al. 2023) finds lower schooling and lower employment in conflict zones; 225/226 find no NEET gradient, more work and
only weakly less attendance. Four candidate reasons are tested; readings are stated before running.

W1 Bad control. 225 conditions on education band, but conflict can lower schooling (a post-treatment variable); urban
   status can also respond (migration, reclassification). Re-estimate the 225 primary without band FE, without urban, and
   without both; and test years of schooling at 15-24 as an outcome. Reading: if beta moves by more than one SE, the
   control choice hid part of the effect.
W2 Stock vs flow. The literature finds attainment losses (grades behind); 226 R1a tested only current attendance, which
   can recover when schools reopen. Outcome: years of schooling completed (hv108) of children 8-14 (age FE), DiD on Post x E.
   Reading: beta < 0 -> conflict cut attainment even where attendance recovered.
W3 Timing and recovery. The literature measures effects during or just after violence; DHS 2024-25 observes Tigray two
   years after the war ended but Amhara during active conflict. Enter the war-phase (Nov 2020 - Nov 2022) and Amhara-phase
   (Aug 2023 - Apr 2025) exposures jointly. Reading: effects loading on the recent phase only -> recovery from the earlier war.
W4 Exposure definition. The literature uses battlefield indicators (Endale et al.: Tigray and North Wollo) rather than a
   death-count dose. DiD with Post x Tigray and Post x North Wollo (ET0303) as separate binary treatments (unit FE); each is
   a single zone, so SEs cluster by DHS cluster (PSU), i.e. design-based within-zone inference, not zone-level inference.
   Reading: large battlefield effects alongside a flat dose slope -> the difference is the exposure definition.
W5 (added after W4 was seen, before it was run) Pre-trend of the battlefield contrasts: the same W4 model on 2011 -> 2016,
   and NEET 20-24 levels by sex for Tigray vs the rest in 2011 / 2016 / 2024-25 (survey-design SEs for the 2011-16 change).
   Reading: a pre-period contrast of the same sign and similar size means the battlefield "effect" is a pre-existing trend
   or mean reversion, not the conflict.
Outcomes 15-24 (NEET, attendance, work12) and 15-29 (work12) as in 225. Licensed microdata: aggregates only.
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
m226 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m226)
m225, m224, fit = m226.m225, m226.m224, m226.fit
FE, FE_RR, CTRL = m226.FE, m226.FE_RR, m226.CTRL


def main():
    warnings.filterwarnings("ignore")
    z, geoms = m225.load_zones()
    expo, _ = m225.load_exposure(z)
    cz, _ = m225.cluster_units(z, geoms)
    ac = pd.read_excel(m225.ACLED, sheet_name="Data"); ac["ym"] = ac.Year.astype("int64") * 100 + ac.Month.map(m225.MONTHS)
    ac["unit"] = ac["Admin2 Pcode"].map(m225.unit_of)
    for lab, (a, b) in {"E_war": (202011, 202211), "E_amh": (202308, 202504)}.items():
        f = ac[ac.ym.between(a, b)].groupby("unit").Fatalities.sum()
        expo[lab] = np.log1p(expo.index.map(f).fillna(0).astype(float))
    cols = ["E", "E_war", "E_amh"]
    D = {}
    for key in ("ET2011", "ET2016", "ET2024"):
        d, _ = m224.load(key)
        d = d.drop(columns=["region"]).merge(cz[key][["cluster", "unit", "region"]], on="cluster", how="inner")
        d = d.merge(expo[cols], left_on="unit", right_index=True, how="left"); d["round"] = key
        D[key] = d[d.unit != "SNNP_MISSING"]

    def frame(ages, a="ET2016", b="ET2024"):
        f = pd.concat([D[a], D[b]], ignore_index=True)
        f = f[f.age.between(*ages)].copy()
        f["post"] = (f["round"] == b).astype(float)
        for c in cols:
            f[f"post_{c}"] = f.post * f[c]
        f["post_tigray"] = f.post * (f.unit == "TIGRAY_POOL"); f["post_nwollo"] = f.post * (f.unit == "ET0303")
        f["post_female"] = f.post * f.female; f["region_round"] = f.region + "_" + f["round"]; f["age_c"] = f.age.astype(int)
        f["band_all"] = "x"
        return f
    F15, F29 = frame((15, 24)), frame((15, 29))
    res = {"prespecified_in_docstring": True}
    w1 = {}
    for lab, f, y in (("NEET_15_24", F15, "neet"), ("attend_15_24", F15, "attend"), ("work12_15_24", F15, "work12"), ("work12_15_29", F29, "work12")):
        w1[f"{lab}_as_225"] = fit(f, y, ["post_E"])["post_E"]
        w1[f"{lab}_no_band"] = fit(f, y, ["post_E"], ["unit", "round", "age_c"], CTRL)["post_E"]
        w1[f"{lab}_no_urban"] = fit(f, y, ["post_E"], FE, ["female", "post_female"])["post_E"]
        w1[f"{lab}_no_band_no_urban"] = fit(f, y, ["post_E"], ["unit", "round", "age_c"], ["female", "post_female"], boot="post_E")["post_E"]
        w1[f"{lab}_no_band_no_urban_region_x_round"] = fit(f, y, ["post_E"], ["unit", "region_round", "age_c"], ["female", "post_female"], boot="post_E")["post_E"]
    w1["educ_years_15_24"] = fit(F15, "educ_years", ["post_E"], ["unit", "round", "age_c"], ["female", "post_female"], boot="post_E")["post_E"]
    w1["educ_years_15_24_region_x_round"] = fit(F15, "educ_years", ["post_E"], ["unit", "region_round", "age_c"], ["female", "post_female"], boot="post_E")["post_E"]
    w1["urban_15_24"] = fit(F15, "urban", ["post_E"], ["unit", "round", "age_c"], ["female", "post_female"])["post_E"]
    res["W1_bad_control"] = w1
    # W2 children's attainment (roster)
    def roster108(key):
        r = m226.roster(key, cz)
        h = pd.read_stata(m226.find(m225.GE[key], "PR"), columns=["hv001", "hv002", "hvidx", "hv108"], convert_categoricals=False)
        h = h.rename(columns={"hv001": "cluster", "hv002": "hh", "hvidx": "line"})
        n0 = len(r); r = r.merge(h, on=["cluster", "hh", "line"], how="left"); assert len(r) == n0
        return r
    R = {k: roster108(k) for k in ("ET2016", "ET2024")}
    c = pd.concat([R["ET2016"], R["ET2024"]], ignore_index=True)
    c = c[(c.hv102 == 1) & c.hv105.between(8, 14) & (c.unit != "SNNP_MISSING")].copy()
    c = c.merge(expo[cols], left_on="unit", right_index=True, how="left")
    c["post"] = (c["round"] == "ET2024").astype(float)
    for cc in cols:
        c[f"post_{cc}"] = c.post * c[cc]
    c["post_tigray"] = c.post * (c.unit == "TIGRAY_POOL"); c["post_nwollo"] = c.post * (c.unit == "ET0303")
    c["years"] = c.hv108.where(c.hv108 < 90).astype(float); c["attend_child"] = (c.hv121 == 2).astype(float).where(c.hv121.isin([0, 2]))
    c["region_round"] = c.region + "_" + c["round"]; c["age_c"] = c.hv105.astype(int); c["female"] = (c.hv104 == 2).astype(float); c["wp"] = c.wh
    w2 = {"children_8_14_years_completed": fit(c, "years", ["post_E"], ["unit", "round", "age_c"], ["female"], boot="post_E")["post_E"],
          "children_8_14_years_completed_region_x_round": fit(c, "years", ["post_E"], ["unit", "region_round", "age_c"], ["female"], boot="post_E")["post_E"],
          "children_8_14_mean_years": {k: float(np.average(g.years.dropna(), weights=g.wp[g.years.notna()])) for k, g in c.groupby("round")}}
    res["W2_attainment"] = w2
    # W3 timing: both phases jointly
    w3 = {}
    for lab, f, y, fe, ct in (("NEET_15_24", F15, "neet", ["unit", "round", "age_c"], ["female", "post_female"]),
                              ("attend_15_24", F15, "attend", ["unit", "round", "age_c"], ["female", "post_female"]),
                              ("work12_15_29", F29, "work12", ["unit", "round", "age_c"], ["female", "post_female"]),
                              ("children_attend_8_14", c, "attend_child", ["unit", "round", "age_c"], ["female"]),
                              ("children_years_8_14", c, "years", ["unit", "round", "age_c"], ["female"])):
        w3[lab] = fit(f, y, ["post_E_war", "post_E_amh"], fe, ct)
        w3[f"{lab}_region_x_round"] = fit(f, y, ["post_E_war", "post_E_amh"], ["unit", "region_round", "age_c"], ct)
    res["W3_timing"] = w3
    # W4 battlefield indicators (Endale et al. definition), PSU-clustered
    w4 = {}
    for lab, f, y, ct in (("NEET_15_24", F15, "neet", ["female", "post_female"]), ("attend_15_24", F15, "attend", ["female", "post_female"]),
                          ("work12_15_24", F15, "work12", ["female", "post_female"]), ("work12_15_29", F29, "work12", ["female", "post_female"]),
                          ("children_attend_8_14", c, "attend_child", ["female"]), ("children_years_8_14", c, "years", ["female"])):
        g = f.copy(); g["psu"] = g["round"] + "_" + g.cluster.astype(str)
        w4[lab] = fit(g, y, ["post_tigray", "post_nwollo"], ["unit", "round", "age_c"], ct, cluster="psu")
    for sx, nm in ((1, "women"), (0, "men")):
        g = F15[F15.female == sx].copy(); g["psu"] = g["round"] + "_" + g.cluster.astype(str)
        for y in ("neet", "attend", "work12"):
            w4[f"{y}_15_24_{nm}"] = fit(g, y, ["post_tigray", "post_nwollo"], ["unit", "round", "age_c"], ["urban"], cluster="psu")
    res["W4_battlefield"] = w4
    w5 = {}
    P15, P29 = frame((15, 24), "ET2011", "ET2016"), frame((15, 29), "ET2011", "ET2016")
    for lab, f, y in (("NEET_15_24", P15, "neet"), ("attend_15_24", P15, "attend"), ("work12_15_29", P29, "work12")):
        g = f.copy(); g["psu"] = g["round"] + "_" + g.cluster.astype(str)
        w5[f"placebo_2011_2016_{lab}"] = fit(g, y, ["post_tigray", "post_nwollo"], ["unit", "round", "age_c"], ["female", "post_female"], cluster="psu")
    for sx, nm in ((1, "women"), (0, "men")):
        g = P15[P15.female == sx].copy(); g["psu"] = g["round"] + "_" + g.cluster.astype(str)
        for y in ("neet", "work12"):
            w5[f"placebo_2011_2016_{y}_15_24_{nm}"] = fit(g, y, ["post_tigray", "post_nwollo"], ["unit", "round", "age_c"], ["urban"], cluster="psu")
        lv = {}
        for k in ("ET2011", "ET2016", "ET2024"):
            d = D[k]; m = (d.female == sx) & d.age.between(20, 24)
            est, cov = m224.svy(d, "neet", [(m & (d.unit == "TIGRAY_POOL")).to_numpy(), (m & (d.unit != "TIGRAY_POOL")).to_numpy()])
            lv[k] = (est, cov)
        e = (lv["ET2016"][0][0] - lv["ET2011"][0][0]) - (lv["ET2016"][0][1] - lv["ET2011"][0][1])
        v = sum(lv[k][1][0, 0] + lv[k][1][1, 1] - 2 * lv[k][1][0, 1] for k in ("ET2011", "ET2016"))
        w5[f"neet_20_24_{nm}_levels_tigray_vs_rest_2011_2016_2024"] = {k: [round(100 * lv[k][0][0], 1), round(100 * lv[k][0][1], 1)] for k in lv}
        w5[f"neet_20_24_{nm}_tigray_minus_rest_change_2011_2016"] = m224.test(e, np.sqrt(v))
    res["W5_pretrend_battlefield"] = w5
    # W6 (added after W4/W5 were seen, before it was run): pre-trend of the Tigray children-attainment contrast (W4: -0.74 years).
    def roster108_any(key):
        r = m226.roster(key, cz)
        h = pd.read_stata(m226.find(m225.GE[key], "PR"), columns=["hv001", "hv002", "hvidx", "hv108"], convert_categoricals=False)
        h = h.rename(columns={"hv001": "cluster", "hv002": "hh", "hvidx": "line"}); return r.merge(h, on=["cluster", "hh", "line"], how="left")
    cc = pd.concat([roster108_any("ET2011"), R["ET2016"]], ignore_index=True)
    cc = cc[(cc.hv102 == 1) & cc.hv105.between(8, 14) & (cc.unit != "SNNP_MISSING")].copy()
    cc["post"] = (cc["round"] == "ET2016").astype(float); cc["post_tigray"] = cc.post * (cc.unit == "TIGRAY_POOL"); cc["post_nwollo"] = cc.post * (cc.unit == "ET0303")
    cc["years"] = cc.hv108.where(cc.hv108 < 90).astype(float); cc["age_c"] = cc.hv105.astype(int); cc["female"] = (cc.hv104 == 2).astype(float); cc["wp"] = cc.wh
    cc["psu"] = cc["round"] + "_" + cc.cluster.astype(str)
    res["W6_children_years_placebo_2011_2016"] = fit(cc, "years", ["post_tigray", "post_nwollo"], ["unit", "round", "age_c"], ["female"], cluster="psu")
    res["W6_children_years_levels"] = {k: {g: float(np.average(x.years.dropna(), weights=x.wp[x.years.notna()])) for g, x in (("tigray", d[d.unit == "TIGRAY_POOL"]), ("rest", d[d.unit != "TIGRAY_POOL"]))}
                                       for k, d in (("ET2011", cc[cc["round"] == "ET2011"]), ("ET2016", cc[cc["round"] == "ET2016"]), ("ET2024", c[c["round"] == "ET2024"]))}
    (OUT / "why_differ_from_literature_2026_11_23.json").write_text(json.dumps(res, indent=1, default=float))
    for blk, v in res.items():
        if isinstance(v, dict):
            for k, r in v.items():
                if isinstance(r, dict) and "beta" in r:
                    s = f"beta {r['beta'] * (1 if 'years' in k or 'educ' in k else 100):+.3f} (se {r['se'] * (1 if 'years' in k or 'educ' in k else 100):.3f}) p_CR1 {r['p_cr1']:.3f}" + (f" p_WCR {r['p_wcr']:.3f}" if 'p_wcr' in r else "") + f" G {r['G']}"
                    print(blk, k, s)
                elif isinstance(r, dict) and all(isinstance(x, dict) and "beta" in x for x in r.values()):
                    sc = 1 if ("years" in k or "educ" in k) else 100
                    print(blk, k, {t: f"{sc * x['beta']:+.3f} (se {sc * x['se']:.3f}, p {x['p_cr1']:.3f})" for t, x in r.items()})
                else:
                    print(blk, k, json.dumps(r, default=float))


if __name__ == "__main__":
    main()
