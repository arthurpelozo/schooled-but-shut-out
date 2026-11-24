"""POST-HOC (labelled as such; written after seeing scripts 198-199) sensitivity of the subjective counterfactual.
ANALYSIS_LOG #33.

Why post hoc: X2(b) in script 199 shows that actual workers' 'would NOT have worked' answers include
implausible alternatives. Among OC men at 29 who would not have worked, 'other', 'care' and
'volunteer' account for 70%. This points to a misreading of the hypothetical by current workers. The
NEET's 'would have worked' answers pass a criterion check: 13.7% among those reporting conflict work
disruption vs 0.45% among those not.

P1  STE_neetonly: take only the actual NEET's counterfactual answers. Actual non-NEET keep their actual
    status (neet_cf := 0). STE = P(actual NEET and counterfactually working or studying).
P2  STE_neetwork: as P1, but only NEET -> work counts. 'Would be studying' is treated as possibly
    aspirational, given the 3% pass rate after the exam reform.
P3  Descriptive: E1 among YC who report neither household job loss in EC2013-2015 nor conflict work
    disruption. Endogenous: own reports may reflect own NEET status.
Report all three next to the pre-specified STE (198), as a range of readings; none replaces it.
Site jackknife t(19). Aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import warnings
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")
cw = load("cw", "198_causal_why.py")
sx = load("sx", "199_site_exposure_and_validity.py")
OUT = gb.OUT


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    res = {"label": "POST-HOC sensitivity; pre-specified estimates are in causal_why_2026_11_20.json"}
    for country in ("Ethiopia", "India", "Peru"):
        df = gb.build(country)
        sp = gc.main_spec(country); xc = sp.xcols
        d = gb.prepare(df, sp, "neet")
        d = d.merge(cw.counterfactual_vars(country, "yc")[["childid", "work_cf", "study_cf", "neet_cf"]], on="childid", how="left")
        d = d[(d.yc == 0) | d.neet_cf.notna()].copy()
        yc = d.yc == 1
        d["neet_cf_p1"] = np.where(yc, np.where(d.neet == 1, d.neet_cf, 0.0), np.nan)
        d["neet_cf_p2"] = np.where(yc, np.where(d.neet == 1, 1.0 - d.work_cf, 0.0), np.nan)
        d["gband"] = pd.cut(d.grade15, cw.GBANDS, labels=cw.GBAND_LABELS).astype(str)
        groups = {"all": None, "men": lambda z: z.female == 0, "women": lambda z: z.female == 1,
                  "urban15": lambda z: z.urban15 == 1, "rural15": lambda z: z.urban15 == 0}
        if country != "Peru":
            groups.update({f"grade15_{g}": (lambda z, g=g: z.gband == g) for g in cw.GBAND_LABELS})
        out = {}
        for gname, fn in groups.items():
            if fn is not None and int((yc & fn(d)).sum()) < 40:
                continue
            row = {"n_yc": int((yc & (fn(d) if fn else True)).sum()),
                   "E1": cw.jk(d, lambda dd, fn=fn: cw.resid_mean(dd, xc, "neet", "neet", fn))}
            for p in ("p1", "p2"):
                row[f"STE_{p}"] = cw.jk(d, lambda dd, fn=fn, p=p: (dd.neet - dd[f"neet_cf_{p}"])[(dd.yc == 1) & (fn(dd) if fn else True)].mean())
                row[f"E1_cf_{p}"] = cw.jk(d, lambda dd, fn=fn, p=p: cw.resid_mean(dd, xc, "neet", f"neet_cf_{p}", fn))
            row["share_of_E1"] = {p: (row[f"STE_{p}"]["est_pp"] / row["E1"]["est_pp"]) if abs(row["E1"]["est_pp"]) > 0.5 else None for p in ("p1", "p2")}
            out[gname] = row
        res[f"{country}_YC"] = out
        if country == "Ethiopia":
            fl = sx.shock_flags("Ethiopia", "yc")[["childid", "job", "conf"]]
            e = d.merge(fl, on="childid", how="left")
            e["unexposed"] = np.where(e.yc == 1, ((e.job == 0) & (e.conf == 0)).astype(float).where(e.job.notna() & e.conf.notna()), np.nan)
            res["P3_E1_by_own_reported_exposure"] = {
                lab: {"n_yc": int(((e.yc == 1) & (e.unexposed == v)).sum()),
                      "E1": cw.jk(e, lambda dd, v=v: cw.resid_mean(dd, xc, "neet", "neet", lambda z: z.unexposed == v))}
                for lab, v in (("unexposed_no_job_loss_no_conflict_work_disruption", 1.0), ("exposed_either", 0.0))}
    (OUT / "ste_posthoc_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    s = lambda x: f"{x['est_pp']:.1f} [{x['ci_pp'][0]:.1f},{x['ci_pp'][1]:.1f}]"
    for c in ("Ethiopia", "India", "Peru"):
        for g, r in res[f"{c}_YC"].items():
            print(c, g, r["n_yc"], "E1", s(r["E1"]), "| STE_p1", s(r["STE_p1"]), "E1cf_p1", s(r["E1_cf_p1"]), "| STE_p2", s(r["STE_p2"]), "E1cf_p2", s(r["E1_cf_p2"]))
    for k, v in res["P3_E1_by_own_reported_exposure"].items():
        print("P3", k, v["n_yc"], s(v["E1"]))


if __name__ == "__main__":
    main()
