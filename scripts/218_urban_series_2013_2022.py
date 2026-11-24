"""Urban labour-market series, Ethiopia 2013 -> 2022, from published ESS reports (ANALYSIS_LOG #61).
PRE-SPECIFIED BEFORE THE 2022 REPORTS WERE OPENED (21 Nov 2026). The 2013-2021 values were already known (#57-#58).

Why urban: ESS itself says urban activity is less affected by seasonal variation (2021 statistical report,
s.4.2.2), so urban rounds fielded in different months are the most comparable national series. The 2022
rounds bring the series closer to the YL Younger Cohort's age-22 interviews (Oct-Dec 2023) and cover the
2021-23 shocks (war spreading to Amhara/Afar from mid-2021; inflation about 34% in 2022).

Series (urban, aged 10+, current status, national relaxed unemployment unless stated):
  Jun 2013 NLFS (statistical report p. 53; key findings), Apr 2016 / Jun 2018 / Jan 2020 UEUS and Feb 2021 LMS
  (2021 key findings annex Table 1B), 2022 UEUS round 1 and round 2 (key findings, to be read).
Indicators: urban LFPR, EPR, UR (total, men, women); urban youth (15-29) UR; by age group and by education
if published. Changes are computed in percentage points.
Checks BEFORE reading levels (each documented in the JSON):
  K1 survey months and reference period; K2 coverage (regions or towns excluded, e.g. for conflict);
  K3 employment concept and unemployment definition (relaxed vs standard), and age base;
  K4 replication: each 2022 report's own back-series values for 2016-2021 must equal the values above
      (within 0.1pp); if they differ, the report's revised series is used for all years and the difference noted.
Reading rules (stated in advance):
  R1 If urban youth UR in both 2022 rounds exceeds Feb 2021 by > 2pp (and urban EPR falls by > 2pp), the
     urban labour market deteriorated after Feb 2021: consistent with the YL period shock (A3), external.
  R2 If changes are within +/-2pp, the urban market was flat through 2022: the YL shock is not visible in
     urban aggregates, and the period reading must rest on YL evidence (A3 a/b, E4b).
  R3 If coverage changed (K2), restrict to towns/regions present in all rounds if the report allows;
     otherwise report the change as coverage-confounded.
  Round-to-round differences within 2022 are not interpreted as trends (different months).
Caveats stated in advance: published point estimates (SEs only if the report gives them); urban areas only;
no NEET; national relaxed unemployment (ESS headline) differs from the ILO standard rate.
Aggregates only (public reports).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"

# Documented values (urban, aged 10+). Filled in from the reports; every value carries its source.
KNOWN = {
    "Jun 2013": {"LFPR": 66.5, "UR": 16.5, "EPR": None, "youth_15_29_UR": 21.6,
                 "src": "NLFS 2013 statistical report p. 53 (LFPR, current status); key findings p. 6-7 (UR, youth UR)"},
    "Apr 2016": {"LFPR": 63.3, "EPR": 52.6, "UR": 16.9, "src": "2021 LMS key findings annex Table 1B"},
    "Jun 2018": {"LFPR": 62.0, "EPR": 50.1, "UR": 19.1, "src": "2021 LMS key findings annex Table 1B"},
    "Jan 2020": {"LFPR": 61.1, "EPR": 49.7, "UR": 18.7, "src": "2021 LMS key findings annex Table 1B"},
    "Feb 2021": {"LFPR": 61.8, "EPR": 50.7, "UR": 17.9, "youth_15_29_UR": 23.1, "src": "2021 LMS key findings annex Table 1B; p. 9"},
}
KNOWN["Jun 2013"]["EPR"] = round(KNOWN["Jun 2013"]["LFPR"] * (1 - KNOWN["Jun 2013"]["UR"] / 100), 1)  # identity

for k, v in (("Apr 2016", 22.0), ("Jun 2018", 25.3), ("Jan 2020", 25.7)):
    KNOWN[k]["youth_15_29_UR"] = v  # 2022 R1 key findings, Figure 3.2 (its Feb 2021 value 23.1 equals the LMS report)

# 2022 rounds (filled AFTER the K1-K4 checks below were documented)
NEW = {
    "Feb 2022": {"LFPR": 60.7, "EPR": 48.9, "UR": 19.4, "UR_men": 11.5, "UR_women": 28.2,
                 "youth_15_29_UR": 26.5, "youth_UR_men": 17.5, "youth_UR_women": 33.6,
                 "src": "2022 UEUS round 1 key findings: Summary Table 1 (country urban), p. 2-5, Summary Table 3b (youth)"},
    "Jun 2022": {"LFPR": None, "EPR": 48.5, "UR": 18.9, "UR_men": 10.2, "UR_women": 29.0,
                 "youth_15_29_UR": 27.2, "youth_UR_men": 17.2, "youth_UR_women": 35.0,
                 "src": "2022 UEUS round 2 key findings: Figures 3.1, 4.1, 4.2; annual averages LFPR 60.2, EPR 48.7, UR 19.2, youth UR 26.8"},
}
NEW["Jun 2022"]["LFPR"] = round(NEW["Jun 2022"]["EPR"] / (1 - NEW["Jun 2022"]["UR"] / 100), 1)  # identity
CHECKS = {
    "K1_months": "Jun 2013 (24 May-12 Jun), Apr 2016, Jun 2018, Jan 2020, Feb 2021 (25 Jan-24 Feb), Feb 2022, Jun 2022; all 7-day current status",
    "K2_coverage": ("2013 NLFS and 2021 LMS: all urban areas (national surveys). UEUS: 'fully covered the entire urban areas' from 2020 on "
                    "(2020 and 2022 reports both say 'unlike the previous surveys'), so 2016 and 2018 had narrower coverage. "
                    "Tigray included to 2020, excluded in 2021 and 2022 (its 2020 urban UR 23.3 and EPR 48.1 vs national 18.7 and 49.7, "
                    "so excluding it from earlier years would make the later rise slightly larger)."),
    "K3_definitions": "Aged 10+; employment >= 1 hour or temporarily absent; national relaxed unemployment (without work and available) in every round",
    "K4_replication": ("Round 1 Summary Table 1 reproduces the 2016-2021 urban LFPR, EPR and UR of the 2021 LMS annex exactly. Report errors found: "
                       "(i) round 1 Figure 2.1 shows Feb 2021 EPR 59.5/69.0/50.2, which are the NATIONAL LMS values (urban is 50.7/61.5/41.0, "
                       "matching the report's own urban employed count 8,103,214); (ii) Figure 3.1 male UR Jan 2020 12.2 vs table 12.7; "
                       "(iii) round 1 Summary Table 3a/3b region labels are shifted by one row ('Tigray' carries data although Tigray was "
                       "not surveyed), so no regional rows are used; (iv) round 2 text swaps the sexes for LFPR. Country-urban totals are "
                       "internally consistent (EPR = LFPR x (1 - UR); counts / population)."),
    "deviation": ("The pre-specified base, Feb 2021, comes from the LMS (a national survey), not the UEUS programme; its urban youth UR "
                  "(23.1) is below both the Jan 2020 (25.7) and Feb 2022 (26.5) UEUS rounds. A same-programme, same-coverage comparison "
                  "(Jan 2020 -> 2022) is therefore added, labelled post-hoc."),
}


def delta(a, b, keys=("EPR", "UR", "youth_15_29_UR", "LFPR")):
    return {k: round(b[k] - a[k], 1) for k in keys if a.get(k) is not None and b.get(k) is not None}


def main():
    allp = {**KNOWN, **NEW}
    res = {"prespecified_in_docstring": True, "known": KNOWN, "new_2022": NEW, "checks": CHECKS}
    # pre-specified: each 2022 round vs Feb 2021
    pre = {r: delta(KNOWN["Feb 2021"], NEW[r]) for r in NEW}
    youth_ok = all(pre[r]["youth_15_29_UR"] > 2 for r in NEW)
    epr_ok = {r: pre[r]["EPR"] < -2 for r in NEW}
    flat = all(abs(pre[r]["youth_15_29_UR"]) <= 2 and abs(pre[r]["EPR"]) <= 2 for r in NEW)
    res["prespecified_vs_Feb2021"] = {"changes_pp": pre, "R1_youth_UR_both_rounds_gt2": youth_ok, "R1_EPR_fall_gt2_by_round": epr_ok,
                                      "R2_flat": flat,
                                      "reading": ("R1 met for youth unemployment in both rounds; the EPR condition is met in Jun 2022 only "
                                                  "(Feb 2022: -1.8pp)") if youth_ok and not all(epr_ok.values()) else None}
    # post-hoc, labelled
    res["POSTHOC_same_programme_Jan2020_to_2022"] = {r: delta(KNOWN["Jan 2020"], NEW[r]) for r in NEW}
    res["POSTHOC_same_month_Jun2013_to_Jun2022"] = delta(KNOWN["Jun 2013"], NEW["Jun 2022"])
    res["POSTHOC_YL_years_Apr2016_to_2022_coverage_caveat"] = {r: delta(KNOWN["Apr 2016"], NEW[r]) for r in NEW}
    res["POSTHOC_within_2022_Feb_vs_Jun_season_check"] = delta(NEW["Feb 2022"], NEW["Jun 2022"])
    res["series_youth_UR"] = {k: v.get("youth_15_29_UR") for k, v in allp.items()}
    res["series_EPR"] = {k: v.get("EPR") for k, v in allp.items()}
    assert abs(NEW["Feb 2022"]["LFPR"] * (1 - NEW["Feb 2022"]["UR"] / 100) - NEW["Feb 2022"]["EPR"]) < 0.1, "Feb 2022 identity"
    assert abs((NEW["Feb 2022"]["LFPR"] + NEW["Jun 2022"]["LFPR"]) / 2 - 60.2) < 0.15, "annual-average LFPR must match the report (60.2)"
    (OUT / "urban_series_2013_2022_2026_11_21.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
