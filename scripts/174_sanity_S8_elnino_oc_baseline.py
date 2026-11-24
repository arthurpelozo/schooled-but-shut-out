"""Sanity check S8: was the OC age-22 benchmark (R5, Oct 2016 - Jan 2017) contaminated by the
2015-16 El Nino drought? Exposure: community kiremt (Jun-Sep) rainfall in 2015, standardised
against the community's own 1981-2010 kiremt distribution (UKDS 9251, UDel interpolation).
Outcome: official 12-month NEET and work at 22 (definitions of script 170). Unit: community.
Inference: randomisation inference permuting exposure across communities (pre-specified:
two-sided, 9,999 draws, seed 20261120). Aggregates only."""
from pathlib import Path
import importlib.util, json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("s170", ROOT / "scripts/170_gateA_official_outcomes.py")
s170 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s170)
CLIM = ROOT / "data_raw/restricted/young_lives/extracted/9251/UKDA-9251-stata/stata/stata13/et_udel_clim.dta"
SEED, NPERM = 20261120, 9999
BASE_YEARS = range(1981, 2011)
KIREMT = [6, 7, 8, 9]

def main():
    clim = pd.read_stata(CLIM, convert_categoricals=False)
    k = clim[clim.MONTH.isin(KIREMT)].groupby(["COMMID", "YEAR"]).PRCP.sum().reset_index()
    base = k[k.YEAR.isin(BASE_YEARS)].groupby("COMMID").PRCP.agg(["mean", "std"])
    assert (base["std"] > 0).all()
    z = k[k.YEAR.isin([2015, 2016])].pivot(index="COMMID", columns="YEAR", values="PRCP")
    z = z.sub(base["mean"], axis=0).div(base["std"], axis=0)
    z.columns = [f"kiremt_z_{c}" for c in z.columns]
    con = pd.read_stata(s170.CON, convert_categoricals=False)
    oc = s170.attach(s170.r5_oc(), 0, 5, con)
    r3 = con[(con.yc == 0) & (con["round"] == 3)][["childid", "commid"]].rename(columns={"commid": "commid15"})
    oc = oc.merge(r3, on="childid", how="left")
    cl = s170.classify(oc, "none")
    oc = oc.assign(neet=cl.neet, work12=oc.work12)
    unmatched = set(oc.commid15.dropna()) - set(z.index)
    g = oc.groupby("commid15").agg(n=("neet", "size"), neet=("neet", "mean"), work12=("work12", "mean")).join(z, how="inner")
    rng = np.random.default_rng(SEED)
    out = {"communities_matched": len(g), "oc_commids_unmatched": sorted(map(str, unmatched)),
           "kiremt_z_2015_summary": g.kiremt_z_2015.describe().round(2).to_dict()}
    for y in ("neet", "work12"):
        x, v, w = g.kiremt_z_2015.to_numpy(), g[y].to_numpy(), g.n.to_numpy(float)
        def slope(xx):
            X = np.column_stack([np.ones_like(xx), xx]) * np.sqrt(w)[:, None]
            return np.linalg.lstsq(X, v * np.sqrt(w), rcond=None)[0][1]
        b = slope(x); perm = np.array([slope(rng.permutation(x)) for _ in range(NPERM)])
        dry = g.kiremt_z_2015 < -1
        out[y] = {"slope_pp_per_sd_rain": round(100 * b, 2), "ri_p": round(float((np.abs(perm) >= abs(b)).mean()), 3),
                  "mean_pp_dry_communities(z<-1)": round(100 * np.average(g[y][dry], weights=g.n[dry]), 1) if dry.any() else None,
                  "mean_pp_other": round(100 * np.average(g[y][~dry], weights=g.n[~dry]), 1), "n_dry": int(dry.sum())}
    (ROOT / "results/sanity_S8_elnino_2026_11_20.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
