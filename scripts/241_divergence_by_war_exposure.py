"""Divergence in war-exposed and other Young Lives sites (ANALYSIS_LOG #87; post hoc, computed on 27 Nov 2026 while
revising the conflict paragraph after the pre-submission review, which asked for the magnitude behind the pre-specified
site contrast 190 T6 (exposed minus other sites +7.4 pp, randomisation p 0.065, Holm 0.36)).
Exposed sites, as fixed in script 190 T6: the four Tigray sites and the two Amhara sites where Round 7 interviewed by
phone because of insecurity. Statistic: the headline Oaxaca-Blinder divergence (main specification, site fixed effects)
estimated separately on the exposed and on the other sites, for NEET and 12-month work; site jackknife, t(G-1).
Reading: if the divergence outside the exposed sites is near zero, local war exposure accounts for it in Young Lives;
if it remains large, the war adds to a divergence present elsewhere.
Licensed microdata: aggregates only.
"""
from pathlib import Path
import importlib.util
import json
import warnings

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
EXPOSED = {5, 7, 17, 18, 19, 20}


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")


def main():
    warnings.filterwarnings("ignore")
    sp = gc.main_spec("Ethiopia")
    df = gb.build("Ethiopia")
    t6 = json.loads((OUT / "gateC_results_2026_11_20.json").read_text())["T6_conflict"]
    assert set(t6["exposed_sites"]) == EXPOSED
    res = {"post_hoc": True, "exposed_sites": sorted(EXPOSED), "T6_prespecified_contrast": t6["divergence_at_22_resid_site_means"]}
    for lab, keep in (("other_sites", lambda s: ~s.isin(EXPOSED)), ("exposed_sites", lambda s: s.isin(EXPOSED))):
        res[lab] = {}
        for y in ("neet", "work12"):
            d = gb.prepare(df[keep(df.site)], sp, y)
            se, G, _ = gb.jackknife(d, sp, y, "ob")
            est = gb.estimate(d, sp, y, which=("ob",))["ob"]
            q = stats.t.ppf(0.975, G - 1)
            res[lab][y] = {"est_pp": float(100 * est), "ci_pp": [float(100 * (est - q * se)), float(100 * (est + q * se))],
                           "p_t": float(2 * stats.t.sf(abs(est / se), G - 1)), "G": int(G), "n_yc": int((d.yc == 1).sum())}
    (OUT / "divergence_by_war_exposure_2026_11_27.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
