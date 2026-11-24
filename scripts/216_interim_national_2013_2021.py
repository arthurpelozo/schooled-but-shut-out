"""FC-1b interim national check, Ethiopia 2013 vs 2021, from published aggregates (ANALYSIS_LOG #56).
PRE-SPECIFIED BEFORE COMPUTING the employment/participation/population-by-education comparisons (20 Nov 2026).
Disclosure: youth (15-24) UNEMPLOYMENT by education was seen while inspecting file structure (#56);
employment, participation and population by education had not been looked at.

Evidence base (all in data_raw/open_source):
  ILOSTAT (same source BA:1126 in both years): EMP_DWAP / EAP_DWAP / POP_XWAP / UNE_DEAP by sex x age x
  aggregate education; NEET by age.
  ESS/CSA 2013 NLFS statistical report (Wayback): replication of ILOSTAT 2013.
  LFMS 2021 questionnaire (Wayback): definition check.
I1  Definition: the 2021 work screen includes 'produce for own consumption' ('work in agriculture for own
    use', 'produce permanent goods for own family'), so the NATIONAL employment definition did not narrow
    to ICLS-19. ILO-harmonisation choices cannot be verified without the 2021 report or microdata.
    (Documented here; no computation.)
I2  Replication (computed below): 2013 report, ages 20-24: employed / population = 5,047,055 / 6,507,320
    (Table p. 123 and p. 121) vs ILOSTAT 2013 EMP_DWAP 20-24 = 77.6. Unemployment differs by definition
    (report 9.1%, national relaxed; ILOSTAT 5.0%, ILO strict); ILOSTAT is used for both years.
I3  2013 -> 2021 by education (ILOSTAT, both sexes, and men/women), for ages 15-24 and 25-34:
    employment-to-population (EPR), participation (LFPR), unemployment (UR, ILO strict), population shares.
    Shift-share of the EPR change: within-education (sum_e mean_share_e x dEPR_e) + composition
    (sum_e dshare_e x mean_EPR_e). 25-34 is the cleaner group (mostly out of school); at 15-24 rising
    enrolment lowers EPR mechanically.
    Predictions from the paper (P1, A19): EPR falls (UR rises) WITHIN every education level (no insurance);
    and, consistent with A17/A21, the advanced-educated show the sharpest UR rise.
Caveats stated in advance: published aggregates only (no NEET by education, no inference beyond the
point estimates; ILOSTAT gives no SEs); Tigray coverage differs in 2021 (LFMS 2021 excluded Tigray per
ILOSTAT note); education aggregates are ILO mappings of national levels.
Aggregates only.

POST-HOC additions (20 Nov 2026, written after the corrected first run; labelled POSTHOC in the JSON):
  PH1 Implied UR = 100 (1 - EPR / LFPR) for every cell (accounting identity), which recovers UR by sex and
      for 25-34 (the published UR-by-education file is both sexes, 15-24 only). Checked against that file
      (|diff| < 0.5pp); the check also guards against another file mix-up.
  PH2 Pooled post-basic (intermediate + advanced). At 25-34 the intermediate share halves while the
      advanced share almost quintuples between 2013 and 2021, which points to a reclassification at that
      boundary; the pooled cell is robust to it.
  PH3 Definition and season triangulation against the NATIONAL headline series (numbers documented below;
      the ratios were computed after the values had been seen, so this check is descriptive):
      2013 NLFS key findings (on disk; aged 10+, June 2013): LFPR 79.8, EPR 76.2, UR 4.5 (men 2.7, women 6.5).
      2021 LFMS: ENA press release of 17 Aug 2021 (LFPR 'about 65', UR 8.0; fieldwork Jan-Feb 2021; Tigray
      excluded); men 5.0 / women 11.7 from a copy of the key-findings report (search snippet). Age base not
      stated; the primary PDF on ess.gov.et refused connections.
      The national 2021 concept screens own-use production (I1). If the national/ILO UR ratio is similar in
      both years, the ILO processing tracks the national series consistently. That does not prove that the
      employment definitions are identical.
  Season: June 2013 (main planting/weeding season) vs Jan-Feb 2021 (post-harvest dry season). The 7-day
  reference period makes agricultural, rural, female and least-educated cells the most exposed to it.

SECOND CORRECTION (#58, after reading the full 2021 statistical report, 506 pp., Wayback copy, on disk).
  The #57 'definition break' below is RETRACTED; the original I1 reading was right:
  - Methodology chapter (pp. 40-41, footnote 1): the 2021 LMS uses the 13th ICLS (1982) concept, and
    production of primary products for own consumption counts as economic activity. The 'for pay or
    profit' line in the key-findings glossary is a generic ILO glossary quote, not the measurement rule.
  - Questionnaire (col. 301): 'work for pay, profit, family gain and/or produce for own consumption',
    with 'work in agriculture for own use' and 'produce permanent goods for own family' listed as work.
  - Operational: 16,978,895 of the 41,637,071 employed (41%) are classified as subsistence farmers.
  - Exact replication: ILOSTAT 2021 EPR equals the report's Table 5.1 in all 12 cells (ages 15-19 to
    30-34 x total/male/female) and at 15-24 (50.77) and 25-34 (75.08).
  The binding confound is SEASON, flagged by ESS itself (section 1.5): June 2013 (peak; end of the school
  year) vs 25 Jan - 24 Feb 2021 (slack; school in session). Farmers with holdings who were idle 'off
  season' count as employed (absent), which absorbs part of the season effect, but not for family helpers
  or students. Published tables cannot size it: the 2021 report does not tabulate the 12-month usual
  status (collected in section 5 of the questionnaire, so the microdata can), and the 2013
  current-minus-usual gap is the same in urban (+2.7) and rural (+2.3) areas, so it is no season measure.
  PH5 (documented numbers): youth inactivity and NEET decomposition, 2013 vs 2021 (see code).

CORRECTION (#57) [RETRACTED in #58, kept for the record], after reading the 2021 key-findings report:
  I1 was WRONG. The 2021 report defines employment as work 'for pay or profit' (ILO glossary, ICLS-19;
  definitions page, p. 23), so own-use production is screened in the questionnaire in order to EXCLUDE it.
  The 2013 statistical report (p. 47) counts 'production of certain products for own consumption' as
  economic activity (ICLS-13). ILOSTAT's 2013 figures replicate the 2013 report (I2), so the ILOSTAT
  2013 -> 2021 series contains an UNFLAGGED definition break (obs_status is 'U' in both years, not 'B').
  PH3 cannot detect a break shared by the national and ILO series: its ratio stability is uninformative
  about the break (logic error, C20). Fieldwork dates confirmed: 25 Jan - 24/25 Feb 2021; Tigray excluded.
  PH4 (documented numbers, descriptive): comparisons where own-use production and farm seasonality
  matter least (urban areas), from the two reports:
    urban LFPR (current status) 66.5 (Jun 2013, statistical report p. 53) -> 61.8 (Feb 2021, annex 1B);
    urban UR 16.5 -> 17.9; urban EPR 55.5 (implied) -> 50.7; urban series 2016-2021 (UEUS + LMS):
    EPR 52.6, 50.1, 49.7, 50.7; urban youth (15-29) UR 21.6 -> 23.1;
    Addis Ababa EPR 47.6 -> 48.1, UR 24.2 -> 22.1 (annex 1A);
    national EPR 76.2 -> 59.5, LFPR 79.8 -> 64.7 (2013 includes Tigray, whose 2013 rates are close
    to the national ones); rural youth UR 3.1 -> about 12 (relaxed definition).
    [#58/#59: the reasoning that stood here ('which a person who no longer counts as employed can
    enter') assumed the retracted break and is withdrawn; the numbers stand.]
  PH6 (#59, documented numbers, descriptive): indirect season check from the 2021 key-findings annex
    Table 1A: national rates by survey month, Mar 1999 / Mar 2005 / Jun 2013 / Feb 2021.
"""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
I = ROOT / "data_raw/open_source/ilostat"
OUT = ROOT / "results"
EDU = {"EDU_AGGREGATE_LTB": "less_than_basic", "EDU_AGGREGATE_BAS": "basic", "EDU_AGGREGATE_INT": "intermediate", "EDU_AGGREGATE_ADV": "advanced", "EDU_AGGREGATE_TOTAL": "total"}
AGES = {"AGE_10YRBANDS_Y15-24": "15-24", "AGE_10YRBANDS_Y25-34": "25-34"}
SEX = {"SEX_T": "all", "SEX_M": "men", "SEX_F": "women"}
YEARS = (2013, 2021)


def tab(fname, ind):
    u = pd.read_csv(I / fname)
    expect = fname.split("_A_ETH")[0]
    assert set(u.indicator) == {expect}, f"{fname} contains {set(u.indicator)}, expected {expect} (file-swap guard)"
    u = u[(u.time.isin(YEARS)) & u.classif1.isin(AGES) & u.classif2.isin(EDU) & u.sex.isin(SEX)]
    assert (u.source == "BA:1126").all(), "both years must come from the same national LFS source"
    u = u.assign(age=u.classif1.map(AGES), edu=u.classif2.map(EDU), sexg=u.sex.map(SEX))
    return u.pivot_table(index=["sexg", "age", "edu"], columns="time", values="obs_value").rename(columns=lambda c: f"{ind}_{c}")


def main():
    epr = tab("EMP_DWAP_SEX_AGE_EDU_RT_A_ETH.csv", "EPR")
    lfpr = tab("EAP_DWAP_SEX_AGE_EDU_RT_A_ETH.csv", "LFPR")
    pop = tab("POP_XWAP_SEX_AGE_EDU_NB_A_ETH.csv", "POP")
    une = pd.read_csv(I / "UNE_DEAP_SEX_AGE_EDU_RT_A_Y15-24_all_2000plus.csv")
    une = une[(une.ref_area == "ETH") & une.time.isin(YEARS) & une.classif2.isin(EDU)].assign(edu=lambda z: z.classif2.map(EDU))
    d = epr.join(lfpr).join(pop)
    for y in YEARS:  # identity: employment cannot exceed the labour force
        assert (d[f"EPR_{y}"] <= d[f"LFPR_{y}"] + 1e-9).all(), f"EPR > LFPR in {y}: check file contents"
    res = {"prespecified_in_docstring": True}
    # I2 replication
    rep_emp, rep_pop = 5_047_055, 6_507_320
    ilo = pd.read_csv(I / "EMP_DWAP_SEX_AGE_RT_A_ETH.csv")
    ilo2024 = ilo[(ilo.time == 2013) & (ilo.sex == "SEX_T") & (ilo.classif1.str.endswith("Y20-24"))].obs_value
    assert len(ilo2024) >= 1
    res["I2_replication_2013_EPR_20_24"] = {"report_pct": 100 * rep_emp / rep_pop, "ilostat_pct": float(ilo2024.iloc[0]), "diff_pp": 100 * rep_emp / rep_pop - float(ilo2024.iloc[0]),
                                            "unemployment_report_relaxed_pct": 9.1, "unemployment_ilostat_strict_pct": 5.0}
    # I3 comparisons
    ur = lambda epr_, lfpr_: float(100 * (1 - epr_ / lfpr_))  # PH1 identity
    out = {}
    for (sx, ag), g in d.groupby(level=["sexg", "age"]):
        g = g.droplevel(["sexg", "age"])
        levels = [e for e in ("less_than_basic", "basic", "intermediate", "advanced") if e in g.index]
        tot = g.loc[levels, ["POP_2013", "POP_2021"]].sum()
        sh = g.loc[levels, ["POP_2013", "POP_2021"]].div(tot)
        within = float(((sh.POP_2013 + sh.POP_2021) / 2 * (g.loc[levels, "EPR_2021"] - g.loc[levels, "EPR_2013"])).sum())
        comp = float(((sh.POP_2021 - sh.POP_2013) * (g.loc[levels, "EPR_2013"] + g.loc[levels, "EPR_2021"]) / 2).sum())
        out[f"{sx}_{ag}"] = {"by_education": {e: {"EPR": [float(g.loc[e, "EPR_2013"]), float(g.loc[e, "EPR_2021"])],
                                                  "LFPR": [float(g.loc[e, "LFPR_2013"]), float(g.loc[e, "LFPR_2021"])],
                                                  "POSTHOC_PH1_UR_implied": [ur(g.loc[e, f"EPR_{y}"], g.loc[e, f"LFPR_{y}"]) for y in YEARS],
                                                  "pop_share_pct": [float(100 * sh.loc[e, "POP_2013"]), float(100 * sh.loc[e, "POP_2021"])]} for e in levels},
                             "EPR_total": [float(g.loc["total", "EPR_2013"]), float(g.loc["total", "EPR_2021"])] if "total" in g.index else None,
                             "POSTHOC_PH1_UR_total_implied": [ur(g.loc["total", f"EPR_{y}"], g.loc["total", f"LFPR_{y}"]) for y in YEARS] if "total" in g.index else None,
                             "shift_share_EPR_change_pp": {"within_education": within, "composition": comp, "sum": within + comp}}
        # PH2 pooled post-basic, weighted by population (EPR and LFPR are per-population ratios, so this is exact)
        pb = [e for e in ("intermediate", "advanced") if e in g.index]
        pooled = {}
        for y in YEARS:
            w = g.loc[pb, f"POP_{y}"] / g.loc[pb, f"POP_{y}"].sum()
            e_, l_ = float((w * g.loc[pb, f"EPR_{y}"]).sum()), float((w * g.loc[pb, f"LFPR_{y}"]).sum())
            pooled[y] = {"EPR": e_, "LFPR": l_, "UR_implied": ur(e_, l_), "pop_share_pct": float(100 * sh.loc[pb, f"POP_{y}"].sum())}
        out[f"{sx}_{ag}"]["POSTHOC_PH2_post_basic_pooled"] = {k: [pooled[y][k] for y in YEARS] for k in ("EPR", "LFPR", "UR_implied", "pop_share_pct")}
    res["I3_EPR_LFPR_by_education"] = out
    assert (une.sex == "SEX_T").all() and set(une.indicator) == {"UNE_DEAP_SEX_AGE_EDU_RT"}
    res["I3_UR_15_24_all"] = {e: [float(une[(une.edu == e) & (une.time == y)].obs_value.iloc[0]) for y in YEARS]
                              for e in ("less_than_basic", "basic", "intermediate", "advanced", "total")}
    # PH1 check: identity-implied UR vs the published UR file (both sexes, 15-24)
    chk = {}
    for e, v in res["I3_UR_15_24_all"].items():
        imp = out["all_15-24"]["POSTHOC_PH1_UR_total_implied"] if e == "total" else out["all_15-24"]["by_education"][e]["POSTHOC_PH1_UR_implied"]
        chk[e] = [round(a - b, 3) for a, b in zip(imp, v)]
        assert all(abs(x) < 0.5 for x in chk[e]), f"implied UR disagrees with the published UR for {e}: {chk[e]}"
    res["POSTHOC_PH1_check_implied_minus_published_UR_pp"] = chk
    # PH3 national headline vs ILO-processed series (UR ratios)
    nat = {2013: {"src": "NLFS 2013 key findings (on disk), aged 10+, June 2013", "LFPR": 79.8, "EPR": 76.2, "UR": {"all": 4.5, "men": 2.7, "women": 6.5}},
           2021: {"src": "ENA 17 Aug 2021 (LFPR about 65, UR 8.0; Jan-Feb 2021; Tigray excluded); sex split from a key-findings copy via search; age base not stated", "LFPR": 65.0, "EPR": None, "UR": {"all": 8.0, "men": 5.0, "women": 11.7}}}
    ua = pd.read_csv(I / "UNE_DEAP_SEX_AGE_RT_A_ETH.csv"); ea = pd.read_csv(I / "EMP_DWAP_SEX_AGE_RT_A_ETH.csv")
    assert set(ua.indicator) == {"UNE_DEAP_SEX_AGE_RT"} and set(ea.indicator) == {"EMP_DWAP_SEX_AGE_RT"}
    pick = lambda t, y, s: float(t[(t.time == y) & (t.sex == s) & (t.classif1 == "AGE_YTHADULT_YGE15")].obs_value.iloc[0])
    ph3 = {}
    for y in YEARS:
        ilo_ur = {SEX[s]: pick(ua, y, s) for s in SEX}
        ilo_epr = pick(ea, y, "SEX_T")
        ph3[y] = {"national": nat[y], "ilo_15plus": {"UR": ilo_ur, "EPR": ilo_epr, "LFPR_implied": ilo_epr / (1 - ilo_ur["all"] / 100)},
                  "ratio_national_to_ilo_UR": {k: nat[y]["UR"][k] / ilo_ur[k] for k in ilo_ur}}
    res["POSTHOC_PH3_national_vs_ilo"] = ph3
    res["POSTHOC_PH3_note"] = ("A ratio check cannot detect a change shared by both series (#57). #58: there is no definition break; "
                               "ILOSTAT 2021 reproduces the national report exactly, so the ratio stability simply reflects the same data")
    # PH4 documented values (reports on disk: ESS_NLFS_2013_statistical_report.pdf, ESS_NLFS_2013_key_findings.pdf,
    # ESS_LFMS_2021_key_findings.pdf); descriptive comparisons where the definition break and farm seasonality matter least
    urb13_lfpr, urb13_ur = 66.5, 16.5
    ph4 = {"definition_2013": "economic activity includes production of certain products for own consumption (statistical report p. 47; ICLS-13)",
           "definition_2021": ("13th ICLS concept, own-consumption production counted (statistical report pp. 40-41; questionnaire col. 301; "
                               "41% of employed are subsistence farmers). [#57 had cited the key-findings glossary 'for pay or profit' line; retracted in #58]"),
           "urban": {"LFPR": [urb13_lfpr, 61.8], "UR_relaxed": [urb13_ur, 17.9], "EPR": [urb13_lfpr * (1 - urb13_ur / 100), 50.7],
                     "EPR_series_2016_2018_2020_2021": [52.6, 50.1, 49.7, 50.7], "youth_15_29_UR": [21.6, 23.1]},
           "addis_ababa": {"LFPR": [62.8, 61.8], "EPR": [47.6, 48.1], "UR_relaxed": [24.2, 22.1]},
           "national_10plus": {"LFPR": [79.8, 64.7], "EPR": [76.2, 59.5], "UR_relaxed": [4.5, 8.0]},
           "rural_youth_15_29_UR_relaxed": [3.1, 12.0]}
    ph4["change_pp"] = {"urban_EPR": ph4["urban"]["EPR"][1] - ph4["urban"]["EPR"][0], "addis_EPR": 48.1 - 47.6, "national_EPR": 59.5 - 76.2}
    res["POSTHOC_PH4_definitions_and_urban"] = ph4
    # PH5 documented counts, ages 20-24 (exact in both reports). 2013: SR pp. 121-123 (population, employed), Summary
    # Table 4.6a p. 57 (inactive and % by reason), Summary Table 6.1 p. 93 (UR 9.1, relaxed). 2021: SR Table 4.1a p. 45,
    # Table 4.5a (inactive by reason). Unemployed 2013 = population - employed - inactive (identity).
    pop13, emp13, ina13 = 6_507_320, 5_047_055, 954_786
    une13 = pop13 - emp13 - ina13
    assert abs(100 * une13 / (pop13 - ina13) - 9.1) < 0.1, "2013 identity must reproduce the published 20-24 UR (9.1)"
    sh13 = {"student": 53.9, "home_maker": 18.2, "pregnancy": 15.8}
    pop21, emp21, une21, ina21 = 7_613_580, 4_558_302, 765_266, 2_290_012
    r21 = {"student": 1_207_081, "home_maker": 657_303, "pregnancy": 296_332, "disability": 24_701, "illness": 54_643,
           "remittances": 9_150, "covid": 4_378, "others": 36_424}
    assert sum(r21.values()) == ina21 and emp21 + une21 + ina21 == pop21, "2021 table must add up"
    pct = lambda x, n: 100 * x / n
    ph5 = {"age": "20-24",
           "share_of_population_pct": {
               "employed": [pct(emp13, pop13), pct(emp21, pop21)],
               "unemployed_relaxed": [pct(une13, pop13), pct(une21, pop21)],
               "inactive": [pct(ina13, pop13), pct(ina21, pop21)],
               "inactive_student": [pct(ina13 * sh13["student"] / 100, pop13), pct(r21["student"], pop21)],
               "inactive_home_maker": [pct(ina13 * sh13["home_maker"] / 100, pop13), pct(r21["home_maker"], pop21)],
               "inactive_pregnancy": [pct(ina13 * sh13["pregnancy"] / 100, pop13), pct(r21["pregnancy"], pop21)]},
           "NEET_reconstructed_pct": [pct(une13 + ina13 * (1 - sh13["student"] / 100), pop13), pct(une21 + ina21 - r21["student"], pop21)],
           "NEET_ilostat_pct": [13.9, 23.6],
           "note": "NEET reconstruction assumes no unemployed person is a student; 2013 reason counts are rebuilt from published percentages"}
    res["POSTHOC_PH5_youth_20_24_decomposition"] = ph5
    ph6 = {"source": "2021 LMS key findings, annex Summary Table 1A (aged 10+; 2021 excludes Tigray)",
           "months": ["Mar 1999", "Mar 2005", "Jun 2013", "Feb 2021"],
           "LFPR": [75.1, 80.7, 79.8, 64.7], "EPR": [69.1, 76.6, 76.2, 59.5], "UR_relaxed": [8.0, 5.0, 4.5, 8.0],
           "Amhara_EPR": [69.8, 80.5, 80.4, 62.9], "Oromia_EPR": [71.6, 77.5, 79.4, 60.4]}
    ph6["EPR_change_pp"] = {"Mar2005_to_Jun2013": ph6["EPR"][2] - ph6["EPR"][1], "Jun2013_to_Feb2021": ph6["EPR"][3] - ph6["EPR"][2]}
    ph6["reading"] = ("Slack-season (Mar 2005) and peak-season (Jun 2013) national rates were nearly identical, so slack-season "
                      "measurement alone did not produce low rates before. Indirect evidence only, not a bound: 2005-2013 trends "
                      "(enrolment, structural change) could offset a season effect, and February is not March.")
    res["POSTHOC_PH6_indirect_season_check"] = ph6
    res["POSTHOC_PH5_urban_rural_UR_relaxed_by_age"] = {
        "source": "2013 SR Summary Table 6.1 p. 93; 2021 SR Table 6.1",
        "urban": {"15-19": [23.1, 21.1], "20-24": [25.8, 28.9], "25-29": [17.2, 19.9], "30-34": [13.9, 15.4], "all": [16.5, 17.9]},
        "rural": {"15-19": [3.1, 7.1], "20-24": [4.0, 9.2], "25-29": [2.1, 8.2], "30-34": [1.6, 4.2], "35-39": [1.2, 4.0], "45-49": [1.0, 3.1], "all": [2.0, 5.2]}}
    (OUT / "interim_national_2013_2021_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
