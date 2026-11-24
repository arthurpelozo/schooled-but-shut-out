"""Revision diagnostics for the zone-level conflict analysis (script 225, #72): why is there no 'more deaths, worse outcomes'
gradient? (ANALYSIS_LOG #73). WRITTEN AFTER #72 WAS SEEN, BEFORE ANY OF THE CHECKS BELOW WAS RUN (23 Nov 2026).
All of this is post-hoc relative to #72; it is a pre-stated audit, not a new primary test. No claim rests on one p-value.
Bugs found in the first full run and fixed before the reproduction run (C24): (i) DHS stores the interview year as int16,
so year * 100 overflowed and the cumulative-exposure variable was all zero (the spec failed loudly; now cast first and
asserted); (ii) v719 ('works for a family member') is not asked of men, so the family-work indicator kept only non-working
men; it is now defined for women only. No other result depended on either.

Verified before writing (metadata only): hv121 code 1 never occurs in the six surveys (0/2/9 only), so attend = (hv121 == 2)
is right; 2016 dates are Ethiopian calendar (2008, months 5-10); 98 women in 2024-25 have dates before fieldwork began
(1 Aug 2024; FR399 section 1.7); FR399 section 1.2: 8 of 805 sampled clusters (all Amhara) dropped for security, and teams
went only to clusters labelled safe; response rates in Tigray and Amhara are 94-98% (Tables A.5-A.6).

Checks and the reading of each (stated in advance):
R1 Does the exposure measure capture real disruption? ('first stage')
   R1a children 7-14 school attendance (household roster), DiD 2016 -> 2024-25 on Post x E. Expect beta < 0.
   R1b 2024-25 only: share of women and men 15-49 who moved in the last 4 years because of conflict (v175 = 10),
       unit level, on E (with and without region FE). Expect beta > 0 (displacement is local or nearby).
   Reading: if R1 shows the expected signs, the measure is valid and the youth null is substantive. If R1 is null,
   the exposure is too noisy (or the survey cannot see the affected), and the youth null is uninformative.
R2 Transparency: leave-one-unit-out beta (NEET, work12); unit-level first differences (aggregates) and quintile bins.
   Reading: a beta that flips when one unit is dropped is not a finding.
R3 Mechanism: four exclusive states at 15-24 (school only, school and work, work only, NEET), beta for each, baseline and
   region x round FE, by sex; plus ages 20-24. Reading: school down and work up with NEET flat = reallocation from school
   to work; then the 'worse outcome' shows up as lost schooling, which NEET cannot see.
R4 Job quality (15-29, unconditional shares): unpaid work (v741 = 0), cash work (v741 in 1, 2), agricultural work (v717 in
   4, 5), work for a family member (v719 = 1). Reading: if unpaid / family / farm work rises with E, the extra work is
   coping, not labour demand (cf. YL B50, script 219).
R5 Who is observed? R5a share male among usual residents 15-29 in the roster, DiD (expect < 0 if conflict removed young men:
   mobilisation, death, migration). R5b non-movers only (lived in place 5+ years or always). R5c interview completion among
   eligible men and women. Reading: R5a < 0 means men's results describe a selected population.
R6 Rival shocks and composition: Post x unit baseline covariates from the 2016 DHS covariates file (drought episodes,
   aridity, nightlights, travel time, population density, 2016 urban share); urban x round FE + unit x urban FE; excluding
   the drought belt (Somali region, Borena-Guji); excluding Addis Ababa. Reading: a beta that moves by more than one SE
   flags confounding.
R7 Exposure measurement: (a) deaths per capita: E_pc = log(1 + fatalities per 1% of national population), population shares
   from DHS household weights (mean of 2016 and 2024-25 de jure shares), and Post x log(population share) as a control;
   (b) windows: northern war only (Nov 2020 - Nov 2022), Amhara phase (Aug 2023 - Apr 2025), cumulative to each cluster's
   interview month (2024-25), long (Jan 2018 - Apr 2025); (c) quintile bins of E. Reading: a per-capita measure is what
   'rate of death' means; if it gives a worse-outcome gradient, counts were the wrong measure.
R8 Inference: cluster by region (12 clusters) with a wild bootstrap using Webb 6-point weights (B = 999).
R9 Reconciliation with YL B5 (+7.4pp in Tigray / Amhara-phone sites): NEET 20-24 change 2016 -> 2024-25 by sex in the
   Tigray pool, in top-tercile Amhara zones and in the rest, with survey-design (PSU) standard errors (script 224 method).
Licensed microdata: aggregates only. ACLED attribution: ACLED, www.acleddata.com.
"""
import importlib.util
import json
import re
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
X = ROOT / "data_raw/restricted/dhs/extracted"
spec = importlib.util.spec_from_file_location("m225", ROOT / "scripts/225_dhs_zone_conflict_did.py")
m225 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m225)
m224 = m225.m224
Reg, holm = m225.Reg, m225.holm
SEED = 20261124
FE = ["unit", "round", "age_c", "band"]; FE_RR = ["unit", "region_round", "age_c", "band"]
CTRL = ["female", "post_female", "urban"]


def find(folder, rec, ext="dta"):
    return [p for p in (X / folder).rglob(f"*.{ext}") if re.search(rf"{rec}..FL\.{ext}$", p.name, re.I)][0]


def wcr_p(reg, term, B=999, dist="rademacher"):
    """Wild cluster bootstrap p (null imposed) with Rademacher or Webb weights, using a fitted Reg object."""
    j = reg.cols.index(term); keep = [i for i in range(reg.k) if i != j]
    Xr = reg.X[:, keep]; XrW = reg.XW[:, keep]
    br = np.linalg.pinv(XrW.T @ Xr) @ (XrW.T @ reg.Y)
    fit_r = Xr @ br; er = reg.Y - fit_r
    b = reg._beta(reg.Y); t_obs = b[j] / reg._se(j, reg.Y - reg.X @ b)
    rng = np.random.default_rng(SEED)
    webb = np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)])
    ts = np.empty(B)
    for r in range(B):
        v = rng.choice([-1.0, 1.0], size=reg.G) if dist == "rademacher" else rng.choice(webb, size=reg.G)
        Ys = fit_r + v[reg.g] * er
        bs = reg._beta(Ys); ts[r] = bs[j] / reg._se(j, Ys - reg.X @ bs)
    return float(np.mean(np.abs(ts) >= abs(t_obs)))


def fit(df, y, terms, fe=FE, ctrl=CTRL, boot=None, cluster="unit", dist="rademacher"):
    """Fault-tolerant wrapper: a failed specification is recorded (with column diagnostics), not fatal."""
    try:
        return _fit(df, y, terms, fe, ctrl, boot, cluster, dist)
    except Exception as ex:  # noqa: BLE001 (diagnostic script: record and continue)
        diag = {t: {"in_df": t in df, "nonnull": int(df[t].notna().sum()) if t in df else 0,
                    "std": float(df[t].std()) if t in df else None} for t in terms}
        print("SPEC FAILED", y, terms, repr(ex), diag)
        return {t: {"error": repr(ex), "diag": diag} for t in terms}


def _fit(df, y, terms, fe, ctrl, boot, cluster, dist):
    d = df.copy()
    if cluster != "unit":
        d["unit_fe"] = d["unit"]; d["unit"] = d[cluster]
        fe = ["unit_fe" if c == "unit" else c for c in fe]
    r = Reg(d, y, terms, fe, ctrl)
    out = r.fit()
    if boot:
        out[boot]["p_wcr"] = wcr_p(r, boot, dist=dist)
        out[boot]["wcr_dist"] = dist
    return out


def extras(key):
    folder = m225.GE[key]
    ivars = ["v001", "v002", "v003", "v104", "v717", "v719", "v741"] + (["v175"] if key == "ET2024" else [])
    ir = pd.read_stata(find(folder, "IR"), columns=ivars, convert_categoricals=False)
    mr = pd.read_stata(find(folder, "MR"), columns=["mv001", "mv002", "mv003", "mv104", "mv717", "mv719", "mv741"], convert_categoricals=False)
    mr.columns = [c[1:] for c in mr.columns]
    ir["female"], mr["female"] = 1, 0
    e = pd.concat([ir, mr], ignore_index=True).rename(columns={"v001": "cluster", "v002": "hh", "v003": "line"})
    if "v175" not in e:
        e["v175"] = np.nan
    return e


def roster(key, cz):
    pr = pd.read_stata(find(m225.GE[key], "PR"), columns=["hv001", "hv002", "hvidx", "hv005", "hv102", "hv104", "hv105", "hv117", "hv118", "hv121", "hv025"],
                       convert_categoricals=False)
    pr = pr.rename(columns={"hv001": "cluster", "hv002": "hh", "hvidx": "line"})
    pr["wh"] = pr.hv005 / 1e6; pr["round"] = key; pr["urban"] = (pr.hv025 == 1).astype(int)
    return pr.merge(cz[key][["cluster", "unit", "region"]], on="cluster", how="inner")


def save(res):
    (OUT / "dhs_conflict_revision_diagnostics_2026_11_23.json").write_text(json.dumps(res, indent=1, default=float))


def main():
    warnings.filterwarnings("ignore")
    z, geoms = m225.load_zones()
    expo, einfo = m225.load_exposure(z)
    cz, cinfo = m225.cluster_units(z, geoms)
    res = {"prespecified_in_docstring": True, "verified_metadata": {"hv121_code1_count_all_surveys": 0, "pre_fieldwork_dates_women_2024": 98}}
    # --- border fix check: boundary distance (includes interior rings) vs exterior-only distance used in 225 robustness
    tree = m225.STRtree(geoms); changed = 0; tot = 0
    for key in ("ET2016",):
        shp = [p for p in (X / m225.GE[key]).rglob("*.shp") if re.search(r"GE..FL\.shp$", p.name, re.I)][0]
        g = m225.shapefile.Reader(str(shp.with_suffix("")))
        for rec, s in zip(g.records(), g.shapes()):
            lon, lat = s.points[0] if s.points else (0, 0)
            if lat == 0 and lon == 0:
                continue
            p = m225.Point(lon, lat); hit = [i for i in tree.query(p) if geoms[i].contains(p)]
            if not hit:
                continue
            gm = geoms[hit[0]]; parts = gm.geoms if gm.geom_type == "MultiPolygon" else [gm]
            ext = min(pp.exterior.distance(p) for pp in parts) * 111.0; bnd = gm.boundary.distance(p) * 111.0
            tot += 1; changed += int((ext < 5) != (bnd < 5))
    res["R0_border_fix_2016_clusters_reclassified_at_5km"] = {"changed": changed, "of": tot}

    # --- population shares by unit (DHS household weights, de jure members), mean of 2016 and 2024-25
    R = {k: roster(k, cz) for k in m225.GE}
    shares = []
    for k in ("ET2016", "ET2024"):
        r = R[k][R[k].hv102 == 1]
        s = r.groupby("unit").wh.sum(); shares.append(s / r.wh.sum())
    popshare = pd.concat(shares, axis=1).mean(axis=1)
    expo = expo.join(popshare.rename("popshare"))
    expo["E_pc"] = np.log1p(expo.Fatalities / (100 * expo.popshare))   # deaths per 1% of national population
    expo["log_pop"] = np.log(expo.popshare)
    # --- alternative exposure windows from the monthly ACLED file
    ac = pd.read_excel(m225.ACLED, sheet_name="Data"); ac["ym"] = ac.Year * 100 + ac.Month.map(m225.MONTHS)
    ac["unit"] = ac["Admin2 Pcode"].map(m225.unit_of)
    for lab, (a, b) in {"E_war": (202011, 202211), "E_amhara_phase": (202308, 202504), "E_long": (201801, 202504)}.items():
        f = ac[ac.ym.between(a, b)].groupby("unit").Fatalities.sum()
        expo[lab] = np.log1p(expo.index.map(f).fillna(0).astype(float))
    monthly = ac[ac.ym >= 202011].groupby(["unit", "ym"]).Fatalities.sum().sort_index()
    q = expo.loc[expo.index != "SNNP_MISSING", "E"].quantile([.2, .4, .6, .8]).to_numpy()
    expo["E_q"] = np.digitize(expo.E, q)  # 0..4
    # unit-level baseline covariates from the 2016 covariates file
    gc = pd.read_csv([p for p in (X / "ET_2016_DHS").rglob("*.csv") if "GC" in p.name.upper()][0])
    gc = gc.rename(columns={"DHSCLUST": "cluster"}).merge(cz["ET2016"][["cluster", "unit"]], on="cluster")
    cov_cols = ["Drought_Episodes", "Aridity_2015", "Nightlights_Composite", "Travel_Times_2015", "UN_Population_Density_2015"]
    gcu = gc.replace(-9999, np.nan).groupby("unit")[cov_cols].mean()
    gcu["UN_Population_Density_2015"] = np.log1p(gcu["UN_Population_Density_2015"]); gcu["Nightlights_Composite"] = np.log1p(gcu["Nightlights_Composite"])
    urb16 = R["ET2016"].groupby("unit").apply(lambda g: np.average(g.urban, weights=g.wh)).rename("urban16")
    base = gcu.join(urb16)
    base = (base - base.mean()) / base.std()
    res["R6_baseline_covariates_missing_units"] = int(base.isna().any(axis=1).sum())
    base = base.fillna(0.0)

    # --- individual data
    D = {}
    for key in m225.GE:
        d, _ = m224.load(key)
        d = d.drop(columns=["region"]).merge(cz[key][["cluster", "unit", "region", "km_border"]], on="cluster", how="inner")
        d = d.merge(extras(key), on=["cluster", "hh", "line", "female"], how="left")
        d = d.merge(expo[["E", "E_pc", "log_pop", "E_war", "E_amhara_phase", "E_long", "E_q", "E_top"]], left_on="unit", right_index=True, how="left")
        d = d.merge(base.add_prefix("b_"), left_on="unit", right_index=True, how="left")
        d["round"] = key
        D[key] = d[d.unit != "SNNP_MISSING"].copy()
    # cumulative exposure to each 2024-25 respondent's interview month (exclusive)
    # cast BEFORE arithmetic: DHS stores year as int16, and year * 100 overflows int16 (bug found in the #73 run)
    d24 = D["ET2024"]; ym = d24.year.astype("int64") * 100 + d24.month.astype("int64")
    assert ym.between(202401, 202512).all(), "interview year-month out of range"
    def cum(u, t):
        if u not in monthly.index.get_level_values(0):
            return 0.0
        s = monthly.loc[u]; return float(s[s.index < t].sum())
    cache = {}
    D["ET2024"]["E_cum"] = [np.log1p(cache.setdefault((u, t), cum(u, t))) for u, t in zip(d24.unit, ym)]
    D["ET2016"]["E_cum"] = 0.0

    def frame(a, b, ages):
        f = pd.concat([D[a], D[b]], ignore_index=True)
        f = f[f.age.between(*ages)].copy()
        f["post"] = (f["round"] == b).astype(float)
        for v in ("E", "E_pc", "log_pop", "E_war", "E_amhara_phase", "E_long", "E_top"):
            f[f"post_{v}"] = f.post * f[v]
        f["post_E_cum"] = f.post * f.E_cum
        for qq in range(1, 5):
            f[f"post_Eq{qq}"] = f.post * (f.E_q == qq)
        for c in base.columns:
            f[f"post_b_{c}"] = f.post * f[f"b_{c}"]
        f["post_female"] = f.post * f.female
        f["region_round"] = f.region + "_" + f["round"]; f["urban_round"] = f.urban.astype(str) + "_" + f["round"]
        f["unit_urban"] = f.unit + "_" + f.urban.astype(str)
        f["age_c"] = f.age.astype(int)
        w = f.work12; a_ = f.attend
        f["s_school_only"] = ((a_ == 1) & (w == 0)).astype(float).where(w.notna() & a_.notna())
        f["s_school_work"] = ((a_ == 1) & (w == 1)).astype(float).where(w.notna() & a_.notna())
        f["s_work_only"] = ((a_ == 0) & (w == 1)).astype(float).where(w.notna() & a_.notna())
        paid_known = (w == 0) | ((w == 1) & f.v741.isin([0, 1, 2, 3]))
        f["q_unpaid"] = ((w == 1) & (f.v741 == 0)).astype(float).where(paid_known)
        f["q_cash"] = ((w == 1) & f.v741.isin([1, 2])).astype(float).where(paid_known)
        occ_known = (w == 0) | ((w == 1) & f.v717.between(1, 96) & (f.v717 != 98))
        f["q_agri"] = ((w == 1) & f.v717.isin([4, 5])).astype(float).where(occ_known)
        # v719 is NOT asked of men in any round (MR label 'na - works for family, others, self'): women only.
        # (Bug found in the #73 run: the men's rows had kept only non-workers, coded 0.)
        fam_known = ((w == 0) | ((w == 1) & f.v719.isin([1, 2, 3]))) & (f.female == 1)
        f["q_family"] = ((w == 1) & (f.v719 == 1)).astype(float).where(fam_known)
        f["nonmover"] = ((f.v104 == 95) | f.v104.between(5, 94)).astype(int)
        return f

    F15 = frame("ET2016", "ET2024", (15, 24)); F20 = frame("ET2016", "ET2024", (20, 24)); F29 = frame("ET2016", "ET2024", (15, 29))

    # R1a children's attendance (roster)
    def rframe(a, b, ages, extra=None):
        f = pd.concat([R[a], R[b]], ignore_index=True)
        f = f[(f.hv102 == 1) & f.hv105.between(*ages) & (f.unit != "SNNP_MISSING")].copy()
        f = f.merge(expo[["E", "E_pc", "log_pop"]], left_on="unit", right_index=True, how="left")
        f["post"] = (f["round"] == b).astype(float); f["post_E"] = f.post * f.E; f["post_E_pc"] = f.post * f.E_pc
        f["region_round"] = f.region + "_" + f["round"]; f["age_c"] = f.hv105.astype(int); f["female"] = (f.hv104 == 2).astype(float)
        f["wp"] = f.wh
        return f
    c = rframe("ET2016", "ET2024", (7, 14)); c["attend_child"] = (c.hv121 == 2).astype(float).where(c.hv121.isin([0, 2]))
    r1 = {"children_7_14_attend": fit(c, "attend_child", ["post_E"], ["unit", "round", "age_c"], ["female", "urban"], boot="post_E")["post_E"],
          "children_7_14_attend_region_x_round": fit(c, "attend_child", ["post_E"], ["unit", "region_round", "age_c"], ["female", "urban"], boot="post_E")["post_E"],
          "children_7_14_attend_per_capita": fit(c, "attend_child", ["post_E_pc"], ["unit", "round", "age_c"], ["female", "urban"], boot="post_E_pc")["post_E_pc"]}
    cp = rframe("ET2011", "ET2016", (7, 14)); cp["attend_child"] = (cp.hv121 == 2).astype(float).where(cp.hv121.isin([0, 2]))
    r1["children_7_14_attend_placebo_2011_2016"] = fit(cp, "attend_child", ["post_E"], ["unit", "round", "age_c"], ["female", "urban"], boot="post_E")["post_E"]
    # R1b conflict in-migration (2024-25 cross-section, unit level)
    m24 = D["ET2024"][D["ET2024"].age.between(15, 49)].copy()
    m24["moved_conflict_4y"] = ((m24.v175 == 10) & m24.v104.between(0, 4)).astype(float).where(m24.v104.notna())
    u = m24.groupby("unit").apply(lambda g: pd.Series({"share": np.average(g.moved_conflict_4y.fillna(0), weights=g.wp), "w": g.wp.sum(), "region": g.region.iloc[0]}))
    u = u.join(expo[["E", "E_pc"]])
    def ufit(df, y, x, region_fe):
        Xd = [np.ones(len(df)), df[x].to_numpy(float)]
        if region_fe:
            Xd += [c_.to_numpy(float) for _, c_ in pd.get_dummies(df.region, drop_first=True, dtype=float).items()]
        Xm = np.column_stack(Xd); W = df.w.to_numpy(float); Y = df[y].to_numpy(float)
        bb = np.linalg.pinv((Xm * W[:, None]).T @ Xm) @ ((Xm * W[:, None]).T @ Y); e = Y - Xm @ bb
        A = np.linalg.pinv((Xm * W[:, None]).T @ Xm); meat = (Xm * (W * e)[:, None]).T @ (Xm * (W * e)[:, None])
        V = A @ meat @ A * len(df) / (len(df) - Xm.shape[1])
        return {"beta": float(bb[1]), "se": float(np.sqrt(V[1, 1])), "n_units": int(len(df)), "mean_share_pct": float(100 * np.average(df[y], weights=W))}
    r1["conflict_migrants_4y_share_on_E"] = ufit(u, "share", "E", False)
    r1["conflict_migrants_4y_share_on_E_regionFE"] = ufit(u, "share", "E", True)
    r1["conflict_migrants_4y_share_on_E_pc"] = ufit(u, "share", "E_pc", False)
    res["R1_first_stage"] = r1
    save(res)

    # R2 leave-one-unit-out and unit-level first differences
    loo = {}
    for lab, f, y in (("NEET_15_24", F15, "neet"), ("work12_15_29", F29, "work12")):
        full = fit(f, y, ["post_E"])["post_E"]["beta"]
        bs = {}
        for un in sorted(f.unit.unique()):
            bs[un] = fit(f[f.unit != un], y, ["post_E"])["post_E"]["beta"]
        s = pd.Series(bs)
        loo[lab] = {"full": full, "min": float(s.min()), "max": float(s.max()), "argmin": s.idxmin(), "argmax": s.idxmax(),
                    "most_influential_5": {k: round(100 * (v - full), 3) for k, v in (s - full).abs().sort_values(ascending=False).head(5).items()}}
    res["R2_leave_one_unit_out_beta"] = loo
    rows = []
    for un in sorted(set(D["ET2016"].unit) & set(D["ET2024"].unit)):
        rr = {"unit": un, "fatalities": float(expo.loc[un, "Fatalities"]), "E": float(expo.loc[un, "E"]), "popshare_pct": float(100 * expo.loc[un, "popshare"]),
              "E_pc": float(expo.loc[un, "E_pc"])}
        for k in ("ET2016", "ET2024"):
            g = D[k][D[k].unit == un]
            for y, ages in (("neet", (15, 24)), ("work12", (15, 29)), ("attend", (15, 24))):
                gg = g[g.age.between(*ages) & g[y].notna()]
                rr[f"{y}_{k}"] = float(100 * np.average(gg[y], weights=gg.wp)) if len(gg) else np.nan
            rr[f"clusters_{k}"] = int(g.cluster.nunique())
        for y in ("neet", "work12", "attend"):
            rr[f"d_{y}"] = rr[f"{y}_ET2024"] - rr[f"{y}_ET2016"]
        rows.append(rr)
    ut = pd.DataFrame(rows)
    ut["Eq"] = pd.qcut(ut.E, 5, labels=False, duplicates="drop")
    wts = ut.popshare_pct
    res["R2_unit_first_differences_by_E_quintile"] = {int(qq): {"units": int(len(g)), "mean_E": round(float(g.E.mean()), 2),
                                                                **{f"d_{y}_pp_popweighted": round(float(np.average(g[f'd_{y}'], weights=g.popshare_pct)), 2) for y in ("neet", "work12", "attend")}}
                                                      for qq, g in ut.groupby("Eq")}
    res["R2_unit_corr_with_E_popweighted"] = {y: float(np.corrcoef(ut.E, ut[f"d_{y}"])[0, 1]) for y in ("neet", "work12", "attend")}
    ut.round(3).to_csv(OUT / "dhs_zone_conflict_unit_table_2026_11_23.csv", index=False)
    save(res)

    # R3 four states
    r3 = {}
    for lab, f in (("15_24", F15), ("20_24", F20)):
        for y in ("s_school_only", "s_school_work", "s_work_only", "neet", "attend", "work12"):
            r3[f"{y}_{lab}"] = fit(f, y, ["post_E"], boot="post_E" if lab == "15_24" else None)["post_E"]
            r3[f"{y}_{lab}_region_x_round"] = fit(f, y, ["post_E"], FE_RR, boot="post_E" if lab == "15_24" else None)["post_E"]
        for sx, nm in ((1, "women"), (0, "men")):
            for y in ("attend", "work12", "neet"):
                r3[f"{y}_{lab}_{nm}_region_x_round"] = fit(f[f.female == sx], y, ["post_E"], FE_RR, ["urban"])["post_E"]
    res["R3_states"] = r3
    save(res)
    # R4 job quality
    r4 = {}
    for y in ("q_unpaid", "q_cash", "q_agri", "q_family"):
        r4[y] = fit(F29, y, ["post_E"], boot="post_E")["post_E"]
        r4[f"{y}_region_x_round"] = fit(F29, y, ["post_E"], FE_RR, boot="post_E")["post_E"]
    res["R4_job_quality_15_29"] = r4
    save(res)
    # R5 who is observed
    r5 = {}
    mm = rframe("ET2016", "ET2024", (15, 29)); mm["male"] = (mm.hv104 == 1).astype(float)
    r5["male_share_usual_residents_15_29"] = fit(mm, "male", ["post_E"], ["unit", "round", "age_c"], ["urban"], boot="post_E")["post_E"]
    r5["male_share_usual_residents_15_29_region_x_round"] = fit(mm, "male", ["post_E"], ["unit", "region_round", "age_c"], ["urban"], boot="post_E")["post_E"]
    for lab, f, y in (("NEET_15_24", F15, "neet"), ("work12_15_29", F29, "work12")):
        r5[f"nonmovers_{lab}"] = fit(f[f.nonmover == 1], y, ["post_E"], boot="post_E")["post_E"]
        r5[f"nonmovers_{lab}_region_x_round"] = fit(f[f.nonmover == 1], y, ["post_E"], FE_RR)["post_E"]
        r5[f"nonmover_share_{lab}"] = fit(f.assign(nm=f.nonmover.astype(float)), "nm", ["post_E"])["post_E"]
    for sexlab, elig, rec in (("men", "hv118", "MR"), ("women", "hv117", "IR")):
        parts = []
        for k in ("ET2016", "ET2024"):
            r = R[k][(R[k][elig] == 1) & (R[k].unit != "SNNP_MISSING")].copy()
            iv = D[k][D[k].female == (1 if sexlab == "women" else 0)][["cluster", "hh", "line"]].drop_duplicates()
            iv["interviewed"] = 1.0
            r = r.merge(iv, on=["cluster", "hh", "line"], how="left"); r["interviewed"] = r.interviewed.fillna(0.0)
            parts.append(r)
        f = pd.concat(parts, ignore_index=True).merge(expo[["E"]], left_on="unit", right_index=True)
        f["post"] = (f["round"] == "ET2024").astype(float); f["post_E"] = f.post * f.E; f["wp"] = f.wh
        f["region_round"] = f.region + "_" + f["round"]
        r5[f"interview_completion_{sexlab}"] = fit(f, "interviewed", ["post_E"], ["unit", "round"], ["urban"])["post_E"]
        r5[f"interview_completion_{sexlab}_levels_pct"] = {k: float(100 * np.average(g.interviewed, weights=g.wp)) for k, g in f.groupby("round")}
    res["R5_selection"] = r5
    save(res)
    # R6 rival shocks / composition
    r6 = {}
    bterms = [f"post_b_{c_}" for c_ in base.columns]
    for lab, f, y in (("NEET_15_24", F15, "neet"), ("work12_15_29", F29, "work12"), ("attend_15_24", F15, "attend")):
        r6[f"{lab}_post_x_baseline"] = fit(f, y, ["post_E"], FE, CTRL + bterms, boot="post_E")["post_E"]
        r6[f"{lab}_post_x_baseline_region_x_round"] = fit(f, y, ["post_E"], FE_RR, CTRL + bterms)["post_E"]
        r6[f"{lab}_urban_round_unit_urban_FE"] = fit(f, y, ["post_E"], ["unit_urban", "round", "urban_round", "age_c", "band"], ["female", "post_female"])["post_E"]
        r6[f"{lab}_excl_drought_belt"] = fit(f[(f.region != "ET05") & (f.unit != "BORENA_GUJI_POOL")], y, ["post_E"])["post_E"]
        r6[f"{lab}_excl_addis"] = fit(f[f.region != "ET14"], y, ["post_E"])["post_E"]
    res["R6_rivals"] = r6
    save(res)
    # R7 exposure measurement
    r7 = {}
    for lab, f, y in (("NEET_15_24", F15, "neet"), ("work12_15_29", F29, "work12"), ("attend_15_24", F15, "attend")):
        r7[f"{lab}_per_capita"] = fit(f, y, ["post_E_pc"], boot="post_E_pc")["post_E_pc"]
        r7[f"{lab}_per_capita_region_x_round"] = fit(f, y, ["post_E_pc"], FE_RR, boot="post_E_pc")["post_E_pc"]
        r7[f"{lab}_E_with_post_logpop"] = fit(f, y, ["post_E", "post_log_pop"])
        for w_ in ("E_war", "E_amhara_phase", "E_long", "E_cum"):
            r7[f"{lab}_{w_}"] = fit(f, y, [f"post_{w_}"])[f"post_{w_}"]
        r7[f"{lab}_quintiles_vs_bottom"] = fit(f, y, [f"post_Eq{qq}" for qq in range(1, 5)])
    res["R7_exposure"] = r7
    save(res)
    # R8 inference: cluster by region, Webb weights
    r8 = {}
    for lab, f, y in (("NEET_15_24", F15, "neet"), ("work12_15_29", F29, "work12"), ("attend_15_24", F15, "attend")):
        r8[lab] = fit(f, y, ["post_E"], boot="post_E", cluster="region", dist="webb")["post_E"]
    r8["children_7_14_attend"] = fit(c, "attend_child", ["post_E"], ["unit", "round", "age_c"], ["female", "urban"], boot="post_E", cluster="region", dist="webb")["post_E"]
    res["R8_region_clustered_webb"] = r8
    save(res)
    # R9 reconciliation with YL B5: NEET 20-24 changes with survey-design SEs
    r9 = {}
    amh_top = set(expo.index[(expo.E_top == 1)]) & set(D["ET2024"].loc[D["ET2024"].region == "ET03", "unit"])
    for k in ("ET2016", "ET2024"):
        D[k]["grp"] = np.where(D[k].unit == "TIGRAY_POOL", "tigray", np.where(D[k].unit.isin(amh_top), "amhara_top", "rest"))
    for sx, nm in ((1, "women"), (0, "men")):
        ch = {}
        for k in ("ET2016", "ET2024"):
            d = D[k]
            masks = [((d.female == sx) & d.age.between(20, 24) & (d.grp == gname)).to_numpy() for gname in ("tigray", "amhara_top", "rest")]
            est, cov = m224.svy(d, "neet", masks)
            ch[k] = (est, cov)
        for i, gname in enumerate(("tigray", "amhara_top", "rest")):
            e = ch["ET2024"][0][i] - ch["ET2016"][0][i]; v = ch["ET2024"][1][i, i] + ch["ET2016"][1][i, i]
            r9[f"{nm}_{gname}"] = {"levels_pct": [100 * ch["ET2016"][0][i], 100 * ch["ET2024"][0][i]], **m224.test(e, np.sqrt(v))}
        for i, gname in ((0, "tigray"), (1, "amhara_top")):
            e = (ch["ET2024"][0][i] - ch["ET2016"][0][i]) - (ch["ET2024"][0][2] - ch["ET2016"][0][2])
            v = sum(ch[k][1][i, i] + ch[k][1][2, 2] - 2 * ch[k][1][i, 2] for k in ("ET2016", "ET2024"))
            r9[f"{nm}_{gname}_minus_rest"] = m224.test(e, np.sqrt(v))
    r9["amhara_top_units"] = sorted(amh_top)
    res["R9_YL_reconciliation_NEET_20_24"] = r9
    # R9b (added after R9 was first seen, before this run): decomposition (work12, attend) by sex, and both sexes pooled
    # (pooled weights wp), group change minus rest, 20-24; survey-design SEs as in script 224.
    r9b = {}
    for y in ("neet", "work12", "attend"):
        for sx, nm, wcol in ((1, "women", "w"), (0, "men", "w"), (None, "both", "wp")):
            ch = {}
            for k in ("ET2016", "ET2024"):
                d = D[k]; base_m = d.age.between(20, 24) & (True if sx is None else (d.female == sx))
                masks = [(base_m & (d.grp == gname)).to_numpy() for gname in ("tigray", "amhara_top", "rest")]
                ch[k] = m224.svy(d, y, masks, wcol=wcol)
            for i, gname in ((0, "tigray"), (1, "amhara_top")):
                e = (ch["ET2024"][0][i] - ch["ET2016"][0][i]) - (ch["ET2024"][0][2] - ch["ET2016"][0][2])
                v = sum(ch[k][1][i, i] + ch[k][1][2, 2] - 2 * ch[k][1][i, 2] for k in ("ET2016", "ET2024"))
                r9b[f"{y}_{nm}_{gname}_minus_rest"] = {"levels_group_pct": [100 * ch["ET2016"][0][i], 100 * ch["ET2024"][0][i]],
                                                       "levels_rest_pct": [100 * ch["ET2016"][0][2], 100 * ch["ET2024"][0][2]], **m224.test(e, np.sqrt(v))}
    res["R9b_decomposition_20_24"] = r9b
    save(res)
    (OUT / "dhs_conflict_revision_diagnostics_2026_11_23.json").write_text(json.dumps(res, indent=1, default=float))

    def fmt(r):
        if not isinstance(r, dict) or "beta" not in r:
            return json.dumps(r, default=float)
        s = f"beta {100 * r['beta']:+.2f} (se {100 * r['se']:.2f})"
        if "p_cr1" in r: s += f" p_CR1 {r['p_cr1']:.3f}"
        if "p_wcr" in r: s += f" p_WCR({r.get('wcr_dist', 'rad')[:3]}) {r['p_wcr']:.3f}"
        if "G" in r: s += f" G {r['G']} n {r['n']}"
        if "n_units" in r: s += f" units {r['n_units']} mean {r['mean_share_pct']:.2f}%"
        return s
    for blk, v in res.items():
        if isinstance(v, dict):
            for k, r in v.items():
                if isinstance(r, dict) and "beta" not in r and all(isinstance(x, dict) and "beta" in x for x in r.values()):
                    print(blk, k, {t: fmt(x) for t, x in r.items()})
                else:
                    print(blk, k, fmt(r))
        else:
            print(blk, v)


if __name__ == "__main__":
    main()
