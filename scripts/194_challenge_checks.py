"""Challenge checks on two Gate C completion results (ANALYSIS_LOG entries 15-16).

F6b  Is Ethiopian men's job loss 22->29 (10.2% of men working at 22 not working at 29, vs India
     3.0% and Peru 0.9%) a PERIOD effect or a structural Ethiopian pattern? Pre-shock analogue:
     share of OC men working (12-month) at 19 (R4, 2013) who are not working at 22 (R5, 2016),
     same harmonised 12-month work definition (script 191), all three countries.
F3b  Is the hump in the YC NEET residual over the rank of OC-predicted P(ever tertiary) an artefact
     of LPM misspecification? Same quadratic fitted to (i) OC in-sample residuals and (ii) the YC
     minus OC difference in quadratic coefficients, jackknife over sites.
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
v191 = load("v191", "191_E4_age_profile_validation.py")
OUT = gb.OUT


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    res = {}
    # F6b
    f6b = {}
    for country, cfg in v191.CFG.items():
        r4, r5 = v191.neet_round(cfg, 4), v191.neet_round(cfg, 5)
        p = r4[["childid", "work12", "female"]].merge(r5[["childid", "work12"]], on="childid", suffixes=("19", "22")).dropna()
        for sex, f in (("men", 0.0), ("women", 1.0)):
            q = p[(p.female == f) & (p.work1219 == 1)]
            f6b[f"{country}_{sex}"] = {"n_working_at_19": int(len(q)), "not_working_at_22_pct": float(100 * (q.work1222 == 0).mean())}
    res["F6b_pre_shock_job_loss_19_to_22"] = f6b

    # F3b
    df = gb.build("Ethiopia")
    sp = gc.main_spec("Ethiopia"); xc = sp.xcols
    df = gc.education_flags(df)
    d = gb.prepare(df, sp, "neet").dropna(subset=["ever_tert"]).copy()
    def coefs(dd):
        o = (dd.yc == 0).to_numpy()
        pt = g2.fit_lpm(dd, xc, "ever_tert", o)
        p = g2.fit_lpm(dd, xc, "neet", o)
        r = dd.neet.to_numpy(float) - p
        out = []
        for mask in (~o, o):
            z = pd.Series(pt[mask]).rank(pct=True).to_numpy() - 0.5
            X = np.column_stack([np.ones_like(z), z, z ** 2])
            out.append(np.linalg.lstsq(X, r[mask], rcond=None)[0][2])
        return np.array([out[0], out[1], out[0] - out[1]])
    b = coefs(d)
    sites = sorted(d.site.unique())
    th = np.array([coefs(d[d.site != s]) for s in sites]); G = len(sites)
    se = np.sqrt((G - 1) / G * np.sum((th - th.mean(axis=0)) ** 2, axis=0))
    res["F3b_hump_vs_OC"] = {k: {"quad_pp": float(100 * b[j]), "se_pp": float(100 * se[j]), "p_t": float(2 * stats.t.sf(abs(b[j] / se[j]), G - 1))}
                             for j, k in enumerate(("YC_residual", "OC_in_sample_residual", "YC_minus_OC"))}
    (OUT / "challenge_checks_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
