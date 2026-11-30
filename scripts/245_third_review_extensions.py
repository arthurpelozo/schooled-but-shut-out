"""Third pre-submission review, part 2: job-loss validation, prices, national reweighting, broader capability, crowding,
the top schooling band, and table documentation (ANALYSIS_LOG #92; written 30 Nov 2026 BEFORE any estimate below was
computed). All post hoc. Ethiopia unless stated; site jackknife, t(G-1), for Young Lives; survey-design standard errors for
DHS (script 224 svy); zone regressions as script 225 (unit-clustered, wild cluster bootstrap for the coefficient of interest).

J. Job loss among older-cohort men working at 22 (review: suggested analysis 1). (a) The last-week measure: men working in
   the week before the interview at 22 who were not working in the week before the interview at 29 (separate items from
   the 12-month ones). (b) Urban and rural sites (urban at 15). (c) Non-farm work only, which the reworded farm item cannot
   touch: men with any non-farm 12-month work at 22 who had none at 29, in Ethiopia, India and Peru. (d) Whether the
   Round 7 farm wording is common to the three countries (variable labels, script 240 M1). Reading: job loss that stays
   high on the last-week and non-farm measures and in urban sites does not hinge on the farm item.
P. Prices (review: suggested analysis 2). (a) Employees' log pay gap (raw and with preparation held fixed) under other
   price indices for 2016 -> 2023: the GDP deflator, implicit value-added deflators (agriculture; industry; services;
   industry and services together, a non-farm product price) and the FAOSTAT food and general consumer price indices.
   (b) Reservation wages: site-bootstrap intervals (1,999 draws) for the medians and the mean log gap. (c) The older
   cohort's real pay from 22 (2016) to 29 (2023) in Ethiopia, India and Peru, employees' highest-paying cash activity at 22
   and paid employees at 29, deflated by each country's consumer price index; Ethiopia minus each comparison country.
   Reading: if the fall survives a product-price deflator, the demand reading for employees does not rest on the consumer
   price index; if Ethiopia's 22 -> 29 growth is below India's and Peru's for a cohort of fixed composition, the pay fall
   is not only a cohort difference.
N. National period effect reweighted to the Young Lives older cohort (review: suggested analysis 3). DHS men reweighted, in
   every cell of the synthetic-cohort calculation of script 238, to the older cohort's men's joint distribution at 22 of
   region (the five Young Lives regions), urban residence and schooling band; then the same within the poorest two-fifths.
   The sample's national wealth position cannot be measured directly. Reading: if the reweighted national period effect
   approaches the Young Lives bounds, the composition of the sites explains the gap in size; if it stays near 1.2, it does not.
K. Broader capability at 15 (review: suggested analysis 4). Agency (two items: effort improves my situation; I plan my
   future studies and work) and pride (four items: clothes, shoes, work, never embarrassed by lacking school things), both
   asked at 15 in both cohorts on a five-point scale; each index is the mean of valid items, ranked within cohort. (a) The
   maths contrast within the more schooled half holding the agency and pride halves fixed (residual on all three
   indicators with site fixed effects, by cohort). (b) The agency and pride contrasts built like the maths contrast.
   (c) Incumbents: older-cohort job loss 22 -> 29 among those working at 22, by maths rank at 15 (slope), Ethiopia
   against India and Peru. Reading: if the maths contrast survives the two indices and they show no contrast of their own,
   the result is not a proxy for these traits; anything else weakens it.
C. Crowding with a zone shift-share measure (review: suggested analysis 5). Pipeline_u: share of 13-16-year-olds attending
   school in 2016 (DHS household roster) in each of the 67 exposure units of script 225; these are 20-24 in 2024-25.
   (a) First stage: the change 2016 -> 2024-25 in the share of 20-24-year-olds with 12 or more years on the pipeline.
   (b) Reduced form: NEET at 20-24 and 12-month work at 20-29 on post x pipeline (standardised) with post x conflict
   exposure, unit, round and single-year-of-age fixed effects, sex and urban controls, both sexes; no schooling controls.
   (c) Placebo: the same with 2011 -> 2016 and the 2011 pipeline. Reading: crowding predicts more NEET where the pipeline
   was larger; a null with a first stage means crowding of this kind is not detected.
   Also (review, Agent 4): the pre-specified conflict dose regression of script 225 without the schooling-band fixed
   effects, which exposure itself can move.
T. The top schooling band (review: Agent 3). DHS NEET at 20-24 and 12-month work at 25-29, 2016 -> 2024-25, by sex, for
   12+ years with any higher education against 12+ years with secondary only. Reading: if the rise is in the secondary-only
   group, the top-band rise in Table 6 is the waiting group, not lost work among graduates.
D. Documentation: unweighted cell sizes and 2011 levels for Table 6 (NEET 20-24 by band and sex, three rounds; the
   2011-16 change in the 'All' row); cell sizes for Table 5 Panels A and C and Table 7 Panel A; the work-slope of the
   divergence among the enrolled at 22, and outside the war-exposed sites among the not-enrolled.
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
SEED = 20261130
EXPOSED = {5, 7, 17, 18, 19, 20}
YLX = ROOT / "data_raw/restricted/young_lives/extracted"


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
cw = load("cw", "198_causal_why.py")
ed = load("ed", "203_education_storyline.py")
s170 = load("s170", "170_gateA_official_outcomes.py")
v191 = load("v191", "191_E4_age_profile_validation.py")
r234 = load("r234", "234_referee_checks.py")
r239 = load("r239", "239_numeracy_falsification.py")
m195 = load("m195", "195_new_analyses_literature.py")
m224 = load("m224", "224_dhs_national_validation.py")
m225 = load("m225", "225_dhs_zone_conflict_did.py")
m236 = load("m236", "236_demand_vs_crowding.py")
m243 = load("m243", "243_second_review_checks.py")
c244 = load("c244", "244_third_review_core.py")


def jk_df(d, f):
    return c244.jk_df(d, f)


def pct(r):
    return {k: (100 * v if k in ("est", "se") else ([100 * x for x in v] if k == "ci" else v)) for k, v in r.items()}


# ----------------------------------------------------------------------------- J
def nonfarm_panel(country):
    """non-farm 12-month work at 22 (Round 5) and 29 (Round 7), older cohort in person at both ages, plus sex and site."""
    cfg = v191.CFG[country]
    p = c244.panel_22_29(country)
    r5 = pd.read_stata(cfg["r5"], convert_categoricals=False)
    nf5 = cfg["w5"][1:]   # [non-household employer, own account]; [0] is the farm item
    a = pd.DataFrame({"childid": r5.CHILDCODE.map(lambda x: cfg["pre"] + str(int(x)).zfill(6)), "nf22": (r5[nf5] == 1).any(axis=1).astype(float)})
    g7 = gb.COUNTRY[country]
    o = pd.read_stata(g7["r7"].parent / g7["r7"].name.replace("ycch", "occh"), convert_categoricals=False)
    b = pd.DataFrame({"childid": o.childid, "nf29": (o[["lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float)})
    return p.merge(a, on="childid", how="left").merge(b, on="childid", how="left")


def part_j():
    out = {}
    pe = c244.panel_22_29("Ethiopia"); men = pe[pe.female == 0]
    q = men[(men.work_lw22 == 1) & men.work_lw29.notna()]
    out["a_last_week_ET_men"] = {**jk_df(q, lambda z: 100 * (z.work_lw29 == 0).mean()), "n": int(len(q))}
    for lab, u in (("urban", 1), ("rural", 0)):
        q = men[(men.work22 == 1) & (men.urban15 == u)]
        out[f"b_{lab}_ET_men"] = {**jk_df(q, lambda z: 100 * (z.work29 == 0).mean()), "n": int(len(q))} if q.site.nunique() > 2 else {"n": int(len(q)), "sites": int(q.site.nunique())}
    for c in ("Ethiopia", "India", "Peru"):
        p = nonfarm_panel(c); q = p[(p.female == 0) & (p.nf22 == 1) & p.nf29.notna()]
        out[f"c_nonfarm_{c}_men"] = {**jk_df(q, lambda z: 100 * (z.nf29 == 0).mean()), "n": int(len(q))}
    for c in ("India", "Peru"):
        out[f"c_nonfarm_Ethiopia_minus_{c}"] = c244.diff_indep(out["c_nonfarm_Ethiopia_men"], out[f"c_nonfarm_{c}_men"])
    lab = json.loads((OUT / "pay_and_work_measurement_2026_11_24.json").read_text())["M1_work_item_labels"]
    out["d_farm_item_R7_label_same_ET_IN"] = lab["Ethiopia"]["R7"]["lst12frmr7"] == lab["India"]["R7"]["lst12frmr7"]
    out["d_labels"] = {c: lab[c]["R7"]["lst12frmr7"] for c in lab}
    return out


# ----------------------------------------------------------------------------- P
def price_ratios():
    w = pd.read_csv(ROOT / "data_raw/open_source/wdi/wdi_deflators_2015_2024.csv")
    g = lambda ind, c, y: float(w[(w.indicator == ind) & (w.country == c) & (w.year == y)].value.iloc[0])
    r = {}
    r["cpi_wdi"] = cw.deflator_2016_to_2023()
    r["gdp_deflator"] = g("NY.GDP.DEFL.ZS", "ETH", 2023) / g("NY.GDP.DEFL.ZS", "ETH", 2016)
    for s, lab in (("AGR", "agriculture"), ("IND", "industry"), ("SRV", "services")):
        d23 = g(f"NV.{s}.TOTL.CN", "ETH", 2023) / g(f"NV.{s}.TOTL.KN", "ETH", 2023)
        d16 = g(f"NV.{s}.TOTL.CN", "ETH", 2016) / g(f"NV.{s}.TOTL.KN", "ETH", 2016)
        r[f"va_{lab}"] = d23 / d16
    nf = lambda y, k: g(f"NV.IND.TOTL.{k}", "ETH", y) + g(f"NV.SRV.TOTL.{k}", "ETH", y)
    r["va_nonfarm"] = (nf(2023, "CN") / nf(2023, "KN")) / (nf(2016, "CN") / nf(2016, "KN"))
    f = pd.read_csv(ROOT / "data_raw/open_source/faostat/faostat_cpi_eth_ind_per_2014_2025.csv")
    e = f[(f.Area == "Ethiopia")]
    for item, lab in (("Consumer Prices, Food Indices (2015 = 100)", "fao_food"), ("Consumer Prices, General Indices (2015 = 100)", "fao_general")):
        s = e[e.Item == item].groupby("Year").Value.mean()
        r[lab] = float(s[2023] / s[2016])
    return r


def reservation_boot(rng, B=1999):
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    defl = cw.deflator_2016_to_2023()
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False)
    conv = {2: m195.DAYS_PER_MONTH, 3: m195.WEEKS_PER_MONTH, 4: 1.0, 5: 1 / 12}
    r5w = pd.DataFrame({"childid": r5.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6)), "resw": pd.to_numeric(r5.MINPAYR5, errors="coerce") * r5.HOWPAYR5.map(conv)})
    r7 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False, columns=["childid", "minwager7"])
    r7w = pd.DataFrame({"childid": r7.childid, "resw": pd.to_numeric(r7.minwager7, errors="coerce") / defl})
    oc22 = s170.attach(s170.r5_oc(), 0, 5, con); yc22 = s170.attach(s170.r7("yc"), 1, 7, con); yc22 = yc22[yc22.phone != 1]
    site1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
    out = {}
    for grp in ("NEET", "not_working_last_week"):
        frames = []
        for base, w, yc in ((oc22, r5w, 0), (yc22, r7w, 1)):
            cl = s170.classify(base, "none")
            m = base.assign(neet=cl.neet).merge(w, on="childid", how="left")
            sel = (m.neet == 1) if grp == "NEET" else (m.work_lastweek == 0)
            frames.append(m[sel & m.resw.between(1, 1e6)][["childid", "resw"]].assign(yc=yc))
        a = pd.concat(frames).merge(site1, on="childid", how="left")
        a["l"] = np.log(a.resw)
        stat = lambda z: (float(z[z.yc == 0].resw.median()), float(z[z.yc == 1].resw.median()), float(z[z.yc == 1].l.mean() - z[z.yc == 0].l.mean()))
        obs = stat(a)
        sites = a.site.unique(); grp_ = {s: g for s, g in a.groupby("site")}
        draws = []
        for _ in range(B):
            pick = rng.choice(sites, len(sites), replace=True)
            bs = pd.concat([grp_[s] for s in pick], ignore_index=True)
            if bs.yc.nunique() < 2:
                continue
            draws.append(stat(bs))
        draws = np.array(draws)
        lo, hi = np.percentile(draws, [2.5, 97.5], axis=0)
        out[grp] = {"n": [int((a.yc == 0).sum()), int((a.yc == 1).sum())], "median_oc": obs[0], "median_yc": obs[1], "mean_log_gap": obs[2],
                    "ci_median_oc": [lo[0], hi[0]], "ci_median_yc": [lo[1], hi[1]], "ci_mean_log_gap": [lo[2], hi[2]], "B": int(len(draws))}
    return out


def pay22(country):
    """highest monthly cash pay from an employee activity at 22 (Round 5 activity file), older cohort, local currency."""
    cfg = v191.CFG[country]
    f = Path(str(cfg["r5"]).replace("olderchild", "activity"))
    a = pd.read_stata(f, convert_categoricals=False)
    own = "ACTOWNR5" if "ACTOWNR5" in a else "ACTFORR5"
    days = a["ACTDYMTR5"] if "ACTDYMTR5" in a else a["ACTDAYMTR5"]
    days = days.where(days.between(1, 31)); hrs = a.ACTHRSR5.where(a.ACTHRSR5.between(1, 24))
    p = a.HWPAIDR5
    mult = np.select([p == 1, p == 2, p == 3, p == 4, p == 5, p == 8], [hrs * days, days, cw.WEEKS_PER_MONTH, 1.0, 1 / 12, cw.FORTNIGHTS_PER_MONTH], np.nan)
    e = pd.DataFrame({"childid": a.CHILDCODE.map(lambda x: cfg["pre"] + str(int(x)).zfill(6)),
                      "ok": a[own].isin([1, 3, 4, 5]) & a.PYMRECR5.isin([1, 3]), "earn": a.ERNCSHR5.where(a.ERNCSHR5 > 0) * mult})
    e = e[e.ok & e.earn.notna() & (e.earn > 0)].groupby("childid").earn.max().reset_index()
    return e


def cpi_ratio(iso):
    w = pd.read_csv(ROOT / "data_raw/open_source/wdi/wdi_deflators_2015_2024.csv")
    s = w[(w.indicator == "FP.CPI.TOTL") & (w.country == iso)].set_index("year").value
    return float(s[2023] / s[2016])


def part_p(rng):
    out = {}
    R = price_ratios(); out["price_ratios_2016_2023"] = R
    core = json.loads((OUT / "third_review_core_2026_11_30.json").read_text())["R3_outside_war_sites"]["all_20"]["pay_log_gap"]
    base = np.log(R["cpi_wdi"])
    out["a_pay_gap_by_deflator"] = {k: {"raw": core["raw"]["est"] + base - np.log(v), "adjusted": core["adjusted"]["est"] + base - np.log(v),
                                        "adjusted_ci": [x + base - np.log(v) for x in core["adjusted"]["ci"]]} for k, v in R.items()}
    out["b_reservation_wages"] = reservation_boot(rng)
    # (c) older cohort 22 -> 29
    G = {}
    for c, iso in (("Ethiopia", "ETH"), ("India", "IND"), ("Peru", "PER")):
        con = pd.read_stata(gb.CON / gb.COUNTRY[c]["con"], convert_categoricals=False)
        s1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
        oc = gb.build(c); oc = oc[(oc.yc == 0) & (oc.observed22 == 1) & (oc.work12 == 1)][["childid"]]
        a = oc.merge(pay22(c), on="childid").merge(s1, on="childid"); a["learn"] = np.log(a.earn)
        b = m236.pay_frame(c, "oc"); b = b.copy(); b["learn"] = b.learn - np.log(cpi_ratio(iso))
        G[c] = m236.jk_gap(a, b)
    for c in ("India", "Peru"):
        e, o = G["Ethiopia"], G[c]
        dlt = e["est"] - o["est"]; se = float(np.hypot(e["se"], o["se"]))
        G[f"Ethiopia_minus_{c}"] = {"est": dlt, "se": se, "ci": [dlt - 1.96 * se, dlt + 1.96 * se], "p": float(2 * stats.norm.sf(abs(dlt / se)))}
    G["cpi_ratios"] = {iso: cpi_ratio(iso) for iso in ("ETH", "IND", "PER")}
    out["c_oc_pay_22_to_29"] = G
    return out


# ----------------------------------------------------------------------------- N
def part_n():
    D = m243.dhs()
    for k in D:
        D[k]["region"] = D[k].region.replace({"s.n.n.p": "snnpr"})
    d, _ = ed.build()
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False, columns=["childid", "yc", "round", "region", "typesite"])
    r5 = con[(con.yc == 0) & (con["round"] == 5)][["childid", "region", "typesite"]]
    rmap = {1: "tigray", 3: "amhara", 4: "oromia", 7: "snnpr", 14: "addis ababa"}
    t = d[(d.yc == 0) & (d.female == 0)][["childid", "grade22"]].merge(r5, on="childid", how="left")
    t["region"] = t.region.map(rmap); t["urban"] = (t.typesite == 1).astype(int)
    t["band"] = pd.cut(t.grade22, [-1, 4, 8, 11, 99], labels=["0-4", "5-8", "9-11", "12+"]).astype(str)
    t = t.dropna(subset=["region"]); t = t[t.band != "nan"]
    target = t.groupby(["region", "urban", "band"]).size() / len(t)
    def rw(dd, mask):
        z = dd[mask].copy()
        z = z[z.region.isin(m243.YL_REGIONS) & z.band.notna()]
        cur = z.groupby(["region", "urban", "band"]).w.sum() / z.w.sum()
        ratio = (target / cur).replace([np.inf], np.nan)
        key = list(zip(z.region, z.urban, z.band))
        z["w"] = z.w * pd.Series(ratio).reindex(key).fillna(0).to_numpy()
        return z
    def cellw(dd, ages, y, extra=None):
        m = (dd.female == 0) & dd.age.between(*ages)
        if extra is not None:
            m &= extra(dd)
        z = rw(dd, m)
        z = z[z.w > 0]
        est, cov = m224.svy(z, y, [np.ones(len(z), bool)])
        return float(100 * est[0]), float(100 * np.sqrt(cov[0, 0])), int(len(z))
    out = {"target_cells": int(len(target)), "target_share_12plus": float(target.xs("12+", level="band").sum())}
    for lab, ex in (("yl_composition", None), ("yl_composition_poorest_two_fifths", lambda z: z.wq <= 2)):
        c = {"y11": cellw(D["ET2011"], (21, 23), "neet", ex), "o16": cellw(D["ET2016"], (26, 28), "nonwork", ex),
             "y16": cellw(D["ET2016"], (21, 23), "neet", ex), "o24": cellw(D["ET2024"], (29, 32), "nonwork", ex),
             "n16": cellw(D["ET2016"], (20, 24), "neet", ex), "n24": cellw(D["ET2024"], (20, 24), "neet", ex)}
        A5 = c["o16"][0] - c["y11"][0]; seA = np.hypot(c["o16"][1], c["y11"][1])
        S2 = c["o24"][0] - c["y16"][0]; seS = np.hypot(c["o24"][1], c["y16"][1])
        P = S2 - A5 * 8.5 / 5; seP = float(np.hypot(seS, seA * 8.5 / 5))
        ch = c["n24"][0] - c["n16"][0]; sech = float(np.hypot(c["n24"][1], c["n16"][1]))
        out[lab] = {"A_7yr": A5 * 7 / 5, "P_national": P, "P_ci": [P - 1.96 * seP, P + 1.96 * seP],
                    "neet_20_24_change": ch, "neet_20_24_change_ci": [ch - 1.96 * sech, ch + 1.96 * sech], "cells_n": {k: v[2] for k, v in c.items()}}
    return out


# ----------------------------------------------------------------------------- K
def psychosocial():
    a = pd.read_stata(YLX / "6853/UKDA-6853-stata/stata/stata13/r3_oc/ethiopia/et_oc_childlevel.dta", convert_categoricals=False)
    b = pd.read_stata(YLX / "8357/UKDA-8357-stata/stata/stata13/ethiopia_r5/etyc_ch_anon/et_r5_ycch_youngerchild.dta", convert_categoricals=False)
    ida = a.CHILDID.astype(str).str.strip()
    if not ida.str.startswith("ET").all():
        ida = a.CHILDID.map(lambda x: "ET" + str(int(x)).zfill(6))
    out = []
    for df_, ids, sfx, yc in ((a, ida, "R3", 0), (b, b.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6)), "R5", 1)):
        v = lambda s: df_[s + sfx].where(df_[s + sfx].between(1, 5))
        ag = pd.concat([v("CTRYHD"), v("CFTRWR")], axis=1).mean(axis=1)
        pr = pd.concat([v("CASHCL"), v("CASHSH"), v("CASHWK"), v("CEMBBK")], axis=1).mean(axis=1)
        out.append(pd.DataFrame({"childid": ids, "agency": ag, "pride": pr, "yc": yc}))
    p = pd.concat(out, ignore_index=True)
    for c in ("agency", "pride"):
        p[c + "_pct"] = p.groupby("yc")[c].rank(pct=True)
    return p[["childid", "agency_pct", "pride_pct"]]


def part_k():
    d, xc = ed.build()
    d = d.merge(psychosocial(), on="childid", how="left")
    d = r239.add_cells(d)
    d["ha"] = (d.agency_pct >= 0.5).astype(int).where(d.agency_pct.notna())
    d["hpr"] = (d.pride_pct >= 0.5).astype(int).where(d.pride_pct.notna())
    out = {"n_with_indices": [int(((d.yc == c) & d.ha.notna() & d.hpr.notna()).sum()) for c in (0, 1)]}
    z = d.dropna(subset=["ha", "hpr"]).copy()
    out["maths_contrast_common_sample"] = r239.pp(c244.cw.jk(z, lambda q: r239.contrast(q, xc, "neet")))
    def within(q, ind, extras):
        r, oc = ed.resid(q, xc, "neet"); q = q.assign(r=r)
        co = []
        for c in (1, 0):
            g = q[(q.yc == c) & (q.hg == 1)].dropna(subset=["r", ind] + extras)
            sites = sorted(g.site.unique())
            S = (g.site.to_numpy()[:, None] == np.array(sites)[None, 1:]).astype(float)
            X = np.column_stack([np.ones(len(g)), g[ind].to_numpy(float)] + [g[e].to_numpy(float) for e in extras] + [S])
            co.append(np.linalg.lstsq(X, g.r.to_numpy(float), rcond=None)[0][1])
        return co[0] - co[1]
    out["maths_within_site_holding_agency_pride"] = r239.pp(c244.cw.jk(z, lambda q: within(q, "hm", ["ha", "hpr"])))
    out["maths_within_site_common_sample"] = r239.pp(c244.cw.jk(z, lambda q: within(q, "hm", [])))
    out["agency_contrast"] = r239.pp(c244.cw.jk(z, lambda q: r239.contrast(q, xc, "neet", ind="ha")))
    out["pride_contrast"] = r239.pp(c244.cw.jk(z, lambda q: r239.contrast(q, xc, "neet", ind="hpr")))
    out["corr_with_maths_pct"] = {c: float(z[[c + "_pct", "math_pct"]].corr().iloc[0, 1]) for c in ("agency", "pride")}
    # incumbents by maths
    J = {}
    for c in ("Ethiopia", "India", "Peru"):
        p = c244.panel_22_29(c)
        m = gb.build(c)[["childid", "math_pct"]]
        q = p[p.work22 == 1].merge(m, on="childid", how="left").dropna(subset=["math_pct"])
        q["lost"] = (q.work29 == 0).astype(float)
        J[c] = {**jk_df(q, lambda z: 100 * c244.fe_slope(z, "lost", "math_pct")), "n": int(len(q)), "note": "pp per unit of maths rank (0-1)"}
    for c in ("India", "Peru"):
        J[f"Ethiopia_minus_{c}"] = c244.diff_indep(J["Ethiopia"], J[c])
    out["c_incumbent_job_loss_by_maths"] = J
    return out


# ----------------------------------------------------------------------------- C
def part_c():
    z, geoms = m225.load_zones()
    expo, _ = m225.load_exposure(z)
    cz, _ = m225.cluster_units(z, geoms)
    D, PL = {}, {}
    for key in ("ET2011", "ET2016", "ET2024"):
        d, _ = m224.load(key)
        d = d.drop(columns=["region"]).merge(cz[key][["cluster", "unit", "region"]], on="cluster", how="inner")
        d = d.merge(expo[["E"]], left_on="unit", right_index=True, how="left")
        d["round"] = key
        D[key] = d[d.unit != "SNNP_MISSING"]
        pr = pd.read_stata(m224.find(key, "PR"), columns=["hv001", "hv005", "hv105", "hv121"], convert_categoricals=False)
        pr = pr.rename(columns={"hv001": "cluster"}).merge(cz[key][["cluster", "unit"]], on="cluster", how="inner")
        k = pr[pr.hv105.between(13, 16) & pr.hv121.isin([0, 2])]
        PL[key] = k.groupby("unit").apply(lambda q: np.average(q.hv121 == 2, weights=q.hv005)).rename("pipe")
    out = {"units_with_pipeline": {k: int(len(v)) for k, v in PL.items()}}
    def frame(a, b, pipe, ages):
        f = pd.concat([D[a], D[b]], ignore_index=True)
        f = f[f.age.between(*ages)].copy()
        f["post"] = (f["round"] == b).astype(float)
        pz = (pipe - pipe.mean()) / pipe.std()
        f["pipe_z"] = f.unit.map(pz)
        f = f.dropna(subset=["pipe_z"])
        f["post_pipe"] = f.post * f.pipe_z; f["post_E"] = f.post * f.E
        f["post_female"] = f.post * f.female; f["age_c"] = f.age.astype(int)
        f["s12"] = (f.educ_years >= 12).astype(float).where(f.educ_years.notna())
        return f
    FE = ["unit", "round", "age_c"]; CTRL = ["female", "post_female", "urban"]
    res = {}
    for lab, (a, b, pk) in {"main_2016_2024": ("ET2016", "ET2024", "ET2016"), "placebo_2011_2016": ("ET2011", "ET2016", "ET2011")}.items():
        f1 = frame(a, b, PL[pk], (20, 24)); f2 = frame(a, b, PL[pk], (20, 29))
        r = {"first_stage_share_12plus_20_24": m225.Reg(f1, "s12", ["post_pipe", "post_E"], FE, CTRL).fit(boot="post_pipe")["post_pipe"],
             "neet_20_24": m225.Reg(f1, "neet", ["post_pipe", "post_E"], FE, CTRL).fit(boot="post_pipe")["post_pipe"],
             "work12_20_29": m225.Reg(f2, "work12", ["post_pipe", "post_E"], FE, CTRL).fit(boot="post_pipe")["post_pipe"]}
        res[lab] = {k: {kk: (100 * vv if kk in ("beta", "se") else vv) for kk, vv in v.items()} for k, v in r.items()}
    out["shift_share"] = res
    # dose regression without schooling-band fixed effects (script 225 primary otherwise)
    def frame225(a, b, ages):
        f = pd.concat([D[a], D[b]], ignore_index=True)
        f = f[f.age.between(*ages)].copy()
        f["post"] = (f["round"] == b).astype(float); f["post_E"] = f.post * f.E
        f["post_female"] = f.post * f.female; f["age_c"] = f.age.astype(int)
        return f
    pub = json.loads((OUT / "dhs_zone_conflict_did_2026_11_23.json").read_text())["primary"]
    nob = {}
    for k, (y, ages) in {"NEET_15_24": ("neet", (15, 24)), "work12_15_29": ("work12", (15, 29))}.items():
        f = frame225("ET2016", "ET2024", ages)
        with_band = m225.Reg(f, y, ["post_E"], ["unit", "round", "age_c", "band"], CTRL).fit()["post_E"]
        no_band = m225.Reg(f, y, ["post_E"], ["unit", "round", "age_c"], CTRL).fit(boot="post_E")["post_E"]
        nob[k] = {"with_band_check": 100 * with_band["beta"], "published": 100 * pub[k]["beta"],
                  "without_band": {kk: (100 * vv if kk in ("beta", "se") else vv) for kk, vv in no_band.items()}}
    out["dose_without_band_FE"] = nob
    return out


# ----------------------------------------------------------------------------- T, D
def part_t():
    D = {k: m224.load(k)[0] for k in ("ET2011", "ET2016", "ET2024")}
    out = {}
    for sex, lab in ((1, "women"), (0, "men")):
        for grp, f in (("12plus_any_higher", lambda z: (z.educ_years >= 12) & (z.educ_level == 3)),
                       ("12plus_secondary_only", lambda z: (z.educ_years >= 12) & (z.educ_level <= 2))):
            row = {}
            for y, ages in (("neet", (20, 24)), ("work12", (25, 29))):
                cells = {}
                for k in ("ET2016", "ET2024"):
                    z = D[k]; m = ((z.female == sex) & z.age.between(*ages) & f(z)).to_numpy()
                    e, c = m224.svy(z, y, [m]); cells[k] = (100 * float(e[0]), 100 * float(np.sqrt(c[0, 0])), int(m.sum()))
                ch = cells["ET2024"][0] - cells["ET2016"][0]; se = float(np.hypot(cells["ET2024"][1], cells["ET2016"][1]))
                row[f"{y}_{ages[0]}_{ages[1]}"] = {"levels": [cells["ET2016"][0], cells["ET2024"][0]], "n": [cells["ET2016"][2], cells["ET2024"][2]],
                                                   "change": ch, "ci": [ch - 1.96 * se, ch + 1.96 * se]}
            out[f"{lab}_{grp}"] = row
    return out


def part_d():
    out = {}
    D = {k: m224.load(k)[0] for k in ("ET2011", "ET2016", "ET2024")}
    bands = ["0-4", "5-8", "9-11", "12+"]
    tab = {}
    for k, z in D.items():
        for sex, lab in ((1, "women"), (0, "men")):
            for b in bands + ["all"]:
                m = (z.female == sex) & z.age.between(20, 24)
                if b != "all":
                    m &= z.band == b
                m = m.to_numpy()
                e, c = m224.svy(z, "neet", [m])
                tab[f"{k}_{lab}_{b}"] = {"pct": 100 * float(e[0]), "se": 100 * float(np.sqrt(c[0, 0])), "n": int((m & z.neet.notna().to_numpy()).sum())}
    out["table6_cells"] = tab
    for lab in ("women", "men"):
        a, b = tab[f"ET2011_{lab}_all"], tab[f"ET2016_{lab}_all"]
        ch = b["pct"] - a["pct"]; se = float(np.hypot(a["se"], b["se"]))
        out[f"all_change_2011_2016_{lab}"] = {"est": ch, "ci": [ch - 1.96 * se, ch + 1.96 * se]}
    # Young Lives cell sizes
    d, xc = ed.build()
    d = r239.add_cells(d)
    n = {}
    for lab, mk in (("all", d.yc.notna()), ("not_enrolled", d.enrolled == 0), ("never_reached_g12", d.reach_g12 == 0), ("no_waiting_group", d.band22 != "G12 reached")):
        n[lab] = [int(((d.yc == c) & mk).sum()) for c in (0, 1)]
    t = d.assign(tc=np.select([d.math_pct < 1 / 3, d.math_pct < 2 / 3], ["low", "middle"], "high"))
    n["maths_terciles"] = {k: [int(((t.yc == c) & (t.tc == k)).sum()) for c in (0, 1)] for k in ("low", "middle", "high")}
    n["reached_g12"] = [int(((d.yc == c) & (d.reach_g12 == 1)).sum()) for c in (0, 1)]
    n["univ_without_g12_flag"] = [int(((d.yc == c) & (d.ever_univ == 1) & (d.reach_g12 == 0)).sum()) for c in (0, 1)]
    out["yl_cell_sizes"] = n
    # work slope of the divergence among the enrolled, and outside the war sites among the not-enrolled
    sp = gc.main_spec("Ethiopia")
    dd = gb.prepare(gb.build("Ethiopia"), sp, "neet")
    for lab, mk in (("work12_enrolled", dd.enrolled == 1), ("work12_not_enrolled_no_war", (dd.enrolled == 0) & ~dd.site.isin(EXPOSED)),
                    ("work12_all_no_war", ~dd.site.isin(EXPOSED))):
        s = r234.divergence_slope(dd[mk].copy(), sp, "work12")
        out[f"slope_{lab}"] = {k: (100 * v if isinstance(v, float) else ([100 * x for x in v] if k == "ci" else v)) for k, v in s.items() if k != "p"}
        out[f"slope_{lab}"]["n"] = [int(((dd.yc == c) & mk).sum()) for c in (0, 1)]
    e_ = gb.prepare(gb.build("Ethiopia"), sp, "enrolled")
    s = r234.divergence_slope(e_, sp, "enrolled")
    out["slope_enrolled_divergence"] = {k: (100 * v if isinstance(v, float) else ([100 * x for x in v] if k == "ci" else v)) for k, v in s.items() if k != "p"}
    # Figure 3, panel (a): older-cohort men's NEET at 22 and at 29 (in-person cross-sections, script 190 E4a), with N and
    # site-jackknife intervals; the published means are reproduced first
    e4a = json.loads((OUT / "gateC_results_2026_11_20.json").read_text())["E4a"]
    fig = {}
    for country in ("Ethiopia", "India", "Peru"):
        df = gb.build(country)
        con = pd.read_stata(gb.CON / gb.COUNTRY[country]["con"], convert_categoricals=False)
        s1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
        o = pd.read_stata(gb.COUNTRY[country]["r7"].parent / gb.COUNTRY[country]["r7"].name.replace("ycch", "occh"), convert_categoricals=False)
        w29 = pd.DataFrame({"childid": o.childid, "work12": (o[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float)})
        if gb.COUNTRY[country]["fulltime"]:
            w29["enr"] = (o[gb.COUNTRY[country]["fulltime"][1]] == 1).astype(float).where(o[gb.COUNTRY[country]["fulltime"][1]].isin([0, 1, 2, 3]))
        c29 = con[(con.yc == 0) & (con["round"] == 7) & (con.inround == 1)][["childid", "enrol", "chsex"] + (["in_phone_r7"] if "in_phone_r7" in con else [])]
        c29 = c29.merge(w29, on="childid", how="left")
        if "in_phone_r7" in c29:
            c29 = c29[c29.in_phone_r7 != 1]
        if "enr" not in c29:
            c29["enr"] = (c29.enrol == 1).astype(float).where(c29.enrol.notna() & (c29.enrol < 77))
        c29["neet"] = ((c29.work12 == 0) & (c29.enr == 0)).astype(float).where(c29.work12.notna() & c29.enr.notna())
        c29["female"] = (c29.chsex == 2).astype(float)
        c29 = c29.merge(s1, on="childid", how="left").dropna(subset=["neet", "site"])
        a = df[(df.observed22 == 1) & (df.yc == 0) & (df.female == 0)].dropna(subset=["neet"])
        b = c29[c29.female == 0]
        r = {}
        for lab, z in (("OC22", a), ("OC29", b)):
            q = jk_df(z, lambda w: 100 * w.neet.mean())
            r[lab] = {**q, "n": int(len(z))}
            assert abs(q["est"] - e4a[country]["male"][lab]) < 1e-6, (country, lab)
        fig[country] = r
    out["fig3a_levels"] = fig
    # Table 3: women's divergence with the same site-jackknife interval as the men's (script 244 R1)
    spw = gb.Spec("main", [c for c in sp.xcols if c != "female"])
    dw = dd[dd.female == 1]
    se, G, _ = gb.jackknife(dw, spw, "neet", "ob")
    e = 100 * gb.estimate(dw, spw, "neet", which=("ob",))["ob"]
    q = stats.t.ppf(0.975, G - 1)
    out["delta_women_jk"] = {"est": float(e), "se": float(100 * se), "ci": [float(e - q * 100 * se), float(e + q * 100 * se)], "G": int(G)}
    return out


def main():
    warnings.filterwarnings("ignore")
    rng = np.random.default_rng(SEED)
    res = {"prespecified_in_docstring": True, "post_hoc": True}
    for lab, f in (("J_job_loss_validation", part_j), ("P_prices", lambda: part_p(rng)), ("N_national_reweighted", part_n),
                   ("K_broader_capability", part_k), ("C_crowding_and_dose", part_c), ("T_top_band_split", part_t), ("D_documentation", part_d)):
        res[lab] = f()
        print(lab, "done", flush=True)
        (OUT / "third_review_extensions_2026_11_30.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float)[:3000])


if __name__ == "__main__":
    main()
