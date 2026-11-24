# Completion checklist: design items not yet run (audited 20 Nov 2026; updated after scripts 181–194)

This audit checks `RESEARCH_DESIGN_2026_11_19.md` §4–§6 against what was actually run. The results live in `ANALYSIS_LOG.md` and in the JSON outputs listed against each item.

**Self-audit finding before the new runs.** Gate C had labelled H1 and H8 "supported" without the §6.5 selection-sensitivity condition. This is now resolved: see C-11.

## Gate B (script 181 → `gateB_completion_2026_11_20.json`)
| ID | Item | Status | Result (Ethiopia NEET E1 unless stated) |
|---|---|---|---|
| B-1 | Reference groups | ✅ | OC reference 7.9; YC reference 7.8 [3.7, 11.9]; pooled (Neumark) 7.0 [3.2, 10.8] |
| B-2 | Functional form | ✅ | Logit 7.7 [3.3, 12.0]; gradient boosting OB 7.3 [2.4, 12.1]; cross-fitted DR with boosting 7.7 [2.5, 12.9] |
| B-3 | Trimmed common support | ✅ | Ethiopia: 0% trimmed (full overlap). India: 1.8% trimmed; DR −5.2 [−9.6, −0.7] |
| B-4 | Aspirations / self-efficacy at 12 | ⏸ deferred | Not in the constructed files; raw OC-R2 and YC-R4 items differ in wording and horizon, so comparability is not established |
| B-5 | S1 (500 reps) + S5 calibration | ✅ | S1 mean −0.08pp [−4.0, 3.4]. S5: E1 between 4.4 and 13.0pp across all 10 deciles of p̂(NEET); 2 of 10 deciles fall outside the null band. A broad shift, not concentrated in one segment. |
| B-6 | Hump-shaped injection | ✅ | Bias +0.35pp; coverage 0.96; shape across maths terciles recovered |
| B-7 | Determinism | ✅ | Two reruns identical; SHA-256 of the inputs recorded |
| B-8 | Movers scenario + breakdown point | ✅ | Abroad imputed at movers' NEET rate (OC 10.4%, YC 19.0%): 8.1. **No breakdown point:** even with all 388 YC attritors set to NEET = 0, E1 = +4.7 |
| B-9 | CR2 / Imbens–Kolesár; RI within site | ✅ | Pooled δ 7.7: CR2 p = 0.0012 (df 17.9); RI p < 0.0003 |
| B-10 | Secondary family by sex, Romano–Wolf | ✅ | NEET: women +8.8 (p_RW 0.027), men +7.0 (< 0.001). Work 12m: women −17.5 (0.002), men −7.8 (0.076). Enrolment: ns. **Ever tertiary (ITT): −12.5 (< 0.001)**; women −13.4, men −11.8 |

## Gate C (scripts 192, 193, 194 → `gateC_completion_*.json`, `gateC_followups_*.json`, `challenge_checks_*.json`)
| ID | Item | Status | Result |
|---|---|---|---|
| C-1 | Insurance test | ✅ | **By maths tercile:** low +9.7 and mid +9.7 (both outside the null band); **high +4.5 (inside the band)**. Linear trend −6.1pp per unit of rank (p = 0.15). **By grade at 15:** 0–4 +2.8 (inside); 5–6 +12.2 and 7–8 +7.8 (outside); 9+ +8.8 (inside, wide) |
| C-2 | Deciles of P(tertiary) + null band | ✅ | Deciles 3, 4, 6, 7 and 8 fall outside the band. Peak in deciles 6–7 (+17pp). The linear trend is ns (p = 0.50) |
| C-2b (added) | Formal hump test (F3/F3b; **exploratory**: functional form chosen after seeing the deciles) | ✅ | YC quadratic −64.9pp (p = 0.003), peak at rank 0.46. OC in-sample quadratic −7.8 (p = 0.48). **Difference −57.0 (p = 0.023)** |
| C-3 | ITT exam timing (predicted class) | ✅ | Ever tertiary: reform-exposed minus pre-reform **−10.6pp (p = 0.025)**. NEET +4.3 (p = 0.32). Too-delayed group: −3.3 / +2.8 |
| C-4 | OC employment trajectory | ✅ (descriptive) | Last-week employment: 62.2 (22, 2016) → 63.4 (pre-COVID) → 49.1 / 55.3 / 52.7 (calls) → 63.6 (29, 2023). **Recovered by 2023** |
| C-5 | Coefficient stability (H6) | ✅ | No significant change. NEET: grade slope +1.4pp per grade (p = 0.14), maths slope −9.6 (p = 0.09); the direction is consistent with H6. **H6: not detected** |
| C-6 | E1 by family status | ✅ after fix (F1) | First version invalid: it did not net out the OC same-group residual. **Corrected (YC minus OC same-group residual):** men +6.2 [1.9, 10.4]; women with no partner and no child +8.9 [2.3, 15.5]; women with a partner or child +23.1 [7.7, 38.4] |
| C-7 | Job quality | ✅ after fix (F4) | First version compared non-comparable groups. **Written contract among employees of non-household employers:** OC 22: 24.2% (n = 248); YC 22: 19.9% (n = 366); OC 29: 49.8%. Hours: R5 and R7 instruments not comparable, so no comparison is made. Earnings: **done in W-3** (deflator D21) |
| C-8 | Exam-failure attribution | ✅ | "Would not have failed exams [without COVID/conflict]": 1.5% of the YC (10.5% of the 171 who answered). Not informative about the reform |
| C-9 | NEET components, OC 22 → 29 | ✅ | Childcare 3.4 → 15.1pp; searching 2.0 → 5.7; other 0.7 → 3.4 |
| C-10 | Sequential (Shapley) decomposition | ✅ | Model total +7.6 [3.0, 11.2]. Reach end of G12: −0.5 [−1.0, 0.4]. **Enrolled at 22 given reach: +3.0 [1.0, 5.9] (39%).** **NEET given not enrolled: +5.1 [0.1, 8.8] (67%)** |
| C-11 | Selection sensitivity (Oster δ) | ✅ | E1 pooled: **δ = 9.4**. Tertiary given reached G12: δ = −3.3 (adding X *widens* the gap). NEET given not enrolled and never reached G12: δ = −112. **The key caveat:** the main unobservable, absolute skill, is exactly what cross-cohort maths cannot measure (A8), so the proportional-selection assumption is weakest for the tertiary link |
| C-12 | E4 range | ✅ | Period share of the raw change at 22: **(a) ≥ 100%** (all, men, women; common-age-profile assumption); **(c) ILOSTAT 66% (men) to 93% (women), 83% overall** [#59: direction only; season-confounded]; (b) pre-shock validation within 1pp |
| C-13 | Multiplicity | ✅ after fix (F5) | First version wrongly included a placebo test. **Holm over 10 confirmatory tests:** links L2 (p 0.0007), L3b (0.006) and L3 (0.010) survive. Exam ITT (0.18), adjusted exam class (0.36), conflict (0.36), head-teacher COVID support (0.57) and insurance trend (0.57) do **not** |
| C-14 | India and Peru | ✅ | NEET given not enrolled: India −1.9 [−8.1, 4.2], Peru −1.0 [−6.1, 4.1], no deterioration. No insurance pattern (trends ns) |

## Added challenge checks (not in the design; triggered by results)
| ID | Check | Result |
|---|---|---|
| F2 | OC 22 → 29 by sex | Men: NEET 2.1 → 10.9, **but** 12-month work 86.2 → 87.4 and last-week employment 71.4 → 80.8 (both up). Women: 12-month work 71.3 → 53.5; childcare 7.2 → 31.8pp |
| F6 | OC NEET at 29 by status at 22 | Ethiopian men: NEET at 29 is 13.3% if enrolled at 22 and 8.8% if not. **10.2% of men working at 22 are not working at 29** (India 3.0%, Peru 0.9%) |
| F6b | The same churn before the shock (19 → 22, 2013–16) | Men working at 19 and not working at 22: **Ethiopia 9.2%, India 9.4%, Peru 8.0% (identical).** Ethiopia's churn did not fall with age in 2016–23, while India's and Peru's did. **Supports a period effect** |
| F7 | E1 by attainment at 22, relative to the OC in the same band | G8 or less +8.3 [1.1, 15.4]; G9–11 without G12 +7.5 [1.3, 13.8]; **reached G12 +11.4 [4.4, 18.4]** (OC NEET 3.3% → YC 15.1%). Divergence at every attainment level, largest among G12 reachers |

## Causal "why" (added 20 Nov; scripts 198–200)
| ID | Item | Status | Result |
|---|---|---|---|
| W-1 | Subjective counterfactual (R7 9.3.2), pre-specified | ✅ | STE +2.9 [−0.5, 6.3] = 39% of E1; E1_cf 4.5, not equivalent to 0. Women and urban fully attributed |
| W-2 | Sector decomposition of the work divergence | ✅ | Non-farm self-employed −7.7 of −11.8; farm +0.3 |
| W-3 | Price–quantity (real earnings; replaces C-7 "earnings not analysed") | ✅ | Log real wage −0.25 [−0.39, −0.11]; Lee [−0.43, −0.08]; employee share −4.0pp, so demand contraction |
| W-4 | Livelihood / net-buyer | ✅ (uninformative) | 94% of rural households own livestock; contrast CI [−11, 29] |
| W-5 | Shock timeline (2.2 grid; 17.1 conflict module) | ✅ | Ethiopian household job loss ~20%/yr for 2020/21–2022/23 (60% conflict); Peru one-off 2020; India ≤ 3% |
| W-6 | Leave-cohort-out site dose-response | ✅ | +0.8–1.1pp per 10pp job loss; +0.9 conflict; ns (19–20 sites). STE tracks OC exposure (p_ri 0.012) |
| W-7 | Validity of self-reports | ✅ | NEET → work answers valid (13.7% vs 0.45%); workers' "would not work" answers misread (C12) |
| W-8 | Post-hoc work-channel STE | ✅ (E) | Ethiopia 3.8 (52% of E1); India 0.3; Peru 2.2 |
| W-9 | National shift-share (Bartik) | ⏸ demoted (D22) | Fragile: ICLS break, uniform value-added growth, about 6 shocks |
| W-10 | Exam reform: adjacent-grade DiD | ✅ (check failed) | Tertiary DiD 0.0 [−15.9, 15.9]; placebo −2.6. **Progression check fails** (G10 abolition): +23.8. C-3 corrected (C14) |
| W-11 | Welfare cost of NEET (PHQ-8, PSS-10, ladder; no GAD-7 in R7 file) | ✅ | Displaced NEET: PHQ-8 +1.7, PSS +2.4, ladder −1.15 vs other NEET; NEET overall: ladder −0.38 |
| W-13 | Pre-determined household non-farm enterprise exposure | ✅ | NEET contrast −1.4 [−6.1, 3.3]; the non-farm loss is equal across groups, so the shock was market-wide (B33) |
| W-12 | Hump test in India and Peru | ✅ (uninformative) | Enrolment ranking gives no hump even in Ethiopia, so B20 is fragile |

## Education storyline (added 20 Nov; script 203)
| ID | Item | Status | Result |
|---|---|---|---|
| ED-1 | Payoff compression (NEET, salaried, wage) | ✅ | No compression; the wage premium widened (low-educated wages fell most) |
| ED-2 | Exposure by education | ✅ (null) | Exposure flat across grade bands; no trend (B34) |
| ED-3 | ILOSTAT cross-country (unemployment by education in demand collapses) | ✅ | 128 countries: equal response at every education level (ADV−BAS −0.003); advanced more exposed in upper-middle (A19) |
| ED-4 | TVET vs academic | ✅ | TVET +8.2 ≈ ≤G8; G12-only stratum 1% → 12.6%, NEET 29% (A17) |
| ED-5 | Learning vs years | ✅ | Maths protects within the high-grade half: −9.9, Holm 0.030 (A16) |
| ED-6 | Women and family formation | ✅ | Family formation fell; not the driver (B35) |
| ED-8 | National before/after (ESS3 2015/16 vs ESPS-5) | ✅ | G12-only 1.8 → 4.8%; awaiting admission 0.7 → 2.5% (A21); work not comparable (C16) |
| ED-9 | Exposure re-test (YL) + cross-country | ✅ | YL: partial, real but small (B34); cross-country: none at 3 sectors (B40); P2-area and P4(iii) not supported or detected (B38, B39) |
| ED-10 | Nigeria external test (GHS-Panel W4 vs W5) | ✅ | Work fell most for the educated (post-secondary −14.8); sector exposure not supported; enrolment absorbed, NEET flat (A22, B41) |
| ED-7 | National validation (LSMS-ISA ESPS) | ✅ partial (ESPS-5 only; ESS4 microdata unavailable) | Replication passes; national NEET 22.7% (ILO 23.6%); G12-only NEET 38.2% nationally vs YL 37.0% (A20). Panel change not testable |

## Reproducibility and audit (20 Nov)
| ID | Item | Status | Result |
|---|---|---|---|
| R-1 | End-to-end re-run 170–210 | ✅ | 31/31 chain outputs identical; post-hoc checks scripted (208b, 212); chain = 33 scripts |
| R-2 | Econometric audit | ✅ first pass | C14 fixes (no conclusion change); X7 bug fixed (national levels revised); age confound ruled out; paper-level Holm all ≤ 0.008 |
| R-3 | Pre-drafting robustness (audit §5) | ✅ | A16 robust and maths-specific (PPVT ns); E1 robust to grade dummies; A21 robust (the strict-coding variant is invalid); A12 robust in all 6 variants |

## Fragility fixes (20 Nov, scripts 214–215)
| ID | Item | Status | Result |
|---|---|---|---|
| F-1 | A16 queue vs gate (expected vs realised by state) | ✅ | QUEUE (WORK +24.2); new G1 gate→queue bumping (A23) **[revised 21 Nov, 219: bumping not supported; gate displacement (to the family farm) and market selection in non-farm self-employment act in parallel; A23 v8]** |
| F-2 | Waiting-stratum timing | ✅ reframed | The national rise predates the reform (calendar plus G10 abolition); the reform deepened it (YL classes) |
| F-3 | Least schooled | ✅ | Late enrolment, not a farm buffer (B42); chores rose (B43) |
| F-4 | Formal model | ✅ | P1, P2, G1 at 100% of the grid; P4 weak 100%, strict 50% |
| F-5 | Limitations (women split, shock separation, LSMS work comparability, exam calendar sources) | ✅ written (model §8) | Women: breakdown ratio 0.73–1.21 |

## Final checks (before submission)
| ID | Item | Status |
|---|---|---|
| FC-1 | ESS Ethiopia LFS 2013 microdata (requested via ESS; awaiting approval): national youth labour by education 2013 vs the 2021 ILO figures. The ILO catalogue is retired (410 Gone), so the 2021 survey must be requested from ESS (same channel as 2013) | ⏳ waiting. **Added value (#58):** the 2021 microdata contain the 12-month usual-activity module (questionnaire §5), which the 2013 report tabulates, so the microdata allow a season-robust 2013 → 2021 comparison by education **Routes (#60):** the 2021 LMS is in no public catalogue; ESS is the only distributor (a 2026 Sci Rep paper says it is 'openly available' via the ESS website). Ask ESS for both 2013 NLFS and 2021 LMS in one request; contacts in `data_raw/open_source/ess_reports/SOURCE.md`. The 2013 file has the 12-month items (IHSN variable list on disk) **Status 21 Nov:** request email for both surveys sent on 21 Nov 2026, 14:07 UTC (To csa@ethionet.et, Cc data@csa.gov.et). Follow up if no reply in about 4–6 weeks. **Fallback if no reply:** the core results do not depend on it (all main-text claims are Young Lives-based; national LFS evidence is appendix and direction-only); report published-table evidence as direction-only and add the microdata at revision if they arrive |
| FC-1d | **Ethiopia DHS 2016 and 2024 microdata (released; free registration at dhsprogram.com).** Enables a national, same-instrument youth NEET-by-education comparison 2016 vs 2024 with a 12-month work reference, plus marriage and births (B35). Nigeria DHS 2018 vs 2024 would cross-check A22. Plan to be pre-specified before the files are opened | ✅ done (#70–#71): replication gate passed; men's NEET +3.7 (period shock, no insurance); educated women hit hardest (P3 +18.2); family formation fell after 2016; Nigeria DHS contradicts A22. Zone-level GPS conflict analysis done (#72, script 225): pre-specified null (B58), placebo null; post-hoc school-to-work signal (B59, conjecture). Open: DHS final report FR399 (403 to automated fetch) for documented non-coverage of insecure areas |
| FC-2 | Exam calendar | ✅ verified (NEAEA official channel, #53) |
| FC-1b | Interim national check from published tables (216, 217) | ✅ done (#56–#58). Full 2021 report read: same 13th-ICLS concept (no break; ILOSTAT = report 12/12); the binding confound is season (June vs Jan–Feb, flagged by ESS). EPR fell within every education level; youth inactivity is mostly school; urban deteriorated modestly; graduate queue at 25–34 (UR 3.8 → 8.4). A19 robust to series breaks | ✅ |
| FC-1c | Urban series extended to 2022 (2022 UEUS rounds 1 and 2; script 218) | ✅ done (#61): urban youth UR series high in 2022 (26.5–27.2); same-month Jun 2013 → Jun 2022 +5.6; gradual, no 2020–22 break; four ESS report errors avoided | ✅ |
| FC-3 | Re-run the full chain (49 scripts, 170–229) after any change; compare | ⏳ at submission |
| FC-4 | **At publication: send a PDF of the paper to references@dhsprogram.com** (DHS terms) | ⏳ at publication |

## Extensions (21 Nov, scripts 219–222; plan in EXTENSIONS_PLAN_2026_11_21.md)
| ID | Item | Status | Result |
|---|---|---|---|
| X-1 | Bumping down the job ladder (219) | ✅ | Bumping not supported; protection sits in non-farm self-employment; displaced high achievers to the family farm (A23 v8, B50) |
| X-2 | Entry vs separation (220) | ✅ | Both margins; entry failure about 55%, job loss about 38% of the gap (B51) |
| X-3 | Time reallocation by sex (221) | ✅ | Household work rose for both sexes alike; not gendered (B52) |
| X-4 | Calibrated counterfactual (222) | ✅ (negative) | Fit rule failed in all 14 fits; no counterfactual reported; three missing model features documented (B53, model §8) |

## Still blocked
- **X-1:** MoE tertiary intake series.
- **X-2:** Fosse & Winship bounds.
- **X-3:** YC drought exposure 2018–23.

## Added 23 Nov 2026 (#73-#74)
| ID | Item | Status |
|---|---|---|
| FC-5 | Target journal: JDE (fallback World Development); requirements in SUBMISSION_PLAN_2026_11_23.md | ✅ decided |
| FC-6 | Verified bibliography paper/references.bib (81 entries); DHS author lines confirmed from the DHS Program's recommended citations (24 Nov); data citations added (ILOSTAT, WDI, LSMS, GHS-P, MoE) | ✅ done (#77) |
| FC-7 | Restate A25 (rank-based), A13 (regional split), B58/B59 in the draft | ✅ done in the draft (#77) |
| FC-8 | Data-availability statement (UKDS SN 6852-9543; DHS licence) and generative-AI declaration (required by JDE) | ◐ drafted (#77); author to confirm funding, competing interests, acknowledgements, repository link |
| FC-9 | Consider registering the ESS-2021 microdata analysis (OSF/AEA) before the data arrive | ☐ |
