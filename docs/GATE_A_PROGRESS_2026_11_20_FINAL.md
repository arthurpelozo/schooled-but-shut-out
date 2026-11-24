# Gate A verdict: PASS WITH CONDITIONS (20 Nov 2026)

Scripts:
- `170_gateA_official_outcomes.py` (Ethiopia A1)
- `172_gateA_preparation_premise.py` (A8, M3, T3 groundwork)
- `173_gateA_completion.py` (A2, A3, A4, A7, A10, T3 censoring)

Outputs:
- `gateA_replication_check_all_2026_11_20.csv`
- `gateA_completion_2026_11_20.json`
- `gateA8_preparation_premise_ethiopia_2026_11_19.json`

| Task | Result | Verdict | Consequence for Gate B |
|---|---|---|---|
| **A1 / A3: official outcomes** | **NEET and last-week employment are within ±1.5pp of the official figures in all 3 countries**, for the OC at 22, the YC at 22 and the OC at 29: Ethiopia 7.1/15.6/26.6 vs 7/16/25.5; India 21.5/19.6/18.8 vs 20.8/20.9/19.0; Peru 8.6/5.6/7.5 vs 9.0/6.4/7.5. India's activity split also passes. **Peru's study split fails by about 4pp**: our enrolment runs higher (work-and-study 36 vs 32 for the YC, 31 vs 27 for the OC). Ethiopia's study-only share is off by 1.8pp. | PASS for NEET and employment; **partial pass for enrolment** | **Primary outcome = official NEET (12-month work).** Enrolment outcomes are secondary; Peru's enrolment is flagged as not replicated. |
| **A2: Ethiopia education** | Grade 12: 16.6 → 22.1 vs official 18.9 → 25.7. University: 16.8 → 12.3 vs 17.6 → 13.6. TVET: 17.2 → 13.6 vs 18.3 → 14.8. **The changes match within 1.3pp; the levels run 1–3.6pp low.** Restricting the OC to R7 respondents does not close the gap. | Partial pass (changes yes, levels no) | Use education variables for *changes* and transitions, not levels. Open item. |
| **A4: sites** | **Exactly 20 Round 1 baseline sites per cohort and country.** The 21st `clustid` code belongs to movers. `clustid` tracks *current* residence. In Ethiopia it differs from the R1 site for 6.7% of the OC at 15 and 29% at 22, and for 12% of the YC at 15 and 41% at 22. The pilot used the site at age 15. | Resolved | **Cluster on, and use fixed effects for, the R1 baseline site** (fixed in time, determined before treatment, always 20 sites). The pilot must be redone this way. |
| **A5: questionnaire crosswalk** | **Correction (20 Nov, ANALYSIS_LOG #25):** the farm item is *not* identical. R5 says 'farm owned or rented by you or any member of your household'; R7 says 'by a member of your household'. Any-of-three work and NEET remain comparable; the farm/non-farm split does not. Original text: the three 12-month work items are identically worded in R5 and R7 (Ethiopia and India: `WRMM12R5`/`WRNO12R5`/`WROW12R5`; Peru: `W12MEMR5`/`W12NOMR5`/`W12OWNR5`; R7: `lst12*r7`). "Reason for not looking for work" gained **code 9 ("no work matching qualifications") in R7**. | Pass for the primary outcome; NEET-reason shares not fully comparable | Collapse code 9 into "other" when comparing reasons. |
| **A6: mode** | Phone interviews: 129 YC and 64 OC, Ethiopia only (two Amhara sites). Excluded, as in the official figures. | Pass | Phone cases are used only in sensitivity checks. |
| **A7: interview season** | Ethiopia: OC Oct 2016–Jan 2017; YC Oct–Dec 2023, with 12% in Feb–Apr 2024. India: Aug–Dec in both cohorts. Peru: Jun–Nov in both. | Pass | Interview-month control as a robustness check. |
| **A8: preparation premise** | The OC's equated maths score falls from age 12 to 15 (445 → 413), and the YC is behind at 12. **The +43-point gap at 15 is probably a test-form artefact.** The YC is more schooled and only modestly more skilled. | **Premise revised** | No cross-cohort maths levels in E1. The enrolment "divergence" must be re-tested. |
| **A9: chronology** | **Primary source (ESAA 2021/22):** the Grade 10 national exam was abolished in 2019/20, and 948,322 registered for the 2021/22 EHEECE. **Secondary sources:** the 2022 exam was completed on 21 Oct 2022 (3.3% passed); the 2023 exam ran July–Aug 2023 (3.2%); the remedial route opened in Feb 2023. The exam sittings of the 2019/20 and 2020/21 classes are **still unverified**. | Partial | T3 treats "first G12 year ≥ 2021" as post-reform; the earlier sitting dates are a sensitivity item. |
| **A10: attrition** | **Ethiopia, R1 → age 22.** OC (n = 1,000): 857 interviewed, 11 died, 61 abroad, 56 not found, 12 refused. YC (n = 1,999): 1,555 interviewed, 107 died (mostly in early childhood), 110 abroad, 149 not found, 62 refused. **Retention among survivors: OC 86.7%, YC 82.2%.** Migration abroad is similar (6.1% vs 5.5%); more YC are "not found" (7.5% vs 5.6%). India retention: OC 92%, YC 91%. Peru: OC 85%, YC 83%. | Pass (documented) | Lee bounds; scenario bounds for people abroad (5–6% in Ethiopia). |
| **T3: right-censoring** | Share **ever** in university after the first G12 year, by class (school year starting): **2018: 71%; 2019: 65%; 2020: 41%; 2021: 27%; 2022: 8%**. 2023 is censored by construction. Interview timing does not explain the drop for the 2021 class: 31% for those interviewed before Dec 2023 vs 10% later (n = 19). | See challenge | — |

## Challenge to the T3 pattern (written before Gate C)
- **The decline starts *before* the reform.** The 2019 → 2020 drop (65 → 41) comes before the first reformed exam (Oct 2022, taken by the class starting 2021). That is consistent with COVID disruption (the 2020/21 school year) **or** with selection: later Grade 12 classes contain more delayed, less-prepared students, the marginal students that M3 identified.
- **The 2022 class is partly censored.** It sat the exam in July–Aug 2023, and most R7 interviews took place in Oct–Nov 2023, around placement time. Its 8% is a lower bound.
- So the reform-specific step (2020 → 2021: 41 → 27) is real but **not cleanly separable from a trend already under way.** Gate C must estimate the transition holding maths rank and grade at 15 fixed, against an OC benchmark, before attributing any of it to the exam.

## Decisions carried into Gate B (design deviations D14–D17)
- **D14** Primary outcome = official 12-month NEET; enrolment is secondary.
- **D15** Clustering and fixed effects on the R1 baseline site (20 sites).
- **D16** The preparation vector excludes cross-cohort maths levels. Main specification: within-cohort maths percentile + grade at 15 + enrolment at 15 + wealth + sex + urban + caregiver education. Sensitivities: an interpolated OC maths score; PPVT within language.
- **D17** Attrition: Lee bounds plus scenarios for migrants abroad (§5.4).

## Follow-up fixes (20 Nov, same day)
- **Peru enrolment: RESOLVED.** The official figures use "currently in full-time education, attending regularly": `ENRSCHR5 == 1` in R5 and `curredur7 == 1` in R7. With that definition:

  | Peru | Ours | Official |
  |---|---|---|
  | OC 22: work only / work+study / study only / NEET | 53.9 / 28.8 / 8.1 / 9.2 | 55 / 27 / 9 / 9 |
  | YC 22: work+study / study only / NEET | 32.8 / 11.0 / 6.1 | 32 / 10 / 6.4 |

  Every figure is within ±1.8pp; only OC work+study is above ±1.5. **Rule (D14a):** use the full-time education item for Peru, and constructed `enrol` for Ethiopia and India (where NEET and the activity split already pass). Ethiopia and India have `curredur7` in R7 but no equivalent full-time item in R5, so constructed `enrol` stays there for cross-round consistency.
- **Ethiopia university and TVET: RESOLVED.** Excluding phone interviews, as the official figures do, gives:

  | Ethiopia, ever enrolled | Ours | Official |
  |---|---|---|
  | University (OC / YC) | 16.8 / 13.4 | 17.6 / 13.6 |
  | TVET incl. teacher training (OC / YC) | 17.2 / 14.9 | 18.3 / 14.8 |

  All within ±1.1pp.
- **Ethiopia Grade 12 completion: EXPLAINED, not resolved.**
  - OC: 18.3% under any definition (official 18.9).
  - YC: the official 25.7% lies between "completed by passing" (codes 1 and 7: **21.6%**) and "reached the end of G12, including those who failed" (codes 1, 2 and 7: **30.0%**).
  - The definitions diverge for the YC because **121 of the 517 YC ever in Grade 12 report failing the course or exam at least once**. Among OC Grade 12 records, only 5 of 124 report failing.
  - "Completed Grade 12" therefore changed meaning between cohorts as exam failure rose. **Rule (D14b):** report both definitions. Use "reached the end of G12" for the progression link and "passed" for the tertiary-gate link.
  - **This is itself direct evidence for H2:** self-reported failure at G12 is roughly six times as common in the YC. It is flagged for Gate C, not interpreted yet: COVID-era disruption and selection could also raise failure rates.
- **Exam calendar: mostly RESOLVED.** The MoE news page (11 Nov 2021) reports that the first round of the 2013 E.C. (2020/21) exam ended in November 2021, with 565,255 sitting it, under the pre-reform administration. The 2012 E.C. (2019/20) exam was COVID-delayed into 2021. Sources disagree on exact dates and counts (358,000 vs 565,255). **Mapping used in T3:** G12 classes starting in 2019 and 2020 sat delayed, pre-reform exams in 2021; the class starting in 2021 sat the first university-campus exam (completed 21 Oct 2022; 3.3% passed); the class starting in 2022 sat the July–Aug 2023 exam (3.2%).

## Open items (do not block Gate B)
- A2 education levels (1–3.6pp low).
- Peru's enrolment definition.
- A9 sitting dates for the 2019/20 and 2020/21 exams.
- Ministry of Education tertiary-intake series.
