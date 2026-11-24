"""New analyses motivated by the literature audit (LITERATURE_AUDIT_v2; ANALYSIS_LOG 17+).

N1  Entry-conditions ('unlucky cohorts', Oreopoulos-von Wachter-Heisz 2012; Schwandt-von Wachter 2019):
    YC NEET residual by the year the person left full-time education (from the R7 year grid:
    left = first year after the last enrolled year, with no later re-enrolment): still enrolled 2023 /
    left <= 2019 (pre-shock) / left 2020-2021 (COVID + war onset) / left 2022-2023 (inflation peak).
    Descriptive: exit timing is endogenous to shocks.
N2  Urban vs rural (at 15) divergence (urban queue literature vs farm buffer).
N3  Real reservation wages (Serneels queuing; Abebe et al.): pre-specified here BEFORE looking
    (deviation D21): R5 MINPAYR5 converted to monthly (per day x 22, per week x 4.33, per month x 1,
    per year / 12; per hour, per piece, other excluded); R7 minwager7 is monthly; R7 deflated to 2016
    Birr by chain-linked WDI CPI inflation 2017-2023. Comparison restricted to those NOT working last
    week (both rounds), and separately to NEET. Queueing predicts higher real reservation wages in
    the YC; a demand collapse with accepted downgrading predicts lower.
N4  Cinelli-Hazlett (2020) robustness value for the pooled cohort coefficient (classical OLS t; the
    cluster-robust t is reported alongside; RV uses df = N - k).
Aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import warnings
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
g2 = load("g2", "192_gateC_completion.py")
s170 = load("s170", "170_gateA_official_outcomes.py")
OUT = gb.OUT
CPI = pd.read_csv(ROOT / "data_raw/open_source/wdi/wdi_selected_2010_2024.csv")
DAYS_PER_MONTH, WEEKS_PER_MONTH = 22.0, 4.33


def jk(d, fun):
    sites = sorted(d.site.unique())
    est = fun(d); th = np.array([fun(d[d.site != s]) for s in sites]); G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2)); q = stats.t.ppf(0.975, G - 1)
    return {"est_pp": float(100 * est), "ci_pp": [float(100 * (est - q * se)), float(100 * (est + q * se))], "p_t": float(2 * stats.t.sf(abs(est / se), G - 1))}


def resid_group(dd, xc, gcol, g):
    o = (dd.yc == 0).to_numpy()
    p = g2.fit_lpm(dd, xc, "neet", o)
    r = dd.neet.to_numpy(float) - p
    m = (dd[gcol] == g).to_numpy()
    return r[m & ~o].mean()


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    res = {}
    df = gb.build("Ethiopia")
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    d = gb.prepare(df, sp, "neet")

    # N1 exit timing (YC)
    e = pd.read_stata(gb.B7 / "ethiopia_r7/et_r7_yc_educationhistory_arch.dta", convert_categoricals=False)
    e["childid"] = e.childcode.map(lambda x: "ET" + str(int(x)).zfill(6))
    enrolled = e[(e.educrsr7 > 0) & ~e.educrsr7.isin([28, 29, 77, 79, 88])]
    last = enrolled.groupby("childid").year.max()
    d["left_year"] = d.childid.map(last + 1)
    def grp(row):
        if row.yc == 0:
            return "OC"
        if pd.isna(row.left_year):
            return "never enrolled 2016-23"
        if row.left_year >= 2024 or (row.enrolled == 1):
            return "still enrolled"
        if row.left_year <= 2019:
            return "left <=2019"
        if row.left_year <= 2021:
            return "left 2020-21"
        return "left 2022-23"
    d["exitgrp"] = d.apply(grp, axis=1)
    res["N1_exit_timing"] = {g: {**jk(d, lambda dd, g=g: resid_group(dd, xc, "exitgrp", g)), "n_yc": int((d.exitgrp == g).sum()),
                                 "yc_neet_pct": float(100 * d[d.exitgrp == g].neet.mean())}
                             for g in ("left <=2019", "left 2020-21", "left 2022-23", "still enrolled", "never enrolled 2016-23") if (d.exitgrp == g).sum() >= 30}
    # difference: left 2020-21 or 2022-23 vs left <=2019
    def diff(dd, a, b):
        return resid_group(dd, xc, "exitgrp", a) - resid_group(dd, xc, "exitgrp", b)
    res["N1_contrasts"] = {f"{a} minus left<=2019": jk(d, lambda dd, a=a: diff(dd, a, "left <=2019")) for a in ("left 2020-21", "left 2022-23")}

    # N2 urban vs rural at 15
    d["area"] = np.where(d.urban15 == 1, "urban", "rural")
    res["N2_urban_rural"] = {g: {**jk(d, lambda dd, g=g: resid_group(dd, xc, "area", g)), "n_yc": int(((d.area == g) & (d.yc == 1)).sum())} for g in ("urban", "rural")}
    res["N2_urban_minus_rural"] = jk(d, lambda dd: resid_group(dd, xc, "area", "urban") - resid_group(dd, xc, "area", "rural"))

    # N3 real reservation wages
    eth = CPI[(CPI.indicator == "FP.CPI.TOTL.ZG") & (CPI.country == "ETH")].set_index("year").value
    deflator = float(np.prod([1 + eth[y] / 100 for y in range(2017, 2024)]))
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False)
    conv = {2: DAYS_PER_MONTH, 3: WEEKS_PER_MONTH, 4: 1.0, 5: 1 / 12}
    r5w = pd.DataFrame({"childid": r5.CHILDCODE.map(lambda x: "ET" + str(int(x)).zfill(6)),
                        "resw": pd.to_numeric(r5.MINPAYR5, errors="coerce") * r5.HOWPAYR5.map(conv)})
    r7 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False)
    r7w = pd.DataFrame({"childid": r7.childid, "resw_nominal": pd.to_numeric(r7.minwager7, errors="coerce"), "fulltime": r7.jobrefr7})
    r7w["resw"] = r7w.resw_nominal / deflator
    con = pd.read_stata(gb.CON / "ethiopia_constructed_r1r7.dta", convert_categoricals=False)
    oc22 = s170.attach(s170.r5_oc(), 0, 5, con); yc22 = s170.attach(s170.r7("yc"), 1, 7, con); yc22 = yc22[yc22.phone != 1]
    out3 = {"cpi_deflator_2016_to_2023": deflator, "assumptions": {"days_per_month": DAYS_PER_MONTH, "weeks_per_month": WEEKS_PER_MONTH}}
    for lab, base, w in (("OC22_2016_Birr", oc22, r5w), ("YC22_2023_in_2016_Birr", yc22, r7w)):
        cl = s170.classify(base, "none")
        m = base.assign(neet=cl.neet).merge(w, on="childid", how="left")
        m = m[m.resw.between(1, 1e6)]
        for sub, mm in (("not_working_last_week", m[m.work_lastweek == 0]), ("NEET", m[m.neet == 1]), ("all_answering", m)):
            out3[f"{lab}_{sub}"] = {"n": int(len(mm)), "median": float(mm.resw.median()) if len(mm) else None,
                                    "p25": float(mm.resw.quantile(.25)) if len(mm) else None, "p75": float(mm.resw.quantile(.75)) if len(mm) else None}
    out3["note"] = "Who is asked differs: R5 asked 208 OC (mostly non-workers), R7 asked 1,003 YC. Compare within the 'not working last week' subgroup."
    res["N3_real_reservation_wages"] = out3

    # N4 Cinelli-Hazlett robustness value
    sites = sorted(d.site.unique())
    X = np.column_stack([gb.design(d, xc, sites), d.yc.to_numpy(float)])
    y = d.neet.to_numpy(float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e_ = y - X @ b
    dof = len(y) - X.shape[1]
    s2 = e_ @ e_ / dof
    V = s2 * np.linalg.pinv(X.T @ X)
    t = b[-1] / np.sqrt(V[-1, -1])
    f = abs(t) / np.sqrt(dof)
    rv = 0.5 * (np.sqrt(f ** 4 + 4 * f ** 2) - f ** 2)
    talpha = stats.t.ppf(0.975, dof - 1); fa = abs(t - np.sign(t) * talpha) / np.sqrt(dof - 1) if abs(t) > talpha else 0.0
    rv_a = 0.5 * (np.sqrt(fa ** 4 + 4 * fa ** 2) - fa ** 2)
    res["N4_cinelli_hazlett"] = {"delta": float(b[-1]), "t_classical": float(t), "df": int(dof), "partial_R2_cohort": float(t ** 2 / (t ** 2 + dof)),
                                 "RV_q1": float(rv), "RV_q1_alpha05": float(rv_a),
                                 "reading": "an omitted confounder explaining RV of the residual variance of both NEET and cohort would reduce the estimate to 0 (RV_alpha: to insignificance)"}
    (OUT / "new_analyses_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
