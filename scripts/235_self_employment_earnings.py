"""Self-employment earnings at 22, Ethiopia (ANALYSIS_LOG #80; written 24 Nov 2026 BEFORE any earnings level was computed).
Post hoc relative to the original design; requested after review (the pay test of script 198 S3 covers paid employees only).

Measurement (checked before running, from the Round 5 older-cohort questionnaire, p. 14, and the data):
  - Round 5 (OC at 22, 2016), activity table: "What form of payment was received or is expected from this activity?",
    then "In cash (Enter value in Birr)" per period (ERNCSHR5, PYMRECR5, HWPAIDR5; who the activity is for: ACTOWNR5,
    6 = own account). Round 5 also asked a separate main-activity question, "What are the net earnings from this
    activity?" with the instruction "If own business deduct production costs", but that variable is not in the released
    data.
  - Round 7 (YC at 22, 2023): "What are the net earnings from this activity (excluding extra benefits) per [period]"
    (ntearncsh12r7, frmpymtn12r7, prdpymnt12r7; employer12r7, 6 = own account); and, for business owners only, "In the
    last year, after paying all expenses, what was the income of the business" (bsnincmr7), which has no Round 5
    counterpart.
  So for employees the two rounds measure the same thing (pay), but for the self-employed the Round 5 figure may include
  gross receipts while the Round 7 figure is net of costs.

Design (same construction as 198 S3: monthly conversion from the payment period, national CPI deflator to 2016 birr,
mean log gap YC minus OC with a site jackknife and t(19), trimming bounds on selection into the earning group):
  G0 paid employees (gate: must reproduce 198 S3 exactly: medians 1,200 and 824, log gap -0.2505);
  G1 own-account workers in non-farm self-employment (main activity codes 8-11, own account, cash payment);
  G2 all own-account workers with cash payment (any main activity);
  G3 all earners with cash payment (any main activity, any employer).
  Validation of the Round 7 measure: for own-account business owners, annual business income after expenses vs 12 x
  monthly net cash earnings (median ratio, share within a factor of 2, rank correlation).

Readings, stated before running:
  - Two biases act in opposite directions for G1/G2. If Round 5 respondents reported gross receipts, 2016 earnings are
    overstated and the gap is pushed down (towards a measured fall). Selection pushes it up: fewer young people were in
    own-account work in 2023, and if the marginal ones left, survivors are positively selected (trimming bounds address
    this part only).
  - Hence a measured rise or no change in real own-account earnings would count against a fall in demand for the
    self-employed's output; a measured fall is consistent with a demand fall but cannot exclude a measurement artefact.
  - If the Round 7 monthly net earnings agree with annual business income after expenses (median ratio near 1), the
    Round 7 measure is confirmed as net.
Licensed microdata: aggregates only.
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
spec = importlib.util.spec_from_file_location("m198", ROOT / "scripts/198_causal_why.py")
m198 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m198)
gb = m198.gb
W, F = m198.WEEKS_PER_MONTH, m198.FORTNIGHTS_PER_MONTH


def frames():
    defl = m198.deflator_2016_to_2023()
    cid = lambda x: "ET" + str(int(x)).zfill(6)
    c = gb.COUNTRY["Ethiopia"]
    r5 = pd.read_stata(c["r5"], convert_categoricals=False, columns=["CHILDCODE", "ACTMSTR5"])
    a5 = pd.read_stata(c["r5"].parent / "et_r5_occh_activity.dta", convert_categoricals=False)
    mr = a5.merge(r5, on="CHILDCODE")
    mr = mr[mr.ACTR5 == mr.ACTMSTR5].drop_duplicates("CHILDCODE")
    days5 = mr.ACTDYMTR5.where(mr.ACTDYMTR5.between(1, 31))
    hrs5 = mr.ACTHRSR5.where(mr.ACTHRSR5.between(1, 24))
    mult5 = np.select([mr.HWPAIDR5 == 1, mr.HWPAIDR5 == 2, mr.HWPAIDR5 == 3, mr.HWPAIDR5 == 4, mr.HWPAIDR5 == 5],
                      [hrs5 * days5, days5, W, 1.0, 1 / 12], np.nan)
    e5 = pd.DataFrame({"childid": mr.CHILDCODE.map(cid), "act": mr.ACTR5, "owner": mr.ACTOWNR5,
                       "cash": mr.PYMRECR5.isin(m198.CASH_CODES), "earn": mr.ERNCSHR5.where(mr.ERNCSHR5 > 0) * mult5})
    r7 = pd.read_stata(c["r7"], convert_categoricals=False,
                       columns=["childid", "typwrk12r7", "employer12r7", "frmpymtn12r7", "ntearncsh12r7", "prdpymnt12r7",
                                "wrkdys12r7", "wrkwks12r7", "wrkhrs12r7", "ownbsnr7", "bsnincmr7"])
    days7 = r7.wrkdys12r7.where(r7.wrkdys12r7.between(1, 7)) * r7.wrkwks12r7.where(r7.wrkwks12r7.between(1, 5))
    hrs7 = r7.wrkhrs12r7.where(r7.wrkhrs12r7.between(1, 24))
    p = r7.prdpymnt12r7
    mult7 = np.select([p == 1, p == 2, p == 3, p == 4, p == 5, p == 7], [hrs7 * days7, days7, W, 1.0, 1 / 12, F], np.nan)
    e7 = pd.DataFrame({"childid": r7.childid, "act": r7.typwrk12r7, "owner": r7.employer12r7,
                       "cash": r7.frmpymtn12r7.isin(m198.CASH_CODES), "earn": r7.ntearncsh12r7.where(r7.ntearncsh12r7 > 0) * mult7 / defl,
                       "earn_nominal_monthly": r7.ntearncsh12r7.where(r7.ntearncsh12r7 > 0) * mult7,
                       "bsn_income_annual": r7.bsnincmr7.where(r7.bsnincmr7 > 0), "owns_bsn": r7.ownbsnr7})
    return defl, e5, e7


GROUPS = {
    "G0_paid_employees": lambda e: e.owner.isin(m198.EMPLOYEE_CODES) & e.cash,
    "G1_own_account_nonfarm": lambda e: e.act.isin([8, 9, 10, 11]) & (e.owner == 6) & e.cash,
    "G2_own_account_all": lambda e: (e.owner == 6) & e.cash,
    "G3_all_earners": lambda e: e.cash,
}


def group_stats(df_obs, e5, e7, sel):
    cells = {}
    out = {}
    for yc, e in ((0, e5), (1, e7)):
        base = df_obs[(df_obs.yc == yc) & (df_obs.observed22 == 1)][["childid", "site", "female", "work12"]]
        m = base.merge(e, on="childid", how="left")
        ing = sel(m).fillna(False).astype(bool) & (m.work12 == 1)
        m["in_group"] = ing.astype(float)
        m["learn"] = np.log(m.earn.where(ing & (m.earn > 0)))
        cells[yc] = m
        w = m[m.learn.notna()]
        lab = "OC22_2016" if yc == 0 else "YC22_2023_in_2016_birr"
        out[lab] = {"n_observed": int(len(m)), "share_in_group_pct": float(100 * m.in_group.mean()), "n_with_earnings": int(len(w)),
                    "median_monthly": float(np.exp(w.learn.median())) if len(w) else None,
                    "p25": float(np.exp(w.learn.quantile(.25))) if len(w) else None, "p75": float(np.exp(w.learn.quantile(.75))) if len(w) else None}
    both = pd.concat([cells[0].assign(yc=0), cells[1].assign(yc=1)], ignore_index=True)
    out["share_gap_pp"] = m198.jk(both, lambda dd: dd[dd.yc == 1].in_group.mean() - dd[dd.yc == 0].in_group.mean())
    g = m198.jk(both, lambda dd: dd[dd.yc == 1].learn.dropna().mean() - dd[dd.yc == 0].learn.dropna().mean())
    out["mean_log_gap"] = {k: (v / 100 if k in ("est_pp", "se_pp") else ([x / 100 for x in v] if k == "ci_pp" else v)) for k, v in g.items()}
    out["median_log_gap"] = float(np.log(out["YC22_2023_in_2016_birr"]["median_monthly"]) - np.log(out["OC22_2016"]["median_monthly"]))
    s0, s1 = cells[0].in_group.mean(), cells[1].in_group.mean()
    hi, lo = (0, 1) if s0 > s1 else (1, 0)
    ptrim = (max(s0, s1) - min(s0, s1)) / max(s0, s1)
    wh = np.sort(cells[hi].learn.dropna().to_numpy())
    k = int(np.floor(ptrim * len(wh)))
    lo_mean, up_mean = wh[: len(wh) - k].mean(), wh[k:].mean()
    wl = cells[lo].learn.dropna().mean()
    bounds = [wl - up_mean, wl - lo_mean] if hi == 0 else [lo_mean - wl, up_mean - wl]
    out["trimming_bounds_log_gap"] = {"trim_fraction": float(ptrim), "trimmed_group": "OC" if hi == 0 else "YC", "bounds": [float(b) for b in bounds]}
    return out


def main():
    df_obs = gb.build("Ethiopia")
    defl, e5, e7 = frames()
    res = {"prespecified_in_docstring": True, "deflator_2016_to_2023": defl}
    for name, sel in GROUPS.items():
        res[name] = group_stats(df_obs, e5, e7, sel)

    pub = json.loads((OUT / "causal_why_2026_11_20.json").read_text())["S3_price_quantity_Ethiopia"]
    g0 = res["G0_paid_employees"]
    gate = {"median_OC": [g0["OC22_2016"]["median_monthly"], pub["OC22_2016"]["median_monthly"]],
            "median_YC": [g0["YC22_2023_in_2016_birr"]["median_monthly"], pub["YC22_2023_in_2016_Birr"]["median_monthly"]],
            "log_gap": [g0["mean_log_gap"]["est_pp"], pub["mean_log_wage_gap"]["est_pp"]]}
    gate["pass"] = bool(all(abs(a - b) < 1e-9 for a, b in gate.values()))
    res["gate_reproduces_198_S3"] = gate
    assert gate["pass"], gate

    # validation of the Round 7 net-earnings measure against annual business income after expenses
    v = e7[(e7.owner == 6) & e7.earn_nominal_monthly.notna() & e7.bsn_income_annual.notna()].copy()
    ratio = v.bsn_income_annual / (12 * v.earn_nominal_monthly)
    res["R7_validation_business_owners"] = {
        "n": int(len(v)), "median_ratio_annual_income_to_12x_monthly_net": float(ratio.median()),
        "share_within_factor_2": float(((ratio >= 0.5) & (ratio <= 2)).mean()),
        "spearman": float(stats.spearmanr(v.bsn_income_annual, v.earn_nominal_monthly).statistic) if len(v) > 5 else None}

    (OUT / "self_employment_earnings_2026_11_24.json").write_text(json.dumps(res, indent=1, default=float))
    for name in GROUPS:
        r = res[name]
        print(f"{name:26s} share OC {r['OC22_2016']['share_in_group_pct']:5.1f}% YC {r['YC22_2023_in_2016_birr']['share_in_group_pct']:5.1f}% | "
              f"n earn {r['OC22_2016']['n_with_earnings']:3d}/{r['YC22_2023_in_2016_birr']['n_with_earnings']:3d} | median {r['OC22_2016']['median_monthly']:7.0f} -> "
              f"{r['YC22_2023_in_2016_birr']['median_monthly']:7.0f} | mean log gap {r['mean_log_gap']['est_pp']:+.2f} "
              f"[{r['mean_log_gap']['ci_pp'][0]:+.2f}, {r['mean_log_gap']['ci_pp'][1]:+.2f}] p={r['mean_log_gap']['p_t']:.3f} | "
              f"bounds [{r['trimming_bounds_log_gap']['bounds'][0]:+.2f}, {r['trimming_bounds_log_gap']['bounds'][1]:+.2f}] (trim {r['trimming_bounds_log_gap']['trimmed_group']} {r['trimming_bounds_log_gap']['trim_fraction']:.2f})")
    print("gate:", gate["pass"], "| R7 validation:", res["R7_validation_business_owners"])


if __name__ == "__main__":
    main()
