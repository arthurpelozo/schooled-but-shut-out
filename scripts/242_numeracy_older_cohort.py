"""Does numeracy at 15 predict who kept work between 22 and 29 in the older cohort? (ANALYSIS_LOG #88; written 27 Nov 2026
BEFORE the estimates were computed.) Post hoc: suggested in the pre-submission review as an out-of-sample check on the
numeracy contrast, using the older cohort's own exposure to the 2016-23 period.
Sample: older-cohort members working (any work in the last 12 months) at 22, interviewed in person at 29, by country.
Outcome: not working at 29 (job loss). Statistic: job loss among the bottom half of the within-cohort maths rank at 15
minus job loss among the top half, within each country, and Ethiopia minus each comparison country. Site jackknife,
t(G-1); independent-country standard errors for the cross-country differences. Both sexes pooled (men alone are reported
too; samples are small).
Reading: if numeracy protected during the shock, Ethiopia's low-minus-high maths gap in job loss should be positive and
larger than India's and Peru's. Older-cohort maths at 15 is interpolated from ages 12 and 19 where the score at 15 is
missing (as in the robustness specification of script 180), so the contrast is noisier than in the younger cohort.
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


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")


def panel(country):
    df = gb.build(country)
    oc = df[(df.yc == 0) & (df.observed22 == 1)].copy()
    oc["mrank"] = oc.math_interp.rank(pct=True)
    oc = oc[["childid", "site", "female", "work12", "mrank"]].rename(columns={"work12": "work22"})
    con = pd.read_stata(gb.CON / gb.COUNTRY[country]["con"], convert_categoricals=False)
    g7 = gb.COUNTRY[country]
    o = pd.read_stata(g7["r7"].parent / g7["r7"].name.replace("ycch", "occh"), convert_categoricals=False)
    w29 = pd.DataFrame({"childid": o.childid, "work29": (o[["lst12frmr7", "lst12nhsr7", "lst12bsnr7"]] == 1).any(axis=1).astype(float)})
    c29 = con[(con.yc == 0) & (con["round"] == 7) & (con.inround == 1)][["childid"] + (["in_phone_r7"] if "in_phone_r7" in con else [])]
    if "in_phone_r7" in c29:
        c29 = c29[c29.in_phone_r7 != 1]
    p = oc.merge(c29[["childid"]], on="childid").merge(w29, on="childid")
    p = p[(p.work22 == 1) & p.mrank.notna()].copy()
    p["lost"] = (p.work29 == 0).astype(float)
    p["lowm"] = (p.mrank < 0.5).astype(int)
    return p


def jk(d, f):
    sites = sorted(d.site.unique()); est = f(d)
    th = np.array([f(d[d.site != s]) for s in sites]); G = len(sites)
    se = float(np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2))); q = stats.t.ppf(0.975, G - 1)
    return {"est": float(est), "se": se, "ci": [float(est - q * se), float(est + q * se)], "p": float(2 * stats.t.sf(abs(est / se), G - 1)), "G": G}


def main():
    warnings.filterwarnings("ignore")
    gap = lambda z: 100 * (z[z.lowm == 1].lost.mean() - z[z.lowm == 0].lost.mean())
    res = {"prespecified_in_docstring": True, "post_hoc": True}
    for country in ("Ethiopia", "India", "Peru"):
        p = panel(country)
        res[country] = {"n": int(len(p)), "job_loss_pct": float(100 * p.lost.mean()),
                        "low_minus_high_maths_all": jk(p, gap), "low_minus_high_maths_men": jk(p[p.female == 0], gap),
                        "job_loss_low_high_pct": [float(100 * p[p.lowm == 1].lost.mean()), float(100 * p[p.lowm == 0].lost.mean())]}
    for c in ("India", "Peru"):
        for s in ("all", "men"):
            a, b = res["Ethiopia"][f"low_minus_high_maths_{s}"], res[c][f"low_minus_high_maths_{s}"]
            d = a["est"] - b["est"]; se = float(np.hypot(a["se"], b["se"]))
            res[f"Ethiopia_minus_{c}_{s}"] = {"est": d, "se": se, "ci": [d - 1.96 * se, d + 1.96 * se], "p": float(2 * stats.norm.sf(abs(d / se)))}
    (OUT / "numeracy_older_cohort_2026_11_27.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
