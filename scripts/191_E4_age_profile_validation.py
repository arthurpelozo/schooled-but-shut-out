"""E4 validation: is the 'common age profile' assumption plausible in a pre-shock period?

Gate C attributed Ethiopia's 2016->2023 deterioration to a period shock under the assumption
that the Ethiopian age profile matches India and Peru. Test of that assumption on an earlier,
pre-shock window: the OC's 19 -> 22 change (R4 2013 -> R5 2016), same harmonised 12-month NEET
definition (household farm / for others / own account; enrolment = constructed `enrol`, Peru
full-time item), by country and sex. If Ethiopia's 19->22 profile resembles India's and Peru's,
the assumption gains support (for the adjacent age range). Aggregates only.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YL = ROOT / "data_raw/restricted/young_lives/extracted"
R4 = YL / "7931/UKDA-7931-stata/stata/stata13/r4_oc"
CON = YL / "9543/UKDA-9543-stata/stata/stata13"
B5 = YL / "8357/UKDA-8357-stata/stata/stata13"
OUT = ROOT / "results"
CFG = {
    "Ethiopia": dict(pre="ET", con="ethiopia_constructed_r1r7.dta", r4_long=R4 / "ethiopia/oc_ch/et_r4_occh_labourforce.dta",
                     r5=B5 / "ethiopia_r5/etoc_ch_anon/et_r5_occh_olderchild.dta", w5=["WRMM12R5", "WRNO12R5", "WROW12R5"], ft=None),
    "India": dict(pre="IN", con="india_constructed_r1r7.dta", r4=R4 / "india/oc_ch_anon/in_r4_occh_olderchild.dta", w4=["WRMM12R4", "WRNO12R4", "WROW12R4"],
                  r5=B5 / "india_r5/inoc_ch_anon/in_r5_occh_olderchild.dta", w5=["WRMM12R5", "WRNO12R5", "WROW12R5"], ft=None),
    "Peru": dict(pre="PE", con="peru_constructed_r1r7.dta", r4=R4 / "peru/ch_oc/pe_r4_occh_olderchild.dta", w4=["W12MEMR4", "W12NOMR4", "W12OWNR4"],
                 r5=B5 / "peru_r5/pe_oc_ch_anon/pe_r5_occh_olderchild.dta", w5=["W12MEMR5", "W12NOMR5", "W12OWNR5"], ft=("ENRSCHR4", "ENRSCHR5")),
}


def neet_round(cfg, rnd):
    cid = lambda x: cfg["pre"] + str(int(x)).zfill(6)
    con = pd.read_stata(CON / cfg["con"], convert_categoricals=False)
    c = con[(con.yc == 0) & (con["round"] == rnd) & (con.inround == 1)][["childid", "enrol", "chsex"]]
    if rnd == 4 and "r4_long" in cfg:
        lf = pd.read_stata(cfg["r4_long"], convert_categoricals=False)
        assert set(lf.WRKIDR4.dropna().unique()) <= {1, 2, 3}, "expected three work-activity rows"
        w = lf.assign(childid=lf.CHILDCODE.map(cid)).groupby("childid").WRK12MR4.apply(lambda s: float((s == 1).any())).rename("work12").reset_index()
        raw = None
    else:
        raw = pd.read_stata(cfg["r4"] if rnd == 4 else cfg["r5"], convert_categoricals=False)
        cols = cfg["w4"] if rnd == 4 else cfg["w5"]
        w = pd.DataFrame({"childid": raw.CHILDCODE.map(cid), "work12": (raw[cols] == 1).any(axis=1).astype(float)})
    if cfg["ft"]:
        item = cfg["ft"][0] if rnd == 4 else cfg["ft"][1]
        w = w.merge(pd.DataFrame({"childid": raw.CHILDCODE.map(cid), "enr": (raw[item] == 1).astype(float).where(raw[item].isin([0, 1, 2]))}), on="childid")
    m = c.merge(w, on="childid", how="left")
    if "enr" not in m:
        m["enr"] = (m.enrol == 1).astype(float).where(m.enrol.notna() & (m.enrol < 77))
    m["neet"] = ((m.work12 == 0) & (m.enr == 0)).astype(float).where(m.work12.notna() & m.enr.notna())
    m["female"] = (m.chsex == 2).astype(float)
    return m


def main():
    out = {}
    for country, cfg in CFG.items():
        r4, r5 = neet_round(cfg, 4), neet_round(cfg, 5)
        both = r4[["childid", "neet", "female"]].merge(r5[["childid", "neet"]], on="childid", suffixes=("19", "22")).dropna()
        out[country] = {}
        for sex, f in (("all", None), ("female", 1.0), ("male", 0.0)):
            a = both if f is None else both[both.female == f]
            out[country][sex] = {"NEET19_2013": round(100 * a.neet19.mean(), 1), "NEET22_2016": round(100 * a.neet22.mean(), 1),
                                 "change_19_to_22": round(100 * (a.neet22.mean() - a.neet19.mean()), 1), "n_panel": int(len(a))}
    for sex in ("all", "female", "male"):
        ref = np.mean([out[c][sex]["change_19_to_22"] for c in ("India", "Peru")])
        out.setdefault("Ethiopia_minus_IN_PE_age_profile_19_22", {})[sex] = round(out["Ethiopia"][sex]["change_19_to_22"] - ref, 1)
    (OUT / "E4_age_profile_validation_2026_11_20.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
