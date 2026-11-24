"""Figure input: realised vs predicted NEET at 22 by decile of predicted risk (ANALYSIS_LOG #78; written 24 Nov 2026
BEFORE it was run). Descriptive visualisation of the pre-specified divergence E1; no new estimand and no new test.

For each country, the main specification of script 180 (same build, prepare and OC linear probability model with
baseline-site fixed effects) gives every young person a predicted NEET probability from the older cohort's relationship.
Young people of both cohorts are grouped into deciles of that prediction, with cut points from the older (reference)
cohort's distribution. [Deviation before any result was read: the first run used pooled cut points and stopped on the
cell-size rule (Peru's older cohort had 36 people in the lowest decile); reference-cohort cut points give equal older-cohort
cells, the natural choice for a calibration plot.] For each
decile and cohort the script reports the mean prediction, the realised NEET rate and a site-clustered standard error of
the realised rate.

Gate: the younger cohort's realised-minus-predicted gap, averaged over deciles with its own counts, must equal the
published Oaxaca-Blinder E1 (results/gateB_estimates_2026_11_20.csv, main, neet) to 1e-9 for every country.
Reading, stated before running: if the younger cohort lies above the 45-degree line in most deciles in Ethiopia and not
in India or Peru, the divergence is spread across the risk distribution rather than concentrated in one group.
Licensed microdata: decile aggregates only (every cell has at least 50 people).
"""
import csv
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
spec = importlib.util.spec_from_file_location("gb", ROOT / "scripts/180_gateB_divergence.py")
gb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gb)


def clustered_mean(y, g):
    """Mean of y with a cluster-robust (CR1) standard error over clusters g."""
    n = len(y)
    m = y.mean()
    s = np.array([np.sum(y[g == k] - m) for k in np.unique(g)])
    G = len(s)
    se = np.sqrt((G / (G - 1)) * np.sum(s ** 2)) / n if G > 1 else np.nan
    return float(m), float(se)


def main():
    pub = {r["country"]: float(r["ob"]) for r in csv.DictReader(open(OUT / "gateB_estimates_2026_11_20.csv", encoding="utf-8"))
           if r["spec"] == "main" and r["outcome"] == "neet"}
    res = {"prespecified_in_docstring": True, "bins": 10}
    for country in gb.COUNTRY:
        df = gb.build(country)
        g15 = ["grade15"] if gb.COUNTRY[country]["grade15"] else []
        core = ["enrol15", "wi15", "female", "urban15", "caredu15"] + g15
        sp = gb.Spec("main", ["math_pct"] + core)
        d = gb.prepare(df, sp, "neet")
        sites = sorted(d.site.unique())
        X = gb.design(d, sp.xcols, sites, sp.dummies)
        y = d["neet"].to_numpy(float)
        oc, yc = (d.yc == 0).to_numpy(), (d.yc == 1).to_numpy()
        b, *_ = np.linalg.lstsq(X[oc], y[oc], rcond=None)
        m0 = X @ b
        cuts = np.quantile(m0[oc], np.linspace(0, 1, 11)[1:-1])  # deciles of the reference (OC) prediction
        dec = np.digitize(m0, cuts)
        site = d.site.to_numpy()
        rows = []
        for k in range(10):
            row = {"decile": k + 1}
            for lab, msk in (("oc", oc), ("yc", yc)):
                mm = msk & (dec == k)
                assert mm.sum() >= 50, (country, k, lab, int(mm.sum()))
                r, se = clustered_mean(y[mm], site[mm])
                row[lab] = {"n": int(mm.sum()), "pred": float(m0[mm].mean()), "real": r, "real_se": se}
            rows.append(row)
        gap = sum(r["yc"]["n"] * (r["yc"]["real"] - r["yc"]["pred"]) for r in rows) / sum(r["yc"]["n"] for r in rows)
        assert abs(gap - pub[country]) < 1e-9, (country, gap, pub[country])
        res[country] = {"rows": rows, "E1_reproduced": gap, "deciles_yc_above_line": int(sum(r["yc"]["real"] > r["yc"]["pred"] for r in rows))}
        print(f"{country:9s} E1 {100 * gap:+.2f}pp (published {100 * pub[country]:+.2f}); YC above the line in "
              f"{res[country]['deciles_yc_above_line']}/10 deciles")
    (OUT / "calibration_bins_2026_11_24.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
