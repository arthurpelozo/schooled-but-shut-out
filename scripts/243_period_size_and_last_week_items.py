"""Post-hoc checks on the size of the period effect, the Round 7 items and the war-exposed sites (ANALYSIS_LOG #90; written 27 Nov 2026 BEFORE the estimates were
computed). All post hoc. Readings are stated here, before running.

L. Is the period effect 'local'? The Young Lives bounds put the men's period effect at 8.6-14.2 points; the national DHS
   estimate is 1.2. If the gap reflects where the sites are, the national estimate should rise towards the Young Lives one
   in samples that resemble them. Men; the same synthetic-cohort construction as script 238 (non-work at 29-32 in 2024-25
   minus NEET at 21-23 in 2016, less the 2011-16 age profile scaled to 8.5 years), and the fixed-age change in NEET at
   20-24 between 2016 and 2024-25, in: all; rural; the bottom two wealth quintiles; the five Young Lives regions (Addis
   Ababa, Amhara, Oromia, the former Southern region, Tigray); rural households in the bottom two quintiles of those
   regions; Tigray. Design-based standard errors, surveys independent. Reading: if the estimates in the Young-Lives-like
   samples approach the Young Lives range, 'local' is supported; if they stay near the national figure, the size of the
   Young Lives effect is not explained by these observable traits of the sites, and the text must say so.
M. A measurement shift in Round 7? A shift common to Round 7 cancels from the cohort component but stays in the headline.
   Check: the divergence (main specification) in work and NEET defined from the last-week activity questions, which are
   separate items from the 12-month ones (Round 7 adds a current-job item). Reading: a divergence of similar sign and size
   on the last-week items argues against a shift confined to the 12-month questions; it cannot rule out a shift common to
   every Round 7 item, against which the India and Peru comparisons (same Round 7 instrument) are the evidence.
T. Last-week employment against 12-month NEET for the older cohort, 22 -> 29, by sex: 12-month work, last-week work,
   enrolment, 12-month NEET and last-week NEET at each age (in-person cross-sections, as in Table 3), and the identity
   NEET = 1 - work - (enrolled and not working). Reading: last-week employment was flat (62.2 -> 63.6)
   while 12-month NEET rose; the decomposition shows which components moved.
W. War-exposed sites: the divergence in the four Tigray sites and in the two Amhara phone sites separately, with the
   number of younger-cohort members interviewed in person and by phone in each.
K. The lower trimming bound (6.7) equals the older cohort's raw NEET rate (6.73) to two decimals. The bound drops a
   random subset of the older cohort's non-NEET members; recompute it under 50 random draws. Reading: if the bound varies
   across draws around 6.7, the match is a coincidence of the draw; if it is always 6.73, it is mechanical.
Licensed microdata: aggregates only.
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
YL_REGIONS = {"addis ababa", "amhara", "oromia", "snnpr", "tigray"}


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


m224 = load("m224", "224_dhs_national_validation.py")
gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
s170 = load("s170", "170_gateA_official_outcomes.py")


def dhs():
    D = {}
    for k in ("ET2011", "ET2016", "ET2024"):
        d, _ = m224.load(k)
        d["region"] = d.region.replace({"s.n.n.p": "snnpr"})   # 2011 label not covered by script 224's map
        for rec, sex in (("IR", 1), ("MR", 0)):
            v = "v190" if rec == "IR" else "mv190"
            w = pd.read_stata(m224.find(k, rec), columns=[("v001" if rec == "IR" else "mv001"), ("v002" if rec == "IR" else "mv002"),
                                                          ("v003" if rec == "IR" else "mv003"), v], convert_categoricals=False)
            w.columns = ["cluster", "hh", "line", "wq"]
            w["female"] = sex
            d = d.merge(w, on=["cluster", "hh", "line", "female"], how="left") if "wq" not in d else d.merge(w, on=["cluster", "hh", "line", "female"], how="left", suffixes=("", "_m")).assign(wq=lambda z: z.wq.fillna(z.wq_m)).drop(columns="wq_m")
        d["nonwork"] = (1 - d.work12).where(d.work12.notna())
        D[k] = d
    return D


def cell(d, ages, y):
    m = ((d.female == 0) & d.age.between(*ages)).to_numpy()
    if m.sum() < 30:
        return None
    est, cov = m224.svy(d, y, [m])
    return float(100 * est[0]), float(100 * np.sqrt(cov[0, 0])), int(m.sum())


def part_l(D):
    subs = {"all": lambda d: d.index == d.index,
            "rural": lambda d: d.urban == 0,
            "bottom_two_quintiles": lambda d: d.wq <= 2,
            "five_YL_regions": lambda d: d.region.isin(YL_REGIONS),
            "YL_regions_rural_bottom_two": lambda d: d.region.isin(YL_REGIONS) & (d.urban == 0) & (d.wq <= 2),
            "tigray": lambda d: d.region == "tigray"}
    out = {}
    for lab, f in subs.items():
        S = {k: v[f(v)] for k, v in D.items()}
        c = {"y11": cell(S["ET2011"], (21, 23), "neet"), "o16": cell(S["ET2016"], (26, 28), "nonwork"),
             "y16": cell(S["ET2016"], (21, 23), "neet"), "o24": cell(S["ET2024"], (29, 32), "nonwork"),
             "n16": cell(S["ET2016"], (20, 24), "neet"), "n24": cell(S["ET2024"], (20, 24), "neet")}
        if any(v is None for v in c.values()):
            out[lab] = {"too_small": {k: (v[2] if v else None) for k, v in c.items()}}
            continue
        A5 = c["o16"][0] - c["y11"][0]; seA = np.hypot(c["o16"][1], c["y11"][1])
        S2 = c["o24"][0] - c["y16"][0]; seS = np.hypot(c["o24"][1], c["y16"][1])
        P = S2 - A5 * 8.5 / 5; seP = float(np.hypot(seS, seA * 8.5 / 5))
        ch = c["n24"][0] - c["n16"][0]; sech = float(np.hypot(c["n24"][1], c["n16"][1]))
        out[lab] = {"A_7yr": A5 * 7 / 5, "A_7yr_se": float(seA * 7 / 5), "P_national": P, "P_ci": [P - 1.96 * seP, P + 1.96 * seP],
                    "neet_20_24_change": ch, "neet_20_24_change_ci": [ch - 1.96 * sech, ch + 1.96 * sech],
                    "neet_20_24_levels": [c["n16"][0], c["n24"][0]], "n_men_20_24": [c["n16"][2], c["n24"][2]]}
    return out


def part_m():
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    lw = pd.concat([s170.r5_oc()[["childid", "work_lastweek"]], s170.r7("yc")[["childid", "work_lastweek", "phone"]].query("phone == 0")[["childid", "work_lastweek"]]])
    df = gb.build("Ethiopia").merge(lw, on="childid", how="left")
    df["neet_lastweek"] = ((df.work_lastweek == 0) & (df.enrolled == 0)).astype(float).where(df.work_lastweek.notna() & df.enrolled.notna())
    sp = gc.main_spec("Ethiopia")
    out = {}
    for y in ("work12", "work_lastweek", "neet", "neet_lastweek"):
        d = gb.prepare(df, sp, y)
        se, G, _ = gb.jackknife(d, sp, y, "ob")
        e = gb.estimate(d, sp, y, which=("ob",))
        q = stats.t.ppf(0.975, G - 1)
        out[y] = {"est_pp": float(100 * e["ob"]), "ci_pp": [float(100 * (e["ob"] - q * se)), float(100 * (e["ob"] + q * se))],
                  "oc_mean_pct": float(100 * e["oc_mean"]), "yc_mean_pct": float(100 * e["yc_mean"]), "n": [e["n_oc"], e["n_yc"]]}
    return out


def part_t():
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    out = {}
    for lab, o, rnd in (("OC22_2016", s170.r5_oc(), 5), ("OC29_2023", s170.r7("oc"), 7)):
        m = s170.attach(o, 0, rnd, con)
        m = m[m.phone != 1].copy()
        m["neet"] = s170.classify(m, "none").neet
        m["neet_lw"] = ((m.work_lastweek == 0) & (m.enrolled == 0)).astype(float).where(m.work_lastweek.notna() & m.enrolled.notna())
        m["enr_notwork"] = ((m.enrolled == 1) & (m.work12 == 0)).astype(float).where(m.work12.notna() & m.enrolled.notna())
        m["work12_not_lastweek"] = ((m.work12 == 1) & (m.work_lastweek == 0)).astype(float).where(m.work12.notna() & m.work_lastweek.notna())
        for sex, s in (("men", 0.0), ("women", 1.0), ("all", None)):
            g = m if s is None else m[m.female == s]
            out[f"{lab}_{sex}"] = {k: float(100 * g[k].mean()) for k in ("work12", "work_lastweek", "enrolled", "neet", "neet_lw", "enr_notwork", "work12_not_lastweek")}
            out[f"{lab}_{sex}"]["n"] = int(g.neet.notna().sum())
    return out


def part_w():
    sp = gc.main_spec("Ethiopia")
    df = gb.build("Ethiopia")
    out = {}
    for lab, sites in (("tigray_4", {17, 18, 19, 20}), ("amhara_phone_2", {5, 7}), ("other_14", set(range(1, 21)) - {5, 7, 17, 18, 19, 20})):
        sub = df[df.site.isin(sites)]
        d = gb.prepare(sub, sp, "neet")
        se, G, _ = gb.jackknife(d, sp, "neet", "ob") if len(sites) > 2 else (np.nan, len(sites), None)
        e = gb.estimate(d, sp, "neet", which=("ob",))["ob"]
        q = stats.t.ppf(0.975, G - 1) if G > 2 else np.nan
        out[lab] = {"neet_est_pp": float(100 * e), "neet_ci_pp": ([float(100 * (e - q * se)), float(100 * (e + q * se))] if G > 2 else None),
                    "n_yc_in_person_in_sample": int((d.yc == 1).sum()),
                    "n_yc_phone": int(((sub.yc == 1) & (sub.in_phone_r7 == 1)).sum()) if "in_phone_r7" in sub else None}
    return out


def part_k():
    sp = gc.main_spec("Ethiopia")
    df = gb.build("Ethiopia")
    d = gb.prepare(df, sp, "neet")
    base = df.dropna(subset=sp.xcols)
    ret = base[base.died22 != 1].groupby("yc").observed22.mean()
    frac = float((ret.max() - ret.min()) / ret.max())
    g = d[d.yc == 0]
    cand = g[g.neet == 0].index
    k = int(round(frac * len(g)))
    vals = []
    for seed in range(50):
        rng = np.random.default_rng(1000 + seed)
        drop = rng.choice(cand, k, replace=False)
        vals.append(100 * gb.estimate(d.drop(index=drop), sp, "neet", which=("ob",))["ob"])
    return {"oc_raw_neet_pct": float(100 * g.neet.mean()), "trim_fraction": frac, "n_dropped": k,
            "lower_bound_over_50_draws": {"min": float(min(vals)), "median": float(np.median(vals)), "max": float(max(vals))}}


def main():
    warnings.filterwarnings("ignore")
    res = {"prespecified_in_docstring": True, "post_hoc": True}
    res["K_trimming_lower_bound"] = part_k()
    res["W_war_sites"] = part_w()
    res["T_older_cohort_22_29"] = part_t()
    res["M_last_week_measures"] = part_m()
    res["L_local_period_effect_men"] = part_l(dhs())
    (OUT / "period_size_and_last_week_items_2026_11_27.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
