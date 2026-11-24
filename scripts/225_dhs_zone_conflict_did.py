"""Zone-level conflict exposure and youth outcomes: DHS 2011 / 2016 / 2024-25 x ACLED (ANALYSIS_LOG #72).
PRE-SPECIFIED BEFORE ANY OUTCOME WAS LINKED TO EXPOSURE (23 Nov 2026). Structure checks done first, no outcomes:
cluster-to-zone assignment (569 / 622 / 796 clusters placed), ACLED-OCHA code and name match (79 codes, all the same zone).

Question. Did youth outcomes deteriorate more between 2016 and 2024-25 where local conflict was more intense (a local
demand-shock channel), or was the deterioration national (B57)? Does schooling protect less in conflict-hit zones?

Geography. DHS cluster coordinates (displaced; in 2024-25 the displacement stays within the zone, so assignment is exact;
in 2011/2016 it may cross a zone border) placed in OCHA COD-AB zones (2025 map) by point-in-polygon. Exposure units,
fixed before outcomes were linked:
  - exact code matches (79 zones; names checked);
  - TIGRAY_POOL: all Tigray zones + the three Contested areas (the contested areas straddle ACLED's Western, North
    Western and Southern Tigray codes, and ACLED under-records Tigray during the 2020-22 blackout, so within-Tigray
    contrasts are not trusted);
  - GOJAM_POOL: East Gojam, West Gojam, North Gojam, Bahir Dar town (the last two are new and not in ACLED);
  - BORENA_GUJI_POOL: Borena, Guji, East Borena (East Borena is new and not in ACLED);
  - ET1600: the five Sidama zones (ACLED has one Sidama code);
  - EXCLUDED: Central Ethiopia and South Ethiopia regions (the former SNNP). ACLED's file shows zero events in
    the former SNNP in every year from 1997 to 2026, so the exposure is missing, not zero. Sensitivity: include
    them with exposure 0 (what a naive linkage would do). Afar Zone 6 (new, parent unknown) is dropped.
Exposure. E = log(1 + ACLED political-violence fatalities in the unit, Nov 2020 - Jun 2024), i.e. the northern war,
  the Oromia insurgency and the Amhara conflict, ending before 2024-25 fieldwork. Secondary: log(1 + events);
  log(1 + fatalities per 1,000 km2) (pooled units are larger, so raw counts rise with size); terciles of E.
Outcomes (individuals; DHS women and men, coding as in script 224): NEET at 15-24; worked in the last 12 months at 15-29.
Model. y = unit FE + round FE + age FE + education-band FE + female + female x Post + urban + beta (Post x E) + error,
  pooled weights (wp, script 224), rounds 2016 and 2024-25 (Post = 2024-25). SEs clustered by exposure unit (CR1,
  t with G-1 df); wild cluster bootstrap with the null imposed (Rademacher, B = 999) for beta.
Primary (Holm over two, on the bootstrap p): beta for NEET 15-24; beta for work12 15-29 (both sexes pooled).
Secondary: beta by sex; heterogeneity Post x E x (12+ years) with Post x (12+) included ('does schooling protect less
  where conflict hit?'); events measure; area-density measure; terciles (top and bottom vs middle).
Placebo (pre-trend): the same model on 2011 and 2016 (Post = 2016) with the same later exposure; beta should be about 0.
Robustness: region x round FE (within-region variation only); excluding Tigray (TIGRAY_POOL); excluding 2016 clusters
  within 5 km of a zone border (possible misassignment); former SNNP included with exposure 0 (sensitivity, see above).
Readings (stated in advance): beta(NEET) > 0 and beta(work) < 0 with a null placebo: youth outcomes deteriorated more
  where conflict was more intense (local channel). Both about 0: the deterioration was national (consistent with B57),
  and the conflict channel is not visible at zone level. A non-null placebo: exposure picks up pre-existing trends, so
  no causal reading. A null here cannot rule out conflict effects that spill over zones (prices, roads, national
  demand), which this design differences out.
Caveats stated in advance: exposure is not population-normalised (no zone population in hand); zones have few clusters;
  conflict is not random (placebo and region x round FE address part of this); ACLED undercounts in blackout areas.
Licensed microdata: aggregates only. ACLED attribution: Armed Conflict Location & Event Data Project (ACLED); www.acleddata.com.
"""
import importlib.util
import json
import re
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import shapefile
from scipy import stats
from shapely.geometry import Point, shape
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
ACLED = ROOT / "data_raw/open_source/acled/ethiopia_hrp_political_violence_events_and_fatalities_by_month-year_as-of-18nov2026.xlsx"
spec = importlib.util.spec_from_file_location("m224", ROOT / "scripts/224_dhs_national_validation.py")
m224 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m224)
GE = {"ET2011": "ET_2011_DHS", "ET2016": "ET_2016_DHS", "ET2024": "ET_2024-25_DHS"}
POOLS = {"GOJAM_POOL": {"ET0306", "ET0307", "ET0313", "ET0314"}, "BORENA_GUJI_POOL": {"ET0412", "ET0414", "ET0422"}}
MISSING_EXPOSURE_ADM1 = {"ET07", "ET08"}  # former SNNP: zero ACLED events in every year (data gap)
DROPPED = {"ET0206"}  # Afar Zone 6: new, no ACLED parent
WINDOW = (202011, 202406)
SEED = 20261123
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], 1)}


def unit_of(pcode):
    """Exposure unit for a zone code (OCHA or ACLED). None = excluded."""
    if not isinstance(pcode, str) or pcode in DROPPED:
        return None
    if pcode[:4] in ("ET01", "ET99"):
        return "TIGRAY_POOL"
    if pcode[:4] == "ET16":
        return "ET1600"
    for name, members in POOLS.items():
        if pcode in members:
            return name
    if pcode[:4] in MISSING_EXPOSURE_ADM1:
        return "SNNP_MISSING"
    return pcode


def load_zones():
    sf = shapefile.Reader(str(ROOT / "data_raw/open_source/ocha_cod_ab/eth_admin2"))
    f = [x[0] for x in sf.fields[1:]]
    z = pd.DataFrame([dict(zip(f, r)) for r in sf.records()])
    g = [shape(s.__geo_interface__) for s in sf.shapes()]
    # area in km2 (equirectangular at the polygon's centroid latitude; adequate for a density secondary)
    z["area_km2"] = [gg.area * 111.32 ** 2 * np.cos(np.radians(gg.centroid.y)) for gg in g]
    z["unit"] = z.adm2_pcode.map(unit_of)
    return z, g


def load_exposure(z):
    ac = pd.read_excel(ACLED, sheet_name="Data")
    ac["ym"] = ac.Year * 100 + ac.Month.map(MONTHS)
    assert ac.ym.notna().all()
    w = ac[ac.ym.between(*WINDOW)].copy()
    w["unit"] = w["Admin2 Pcode"].map(unit_of)
    unmatched = w[~w.unit.isin(set(z.unit.dropna()))]
    tot = w[w.unit.notna()].groupby("unit")[["Events", "Fatalities"]].sum()
    area = z[z.unit.notna()].groupby("unit").area_km2.sum()
    e = pd.DataFrame({"area_km2": area}).join(tot).fillna({"Events": 0.0, "Fatalities": 0.0})
    e.loc["SNNP_MISSING", ["Events", "Fatalities"]] = 0.0
    e["E"] = np.log1p(e.Fatalities); e["E_ev"] = np.log1p(e.Events)
    e["E_area"] = np.log1p(1000 * e.Fatalities / e.area_km2)
    ok = e.index != "SNNP_MISSING"
    q = e.loc[ok, "E"].quantile([1 / 3, 2 / 3]).to_numpy()
    e["E_top"] = (e.E > q[1]).astype(float); e["E_bottom"] = (e.E <= q[0]).astype(float)
    info = {"window": WINDOW, "fatalities_in_window_all": float(w.Fatalities.sum()),
            "fatalities_unmatched_or_excluded": float(w.loc[w.unit.isna() | (w.unit == "SNNP_MISSING"), "Fatalities"].sum()),
            "acled_codes_without_ocha_unit": sorted(set(unmatched["Admin2 Pcode"].astype(str))),
            "units_with_exposure": int(ok.sum()), "units_zero_fatalities": int((e.loc[ok, "Fatalities"] == 0).sum()),
            "E_quantiles_0_25_50_75_100": [round(float(x), 3) for x in e.loc[ok, "E"].quantile([0, .25, .5, .75, 1])],
            "top5_fatalities": {k: float(v) for k, v in e.loc[ok, "Fatalities"].sort_values(ascending=False).head(5).items()}}
    return e, info


def cluster_units(z, geoms):
    tree = STRtree(geoms); out = {}; info = {}
    for key, folder in GE.items():
        shp = [p for p in (ROOT / "data_raw/restricted/dhs/extracted" / folder).rglob("*.shp") if re.search(r"GE..FL\.shp$", p.name, re.I)][0]
        g = shapefile.Reader(str(shp.with_suffix("")))
        gf = [x[0] for x in g.fields[1:]]
        gd = pd.DataFrame([dict(zip(gf, r)) for r in g.records()])
        rows = []
        for clu, lat, lon in zip(gd.DHSCLUST, gd.LATNUM, gd.LONGNUM):
            if lat == 0 and lon == 0:
                continue
            p = Point(lon, lat)
            hit = [i for i in tree.query(p) if geoms[i].contains(p)]
            if not hit:
                continue
            i = hit[0]; gm = geoms[i]
            # full boundary (outer rings AND holes such as town enclaves); fixed in the #73 revision (was exterior only)
            km = gm.boundary.distance(p) * 111.0
            rows.append({"cluster": int(clu), "pcode": z.adm2_pcode.iloc[i], "adm1": z.adm1_pcode.iloc[i], "km_border": km})
        cz = pd.DataFrame(rows)
        cz["unit"] = cz.pcode.map(unit_of)
        cz["region"] = cz.adm1.replace({"ET99": "ET01"})
        info[key] = {"clusters_in_file": int(len(gd)), "placed": int(len(cz)), "dropped_zone6": int(cz.unit.isna().sum()),
                     "snnp_missing_exposure": int((cz.unit == "SNNP_MISSING").sum()),
                     "in_analysis": int(cz.unit.notna().sum() - (cz.unit == "SNNP_MISSING").sum())}
        out[key] = cz[cz.unit.notna()]
    return out, info


class Reg:
    """WLS with unit-clustered CR1 SEs and a wild cluster (Rademacher, null imposed) bootstrap for one coefficient."""

    def __init__(self, df, y, terms, fe, controls, wcol="wp"):
        d = df.dropna(subset=[y, wcol] + terms + controls + fe).copy()
        dummies = [pd.get_dummies(d[c].astype(str), prefix=c, drop_first=True, dtype=float) for c in fe]
        X = pd.concat([pd.Series(1.0, index=d.index, name="const")] + dummies + [d[terms + controls].astype(float)], axis=1)
        X = X[[c for c in X.columns if c == "const" or X[c].std() > 0]]
        self.cols = list(X.columns); self.terms = terms
        self.X = X.to_numpy(float); self.W = d[wcol].to_numpy(float); self.Y = d[y].to_numpy(float)
        self.g = pd.factorize(d.unit)[0]; self.G = int(self.g.max() + 1); self.n, self.k = self.X.shape
        self.XW = self.X * self.W[:, None]
        self.XtWX_inv = np.linalg.pinv(self.XW.T @ self.X)
        self.c = self.G / (self.G - 1) * (self.n - 1) / (self.n - self.k)
        self._h = {}

    def _beta(self, Y):
        return self.XtWX_inv @ (self.XW.T @ Y)

    def _se(self, j, e):
        if j not in self._h:
            self._h[j] = (self.X @ self.XtWX_inv[j]) * self.W
        s = np.bincount(self.g, weights=self._h[j] * e, minlength=self.G)
        return float(np.sqrt(self.c * (s ** 2).sum()))

    def fit(self, boot=None, B=999):
        b = self._beta(self.Y); e = self.Y - self.X @ b
        out = {}
        for t in self.terms:
            j = self.cols.index(t); se = self._se(j, e)
            out[t] = {"beta": float(b[j]), "se": se, "p_cr1": float(2 * stats.t.sf(abs(b[j] / se), self.G - 1)), "G": self.G, "n": int(self.n)}
        if boot:
            j = self.cols.index(boot); keep = [i for i in range(self.k) if i != j]
            Xr = self.X[:, keep]; XrW = self.XW[:, keep]
            br = np.linalg.pinv(XrW.T @ Xr) @ (XrW.T @ self.Y)
            fit_r = Xr @ br; er = self.Y - fit_r
            t_obs = out[boot]["beta"] / out[boot]["se"]
            rng = np.random.default_rng(SEED); ts = np.empty(B)
            for r in range(B):
                Ys = fit_r + rng.choice([-1.0, 1.0], size=self.G)[self.g] * er
                bs = self._beta(Ys)
                ts[r] = bs[j] / self._se(j, Ys - self.X @ bs)
            out[boot]["p_wcr"] = float(np.mean(np.abs(ts) >= abs(t_obs)))
        return out


def holm(pv):
    ks = sorted(pv, key=pv.get); adj = {}; run = 0.0
    for i, k in enumerate(ks):
        run = max(run, min(1.0, (len(ks) - i) * pv[k])); adj[k] = run
    return adj


def posthoc(F, frame, FE, CTRL):
    """POST-HOC (added 23 Nov 2026 AFTER the pre-specified results were seen; label as post-hoc wherever reported).
    Trigger: the primary betas were null, but work12 rose MORE in conflict zones under region x round FE (+3.0, p 0.03)
    and excluding Tigray (+1.95, p 0.02), the opposite sign to a demand shock. Two rival readings, tested here:
      PH1 interview timing: in 2024-25, 12-month work is much higher for Oct-Mar interviews than Jul-Sep (#71); if
          conflict zones were interviewed later, the positive beta is an artefact. Check: E vs interview month in
          2024-25; add interview month x round FE (calendar differences across rounds are absorbed by the interaction).
      PH2 school disruption: conflict closed schools (Amhara 2023-24), moving youth from school to work with NEET
          unchanged. Check: beta for school attendance at 15-24 (expect < 0) and for work12 at 15-24.
    Wild cluster bootstrap p-values for every post-hoc beta; no multiplicity claim is made."""
    out = {}
    f24 = F["work12_15_29"][F["work12_15_29"]["round"] == "ET2024"].copy()
    f24["late"] = (~f24.month.isin([7, 8, 9])).astype(float)
    f24["terc"] = np.where(f24.E_top == 1, "top", np.where(f24.E_bottom == 1, "bottom", "middle"))
    out["PH1_share_interviewed_Oct_Mar_2024_by_tercile"] = {t: round(float(np.average(g.late, weights=g.wp)), 3) for t, g in f24.groupby("terc")}
    out["PH1_mean_E_by_interview_month_2024"] = {f"{int(y)}-{int(mo):02d}": round(float(np.average(g.E, weights=g.wp)), 2)
                                                 for (y, mo), g in f24.groupby(["year", "month"])}
    out["PH1_work12_by_month_x_tercile_2024_pct"] = {f"{t}": {"Jul-Sep": round(100 * float(np.average(g[g.late == 0].work12.dropna(), weights=g[(g.late == 0) & g.work12.notna()].wp)), 1) if (g.late == 0).any() else None,
                                                             "Oct-Mar": round(100 * float(np.average(g[g.late == 1].work12.dropna(), weights=g[(g.late == 1) & g.work12.notna()].wp)), 1) if (g.late == 1).any() else None}
                                                    for t, g in f24.groupby("terc")}
    for k in F:
        F[k]["month_round"] = F[k]["round"] + "_" + F[k].month.astype(int).astype(str)
    y = {"NEET_15_24": "neet", "work12_15_29": "work12"}
    specs = {"month_x_round_FE": ["unit", "round", "age_c", "band", "month_round"],
             "month_x_round_and_region_x_round_FE": ["unit", "region_round", "age_c", "band", "month_round"]}
    for k, yy in y.items():
        for s, fe in specs.items():
            out[f"PH1_{k}_{s}"] = Reg(F[k], yy, ["post_E"], fe, CTRL).fit(boot="post_E")["post_E"]
        out[f"PH1_{k}_region_x_round_FE_wcr"] = Reg(F[k], yy, ["post_E"], ["unit", "region_round", "age_c", "band"], CTRL).fit(boot="post_E")["post_E"]
        out[f"PH1_{k}_excl_tigray_wcr"] = Reg(F[k][F[k].unit != "TIGRAY_POOL"], yy, ["post_E"], FE, CTRL).fit(boot="post_E")["post_E"]
    fa = frame("ET2016", "ET2024", (15, 24))
    fa["month_round"] = fa["round"] + "_" + fa.month.astype(int).astype(str)
    for lab, fe in (("baseline_FE", FE), ("region_x_round_FE", ["unit", "region_round", "age_c", "band"]),
                    ("month_x_round_and_region_x_round_FE", ["unit", "region_round", "age_c", "band", "month_round"])):
        out[f"PH2_attend_15_24_{lab}"] = Reg(fa, "attend", ["post_E"], fe, CTRL).fit(boot="post_E")["post_E"]
        out[f"PH2_work12_15_24_{lab}"] = Reg(fa, "work12", ["post_E"], fe, CTRL).fit(boot="post_E")["post_E"]
    # PH3 (descriptive): did sample coverage change with exposure? Insecure areas may have gone unsurveyed in 2024-25,
    # leaving a selected (accessible) sample in high-exposure zones. Clusters, urban share and 12+ share by tercile x round.
    fw = F["work12_15_29"].copy()
    fw["terc"] = np.where(fw.E_top == 1, "top", np.where(fw.E_bottom == 1, "bottom", "middle"))
    out["PH3_coverage_by_tercile"] = {t: {r: {"clusters": int(g.cluster.nunique()), "units": int(g.unit.nunique()),
                                              "urban_share": round(float(np.average(g.urban, weights=g.wp)), 3),
                                              "share_12plus": round(float(np.average(g.hi_ed.fillna(0), weights=g.wp)), 3)}
                                          for r, g in gt.groupby("round")} for t, gt in fw.groupby("terc")}
    return out


def main():
    warnings.filterwarnings("ignore")
    z, geoms = load_zones()
    expo, einfo = load_exposure(z)
    cz, cinfo = cluster_units(z, geoms)
    res = {"prespecified_in_docstring": True, "exposure": einfo, "clusters": cinfo}
    D = {}
    for key in GE:
        d, _ = m224.load(key)
        d = d.drop(columns=["region"]).merge(cz[key][["cluster", "unit", "region", "km_border"]], on="cluster", how="inner")
        d = d.merge(expo[["E", "E_ev", "E_area", "E_top", "E_bottom"]], left_on="unit", right_index=True, how="left")
        d["round"] = key
        D[key] = d
    res["individuals_linked"] = {k: int(len(v)) for k, v in D.items()}

    def frame(a, b, ages, snnp=False):
        f = pd.concat([D[a], D[b]], ignore_index=True)
        f = f[f.age.between(*ages)].copy()
        if not snnp:
            f = f[f.unit != "SNNP_MISSING"]
        f["post"] = (f["round"] == b).astype(float)
        for v in ("E", "E_ev", "E_area", "E_top", "E_bottom"):
            f[f"post_{v}"] = f.post * f[v]
        f["hi_ed"] = (f.educ_years >= 12).astype(float).where(f.educ_years.notna())
        f["post_E_hied"] = f.post_E * f.hi_ed; f["post_hied"] = f.post * f.hi_ed
        f["post_female"] = f.post * f.female
        f["region_round"] = f.region + "_" + f["round"]
        f["age_c"] = f.age.astype(int)
        return f

    FE = ["unit", "round", "age_c", "band"]; CTRL = ["female", "post_female", "urban"]
    Y = {"NEET_15_24": ("neet", (15, 24)), "work12_15_29": ("work12", (15, 29))}
    F = {k: frame("ET2016", "ET2024", a) for k, (_, a) in Y.items()}
    P = {k: frame("ET2011", "ET2016", a) for k, (_, a) in Y.items()}
    res["primary"] = {k: Reg(F[k], y, ["post_E"], FE, CTRL).fit(boot="post_E")["post_E"] for k, (y, _) in Y.items()}
    res["primary_holm_on_wcr"] = holm({k: v["p_wcr"] for k, v in res["primary"].items()})
    res["placebo_2011_2016"] = {k: Reg(P[k], y, ["post_E"], FE, CTRL).fit(boot="post_E")["post_E"] for k, (y, _) in Y.items()}
    sec = {}
    for k, (y, _) in Y.items():
        for lab, s in (("women", 1), ("men", 0)):
            sec[f"{k}_{lab}"] = Reg(F[k][F[k].female == s], y, ["post_E"], FE, ["urban"]).fit()["post_E"]
        sec[f"{k}_x_12plus"] = Reg(F[k], y, ["post_E", "post_E_hied"], FE, CTRL + ["post_hied"]).fit()
        sec[f"{k}_events"] = Reg(F[k], y, ["post_E_ev"], FE, CTRL).fit()["post_E_ev"]
        sec[f"{k}_area_density"] = Reg(F[k], y, ["post_E_area"], FE, CTRL).fit()["post_E_area"]
        sec[f"{k}_terciles"] = Reg(F[k], y, ["post_E_top", "post_E_bottom"], FE, CTRL).fit()
    res["secondary"] = sec
    rob = {}
    for k, (y, a) in Y.items():
        f = F[k]
        rob[f"{k}_region_x_round_FE"] = Reg(f, y, ["post_E"], ["unit", "region_round", "age_c", "band"], CTRL).fit()["post_E"]
        rob[f"{k}_excl_tigray"] = Reg(f[f.unit != "TIGRAY_POOL"], y, ["post_E"], FE, CTRL).fit()["post_E"]
        rob[f"{k}_excl_2016_border5km"] = Reg(f[~((f["round"] == "ET2016") & (f.km_border < 5))], y, ["post_E"], FE, CTRL).fit()["post_E"]
        rob[f"{k}_snnp_as_zero"] = Reg(frame("ET2016", "ET2024", a, snnp=True), y, ["post_E"], FE, CTRL).fit()["post_E"]
    res["robustness"] = rob
    res["posthoc"] = posthoc(F, frame, FE, CTRL)
    # descriptive: weighted outcome by exposure tercile and round (unadjusted), for the reader
    desc = {}
    for k, (y, _) in Y.items():
        f = F[k].dropna(subset=[y]).copy()
        f["terc"] = np.where(f.E_top == 1, "top", np.where(f.E_bottom == 1, "bottom", "middle"))
        m = f.groupby(["terc", "round"]).apply(lambda g: 100 * np.average(g[y], weights=g.wp)).unstack()
        desc[k] = {t: {"2016": round(float(m.loc[t, "ET2016"]), 2), "2024": round(float(m.loc[t, "ET2024"]), 2)} for t in m.index}
    res["descriptive_by_tercile_pct"] = desc
    (OUT / "dhs_zone_conflict_did_2026_11_23.json").write_text(json.dumps(res, indent=1, default=float))

    def fmt(r):
        s = f"beta {100 * r['beta']:+.2f}pp per log-unit (se {100 * r['se']:.2f}) p_CR1 {r['p_cr1']:.3f}"
        return s + (f" p_WCR {r['p_wcr']:.3f}" if "p_wcr" in r else "") + f" | G {r['G']} n {r['n']}"
    print("exposure:", json.dumps(einfo)); print("clusters:", json.dumps(cinfo)); print("linked:", res["individuals_linked"])
    for blk in ("primary", "placebo_2011_2016", "secondary", "robustness", "posthoc"):
        for k, v in res[blk].items():
            if isinstance(v, dict) and "beta" in v:
                print(blk.upper(), k, fmt(v))
            elif isinstance(v, dict) and all(isinstance(r, dict) and "beta" in r for r in v.values()):
                print(blk.upper(), k, {t: fmt(r) for t, r in v.items()})
            else:
                print(blk.upper(), k, json.dumps(v))
    print("Holm on WCR:", res["primary_holm_on_wcr"]); print("descriptive:", json.dumps(desc))


if __name__ == "__main__":
    main()
