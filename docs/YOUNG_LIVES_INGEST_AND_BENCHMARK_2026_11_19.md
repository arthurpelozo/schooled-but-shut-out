# Young Lives — ingestion, sample flow and descriptive benchmark

19 November 2026. Aggregate outputs only; no participant-level records are
reproduced. Restricted microdata sit in
`data_raw/restricted/young_lives/` (UK Data Service End User Licence, not to be
committed or redistributed). Zip hashes are in `INGEST_MANIFEST.json`.

## Ingested studies
9543 (R1–7 constructed), 9538 (R7), 8357 (R5), 7931 (R4), 6853 (R3), 6852 (R2),
9070 (COVID calls 1–5 constructed). All extracted cleanly (no unsafe paths).

**Missing and needed:** study **7483** (R1–5 constructed). The 9543
documentation (TN63) states that the IRT-equated maths, reading and PPVT scores
are not in the 9543 files and are distributed separately. The UKDS catalogue
confirms that 7483 contains `7483_all_countries_math_irt_scores`
(32,632 cases). The earlier recommendation to skip 7483 was wrong.

## Sample flow — interviewed participants by round
| Country | Cohort | R1 | R2 | R3 | R4 | R5 | R7 | Retained at age 22 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ethiopia | OC | 1,000 | 979 | 974 | 908 | **814** | 696 | 81% (R5) |
| Ethiopia | YC | 1,999 | 1,912 | 1,885 | 1,875 | 1,812 | **1,535** | 77% (R7) |
| India | OC | 1,008 | 994 | 977 | 952 | **922** | 847 | 91% (R5) |
| India | YC | 2,011 | 1,950 | 1,931 | 1,915 | 1,900 | **1,826** | 91% (R7) |
| Peru | OC | 714 | 685 | 678 | 635 | **608** | 517 | 85% (R5) |
| Peru | YC | 2,052 | 1,963 | 1,943 | 1,902 | 1,860 | **1,702** | 83% (R7) |

Sentinel sites: Ethiopia 22, India 22, Peru 25. Retention to 22 is similar
across cohorts, so cross-cohort differential attrition is small at the
aggregate level. Selectivity by baseline characteristics is still to be tested.

## Descriptive benchmark at age 22 (unweighted, constructed panel)
| Country | Cohort (year at 22) | Employed (last week, or has job) | Worked last year | Enrolled | NEET (approx.) | Ever married/cohabited | Has a child | n |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ethiopia | OC 2016 | 66.0% | 79.1% | 36.1% | 13.9% | 20.3% | 13.9% | 814 |
| Ethiopia | YC 2023 | 53.9% | (8% coverage) | 33.7% | 22.6% | 12.7% | 9.4% | 1,535 |
| India | OC 2016 | 60.4% | 67.2% | 21.3% | 26.2% | 34.5% | 24.1% | 922 |
| India | YC 2023 | 53.2% | 62.9% | 31.7% | 24.1% | 24.6% | 16.1% | 1,826 |
| Peru | OC 2016 | 69.1% | 82.7% | 40.0% | 13.0% | 33.5% | 28.4% | 608 |
| Peru | YC 2023 | 67.5% | 82.8% | 47.5% | 12.1% | 27.6% | 22.0% | 1,702 |

NEET here is "not employed last week and not enrolled". Training is not yet
included.

**Implementation check passed (qualitatively).** These reproduce the legacy
report: employment at 22 falls in Ethiopia and India, Ethiopian NEET rises
(+8.7pp, ×1.6, "increased", not "doubled"), and India has the highest NEET.

**First discriminating pattern (exploratory).** The report attributes falling
employment to longer schooling. That fits **India** (employment −7.2pp,
enrolment +10.4pp, NEET flat). It does **not** fit **Ethiopia** (employment
−12.1pp, enrolment −2.4pp, NEET +8.7pp), which points instead to an absorption
explanation (COVID at 19/20, conflict, drought). Marriage and childbearing at 22
fell in all three countries, so a rise in early family formation cannot explain
the drop in employment. To do: conditioning on age-15 preparation, uncertainty
clustered by site, and gender splits.

## Measurement findings (verified in the files)
1. **Aspiration items differ by cohort.** OC at 15 (R3, `FTRWRKR3`) was asked about the job "when you are about 20". YC at 15 (R5, `JOBLKER5`) was asked about "about 25". Desired occupation, not a probability. Use only with a horizon caveat, or restrict to occupational category.
2. **Test scores.** The raw files hold item-level PPVT and maths. Cross-cohort comparison needs the IRT-equated scores from 7483.
3. **Constructed panel gaps.** Job type, employment type and written contract are missing for OC at R5 (take them from R5 raw files). Ethiopia R7 YC has `work_12` and `typesite` at only 8% coverage. India R7 lacks `ageyea`.
4. **Ethiopia R7.** About 8–9% were interviewed by phone. Tigray is included (282 YC respondents). Region 16 appears to be the new Sidama split from SNNP, so harmonise at the site (`clustid`) level.
