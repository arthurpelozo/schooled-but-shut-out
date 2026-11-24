"""Where do Young Lives respondents attribute job loss to the conflict? (ANALYSIS_LOG #73, revision check; post-hoc to #72).
WRITTEN BEFORE THE TABULATION WAS RUN (23 Nov 2026).

Why. A13/A15 rest on YL self-reports that the conflict cost jobs (60% of household job losses attributed to it), while the
DHS zone-level analysis (B58) finds no local gradient. The two fit together only if the conflict's labour-market effect
ran largely through national channels (prices, demand, fiscal and trade disruption) that reached regions far from the
fighting. Test: tabulate, by the respondent's Round 7 region, (a) household job loss, (b) the share of those losses the
household says happened because of the conflict, and (c)-(e) the Ethiopia conflict module items (unable to work or find
work; serious food shortage; unable to continue education), YC and OC pooled, unweighted (sentinel sites).
Readings (stated in advance): conflict-attributed job loss common in Addis Ababa, Oromia and SNNP (say a third or more of
losses) -> a national channel, consistent with B58 and A13. Confined to Tigray and Amhara -> the YL attribution is local,
and the tension with B58 stands (then B58's null must be explained by measurement or selection, see script 226).
Licensed data (UK Data Service, Young Lives): aggregates only.
"""
import importlib.util
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
s = importlib.util.spec_from_file_location("gb", ROOT / "scripts" / "180_gateB_divergence.py"); gb = importlib.util.module_from_spec(s); s.loader.exec_module(gb)
REG = {1: "Tigray", 3: "Amhara", 4: "Oromia", 7: "SNNP", 14: "Addis Ababa", 16: "Sidama"}


def share(x):
    v = x[x.isin([0, 1])]
    return (float(100 * v.mean()), int(len(v))) if len(v) else (np.nan, 0)


def main():
    con = pd.read_stata(gb.CON / gb.COUNTRY["Ethiopia"]["con"], convert_categoricals=False, columns=["childid", "round", "region", "inround"])
    reg7 = con[(con["round"] == 7)][["childid", "region"]].drop_duplicates("childid")
    p = gb.COUNTRY["Ethiopia"]["r7"]
    rows = []
    for cohort in ("yc", "oc"):
        f = p.parent / p.name.replace("ycch", f"{cohort}ch")
        r = pd.read_stata(f, convert_categoricals=False, columns=["childid", "shkjblossr7", "shkjblosscnfr7", "unwrkr7", "fdshrtgr7", "eduintr7"])
        r["cohort"] = cohort
        rows.append(r)
    d = pd.concat(rows, ignore_index=True).merge(reg7, on="childid", how="left")
    d["region_name"] = d.region.map(REG).fillna("Other/unknown")
    d["conflict_loss_among_loss"] = d.shkjblosscnfr7.where(d.shkjblossr7 == 1)
    out = {}
    for g, x in d.groupby("region_name"):
        out[g] = {"n": int(len(x)), "job_loss_pct": share(x.shkjblossr7), "conflict_attributed_pct_of_losses": share(x.conflict_loss_among_loss),
                  "unable_to_work_or_find_work_pct": share(x.unwrkr7), "serious_food_shortage_pct": share(x.fdshrtgr7),
                  "unable_to_continue_education_pct": share(x.eduintr7)}
    far = d[d.region_name.isin(["Addis Ababa", "Oromia", "SNNP", "Sidama"])]
    near = d[d.region_name.isin(["Tigray", "Amhara"])]
    out["_far_from_front_pooled"] = {"conflict_attributed_pct_of_losses": share(far.conflict_loss_among_loss), "unable_to_work_or_find_work_pct": share(far.unwrkr7), "job_loss_pct": share(far.shkjblossr7)}
    out["_near_front_pooled"] = {"conflict_attributed_pct_of_losses": share(near.conflict_loss_among_loss), "unable_to_work_or_find_work_pct": share(near.unwrkr7), "job_loss_pct": share(near.shkjblossr7)}
    (OUT / "yl_conflict_attribution_by_region_2026_11_23.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, json.dumps(v))


if __name__ == "__main__":
    main()
