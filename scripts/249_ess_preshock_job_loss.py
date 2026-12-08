"""Ethiopian pre-shock benchmark for job loss among young working adults, from the ESS panel (ANALYSIS_LOG #99; written
8 Dec 2026 BEFORE any job-loss estimate below was computed; only the codebook (variable and value labels), the Basic
Information Documents and the two survey reports were read first). Post hoc relative to the original design: added after
the 7 Dec review to give the Young Lives older cohort's men's job loss between 22 and 29 (2016 -> 2023; 10.2 percent on
the 12-month item, 15.7 on the last-week items) an Ethiopian benchmark from before the shocks, which the paper so far
takes from India and Peru.

Data. Ethiopia Socioeconomic Survey panel: wave 1 (ERSS 2011/12, rural areas and small towns; household visit Jan-Mar
2012), wave 2 (ESS 2013/14; adds medium and large towns; Feb-Apr 2014), wave 3 (ESS 2015/16; Feb-Mar 2016), all in the
same post-harvest season. Households were tracked if they moved within Ethiopia; when a household split, only the part
with the wave-1 head was followed, so members who left are not interviewed, but the roster records why they left and,
for some, whether they found work. individual_id (wave 1) and individual_id2 (wave 2) link people across waves.

Work. The labour module is the same in the three waves. Own-farm and own-business work are asked only for the last 7 days
(hours); wage work, PSNP work and other casual work also for the last 12 months.
  W7: any hours in the last 7 days in household agriculture, a household non-farm enterprise, casual/part-time/temporary
      work or wage work (q04-q07 > 0; script 207's at-work measure); the counterpart of the Young Lives last-week items.
  WB (primary): W7, or in the last 12 months a job for wage/salary/commission/casual pay (q09 = 1), PSNP work (q31 = 1) or
      other casual work (q34 = 1); the closest available counterpart of the Young Lives 12-month item. It still misses
      own-farm and own-business work outside the reference week, so it undercounts work and OVERSTATES job loss relative
      to the Young Lives item.

Gates (replicate the published reports first; weighted by the household weight; members aged 7+ marked for the labour
module; tolerance 0.5 pp):
  G1 wave 1 report, Table 6.3, men, any time on agricultural activities in the past 7 days: all 67.7, rural 68.1,
     ages 15-64 72.1; Table 6.4, men, any time on non-farm enterprise activities: all 16.6.
  G2 wave 2 report, Table 6.3, men: country 56.2, rural 63.4, ages 15-64 58.2; Table 6.4, men: country 6.5.
  If a gate fails, the script stops and the discrepancy is investigated before any job-loss number is read.
  Amendment (8 Dec 2026, after the first gate run and before any job-loss number was computed). The rural cells reproduce
  exactly: all 16 rural cells of Tables 6.3 and 6.4 (men and women; all ages, 7-14, 15-64, 65+) match within 0.1 pp in
  both waves. The town cells and the all-area rows do not (wave 1 small-town men, agriculture: 22.0 against 19.4; wave 1
  all men 65.9 against 67.7; wave 2 country men 53.2 against 56.2). The reports' all-area rows imply a town population
  share of about 1 percent in wave 1 and 13 percent in wave 2, against 5.1 and 20.6 percent with the released weights, so
  the town weights (and some town records) were revised after the reports were written. The gate is therefore the 32
  rural cells (tolerance 0.5 pp); town cells and all-area rows are reported, not asserted. Because the town weights are
  the part that could not be checked, every job-loss estimate is also reported for rural areas alone, and the reading
  rule below must hold both for the area the wave covers and for rural areas.
  Second amendment (same day, after a linkage check that counted follow-up statuses and before any job-loss number was
  computed). Wave-1 ids carried into wave 3 agree with the wave-2 links for 99.95 percent of people. But 35 percent of
  base men aged 22-25 left the household between waves 1 and 3 (mostly for work, marriage, their own home or study), and
  Young Lives follows movers. So the observed-only estimate is not enough on its own: the reading category is the most
  conservative (the highest number) of four versions: observed-only and roster-item, each for the area the wave covers
  and for rural areas.

Job loss. Among people working at the base wave (on a given measure), the share not working at the follow-up wave on the
same measure.
  Spans: S13 wave 1 -> wave 3 (about 4 years; rural areas and small towns); S23 wave 2 -> wave 3 (about 2 years; all
  areas); S12 wave 1 -> wave 2 (about 2 years).
  Ages at base (base roster): A primary, men 22-25 (the Young Lives older cohort's men were 22 in 2016 and 29 in 2023; S13
  covers ages 22-25 -> 26-29). C calibration, men 18-20 at wave 2: S23 covers 2014 -> 2016, the same years and ages as the
  Young Lives older cohort's 19 -> 22 span (9.2 percent on its 12-month item). Women and both sexes: secondary.
Attrition. Base workers are classified at follow-up as observed (still a member, labour module answered), left the
  household alive (reason recorded), died, missing from a re-interviewed household, or lost with the household. Primary
  estimate on the observed; bounds count leavers as all not working (upper) and all working (lower); a third version uses
  the roster item 'has [NAME] found work or started work?' where answered (yes = working, no = not working). Deaths are
  excluded.
Inference. Base-wave household weights (pw, pw2), EA-clustered linearised standard errors (script 207's wm), normal 95%
  intervals; unweighted rates as a check. Differences with Young Lives: independent samples, normal standard errors.
Reading rule (fixed now). WB undercounts work, so ESS job loss on WB is an upper bound for a Young Lives-comparable rate.
  (1) If S13 job loss for men 22-25 on WB lies below the Young Lives 22 -> 29 rate (10.2) with its upper 95% limit, the
      paper may say that Ethiopian men of these ages lost work less often before the shocks, which supports the period
      reading with domestic data.
  (2) If the point estimate lies below 10.2 but the interval includes it, the benchmark points the same way but does not
      settle it.
  (3) If it lies at or above 10.2, the domestic benchmark cannot separate normal churn from measurement; the paper says so
      and keeps India and Peru as the benchmark. The calibration C shows how far the ESS measure inflates job loss
      relative to Young Lives in the same pre-shock years; the ratio is reported, not used to adjust the headline.
  The two-year spans show whether the rate grows with the span; no annualisation is used for the reading. Because the
  reports' non-farm enterprise rate falls sharply between waves 1 and 2 (a possible break in that item), all rates are
  also reported on both measures without the non-farm enterprise item (q05) as a check.
Licensed microdata: aggregates only.
"""
from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
W1 = ROOT / "data_raw/restricted/lsms_ess1/extracted_w1"
W2 = ROOT / "data_raw/restricted/lsms_ess2/extracted_w2"
W3 = ROOT / "data_raw/restricted/lsms_ess3/extracted_w3/Household"
LAB = ["hh_s4q01", "hh_s4q04", "hh_s4q05", "hh_s4q06", "hh_s4q07", "hh_s4q09", "hh_s4q31", "hh_s4q34"]
DEAD = 11
TOL = 0.5


def rd(path, cols):
    return pd.read_stata(path, convert_categoricals=False, columns=cols)


def key(s):
    """individual / household ids as clean strings (they are stored as strings or doubles depending on the wave)."""
    if pd.api.types.is_numeric_dtype(s):
        return s.map(lambda x: None if pd.isna(x) else str(int(x)))
    return s.astype(str).str.strip().replace({"": None, "nan": None, "None": None})


def work_measures(l):
    marked = l.hh_s4q01.astype(str).str.strip().str.upper().isin(["X", "1", "1.0"])
    h = l[["hh_s4q04", "hh_s4q05", "hh_s4q06", "hh_s4q07"]].apply(pd.to_numeric, errors="coerce").fillna(0) > 0
    yr = (l[["hh_s4q09", "hh_s4q31", "hh_s4q34"]] == 1).any(axis=1)
    o = pd.DataFrame(index=l.index)
    o["marked"] = marked
    o["ag"] = h.hh_s4q04.astype(float)
    o["nfe"] = h.hh_s4q05.astype(float)
    o["w7"] = h.any(axis=1).astype(float)
    o["wb"] = (h.any(axis=1) | yr).astype(float)
    o["w7x"] = h[["hh_s4q04", "hh_s4q06", "hh_s4q07"]].any(axis=1).astype(float)
    o["wbx"] = (h[["hh_s4q04", "hh_s4q06", "hh_s4q07"]].any(axis=1) | yr).astype(float)
    return o


MEAS = ("wb", "w7", "wbx", "w7x")


# ----------------------------------------------------------------------------- waves
def wave1():
    r = rd(W1 / "sect1_hh_w1.dta", ["household_id", "individual_id", "ea_id", "rural", "pw", "hh_s1q03", "hh_s1q04_a"])
    l = rd(W1 / "sect4_hh_w1.dta", ["household_id", "individual_id"] + LAB)
    d = r.merge(l, on=["household_id", "individual_id"], how="left")
    o = pd.DataFrame({"hid": key(d.household_id), "iid": key(d.individual_id), "ea": key(d.ea_id), "w": d.pw.astype(float),
                      "male": (d.hh_s1q03 == 1).astype(float), "age": pd.to_numeric(d.hh_s1q04_a, errors="coerce"),
                      "area": np.where(d.rural == 1, "rural", "small town")})
    return pd.concat([o, work_measures(d)], axis=1)


def wave2():
    r = rd(W2 / "sect1_hh_w2.dta", ["household_id", "household_id2", "individual_id", "individual_id2", "ea_id2", "rural", "pw2",
                                    "hh_s1q03", "hh_s1q04_a", "hh_s1q04h", "hh_s1q04c", "hh_s1q22", "hh_s1q31"])
    l = rd(W2 / "sect4_hh_w2.dta", ["household_id2", "individual_id2"] + LAB)
    d = r.merge(l, on=["household_id2", "individual_id2"], how="left")
    age = pd.to_numeric(d.hh_s1q04h, errors="coerce").fillna(pd.to_numeric(d.hh_s1q04_a, errors="coerce"))
    o = pd.DataFrame({"hid1": key(d.household_id), "hid": key(d.household_id2), "iid1": key(d.individual_id), "iid": key(d.individual_id2),
                      "ea": key(d.ea_id2), "w": d.pw2.astype(float), "male": (d.hh_s1q03 == 1).astype(float), "age": age,
                      "area": d.rural.map({1: "rural", 2: "small town", 0: "small town", 3: "large town"}),
                      "member": d.hh_s1q04c, "why_left": d.hh_s1q22, "found_work": d.hh_s1q31})
    return pd.concat([o, work_measures(d)], axis=1)


def wave3():
    r = rd(W3 / "sect1_hh_w3.dta", ["household_id", "household_id2", "individual_id", "individual_id2", "rural", "hh_s1q03", "hh_s1q04a",
                                    "hh_s1q04c", "hh_s1q22", "hh_s1q31"])
    l = rd(W3 / "sect4_hh_w3.dta", ["household_id2", "individual_id2"] + LAB)
    d = r.merge(l, on=["household_id2", "individual_id2"], how="left")
    o = pd.DataFrame({"hid1": key(d.household_id), "hid": key(d.household_id2), "iid1": key(d.individual_id), "iid": key(d.individual_id2),
                      "member": d.hh_s1q04c, "why_left": d.hh_s1q22, "found_work": d.hh_s1q31,
                      "age": pd.to_numeric(d.hh_s1q04a, errors="coerce")})
    return pd.concat([o, work_measures(d)], axis=1)


# ----------------------------------------------------------------------------- statistics
def wm(g, y):
    g = g.dropna(subset=[y])
    w = g.w.to_numpy(float); v = g[y].to_numpy(float)
    if len(g) == 0:
        return {"pct": None, "n": 0}
    m = np.sum(w * v) / np.sum(w)
    s = pd.Series(w * (v - m)).groupby(g.ea.to_numpy()).sum().to_numpy(); G = len(s)
    out = {"pct": float(100 * m), "n": int(len(g)), "clusters": int(G), "unweighted_pct": float(100 * v.mean())}
    if len(g) >= 30 and G >= 10:
        se = np.sqrt(G / (G - 1) * np.sum(s ** 2)) / np.sum(w)
        out.update({"se": float(100 * se), "ci": [float(100 * (m - 1.96 * se)), float(100 * (m + 1.96 * se))]})
    return out


def diff(a, b):
    """a minus b, independent samples, normal."""
    if a.get("se") is None or b.get("se") is None:
        return None
    d = a["pct"] - b["pct"]; se = float(np.hypot(a["se"], b["se"]))
    return {"diff_pp": float(d), "ci": [float(d - 1.96 * se), float(d + 1.96 * se)], "p": float(2 * stats.norm.sf(abs(d / se)))}


# ----------------------------------------------------------------------------- gates
# published cells: (activity, sex, area) -> [all ages, 7-14, 15-64, 65+]; Tables 6.3 (ag) and 6.4 (nfe) of the reports
PUB = {
    "w1": {("ag", "M", "rural"): [68.1, 61.3, 72.6, 61.0], ("ag", "F", "rural"): [48.8, 43.6, 52.5, 30.3],
           ("nfe", "M", "rural"): [16.4, 9.3, 20.2, 18.4], ("nfe", "F", "rural"): [22.2, 13.3, 26.7, 25.4],
           ("ag", "M", "small town"): [19.4, 15.5, 20.6, 26.6], ("ag", "F", "small town"): [13.8, 4.7, 17.1, 22.1],
           ("nfe", "M", "small town"): [37.1, 19.6, 44.0, 37.8], ("nfe", "F", "small town"): [51.4, 36.1, 58.5, 38.1],
           ("ag", "M", "all"): [67.7, 61.0, 72.1, 60.8], ("ag", "F", "all"): [48.4, 43.3, 52.1, 30.2],
           ("nfe", "M", "all"): [16.6, 9.4, 20.4, 18.5], ("nfe", "F", "all"): [22.5, 13.5, 27.0, 25.5]},
    "w2": {("ag", "M", "rural"): [63.4, 56.0, 68.1, 59.4], ("ag", "F", "rural"): [43.6, 39.6, 47.0, 25.4],
           ("nfe", "M", "rural"): [5.2, 1.8, 7.5, 2.9], ("nfe", "F", "rural"): [5.6, 2.0, 7.5, 4.6],
           ("ag", "M", "small town"): [16.7, 20.5, 14.9, 21.0], ("ag", "F", "small town"): [17.6, 13.8, 19.1, 20.1],
           ("nfe", "M", "small town"): [21.0, 5.8, 26.5, 28.2], ("nfe", "F", "small town"): [23.5, 7.2, 30.2, 22.8],
           ("ag", "M", "large town"): [6.3, 6.1, 6.3, 7.6], ("ag", "F", "large town"): [4.0, 3.1, 4.1, 6.0],
           ("nfe", "M", "large town"): [14.9, 2.2, 17.9, 10.9], ("nfe", "F", "large town"): [11.6, 3.4, 13.6, 5.6],
           ("ag", "M", "all"): [56.2, 52.5, 58.2, 55.7], ("ag", "F", "all"): [37.7, 36.5, 39.3, 22.7],
           ("nfe", "M", "all"): [6.5, 1.9, 9.2, 3.6], ("nfe", "F", "all"): [6.6, 2.2, 8.8, 4.9]}}
AGES = (("all", 7, 200), ("7_14", 7, 14), ("15_64", 15, 64), ("65_plus", 65, 200))


def gates(w1, w2):
    out = {}
    for lab, d in (("w1", w1), ("w2", w2)):
        d = d[d.marked & (d.age >= 7)]
        cells = []
        for (act, sex, area), vals in PUB[lab].items():
            g = d[d.male == (1 if sex == "M" else 0)]
            if area != "all":
                g = g[g.area == area]
            for (al, lo, hi), p in zip(AGES, vals):
                c = wm(g[g.age.between(lo, hi)], act)["pct"]
                cells.append({"activity": act, "sex": sex, "area": area, "ages": al, "computed": c, "published": p,
                              "gap": c - p, "asserted": area == "rural", "ok": bool(abs(c - p) <= TOL)})
        share = d.groupby("area").w.sum() / d.w.sum()
        out[lab] = {"cells": cells, "rural_cells_ok": all(x["ok"] for x in cells if x["asserted"]),
                    "max_abs_gap_rural": max(abs(x["gap"]) for x in cells if x["asserted"]),
                    "max_abs_gap_towns_and_all": max(abs(x["gap"]) for x in cells if not x["asserted"]),
                    "town_share_released_weights": float(1 - share.get("rural", 0))}
    return out


# ----------------------------------------------------------------------------- panel
def follow(base, fol, mid=None, link="iid"):
    """status at follow-up and work measures for each base person.
    base: base-wave frame (iid = base-wave individual id); fol: follow-up frame, linked on the base-wave id column
    (iid1 for wave-1 ids, iid for wave-2 ids); mid: wave 2 when following wave-1 people to wave 3 (leavers before wave 2)."""
    b = base.copy()
    fcol = "iid1" if link == "iid1" else "iid"
    f = fol.dropna(subset=[fcol]).drop_duplicates(fcol).set_index(fcol)
    b["status"] = "household lost"
    hh_back = set(fol.hid1.dropna()) if link == "iid1" else set(fol.hid.dropna())
    if link == "iid1":
        # wave-2 hids of the follow-up are wave-2 ids; wave-1 hids are in hid1
        b.loc[b.hid.isin(hh_back), "status"] = "missing from roster"
    else:
        b.loc[b.hid.isin(hh_back), "status"] = "missing from roster"
    for c in ("why_left", "found_work") + tuple(f"{m}_f" for m in MEAS):
        b[c] = np.nan
    if mid is not None:
        mm = mid.dropna(subset=["iid1"]).drop_duplicates("iid1").set_index("iid1")
        left_mid = mm.index[(mm.member == 2)]
        sel = b.iid.isin(left_mid)
        b.loc[sel, "status"] = "left"
        b.loc[sel, "why_left"] = b.loc[sel, "iid"].map(mm.why_left)
        b.loc[sel, "found_work"] = b.loc[sel, "iid"].map(mm.found_work)
    pres = b.iid.isin(f.index) & (b.status != "left")
    fi = f.reindex(b.loc[pres, "iid"])
    left_now = (fi.member == 2).to_numpy()
    idx = b.index[pres]
    b.loc[idx[left_now], "status"] = "left"
    b.loc[idx[left_now], "why_left"] = fi.why_left.to_numpy()[left_now]
    b.loc[idx[left_now], "found_work"] = fi.found_work.to_numpy()[left_now]
    stay = ~left_now
    obs = stay & fi.marked.to_numpy()
    b.loc[idx[stay], "status"] = "member, no labour module"
    b.loc[idx[obs], "status"] = "observed"
    for m in MEAS:
        b.loc[idx[obs], f"{m}_f"] = fi[m].to_numpy()[obs]
    b.loc[(b.status == "left") & (b.why_left == DEAD), "status"] = "died"
    return b


def job_loss(b, meas):
    """estimates among base workers on measure meas (b already restricted to the age-sex group, marked at base)."""
    w = b[b[meas] == 1].copy()
    counts = w.status.value_counts().to_dict()
    o = w[w.status == "observed"].copy(); o["lost"] = 1 - o[f"{meas}_f"]
    lv = w[w.status == "left"].copy()
    res = {"observed": wm(o, "lost"), "status_counts": {k: int(v) for k, v in counts.items()}}
    up = pd.concat([o[["w", "ea", "lost"]], lv[["w", "ea"]].assign(lost=1.0)])
    lo = pd.concat([o[["w", "ea", "lost"]], lv[["w", "ea"]].assign(lost=0.0)])
    fw = lv[lv.found_work.isin([1, 2])].assign(lost=lambda z: (z.found_work == 2).astype(float))
    q31 = pd.concat([o[["w", "ea", "lost"]], fw[["w", "ea", "lost"]]])
    res["leavers_not_working"] = wm(up, "lost")
    res["leavers_working"] = wm(lo, "lost")
    res["leavers_by_roster_item"] = {**wm(q31, "lost"), "leavers_with_item": int(len(fw)), "leavers": int(len(lv))}
    res["leaver_reasons"] = {str(int(k)): int(v) for k, v in lv.why_left.value_counts().items() if pd.notna(k)}
    return res


def main():
    w1, w2, w3 = wave1(), wave2(), wave3()
    res = {"prespecified_in_docstring": True, "post_hoc": True}
    G = gates(w1, w2)
    res["gates"] = {k: {kk: vv for kk, vv in v.items()} for k, v in G.items()}
    for lab, g in G.items():
        print(f"gate {lab}: rural cells ok {g['rural_cells_ok']} (max gap {g['max_abs_gap_rural']:.2f} pp); towns and all-area rows"
              f" max gap {g['max_abs_gap_towns_and_all']:.2f} pp; town share with released weights {g['town_share_released_weights']:.3f}")
    assert all(g["rural_cells_ok"] for g in G.values()), "a published rural cell is not reproduced; stop and investigate"

    # base frames: marked for the labour module at base
    b1 = w1[w1.marked].copy()
    b2 = w2[w2.marked].rename(columns={"iid": "iid_w2"}).copy()
    b2["iid"] = b2.iid_w2
    spans = {"S13": (b1, w3, w2, "iid1"), "S12": (b1, w2, None, "iid1"), "S23": (b2, w3, None, "iid")}
    groups = {"A_men_22_25": lambda z: (z.male == 1) & z.age.between(22, 25),
              "men_18_20": lambda z: (z.male == 1) & z.age.between(18, 20),
              "women_22_25": lambda z: (z.male == 0) & z.age.between(22, 25),
              "both_22_25": lambda z: z.age.between(22, 25)}
    areas = {"covered": lambda z: z.area.notna(), "rural": lambda z: z.area == "rural"}
    out = {}
    for sp, (base, fol, mid, link) in spans.items():
        f = follow(base, fol, mid=mid, link=link)
        out[sp] = {}
        for al, af in areas.items():
            out[sp][al] = {}
            for gl, gf in groups.items():
                g = f[gf(f) & af(f)]
                out[sp][al][gl] = {m: job_loss(g, m) for m in MEAS}
                out[sp][al][gl]["n_base"] = int(len(g))
        if sp == "S23":
            g = f[groups["A_men_22_25"](f)]
            out[sp]["men_22_25_wb_by_town_type"] = {a: job_loss(g[g.area == a], "wb")["observed"] for a in ("small town", "large town")}
    res["job_loss"] = out

    # Young Lives comparisons
    pw = json.loads((OUT / "pay_and_work_measurement_2026_11_24.json").read_text())["J_job_loss_men"]
    lw = json.loads((OUT / "prices_reweighting_and_capability_2026_11_30.json").read_text())["J_job_loss_validation"]["a_last_week_ET_men"]
    yl = {"ET_22_29_12m": pw["Ethiopia_22_29"], "ET_19_22_12m": pw["Ethiopia_19_22"], "IN_22_29_12m": pw["India_22_29"],
          "PE_22_29_12m": pw["Peru_22_29"], "ET_22_29_last_week": lw}
    yl = {k: {"pct": v["est"], "se": v.get("se"), "ci": v.get("ci")} for k, v in yl.items()}
    res["young_lives"] = yl
    cmp, cats = {}, {}
    ref = yl["ET_22_29_12m"]["pct"]
    for al in areas:
        A = out["S13"][al]["A_men_22_25"]
        for ver in ("observed", "leavers_by_roster_item"):
            cmp[f"S13_{al}_men_22_25_wb_{ver}_minus_YL_ET_22_29"] = diff(A["wb"][ver], yl["ET_22_29_12m"])
            r = A["wb"][ver]
            cats[f"{al}_{ver}"] = 1 if r["ci"][1] < ref else 2 if r["pct"] < ref else 3
        cmp[f"S13_{al}_men_22_25_w7_observed_minus_YL_ET_22_29_last_week"] = diff(A["w7"]["observed"], yl["ET_22_29_last_week"])
        cmp[f"S13_{al}_men_22_25_wb_observed_minus_YL_IN_22_29"] = diff(A["wb"]["observed"], yl["IN_22_29_12m"])
        C = out["S23"][al]["men_18_20"]["wb"]
        for ver in ("observed", "leavers_by_roster_item"):
            cmp[f"S23_{al}_men_18_20_wb_{ver}_minus_YL_ET_19_22"] = diff(C[ver], yl["ET_19_22_12m"])
            res.setdefault("calibration_ratio_ESS_over_YL_19_22", {})[f"{al}_{ver}"] = float(C[ver]["pct"] / yl["ET_19_22_12m"]["pct"])
    res["comparisons"] = cmp
    res["reading_categories"] = cats
    res["reading"] = {1: "1: below the Young Lives rate with its upper limit",
                      2: "2: point estimate below, interval includes the Young Lives rate",
                      3: "3: at or above the Young Lives rate; benchmark inconclusive"}[max(cats.values())]
    (OUT / "ess_preshock_job_loss_2026_12_08.json").write_text(json.dumps(res, indent=1, default=float))

    f = lambda r: (f"{r['pct']:.1f} [{r['ci'][0]:.1f}, {r['ci'][1]:.1f}] n={r['n']}" if r.get("ci") else f"{r.get('pct')} n={r.get('n')}")
    for sp in out:
        for al in areas:
            for gl in out[sp][al]:
                for m in MEAS:
                    j = out[sp][al][gl][m]
                    print(f"{sp} {al:7s} {gl:12s} {m:4s} obs {f(j['observed'])} | bounds {j['leavers_working']['pct']:.1f}-{j['leavers_not_working']['pct']:.1f}"
                          f" | roster {f(j['leavers_by_roster_item'])} | {j['status_counts']}")
    print("S23 men 22-25 by town type:", {a: v.get("pct") for a, v in out["S23"]["men_22_25_wb_by_town_type"].items()})
    print("YL", {k: round(v["pct"], 1) for k, v in yl.items()})
    for k, v in cmp.items():
        print(k, None if v is None else f"{v['diff_pp']:.1f} [{v['ci'][0]:.1f}, {v['ci'][1]:.1f}] p={v['p']:.3f}")
    print("calibration ratios", res["calibration_ratio_ESS_over_YL_19_22"])
    print("reading categories", cats, "->", res["reading"])


if __name__ == "__main__":
    main()
