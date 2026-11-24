"""Post-hoc robustness of A19 (script 204) to series breaks in ILOSTAT (ANALYSIS_LOG #57).
WRITTEN BEFORE RUNNING ANY OF THE VARIANTS BELOW (20 Nov 2026). Trigger: the Ethiopia 2013 -> 2021 ILOSTAT
series turned out to contain an UNFLAGGED definition break (ICLS-13 'own consumption' counted as work in
2013; ICLS-19 'for pay or profit' in 2021; #57). Many countries moved to ICLS-19 around 2019-2021,
the COVID growth-shortfall years, so breaks could be correlated with the shock in 204's design.
Variants (same estimator, samples and contrast as 204; nothing else changed):
  V0  baseline; must reproduce 204's saved JSON exactly (assert).
  V1  drop year-on-year changes whose current or previous year is flagged obs_status 'B' (break).
  V2  drop changes ending in 2020 or 2021 (COVID and the main ICLS-19 transition window).
  V3  V1 and V2 together.
Reading rule (stated in advance): A19 ('no insurance': ADV - BAS about 0, every level's slope negative)
survives if, in the 'all' sample, every level's slope stays negative with p < 0.05 and the ADV - BAS
95% CI covers 0 in V1-V3. Unflagged breaks (like Ethiopia's) cannot be removed by V1; V2 is the guard
for those that fall in the transition window. Breaks outside 2020-2021 that are unflagged remain a
stated limitation.
Aggregates only (public data). Deterministic.
NOTE (#58): the Ethiopia premise above was RETRACTED. The full 2021 report shows that the 2021 LMS uses
the 13th ICLS concept, and ILOSTAT 2021 reproduces it exactly, so there is no Ethiopian definition
break (Ethiopia is not in this panel anyway). The check stands on its own: ILOSTAT flags breaks in
8.7% of the year-on-year changes used here.
"""
import importlib.util
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
spec = importlib.util.spec_from_file_location("s204", ROOT / "scripts/204_crosscountry_education_insurance.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def main():
    d = m.load()
    raw = pd.read_csv(ROOT / "data_raw/open_source/ilostat/UNE_DEAP_SEX_AGE_EDU_RT_A_Y15-24_all_2000plus.csv")
    raw = raw[raw.classif2.isin(m.LEVELS)].assign(edu=lambda z: z.classif2.map(m.LEVELS), prev_year=lambda z: z.time.astype(int))
    prev = raw[["ref_area", "source", "edu", "prev_year", "obs_status"]].rename(columns={"obs_status": "prev_status"})
    n0 = len(d)
    d = d.merge(prev, on=["ref_area", "source", "edu", "prev_year"], how="left")
    assert len(d) == n0, "previous-year status merge must be one-to-one"
    brk = (d.obs_status == "B") | (d.prev_status == "B")
    covid = d.year.isin([2020, 2021])
    variants = {"V0_baseline": d, "V1_drop_flagged_breaks": d[~brk], "V2_drop_2020_2021": d[~covid], "V3_both": d[~brk & ~covid]}
    base = json.loads((OUT / "crosscountry_education_insurance_2026_11_20.json").read_text())
    res = {"prespecified_in_docstring": True, "share_changes_flagged_break": float(brk.mean()), "share_changes_2020_2021": float(covid.mean())}
    for vk, vd in variants.items():
        groups = {"all": vd, "low_and_lower_middle": vd[vd.IncomeGroup.isin(["Low income", "Lower middle income"])],
                  "upper_middle": vd[vd.IncomeGroup == "Upper middle income"], "high": vd[vd.IncomeGroup == "High income"]}
        res[vk] = {k: m.summarise(v, "du", k) for k, v in groups.items()}
    for k in ("all", "low_and_lower_middle", "upper_middle", "high"):  # V0 must equal 204
        a, b = res["V0_baseline"][k]["ADV_minus_BAS"]["est"], base[f"pp_{k}"]["ADV_minus_BAS"]["est"]
        assert abs(a - b) < 1e-12, f"V0 does not reproduce 204 for {k}: {a} vs {b}"
    def survives(r):
        s = r["all"]
        return all(v["b"] < 0 and v["p"] < 0.05 for v in s["slopes"].values()) and s["ADV_minus_BAS"]["ci"][0] <= 0 <= s["ADV_minus_BAS"]["ci"][1]
    res["A19_survives"] = {vk: bool(survives(res[vk])) for vk in variants}
    (OUT / "crosscountry_series_break_robustness_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    for vk in variants:
        for k in ("all", "low_and_lower_middle", "upper_middle", "high"):
            s = res[vk][k]
            print(f"{vk:24s} {k:22s} G={s['G_countries']:3d} n={s['n_obs']:5d} " + " ".join(f"{lv[:3]} {v['b']:+.3f}(p{v['p']:.3f})" for lv, v in s["slopes"].items())
                  + f" | ADV-BAS {s['ADV_minus_BAS']['est']:+.3f} [{s['ADV_minus_BAS']['ci'][0]:+.2f},{s['ADV_minus_BAS']['ci'][1]:+.2f}] p{s['ADV_minus_BAS']['p']:.3f}")
    print("share flagged", round(res["share_changes_flagged_break"], 3), "share 2020-21", round(res["share_changes_2020_2021"], 3), "survives", res["A19_survives"])


if __name__ == "__main__":
    main()
