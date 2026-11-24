"""D10: export the pooled Ethiopia E1 sample for the Diegert-Masten-Poirier sensitivity run in R (210b).
The file is written INSIDE data_raw/restricted/ (git-ignored, licensed); it is never redistributed.
Variables: neet, yc (primary regressor), the main-spec controls, and site dummies (FE; excluded from the
calibration set in R).
"""
from pathlib import Path
import importlib.util
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


gb = load("gb", "180_gateB_divergence.py")
gc = load("gc", "190_gateC_mechanisms.py")


def main():
    sp = gc.main_spec("Ethiopia")
    d = gb.prepare(gb.build("Ethiopia"), sp, "neet")
    cols = ["neet", "yc"] + sp.xcols
    out = d[cols + ["site"]].copy()
    assert not out.isna().any().any()
    sites = sorted(out.site.unique())
    for s in sites[1:]:
        out[f"site_{s}"] = (out.site == s).astype(float)
    out = out.drop(columns="site")
    dest = ROOT / "data_raw/restricted/young_lives/derived"; dest.mkdir(parents=True, exist_ok=True)
    out.to_csv(dest / "dmp_input_ethiopia.csv", index=False)
    print("rows", len(out), "yc share", round(out.yc.mean(), 3), "controls", sp.xcols, "site dummies", len(sites) - 1)


if __name__ == "__main__":
    main()
