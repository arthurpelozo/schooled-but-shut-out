# Methodological revision, 23 Nov 2026 (ANALYSIS_LOG #73–#74)

After #72: re-check every step, above all the zone-level conflict analysis, whose results ran against intuition and the literature. Scripts: 226 (revision diagnostics), 227 (Young Lives conflict attribution by region), 228 (why the results differ from the literature), 229 (final audit checks). Every check had its reading stated in a docstring before it ran; all are post-hoc relative to the pre-specified #72 and are labelled so.

## 1. Verdict

1. **No reported result (#1–#72) was produced by a coding error.** Two bugs were found, both in the new diagnostics script (226), and both failed loudly or were caught before use (C24).
   - The DHS stores the interview year as int16, so `year * 100` overflowed.
   - The "works for a family member" item is not asked of men.
   - A third issue was a small geometry fix in 225 (zone-border distance ignored enclave edges). It reclassified 1 of 622 clusters.
2. **The zone-level "no gradient" result (B58) is real but narrow.** Death counts by zone do not predict the change in youth NEET. Three things explain why, none of them an error:
   - NEET is the wrong lens: conflict moves youth from school into family work.
   - The effects differ by war theatre and by phase and cancel in a pooled dose.
   - A death count does not measure a siege.
3. **Two conflict signatures survive the pre-period placebo, both in Tigray:**
   - Women 20–24: NEET +16.6 pp relative to the rest [4.9, 28.4], against a flat 2011–2016 pre-trend (+0.8, p 0.89). This matches the Young Lives conflict-site result (B5).
   - Children 8–14: −0.74 years of schooling completed relative to the rest (p < 0.001), against a flat pre-trend (−0.00, p 0.99). This matches the attainment-loss literature.
4. **Most battlefield "effects" one would report following the literature fail a pre-period placebo.** Tigray's work decline was already under way in 2011–2016, and North Wollo's +26 pp work is a return from an abnormal 2016. This is a methodological contribution of the paper.
5. **Two headline statements in A25 need restating:**
   - The rise among the most schooled women is +8.4 pp at a fixed position in the schooling distribution, not the +15.4 measured within the 12+ band. The 12+ band doubled in size (credential dilution). The insurance gradient keeps +14.7 of +18.2.
   - For men, "the schooled lost more" holds in percentage points (+2.1) but reverses in log-odds (−0.44). Only "no schooling level was insured" survives on both scales.
6. **A13 needs a qualifier.** The "60% of job losses attributed to the conflict" is driven by the Tigray and Amhara sites (96% near the front against 21% elsewhere; script 227).

## 2. Code and data audit

| Item | Check | Result |
|---|---|---|
| hv121 attendance coding (224) | Code frequencies in all six surveys | Code 1 never occurs (only 0/2/9); `== 2` correct |
| Interview dates | (v007, v006) tabulation | 2016 in the Ethiopian calendar (handled by within-round month FE). 98 women in 2024–25 dated before fieldwork began (1 Aug 2024; FR399 §1.7). Flagged, immaterial |
| Integer overflow | year × 100 with int16 | **Bug in 226 only** (cumulative exposure all zero; the spec failed loudly). Cast and asserted. Grep of scripts 170–229: no other instance |
| v719 (work for family) | MR labels | Not asked of men in any round ('na -'). **226 indicator fixed to women only** |
| Border distance (225) | exterior vs full boundary | Fixed. 1 of 622 2016 clusters reclassified at 5 km |
| Estimator (225 `Reg`) | Simulated data vs statsmodels; null size | Identical point estimates and SEs. Null size: wild cluster bootstrap 4.75%; CR1 5.9–7.8% (skewed exposure) |
| Sample coverage 2024–25 | FR399 §1.2, §1.7, Tables A.5–A.6 | 8 of 805 sampled clusters dropped (all Amhara). Teams entered only clusters judged safe ('green'). Response: women 97.7% (Tigray), 98.2% (Amhara); men 93.8% / 95.0% |
| FR399 citation | Report's own citation line | ESS and ICF (2026); SOURCE.md corrected (it said EPHI) |

## 3. The conflict results, re-examined

| Question | Evidence | Reading |
|---|---|---|
| Does exposure capture real disruption? (first stage, 226 R1) | Conflict migrants (moved in the last 4 years because of conflict): +0.09 pp per log-unit (SE 0.04), mean 0.28%. Children's attendance: ≈ 0 | Partly validated. The household frame records few conflict migrants (0.28% of adults), which bounds what the survey can see of displacement |
| Mechanism (226 R3–R4, within regions) | Full-time schooling at 15–24 −2.8 pp per log-unit (WCR p 0.046); women working for a family member +3.1 (WCR p 0.046); NEET ≈ 0 | Reallocation from school to work; NEET cannot see it |
| Selection (226 R5, 229 F1) | Male share among usual residents at 20–24: 46.7 / 43.7 / 46.5 (2011 / 2016 / 2024–25); within regions it rises with exposure. Non-movers only: same results. Interview completion stable | No 'missing young men'. Migration composition does not drive the null |
| Rival shocks (226 R6) | Post × baseline covariates (drought, aridity, nightlights, travel time, density, urban); urban × round FE; drought belt or Addis excluded | NEET null robust in every variant |
| Exposure definition (226 R7) | Per capita (population shares from DHS weights); windows; quintiles; region-clustered Webb bootstrap | NEET null robust |
| Spillovers (229 F3) | Neighbour exposure | Attendance falls with **neighbours'** exposure (−5.2 per log-unit, p 0.004), not own: the zone is too small a unit for schooling |
| Timing (228 W3) | War phase (2020–22) vs Amhara phase (2023–25), entered jointly, within regions | Children's attendance +6.1 (war phase; catch-up) and −3.8 (Amhara phase, p 0.025): opposite signs cancel in a pooled dose. The two exposures correlate, so the split is approximate |
| Bad control (228 W1) | Without education-band and urban controls; schooling as outcome | Unchanged. Conflict did not change years of schooling at 15–24 |
| Battlefield definition (228 W4–W6) | Tigray and North Wollo binary DiD (PSU-clustered) with 2011–16 placebo | Tigray work −8.9 vs placebo −11.3; North Wollo +25.7 vs placebo −27.3 (a 2016 dip). Tigray women 20–24 NEET +16.6 with flat placebo +0.8 (clean). Children's attainment (8–14) in Tigray −0.74 years (p < 0.001) with a flat placebo (−0.00, p 0.99; levels 2.55 / 2.78 / 2.41 vs the rest 1.72 / 1.93 / 2.28): clean |
| Young Lives attribution (227) | Job loss blamed on conflict, by region | Near the front 96% (unable to work 71%) vs 21% (5%) elsewhere: the Young Lives damage is local and Tigray-heavy |

**Why our results differ from the literature (verified references in `paper/references.bib`):**
1. **Pre-trends.** Most studies are cross-sectional or have no pre-period: Endale et al. (2026), with n = 140. With a pre-period, most battlefield contrasts are pre-existing trends or mean reversion.
2. **Outcome.** Studies measure schooling and work separately, and conflict moves them in opposite directions. That is consistent with Rodríguez & Sánchez (2012), Di Maio & Nandi (2013) and Menon & Rodgers (2015).
3. **Timing.** Most studies measure during or right after violence: Abay et al. (2022; 2023), seven months into the war. The DHS sees Tigray two years after the war ended.
4. **Exposure.** Studies use battlefield dummies or self-reported shocks, the latter with same-source bias (Brück et al. 2015). We use ACLED deaths, which under-record blackout areas (Weidmann 2016; Eck 2012) and cannot see a siege (Meaza et al. 2024).

## 4. Other qualifications found in the full-paper pass

| Claim | Issue | Action |
|---|---|---|
| A25 (women 12+) | 12+ band doubled (11.6% → 22.4% of women 20–24); attendance within it fell 37 → 27% | Report the rank-based rise (+8.4) and gradient (+14.7) as main; band-based in a footnote |
| A25 (men) | Scale dependence: pp gradient +2.1, log-odds −0.44 | Claim only 'no level insured' (all bands rose); report both scales |
| A25 / P4 (women) | 2016 baseline in the 2015–16 El Niño year (all YL communities had below-normal 2015 rains, script 174); the 2011 → 2016 women's rise may be partly drought and partly the phase-6 → 7 change | Soften 'the women's rise predates 2016' to 'cannot be dated' |
| A13 | 60% conflict attribution is driven by near-front sites | Add the regional split |
| A10 / A15 | Self-reported attribution | Note that attribution to conflict is local (227) |
| B5 | YL conflict sites +7.4 | Now partly corroborated nationally (Tigray women 20–24); not by the zone dose |
| B58 / B59 | Reworded per §3; B59 downgraded (North Wollo mean reversion) | Registry updated |
| DHS frame | Institutional populations (dormitories, barracks, IDP camps) are out of frame; the 2022 exit exam and the war changed them | Caveat in the data section; the male share at 20–24 did not fall, and attendance among 12+ fell as the intake collapse predicts |
| A22 / B56 (Nigeria) | Two national sources disagree on who lost most | Present as mixed external evidence in the appendix, not as replication |
| Reverse causality (conflict) | Youth idleness can feed insurgency recruitment | Argued: it would bias the dose slope upward, but the slope is ≈ 0 and the placebo is null |

## 5. What cannot be ruled out

- Conflict effects that spread across zones through prices, demand or budgets are differenced out of the zone design.
- Small local NEET effects remain possible: the upper bound is +3.6 pp for a 25th → 75th percentile move in exposure.
- Effects on the displaced in camps and on people outside the household frame are unobserved.
- The Tigray result is one region and one age band. Any other Tigray-specific shock (the siege, services, banking) is part of the 'treatment', not separable from it.

## 6. Reproduction (#74)

The full chain (47 scripts, 170–227) was re-run from raw data, each script in a fresh process: 47/47 exit 0. Of 63 outputs, 61 are numerically identical to the pre-run snapshot. The 2 that differ are the intended fixes: the 225 border robustness (NEET β 0.143 → 0.125 pp), and 226 (bugs fixed; R9b added). R9b shows the Tigray women's NEET rise is a loss of work (−16.9 pp, p 0.003), not schooling. Both sexes pooled: +7.8 pp (p 0.066), close to the Young Lives conflict-site estimate (B5: +7.4, p 0.065). Report: REPRODUCIBILITY_REPORT_2026_11_23.json. Scripts 228 and 229 were added to the chain afterwards (CHAIN 49).
