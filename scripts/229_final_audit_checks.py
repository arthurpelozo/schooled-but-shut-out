"""Final audit checks before drafting (ANALYSIS_LOG #74). WRITTEN BEFORE RUNNING (23 Nov 2026). Three issues the project had not
tested; each reading is stated in advance. Licensed microdata: aggregates only.

F1 Out-of-frame populations (DHS samples households). Soldiers in barracks, migrants abroad and students in university
   residence are outside the frame; the war (mobilisation) and the 2022 exit-exam reform (university intake) changed these
   groups between 2016 and 2024-25. Check: weighted share male among usual residents by age (15-19, 20-24, 25-29) in each
   round, and the share of 20-24 attending school by sex and by 12+ schooling. Reading: a fall in the male share at 20-29
   in 2024-25 (beyond 2011-16) means young men left the frame, so household-sample NEET for men describes a selected
   group (direction: if those who left were working, NEET among the remaining is biased up). A fall in attendance among
   12+ at 20-24 is consistent with the intake collapse (and with fewer students out of frame in 2024-25).
F2 Floor effects in the insurance gradient (A25 P3). Absolute changes in a rare outcome are bounded near 0, so the 12+ minus
   0-4 gradient in pp can favour 'no insurance' mechanically. Check: the same gradient in log-odds and in ratios, from the
   224 band levels. Reading: if the log-odds gradient keeps the sign of the pp gradient, the conclusion is not a floor artefact.
F3 Spatial spillovers (SUTVA) in the zone design (225). Add Post x neighbour exposure (log(1 + fatalities in adjacent
   units), excluding own) to the 225 primary. Reading: a neighbour coefficient of the same sign as the expected own effect
   and comparable size means spillovers attenuate the own-zone beta (relative, not absolute, effects are identified).
"""
import importlib.util
import json
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
spec = importlib.util.spec_from_file_location("m226", ROOT / "scripts/226_conflict_revision_diagnostics.py")
m226 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m226)
m225, m224, fit = m226.m225, m226.m224, m226.fit


def logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4); return np.log(p / (1 - p))


def main():
    warnings.filterwarnings("ignore")
    res = {"prespecified_in_docstring": True}
    z, geoms = m225.load_zones()
    expo, _ = m225.load_exposure(z)
    cz, _ = m225.cluster_units(z, geoms)
    # F1 out-of-frame populations
    f1 = {}
    for key in ("ET2011", "ET2016", "ET2024"):
        pr = pd.read_stata(m226.find(m225.GE[key], "PR"), columns=["hv005", "hv102", "hv104", "hv105", "hv121", "hv108"], convert_categoricals=False)
        pr = pr[pr.hv102 == 1]; pr["w"] = pr.hv005 / 1e6
        out = {}
        for a, b in ((15, 19), (20, 24), (25, 29)):
            g = pr[pr.hv105.between(a, b)]
            out[f"male_share_{a}_{b}"] = round(float(100 * np.average(g.hv104 == 1, weights=g.w)), 2)
        g = pr[pr.hv105.between(20, 24) & pr.hv121.isin([0, 2])]
        for sx, nm in ((1, "men"), (2, "women")):
            gg = g[g.hv104 == sx]
            out[f"attend_20_24_{nm}"] = round(float(100 * np.average(gg.hv121 == 2, weights=gg.w)), 2)
            g12 = gg[(gg.hv108 >= 12) & (gg.hv108 < 90)]
            out[f"attend_20_24_{nm}_12plus"] = round(float(100 * np.average(g12.hv121 == 2, weights=g12.w)), 2)
            out[f"share_12plus_20_24_{nm}"] = round(float(100 * np.average((gg.hv108 >= 12) & (gg.hv108 < 90), weights=gg.w)), 2)
        f1[key] = out
    res["F1_out_of_frame"] = f1
    # F2 floor effects: log-odds gradient from the 224 levels
    j = json.loads((OUT / "dhs_national_validation_2026_11_23.json").read_text(encoding="utf-8"))
    lev = j["levels_NEET_20_24_pct"]
    f2 = {}
    for sx in ("men", "women"):
        r = {}
        for band in ("0-4", "5-8", "9-11", "12+"):
            p16, p24 = lev["ET2016"][f"{sx}_{band}"] / 100, lev["ET2024"][f"{sx}_{band}"] / 100
            r[band] = {"pp_change": round(100 * (p24 - p16), 2), "logodds_change": round(float(logit(p24) - logit(p16)), 3), "ratio": round(p24 / p16, 2) if p16 > 0 else None,
                       "levels": [round(100 * p16, 2), round(100 * p24, 2)]}
        r["gradient_12plus_minus_0_4"] = {"pp": round(r["12+"]["pp_change"] - r["0-4"]["pp_change"], 2), "logodds": round(r["12+"]["logodds_change"] - r["0-4"]["logodds_change"], 3)}
        f2[sx] = r
    res["F2_floor_effects"] = f2
    # F3 spatial spillovers
    ug = {}
    for u, g in z[z.unit.notna()].groupby("unit"):
        ug[u] = unary_union([geoms[i] for i in g.index]).buffer(0.01)
    units = [u for u in ug if u != "SNNP_MISSING"]
    nb = {u: [v for v in units if v != u and ug[u].intersects(ug[v])] for u in units}
    expo["E_nbr"] = [np.log1p(sum(expo.loc[v, "Fatalities"] for v in nb.get(u, []))) if u in nb else np.nan for u in expo.index]
    res["F3_neighbours"] = {"mean_neighbours": float(np.mean([len(v) for v in nb.values()])), "corr_E_Enbr": float(expo.loc[units, ["E", "E_nbr"]].corr().iloc[0, 1])}
    D = {}
    for key in ("ET2016", "ET2024"):
        d, _ = m224.load(key)
        d = d.drop(columns=["region"]).merge(cz[key][["cluster", "unit", "region"]], on="cluster", how="inner")
        d = d.merge(expo[["E", "E_nbr"]], left_on="unit", right_index=True, how="left"); d["round"] = key
        D[key] = d[d.unit != "SNNP_MISSING"]
    for lab, ages, y in (("NEET_15_24", (15, 24), "neet"), ("work12_15_29", (15, 29), "work12"), ("attend_15_24", (15, 24), "attend")):
        f = pd.concat([D["ET2016"], D["ET2024"]], ignore_index=True); f = f[f.age.between(*ages)].copy()
        f["post"] = (f["round"] == "ET2024").astype(float); f["post_E"] = f.post * f.E; f["post_E_nbr"] = f.post * f.E_nbr
        f["post_female"] = f.post * f.female; f["region_round"] = f.region + "_" + f["round"]; f["age_c"] = f.age.astype(int)
        res.setdefault("F3_spillovers", {})[lab] = fit(f, y, ["post_E", "post_E_nbr"])
        res["F3_spillovers"][f"{lab}_region_x_round"] = fit(f, y, ["post_E", "post_E_nbr"], m226.FE_RR)
    # F4 (added after F1 was seen, before it was run): positional (rank-based) insurance gradient. The 12+ band doubled in size
    # (F1), so the 2024-25 12+ group is less selected. Compare groups at the SAME position in the schooling distribution:
    # the top (bottom) share equal to the 2016 share of 12+ (0-4) among 20-24 of each sex, with fractional weight at the
    # threshold year. Reading: if the positional gradient keeps its sign and much of its size, A25's 'most schooled hit
    # hardest' is not just dilution; if it shrinks towards 0, the band result is mainly composition (credential dilution).
    f4 = {}
    N = {k: m224.load(k)[0] for k in ("ET2016", "ET2024")}
    def pos_mean(g, share, top):
        g = g.sort_values("educ_years", ascending=not top)
        w = g.wp.to_numpy(float); cw = np.cumsum(w) / w.sum()
        prev = np.concatenate([[0.0], cw[:-1]])
        frac = np.clip((share - prev) / (cw - prev), 0, 1)  # share of each row's weight inside the target group
        # ties: apply the same fraction to all rows of the threshold year
        g = g.assign(frac=frac); thr = g.educ_years.iloc[int(np.searchsorted(cw, share))] if share < 1 else g.educ_years.iloc[-1]
        inside = g[g.frac >= 1]; at = g[g.educ_years == thr]
        need = share * w.sum() - inside[inside.educ_years != thr].wp.sum()
        fa = need / at.wp.sum() if at.wp.sum() > 0 else 0
        ww = np.concatenate([inside[inside.educ_years != thr].wp.to_numpy(), at.wp.to_numpy() * fa])
        yy = np.concatenate([inside[inside.educ_years != thr].neet.to_numpy(), at.neet.to_numpy()])
        return float(100 * np.average(yy, weights=ww)), float(thr), float(fa)
    for sx, nm in ((1, "women"), (0, "men")):
        g16 = N["ET2016"][(N["ET2016"].female == sx) & N["ET2016"].age.between(20, 24) & N["ET2016"].neet.notna() & N["ET2016"].educ_years.notna()]
        g24 = N["ET2024"][(N["ET2024"].female == sx) & N["ET2024"].age.between(20, 24) & N["ET2024"].neet.notna() & N["ET2024"].educ_years.notna()]
        s_top = float(np.average(g16.educ_years >= 12, weights=g16.wp)); s_bot = float(np.average(g16.educ_years <= 4, weights=g16.wp))
        t16 = pos_mean(g16, s_top, True); t24 = pos_mean(g24, s_top, True); b16 = pos_mean(g16, s_bot, False); b24 = pos_mean(g24, s_bot, False)
        f4[nm] = {"top_share_matched_pct": round(100 * s_top, 2), "bottom_share_matched_pct": round(100 * s_bot, 2),
                  "top_NEET_2016_2024": [round(t16[0], 2), round(t24[0], 2)], "top_threshold_years_2016_2024": [t16[1], t24[1]],
                  "bottom_NEET_2016_2024": [round(b16[0], 2), round(b24[0], 2)], "bottom_threshold_years_2016_2024": [b16[1], b24[1]],
                  "positional_gradient_pp": round((t24[0] - t16[0]) - (b24[0] - b16[0]), 2)}
    res["F4_positional_gradient"] = f4
    print("F4", json.dumps(f4))
    (OUT / "final_audit_checks_2026_11_23.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if k != "F3_spillovers"}, indent=1, default=float))
    for k, v in res["F3_spillovers"].items():
        print("F3", k, {t: f"{100 * r['beta']:+.2f} (se {100 * r['se']:.2f}, p {r['p_cr1']:.3f})" for t, r in v.items()})


if __name__ == "__main__":
    main()
