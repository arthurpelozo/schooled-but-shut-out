"""N5: agricultural buffer. Why are the least-schooled (grade 0-4 at 15) barely affected (B19), when the
entry-conditions literature predicts the less advantaged suffer most (Oreopoulos et al. 2012;
Schwandt & von Wachter 2019)? Hypothesis: they work on household farms, which absorbs the shock.
Tests:
 (a) share doing household-farm work in the last 12 months (R5 WRMM12R5 / R7 lst12frmr7) by grade band
     at 15, OC vs YC;
 (b) E1 (NEET residual) by grade band x rural/urban at 15;
 (c) E1 for 'non-farm work' outcome: work12 excluding household-farm-only workers, by grade band.
Prediction if the buffer holds: farm work share among grade 0-4 rural is high and stable across cohorts;
their NEET divergence is ~0 while their non-farm work divergence is negative.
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
OUT = gb.OUT


def jk(d, fun):
    sites = sorted(d.site.unique())
    est = fun(d); th = np.array([fun(d[d.site != s]) for s in sites]); G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean()) ** 2)); q = stats.t.ppf(0.975, G - 1)
    return {"est_pp": float(100 * est), "ci_pp": [float(100 * (est - q * se)), float(100 * (est + q * se))]}


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    df = gb.build("Ethiopia")
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    cid = lambda x: "ET" + str(int(x)).zfill(6)
    r5 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r5"], convert_categoricals=False)
    f5 = pd.DataFrame({"childid": r5.CHILDCODE.map(cid), "farm": (r5.WRMM12R5 == 1).astype(float),
                       "nonfarm": ((r5.WRNO12R5 == 1) | (r5.WROW12R5 == 1)).astype(float)})
    r7 = pd.read_stata(gb.COUNTRY["Ethiopia"]["r7"], convert_categoricals=False)
    f7 = pd.DataFrame({"childid": r7.childid, "farm": (r7.lst12frmr7 == 1).astype(float),
                       "nonfarm": ((r7.lst12nhsr7 == 1) | (r7.lst12bsnr7 == 1)).astype(float)})
    df = df.merge(pd.concat([f5, f7]), on="childid", how="left")
    df.loc[df.observed22 != 1, ["farm", "nonfarm"]] = np.nan
    d = gb.prepare(df, sp, "neet").dropna(subset=["farm", "nonfarm"]).copy()
    d["gband"] = pd.cut(d.grade15, [-1, 4, 6, 8, 13], labels=["0-4", "5-6", "7-8", "9+"]).astype(str)
    d["area"] = np.where(d.urban15 == 1, "urban", "rural")
    res = {"a_work_shares_pct": {}, "b_neet_divergence_by_band_area": {}, "c_nonfarm_work_divergence_by_band": {}, "c2_farm_work_divergence_by_band": {}}
    for (g, a, yc), h in d.groupby(["gband", "area", "yc"]):
        res["a_work_shares_pct"][f"{g}_{a}_{'YC' if yc else 'OC'}"] = {"n": int(len(h)), "farm": float(100 * h.farm.mean()), "nonfarm": float(100 * h.nonfarm.mean()), "neet": float(100 * h.neet.mean())}
    def grp_res(dd, y, mask_fn):
        o = (dd.yc == 0).to_numpy()
        p = g2.fit_lpm(dd, xc, y, o)
        r = dd[y].to_numpy(float) - p
        m = mask_fn(dd).to_numpy()
        return r[m & ~o].mean() - r[m & o].mean()
    for g in ("0-4", "5-6", "7-8", "9+"):
        for a in ("rural", "urban"):
            n = int(((d.gband == g) & (d.area == a) & (d.yc == 1)).sum())
            if n >= 40:
                res["b_neet_divergence_by_band_area"][f"{g}_{a}"] = {**jk(d, lambda dd, g=g, a=a: grp_res(dd, "neet", lambda z: (z.gband == g) & (z.area == a))), "n_yc": n}
        res["c_nonfarm_work_divergence_by_band"][g] = jk(d, lambda dd, g=g: grp_res(dd, "nonfarm", lambda z: z.gband == g))
        res["c2_farm_work_divergence_by_band"][g] = jk(d, lambda dd, g=g: grp_res(dd, "farm", lambda z: z.gband == g))
    (OUT / "agricultural_buffer_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
