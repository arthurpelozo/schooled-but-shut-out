"""Two follow-ups to the third review (ANALYSIS_LOG #95; written 3 Dec 2026 BEFORE any estimate below was computed). Post hoc.

F. Local food prices and casual wages (the channel the conclusion lists as future work). WFP market prices (data_raw/open_source/
   wfp): markets are placed in the OCHA zones with their coordinates and pooled into the 67 exposure units of script 225.
   Measures, each averaged over the markets in a unit and standardised across units:
     dP_maize   log change in the price of white maize, 2015-16 average to 2023-24 average (the only staple priced in both
                periods in the same markets). Relative local inflation: the national change is absorbed by the round effect.
     dP_maize20 the same from 2020 to 2023-24 (more markets; the inflationary war years).
     dW_real    log change in the casual daily wage in kilograms of maize, 2020 to 2023-24, a local labour-demand indicator.
   Regression as script 225 (DHS 2016 and 2024-25, individuals): outcome on post x measure, with unit, round and single-year-
   of-age fixed effects, sex, post x sex and urban controls, and post x conflict exposure; no schooling controls. Outcomes:
   NEET at 15-24 and 12-month work at 15-29. Units without exposure data (the former Southern region) are excluded in the main
   version, as in script 225, and included without the conflict control in a second version. Placebo: the same on 2011-2016.
   Wild cluster bootstrap p for the measure. Readings, stated before running: if the period shock worked through local food
   prices, NEET rises and work falls more where staple prices rose more; if local labour demand moved youth outcomes, NEET
   rises more where real casual wages fell more (negative coefficient on dW_real). Units with prices are few (about 20 for
   dP_maize), so only large slopes are detectable; a null does not rule out a national price channel, which a zone design
   cannot identify.
B. Own-account work and achievement (Round 7 business module; Round 5 has none, so no comparison across cohorts at 22).
   B1. Younger-cohort business owners at 22 (2023, in person, preparation data complete): log annual business income after
       expenses on the maths rank and grade at 15 (each per standard deviation of the analysis sample), with site fixed effects
       and the other preparation controls; the same for the older cohort's owners at 29 (same year and instrument).
   B2. Ownership: the probability of owning a business at 22 on the same regressors, younger cohort.
   B3. Survival: older-cohort members with own-account or business work in the last 12 months at 22 (2016): share still with
       such work at 29, by maths rank at 15 (slope), Ethiopia, India and Peru; Ethiopia minus each.
   B4. Descriptive: the most serious difficulty in establishing the business and the main source of capital, both cohorts.
   Readings: if customers and survival select on achievement in own-account work, maths predicts business income and survival
   conditional on grade, and grade adds little; if neither predicts them, the paper's channel reading loses support.
Licensed microdata: aggregates only. Site jackknife, t(G-1), for Young Lives.
"""
from pathlib import Path
import importlib.util
import json
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from shapely.geometry import Point
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
R7 = ROOT / "data_raw/restricted/young_lives/extracted/9538/UKDA-9538-stata/stata/stata13/ethiopia_r7"


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
v191 = load("v191", "191_E4_age_profile_validation.py")
m224 = load("m224", "224_dhs_national_validation.py")
m225 = load("m225", "225_dhs_zone_conflict_did.py")
c244 = load("c244", "244_third_review_core.py")


# ----------------------------------------------------------------------------- F
def market_units(z, geoms, mk):
    tree = STRtree(geoms)
    rows = []
    for mid, lat, lon in mk[["market_id", "latitude", "longitude"]].drop_duplicates("market_id").itertuples(index=False):
        if pd.isna(lat) or pd.isna(lon):
            continue
        p = Point(lon, lat)
        hit = [i for i in tree.query(p) if geoms[i].contains(p)]
        if hit:
            pc = z.adm2_pcode.iloc[hit[0]]
            rows.append({"market_id": mid, "pcode": pc, "unit": m225.unit_of(pc)})
    return pd.DataFrame(rows)


def price_measures(z, geoms):
    w = pd.read_csv(ROOT / "data_raw/open_source/wfp/wfp_food_prices_eth_extract_2014_2025.csv").rename(columns={"unit": "qty_unit"})
    w["year"] = w.date.str[:4].astype(int)
    w = w[w.priceflag.astype(str).str.contains("actual")]
    mu = market_units(z, geoms, w)
    w = w.merge(mu, on="market_id", how="inner")
    w = w[w.unit.notna()]
    # SNNP units: keep their own zone code for the version without the conflict control
    w["unit_all"] = np.where(w.unit == "SNNP_MISSING", w.pcode, w.unit)
    # price per kg; maize is quoted per 100 kg; wholesale and retail kept separate (pricetype fixed within a market's series)
    m = w[w.commodity == "Maize (white)"].copy()
    m["p_kg"] = m.price / 100.0
    wage = w[w.commodity == "Wage (casual labour)"].copy()
    def mean_log(df, years, col):
        g = df[df.year.isin(years)]
        return g.groupby(["market_id", "pricetype"])[col].apply(lambda s: float(np.log(s).mean()))
    out = {}
    pre, post, y20 = mean_log(m, [2015, 2016], "p_kg"), mean_log(m, [2023, 2024], "p_kg"), mean_log(m, [2020], "p_kg")
    d1 = (post - pre).dropna().rename("dP_maize").reset_index()
    d2 = (post - y20).dropna().rename("dP_maize20").reset_index()
    # real casual wage: daily wage in maize kg, market-level, retail maize where both are quoted
    wl20, wl24 = mean_log(wage, [2020], "price"), mean_log(wage, [2023, 2024], "price")
    wl20 = wl20.reset_index(level=1, drop=True); wl24 = wl24.reset_index(level=1, drop=True)
    mr = m[m.pricetype == "Retail"]  # retail maize only, so the deflator does not mix price types across years
    pm20 = mean_log(mr, [2020], "p_kg").reset_index(level=1, drop=True)
    pm24 = mean_log(mr, [2023, 2024], "p_kg").reset_index(level=1, drop=True)
    rw = ((wl24 - pm24) - (wl20 - pm20)).dropna().rename("dW_real").reset_index()
    mk_unit = w.drop_duplicates("market_id")[["market_id", "unit", "unit_all"]]
    res = {}
    for name, df in (("dP_maize", d1), ("dP_maize20", d2), ("dW_real", rw)):
        df = df.merge(mk_unit, on="market_id")
        res[name] = {"markets": int(df.market_id.nunique()),
                     "by_unit": df.groupby("unit")[name].mean(), "by_unit_all": df.groupby("unit_all")[name].mean()}
    out["national_mean_change"] = {k: float(v["by_unit"].mean()) for k, v in res.items()}
    return res, out


def part_f():
    z, geoms = m225.load_zones()
    expo, _ = m225.load_exposure(z)
    cz, _ = m225.cluster_units(z, geoms)
    meas, info = price_measures(z, geoms)
    D = {}
    for key in ("ET2011", "ET2016", "ET2024"):
        d, _ = m224.load(key)
        c = cz[key].copy()
        c["unit_all"] = np.where(c.unit == "SNNP_MISSING", c.pcode, c.unit)
        d = d.drop(columns=["region"]).merge(c[["cluster", "unit", "unit_all"]], on="cluster", how="inner")
        d = d.merge(expo[["E"]], left_on="unit", right_index=True, how="left")
        d["round"] = key
        D[key] = d
    out = {"info": info, "markets": {k: v["markets"] for k, v in meas.items()}}

    def frame(a, b, ages, name, version):
        f = pd.concat([D[a], D[b]], ignore_index=True)
        f = f[f.age.between(*ages)].copy()
        ucol = "unit" if version == "main" else "unit_all"
        if version == "main":
            f = f[f.unit != "SNNP_MISSING"]
        x = meas[name]["by_unit" if version == "main" else "by_unit_all"]
        xz = (x - x.mean()) / x.std()
        f["m_z"] = f[ucol].map(xz)
        f = f.dropna(subset=["m_z"])
        f["unit"] = f[ucol]
        f["post"] = (f["round"] == b).astype(float)
        f["post_m"] = f.post * f.m_z; f["post_E"] = f.post * f.E.fillna(0)
        f["post_female"] = f.post * f.female; f["age_c"] = f.age.astype(int)
        return f

    FE = ["unit", "round", "age_c"]
    res = {}
    for name in ("dP_maize", "dP_maize20", "dW_real"):
        for version in ("main", "all_zones_no_conflict_control"):
            for lab, (a, b) in (("2016_2024", ("ET2016", "ET2024")), ("placebo_2011_2016", ("ET2011", "ET2016"))):
                for y, ages in (("neet", (15, 24)), ("work12", (15, 29))):
                    f = frame(a, b, ages, name, version)
                    terms = ["post_m"] + (["post_E"] if version == "main" else [])
                    r = m225.Reg(f, y, terms, FE, ["female", "post_female", "urban"]).fit(boot="post_m")["post_m"]
                    r = {k: (100 * v if k in ("beta", "se") else v) for k, v in r.items()}
                    r["units"] = int(f.unit.nunique())
                    res[f"{name}|{version}|{lab}|{y}"] = r
    out["regressions_pp_per_sd"] = res
    return out


# ----------------------------------------------------------------------------- B
def r7_business(cohort):
    f = R7 / f"et_r7_{cohort}ch_arch.dta"
    d = pd.read_stata(f, convert_categoricals=False, columns=["childid", "ownbsnr7", "bsnincmr7", "dfcltbsnr7", "maincapr7", "lst12bsnr7"])
    d["owner"] = d.ownbsnr7.isin([1, 2]).astype(float)
    d["linc"] = np.log(d.bsnincmr7.where(d.bsnincmr7 > 0))
    return d


def jk(d, f):
    return c244.jk_df(d, f)


def fe_coefs(z, y, xs, ctrl):
    sites = sorted(z.site.unique())
    S = (z.site.to_numpy()[:, None] == np.array(sites)[None, 1:]).astype(float)
    X = np.column_stack([np.ones(len(z))] + [z[c].to_numpy(float) for c in xs + ctrl] + [S])
    b = np.linalg.lstsq(X, z[y].to_numpy(float), rcond=None)[0]
    return b[1:1 + len(xs)]


def part_b():
    out = {}
    df = gb.build("Ethiopia")
    sp = gc.main_spec("Ethiopia")
    ctrl = [c for c in sp.xcols if c not in ("math_pct", "grade15")]
    sd = {v: float(df.dropna(subset=sp.xcols)[v].std()) for v in ("math_pct", "grade15")}
    for cohort, yc in (("yc", 1), ("oc", 0)):
        b = r7_business(cohort)
        base = df[df.yc == yc].dropna(subset=sp.xcols)
        if cohort == "yc":
            base = base[base.observed22 == 1]
        z = base.merge(b, on="childid", how="inner")
        con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round", "inround", "in_phone_r7"])
        inp = con[(con.yc == yc) & (con["round"] == 7) & (con.inround == 1) & (con.in_phone_r7 != 1)].childid
        z = z[z.childid.isin(set(inp))].copy()
        z["m_sd"] = z.math_pct / sd["math_pct"]; z["g_sd"] = z.grade15 / sd["grade15"]
        own = z[z.linc.notna()]
        r = {"n_owners_with_income": int(len(own)), "n_in_sample": int(len(z)), "owner_share_pct": float(100 * z.owner.mean())}
        for k, i in (("maths_per_sd", 0), ("grade_per_sd", 1)):
            r[f"log_income_{k}"] = jk(own, lambda q, i=i: fe_coefs(q, "linc", ["m_sd", "g_sd"], ctrl)[i])
            r[f"owner_pp_{k}"] = {kk: (100 * vv if kk in ("est", "se") else ([100 * x for x in vv] if kk == "ci" else vv)) for kk, vv in jk(z, lambda q, i=i: fe_coefs(q, "owner", ["m_sd", "g_sd"], ctrl)[i]).items()}
        r["log_income_maths_minus_grade"] = jk(own, lambda q: float(np.subtract(*fe_coefs(q, "linc", ["m_sd", "g_sd"], ctrl))))
        lab_d = {1: "no difficulty", 2: "capital or credit", 3: "technical know-how", 4: "government regulation", 5: "other"}
        lab_c = {1: "formal loan", 2: "informal loan", 3: "gift", 4: "government grant", 5: "self-financed"}
        ow = z[z.owner == 1]
        r["difficulty_pct"] = {lab_d[k]: float(100 * v) for k, v in ow.dfcltbsnr7.value_counts(normalize=True).items() if k in lab_d}
        r["capital_pct"] = {lab_c[k]: float(100 * v) for k, v in ow.maincapr7.value_counts(normalize=True).items() if k in lab_c}
        out[f"B1_B2_B4_{cohort}"] = r
    # B3 survival of own-account or business work, older cohort, 22 -> 29
    S = {}
    for country in ("Ethiopia", "India", "Peru"):
        cfg = v191.CFG[country]
        p = c244.panel_22_29(country)
        r5 = pd.read_stata(cfg["r5"], convert_categoricals=False)
        a = pd.DataFrame({"childid": r5.CHILDCODE.map(lambda x: cfg["pre"] + str(int(x)).zfill(6)), "own22": (r5[cfg["w5"][2]] == 1).astype(float)})
        g7 = gb.COUNTRY[country]
        o = pd.read_stata(g7["r7"].parent / g7["r7"].name.replace("ycch", "occh"), convert_categoricals=False, columns=["childid", "lst12bsnr7"])
        q = p.merge(a, on="childid").merge(o.assign(own29=(o.lst12bsnr7 == 1).astype(float))[["childid", "own29"]], on="childid")
        m = gb.build(country)[["childid", "math_pct"]]
        q = q[q.own22 == 1].merge(m, on="childid").dropna(subset=["math_pct"])
        S[country] = {"survival_pct": jk(q, lambda z: 100 * z.own29.mean()), "n": int(len(q)),
                      "slope_maths_rank_pp": jk(q, lambda z: 100 * c244.fe_slope(z, "own29", "math_pct"))}
    for c in ("India", "Peru"):
        S[f"Ethiopia_minus_{c}_slope"] = c244.diff_indep(S["Ethiopia"]["slope_maths_rank_pp"], S[c]["slope_maths_rank_pp"])
    out["B3_own_account_survival_22_29"] = S
    return out


def main():
    warnings.filterwarnings("ignore")
    res = {"prespecified_in_docstring": True, "post_hoc": True}
    res["B_business"] = part_b()
    print("B done", flush=True)
    res["F_food_prices"] = part_f()
    print("F done", flush=True)
    (OUT / "food_prices_and_business_2026_12_03.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float)[:6000])


if __name__ == "__main__":
    main()
