"""Pay test robustness, the work items across rounds, and job-loss intervals (ANALYSIS_LOG #86; written 24 Nov 2026
BEFORE any of these estimates was computed). Post hoc relative to the original design: requested in the pre-submission
review. Ethiopia unless stated; main specification; site jackknife, t(G-1).

W1. Pay divergence with preparation held fixed: the older cohort's model of log real monthly pay of paid employees on the
    main specification with site fixed effects, fitted on older-cohort employees and applied to younger-cohort employees.
    Selection into paid work remains (the raw gap's trimming bounds address it).
W2. Deflator. (a) The cumulative price rise at which the pay gap would be zero, against the 3.88-fold rise in the national
    CPI 2016-2023. (b) If the GDP deflator series is on disk (data_raw/open_source/wdi/), the gap under it.
W3. Site pay change against site job loss: site mean log real pay of employees, younger minus older cohort, on the share
    of older-cohort households reporting a job loss (script 199), younger-cohort employee counts as weights; HC2 and
    randomisation inference (9,999 permutations). Reading: a demand fall predicts larger pay falls where more jobs were lost.
W4. Reservation wages among the NEET (script 195 N3 construction), with the younger cohort reweighted to the older cohort's
    preparation profile among the NEET (logit reweighting on the main specification without site effects, which are
    too many for these samples). Reading: if the fall survives reweighting, it is not a change in who is NEET.
M1. The 12-month work items in each round and country: the variable labels, to document which items were reworded.
M2. Divergence in each 12-month work item separately (farm, work for a non-household employer, own business), and in
    'any non-farm item'. Reading: if the work shortfall is in items worded the same in both rounds, the changed farm
    wording does not drive it.
J.  Job loss of older-cohort men (Table 3, Panel A): share of men working at the first age not working at the second,
    19 -> 22 and 22 -> 29, by country, with site-jackknife intervals and Ethiopia-minus-comparison differences.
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
SEED, R_PERM = 20261124, 9_999


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
cw = load("cw", "198_causal_why.py")
sx = load("sx", "199_site_exposure_and_validity.py")
ed = load("ed", "203_education_storyline.py")
s170 = load("s170", "170_gateA_official_outcomes.py")
v191 = load("v191", "191_E4_age_profile_validation.py")
m236 = load("m236", "236_demand_vs_crowding.py")


def jk(d, f):
    sites = sorted(d.site.unique()); est = f(d)
    th = np.array([f(d[d.site != s]) for s in sites]); G = len(sites)
    se = float(np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))); q = stats.t.ppf(0.975, G - 1)
    return {"est": float(est), "se": se, "ci": [float(est - q * se), float(est + q * se)], "p": float(2 * stats.t.sf(abs(est / se), G - 1)) if se > 0 else None, "G": G}


def w1(d, xc):
    e = d[d.learn.notna()].copy()
    def f(z):
        sites = sorted(z.site.unique()); X = gb.design(z, xc, sites)
        oc = (z.yc == 0).to_numpy()
        b = np.linalg.lstsq(X[oc], z.learn.to_numpy(float)[oc], rcond=None)[0]
        p = X @ b
        return z.learn.to_numpy(float)[~oc].mean() - p[~oc].mean()
    raw = jk(e, lambda z: z[z.yc == 1].learn.mean() - z[z.yc == 0].learn.mean())
    return {"adjusted_ob": jk(e, f), "raw": raw, "n": [int((e.yc == 0).sum()), int((e.yc == 1).sum())]}


def w2(gap):
    cpi = cw.deflator_2016_to_2023()
    out = {"cpi_cumulative_2016_2023": cpi, "breakeven_cumulative_price_rise": float(cpi * np.exp(gap)),
           "breakeven_annual_inflation_pct": float(100 * ((cpi * np.exp(gap)) ** (1 / 7) - 1)), "cpi_annual_inflation_pct": float(100 * (cpi ** (1 / 7) - 1))}
    f = ROOT / "data_raw/open_source/wdi/wdi_gdp_deflator_2016_2023.csv"
    if f.exists():
        g = pd.read_csv(f)
        g = g[(g.country == "ETH") & g.year.between(2017, 2023)].set_index("year").value
        gd = float(np.prod(1 + g / 100))
        out["gdp_deflator_cumulative"] = gd
        out["gap_under_gdp_deflator"] = float(gap + np.log(cpi) - np.log(gd))
    else:
        out["gdp_deflator"] = "series not on disk"
    return out


def w3(d, rng):
    e = d[d.learn.notna()]
    t = e[e.yc == 1].groupby("site").agg(l1=("learn", "mean"), n_yc=("learn", "size")).join(e[e.yc == 0].groupby("site").agg(l0=("learn", "mean")), how="inner")
    t["dpay"] = t.l1 - t.l0
    t = t.join(sx.site_exposure("Ethiopia", False)[["job"]].rename(columns={"job": "E_job"}), how="left")
    r = m236.site_test(t, "dpay", "E_job", [], rng)
    r = {k: (v / 100 if k in ("slope_pp_per_unit", "se_pp", "slope_pp_per_site_sd", "mde_pp_per_site_sd") else v) for k, v in r.items()}
    r["units"] = "log points of pay per unit (share) of job loss, and per site SD"
    r["sites_with_employees_in_both"] = int(len(t))
    return r


def w4():
    m195 = load("m195", "195_new_analyses_literature.py")
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    defl = cw.deflator_2016_to_2023()
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False)
    conv = {2: m195.DAYS_PER_MONTH, 3: m195.WEEKS_PER_MONTH, 4: 1.0, 5: 1 / 12}
    r5w = pd.DataFrame({"childid": r5.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6)), "resw": pd.to_numeric(r5.MINPAYR5, errors="coerce") * r5.HOWPAYR5.map(conv)})
    r7 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False, columns=["childid", "minwager7"])
    r7w = pd.DataFrame({"childid": r7.childid, "resw": pd.to_numeric(r7.minwager7, errors="coerce") / defl})
    oc22 = s170.attach(s170.r5_oc(), 0, 5, con); yc22 = s170.attach(s170.r7("yc"), 1, 7, con); yc22 = yc22[yc22.phone != 1]
    df = gb.build("Ethiopia")
    xcols = [c for c in gc.main_spec("Ethiopia").xcols]
    out = {}
    for grp in ("NEET", "not_working_last_week"):
        frames = []
        for base, w, yc in ((oc22, r5w, 0), (yc22, r7w, 1)):
            cl = s170.classify(base, "none")
            m = base.assign(neet=cl.neet).merge(w, on="childid", how="left")
            sel = (m.neet == 1) if grp == "NEET" else (m.work_lastweek == 0)
            m = m[sel & m.resw.between(1, 1e6)][["childid", "resw"]].assign(yc=yc)
            frames.append(m)
        allr = pd.concat(frames)
        r = allr.merge(df[["childid"] + xcols], on="childid", how="left").dropna(subset=xcols)
        r["lres"] = np.log(r.resw)
        X = np.column_stack([np.ones(len(r))] + [r[c].to_numpy(float) for c in xcols])
        g = gb.logit_fit(X, r.yc.to_numpy(float))
        p = 1 / (1 + np.exp(-np.clip(X @ g, -30, 30)))
        r["w"] = np.where(r.yc == 1, (1 - p) / p, 1.0)   # reweight the younger cohort to the older cohort's profile
        def wmed(x, w):
            o = np.argsort(x); cw_ = np.cumsum(w[o]) / w.sum(); return float(x[o][np.searchsorted(cw_, 0.5)])
        oc, yc = r[r.yc == 0], r[r.yc == 1]
        out[grp] = {"n_all": [int((allr.yc == 0).sum()), int((allr.yc == 1).sum())], "n_with_preparation": [int(len(oc)), int(len(yc))],
                    "median_oc_all": float(allr[allr.yc == 0].resw.median()), "median_yc_all": float(allr[allr.yc == 1].resw.median()),
                    "median_oc": float(oc.resw.median()), "median_yc_raw": float(yc.resw.median()),
                    "median_yc_reweighted": float(np.exp(wmed(yc.lres.to_numpy(), yc.w.to_numpy()))),
                    "mean_log_gap_raw": float(yc.lres.mean() - oc.lres.mean()),
                    "mean_log_gap_reweighted": float(np.average(yc.lres, weights=yc.w) - oc.lres.mean()),
                    "kish_ess_yc": float(yc.w.sum() ** 2 / (yc.w ** 2).sum())}
    return out


def m1():
    out = {}
    for c in ("Ethiopia", "India", "Peru"):
        lab5 = pd.read_stata(gb.COUNTRY[c]["r5"], iterator=True).variable_labels()
        lab7 = pd.read_stata(gb.COUNTRY[c]["r7"], iterator=True).variable_labels()
        out[c] = {"R5": {v: lab5.get(v) for v in gb.COUNTRY[c]["w5"]}, "R7": {v: lab7.get(v) for v in ("lst12frmr7", "lst12nhsr7", "lst12bsnr7")}}
    return out


def m2():
    c = gb.COUNTRY["Ethiopia"]
    r5 = pd.read_stata(c["r5"], convert_categoricals=False, columns=["CHILDCODE"] + c["w5"])
    i5 = pd.DataFrame({"childid": r5.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6)), "farm": (r5[c["w5"][0]] == 1).astype(float),
                       "nonhh": (r5[c["w5"][1]] == 1).astype(float), "own": (r5[c["w5"][2]] == 1).astype(float)})
    r7 = pd.read_stata(c["r7"], convert_categoricals=False, columns=["childid", "lst12frmr7", "lst12nhsr7", "lst12bsnr7"])
    i7 = pd.DataFrame({"childid": r7.childid, "farm": (r7.lst12frmr7 == 1).astype(float), "nonhh": (r7.lst12nhsr7 == 1).astype(float), "own": (r7.lst12bsnr7 == 1).astype(float)})
    items = pd.concat([i5, i7])
    items["nonfarm_any"] = ((items.nonhh == 1) | (items.own == 1)).astype(float)
    df = gb.build("Ethiopia").merge(items, on="childid", how="left")
    sp = gc.main_spec("Ethiopia")
    d = gb.prepare(df, sp, "neet")
    out = {}
    for y in ("farm", "nonhh", "own", "nonfarm_any", "work12"):
        dd = d.dropna(subset=[y])
        out[y] = {**jk(dd, lambda z, y=y: gb.estimate(z, sp, y, which=("ob",))["ob"]), "oc_mean": float(dd[dd.yc == 0][y].mean()), "yc_mean": float(dd[dd.yc == 1][y].mean())}
        for k in ("est", "se"):
            out[y][k] *= 100
        out[y]["ci"] = [100 * x for x in out[y]["ci"]]
    return out


def job_loss():
    out = {}
    for country, cfg in v191.CFG.items():
        con = pd.read_stata(gb.CON / cfg["con"], convert_categoricals=False)
        s1 = con[con["round"] == 1][["childid", "clustid"]].rename(columns={"clustid": "site"})
        r4, r5 = v191.neet_round(cfg, 4), v191.neet_round(cfg, 5)
        a = r4[["childid", "work12", "female"]].merge(r5[["childid", "work12"]], on="childid", suffixes=("19", "22")).dropna().merge(s1, on="childid")
        # same sample as script 193 F6 (Table 3): in person at 29, NEET at 29 and enrolment at 22 observed
        oc22 = gb.build(country)
        oc22 = oc22[(oc22.yc == 0) & (oc22.observed22 == 1)][["childid", "enrolled", "work12", "female", "site"]].rename(columns={"enrolled": "enr22", "work12": "work22"})
        g7 = gb.COUNTRY[country]
        o = pd.read_stata(g7["r7"].parent / g7["r7"].name.replace("ycch", "occh"), convert_categoricals=False)
        w29 = pd.DataFrame({"childid": o.childid, "work29": (o[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float)})
        if g7["fulltime"]:
            w29["enr29"] = (o[g7["fulltime"][1]] == 1).astype(float).where(o[g7["fulltime"][1]].isin([0, 1, 2, 3]))
        c29 = con[(con.yc == 0) & (con["round"] == 7) & (con.inround == 1)][["childid", "enrol"] + (["in_phone_r7"] if "in_phone_r7" in con else [])].merge(w29, on="childid")
        if "in_phone_r7" in c29:
            c29 = c29[c29.in_phone_r7 != 1]
        if "enr29" not in c29:
            c29["enr29"] = (c29.enrol == 1).astype(float).where(c29.enrol.notna() & (c29.enrol < 77))
        c29["neet29"] = ((c29.work29 == 0) & (c29.enr29 == 0)).astype(float).where(c29.work29.notna() & c29.enr29.notna())
        b = oc22.merge(c29[["childid", "neet29", "work29"]], on="childid").dropna(subset=["neet29", "enr22"])
        for lab, fr, w0, w1_ in (("19_22", a, "work1219", "work1222"), ("22_29", b, "work22", "work29")):
            q = fr[(fr.female == 0) & (fr[w0] == 1)].copy()
            q["lost"] = (q[w1_] == 0).astype(float)
            r = jk(q, lambda z: 100 * z.lost.mean())
            out[f"{country}_{lab}"] = {**r, "n_working_at_start": int(len(q))}
    for lab in ("19_22", "22_29"):
        e = out[f"Ethiopia_{lab}"]
        for c in ("India", "Peru"):
            o = out[f"{c}_{lab}"]; dlt = e["est"] - o["est"]; se = float(np.hypot(e["se"], o["se"]))
            out[f"Ethiopia_minus_{c}_{lab}"] = {"est": dlt, "se": se, "ci": [dlt - 1.96 * se, dlt + 1.96 * se], "p": float(2 * stats.norm.sf(abs(dlt / se)))}
    return out


def main():
    warnings.filterwarnings("ignore")
    rng = np.random.default_rng(SEED)
    d, xc = ed.build()
    res = {"prespecified_in_docstring": True, "post_hoc": True}
    res["W1_pay"] = w1(d, xc)
    res["W2_deflator"] = w2(res["W1_pay"]["raw"]["est"])
    res["W3_site_pay_vs_job_loss"] = w3(d, rng)
    res["W4_reservation_wages_neet"] = w4()
    res["M1_work_item_labels"] = m1()
    res["M2_divergence_by_work_item"] = m2()
    res["J_job_loss_men"] = job_loss()
    (OUT / "pay_and_work_measurement_2026_11_24.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if k != "M1_work_item_labels"}, indent=1, default=float)[:6000])
    print(json.dumps(res["M1_work_item_labels"], indent=1))


if __name__ == "__main__":
    main()
