# Econometric audit and reproducibility run (20 Nov 2026)

Before drafting: check every econometric approach and analysis for coherence and for anything let past. The audit reads the code, not the summaries. Reproducibility results are in §4.

## 1. Cross-cutting design checks

| # | Check | Finding | Status |
|---|---|---|---|
| X1 | **Age at outcome** comparable across cohorts | Ethiopia: OC 264.3 vs YC 264.6 months (gap 0.3); India −0.6; Peru −0.6 | ✅ no age confound |
| X2 | **Age at preparation (15)** | Ethiopia: 180.4 vs 180.9 months | ✅ |
| X3 | **Interview season** | Outcome rounds in the same months (A7); YL R7 12% Feb–Apr 2024 (interview-month control in robustness) | ✅ |
| X4 | **Same sites, same instruments** | R1 baseline sites; NEET replicates official figures within ±1.5pp in all 3 countries | ✅ |
| X5 | **Common support** | Propensity trimming drops 0% (B-1). **But the OC has only n = 23 at grade 9+ at 15 (YC 97)**, so OC predictions for the top grade band rest on thin support | ✅ done (§5, script 213): E1 with grade dummies 7.86, excluding grade 9+ 7.78 (main 7.90); thin OC support at 9+ remains a stated limitation |
| X6 | **Netting rule C14** (group contrasts net the OC same-group residual) | Violated in 192 C-1/C-2, 198 S1/S4, 200 P2. **Recomputed (script 211): no conclusion changes.** Maths tercile low/mid/high: 8.7 / **11.3** / 3.6 (was 9.5/9.6/4.6); high−low −5.1 (was −5.0). Grade bands shift ≤ 1pp. Deciles shift ≤ 5pp; the hump stays fragile. Dummy groups give an OC residual of exactly 0 (3e-14), as theory says | ✅ fixed; registry numbers to be updated |
| X7 | **National surveys: never-attended youth dropped from denominators** (205, 207) | Bug: 'currently attending' is asked only of the ever-attended, so never-attended youth got NaN and dropped out. **Fixed and re-run:** national NEET 20–24 22.7 → **25.2**; never-attended NEET 42.9% (the highest group), so A20 is reworded to 'highest among schooled youth (38.2%)'; awaiting (all) 0.54 → 2.17 (p 0.009). G12-only figures unchanged | ✅ fixed (C17) |
| X8 | **Earnings main-activity ambiguity** (R5) | 8 of 643 children have >1 matching main-activity row; 6 differ in employer or pay; the first row is kept | ✅ negligible; noted |
| X9 | **Phone interviews** | Excluded from YL outcomes (official rule) and from the STE module (not asked by phone) | ✅ |
| X10 | **Weights** | YL unweighted (sentinel-site design; results describe the YL population); LSMS weighted with EA-clustered SEs (strata ignored, which is conservative) | ✅ state in paper |
| X11 | **Few clusters** (YL, 20 sites) | Site jackknife t(19) as default; CR2 + Imbens–Kolesár df, WCR (B = 9,999) and RI for the headline; RI for site-level designs | ✅ |
| X12 | **Pre-specification** | Each analysis has a dated docstring written before it ran; post-hoc analyses are labelled. **Not externally registered.** The paper must say "analysis plan documented in code before running", not "pre-registered" | ⚠️ wording |
| X13 | **Self-caught errors** | C8 (3), C14, C15, plus X7 (a 6th) | documented in the measurement-traps appendix |
| X14 | **Oster δ labelling** | The earlier δ = 9.4 is an *explain-away* δ; the sign-change breakdown caps at 1 (Masten & Poirier 2026). DMP rxbar\* = 0.40–0.43 is the robustness statement | ✅ corrected (C10) |
| X15 | **National LFS comparability, 2013 vs 2021** (added 21 Nov, #59) | Same 13th-ICLS employment concept in both years (no break; ILOSTAT reproduces the 2021 report in 12/12 cells). Season differs: 24 May – 12 Jun 2013 (IHSN metadata) vs 25 Jan – 24 Feb 2021 (flagged by ESS, §1.5). Fresh graduates: 12,959 graduated on 13 Feb 2021, inside the 2021 fieldwork (#60). Indirect check: Mar 2005 vs Jun 2013 national EPR 76.6 vs 76.2. National changes are used for direction only (A3 (c), A4, A24, B25); YL outcomes use a 12-month work reference and matched interview months (X3) | ✅ caveat propagated |
| X16 | **Zone-level inference (DHS × ACLED, 67 exposure units)** (added 23 Nov, #72) | Estimator matches statsmodels on simulated data and recovers a known effect. Null size by simulation: wild cluster bootstrap (null imposed, Rademacher) 4.75%; CR1 5.9% with uniform exposure and 7.8% with skewed (real-like) exposure. Primary inference uses the WCR p-value (pre-specified); CR1 p-values for secondaries are read as mildly liberal, and the post-hoc within-region work estimates are reported with WCR p | ✅ |
| X17 | **Out-of-frame populations and credential dilution (DHS)** (#74) | Household frame excludes dormitories, barracks and camps. Male share at 20-24 stable (46.7/43.7/46.5); the 12+ band doubled, so A25 is restated at fixed ranks (F4: +8.4, gradient +14.7) | ✅ restated |
| X18 | **Scale dependence of gradients** (#74) | Men's insurance gradient +2.1pp but -0.44 log-odds; women's robust on both | ✅ report both scales |
| X19 | **Spatial spillovers / SUTVA in the zone design** (#74) | Neighbour exposure: NEET and work unaffected; attendance responds to neighbours (B64). Zone-level dose effects are relative | ✅ stated |
| X20 | **Pre-period placebos for single-region contrasts** (#73) | Battlefield DiDs fail them except Tigray women's NEET (20-24) and children's schooling (B60, B61, B65) | ✅ |

## 2. Claim-by-claim audit (main-text candidates)

| Claim | Estimand / identification | Inference | Threats checked | Verdict |
|---|---|---|---|---|
| **A1** divergence +7.9 | Predictive divergence E[Y_YC] − E[f_OC(X_YC)]; causal reading needs a stable preparation→outcome map absent the period shock | Jackknife, CR2, WCR, RI; 7 estimators | Attrition (Lee; no breakdown), overlap (X5), age (X1), DMP 0.40 | **Robust** as predictive divergence; causal reading via A3d |
| **A3d** period ≥ 98% | Additive APC; bounds on the 22→29 age effect from own pre-shock and India | Jackknife | The equal-period-effect assumption; ILO suggests a larger shock at 20–24 (conservative) [#59: that ILO comparison is season-confounded, so 'conservative' is direction-only (X15)] | **S-** (assumption stated) |
| **A6** labour-market link 67% | Shapley sequential decomposition | Bootstrap | Order dependence (Shapley) | **S** |
| **A12** demand (wages −0.25) | Price–quantity: wages and employment both fall → demand shift dominates | Jackknife; Lee bounds | Different earnings wording (cash vs net); CPI; selection | **S-** |
| **A11** non-farm own-account −7.7 | Exact sector decomposition | Jackknife | Multiplicity (Holm ≈ 0.19); farm wording (C11) | **C** |
| **A10/A10b** self-attribution | Subjective counterfactual; NEET→work validated (criterion plus independent reporter) | Jackknife | Misreading by workers (C12); post-hoc for A10b | **C / E** |
| **A16** learning vs years | 2×2 within-cohort cells, netted | Jackknife; Holm over 4 | Cell composition: within the high-grade half, high-maths youth may also have higher grades, and E1 varies by grade | **S** (§5 done, script 213: within exact grade −9.95, p 0.059; continuous interaction −4.6, p 0.035; terciles −8.7, p 0.037; PPVT −4.4, ns → maths-specific) |
| **A17/A20/A21** waiting stratum | Descriptive levels and national before/after on comparable education items | Cluster-robust | X7 bug in 207 (denominator); small 2015/16 cell | **S** for the share; recompute 'awaiting' after the fix [#59: the national rise is attributable jointly to the G10 abolition and the delayed calendar; P4(ii) is not tested nationally] |
| **A19/B40** cross-country | FE panel; common-shock shift-share | CR1 by country | Unemployment ≠ NEET; 3 sectors; leave-out artefact fixed (C15) | **C** |
| **A22** Nigeria | Harmonised core items, same visit | Cluster-robust | ILO break; ICLS-19 probes excluded; panel overlap (conservative) | **C** [#71: contradicted by the Nigerian DHS, where education protected (B56); 'sources disagree'] |
| **B35** family formation fell | Netted E1 on partnered/mother | Jackknife | Secular decline (affects size, not sign) | **S** (sign) |
| **A8b** no reform-specific shortfall | Adjacent-grade DiD | Jackknife | Progression check failed (G10 abolition) | **C** (benchmark imperfect) |
| **B31** welfare | Association | Jackknife | Conflict trauma, attribution style | **D** |

## 3. Paper-level multiplicity
Headline confirmatory family (Holm across 6; `paper_level_multiplicity_2026_11_20.json`):

| Test | p | Holm |
|---|---|---|
| A1 divergence | 0.0015 | 0.005 |
| A12 real-wage fall | 0.0013 | 0.005 |
| A16 learning protects within the high-grade half | 0.0074 | 0.008 |
| A21 national G12-only growth | 0.0009 | 0.005 |
| A22 Nigeria post-secondary work loss | 0.0040 | 0.008 |
| B35 women's family formation fell | 0.0010 | 0.005 |

**All survive.**

## 4. Reproducibility run
- Chain 170–210 re-run from raw data (Python 3.14, R 4.5.1), fresh process per script: **all exit 0; 31 evidence-chain outputs identical at 1e-9** (seeded bootstrap and RI included).
- The 11 non-regenerated files are pilot/superseded outputs.
- **One gap: post-hoc checks run inline.** Now scripted (208b, 212); the chain is 33 scripts.
- Fixes applied after the run: X7 (205, 207) and C14 (211). Each is documented with before/after numbers in ANALYSIS_LOG #48.

## 5. Robustness additions required before drafting (pre-specify each)
1. A16: the maths contrast within exact grade at 15 (cell × grade, averaged); a continuous maths × grade interaction; terciles; PPVT as the learning measure.
2. X5: E1 with grade15 dummies (OC 9+ thin support), and E1 excluding grade 9+.
3. A21: alternative age bands (20–24, 21–23, 19–25); G12-only defined with and without NC/vocational codes; 'awaiting admission' with corrected denominators (X7).
4. A12: wage gap excluding the 6 ambiguous R5 rows; hourly vs monthly.

### §5 results (script 213, ANALYSIS_LOG #49)
| Check | Result | Verdict |
|---|---|---|
| A16 within exact grade / interaction / terciles / PPVT | −9.95 (p 0.059) / −4.6 (p 0.035) / −8.7 (p 0.037) / −4.4 (ns) | **Robust; maths-specific** → reword as 'maths (numeracy) achievement' |
| E1 grade dummies / excluding grade 9+ | 7.86 / 7.78 (main 7.90) | **Robust** |
| A21 ages 19–25, 21–23; both denominators | +2.8 / +4.0; +1.6 / +1.8 (all p < 0.015) | **Robust** |
| A21 'code 12 only' | +0.19 (ns) | Invalid variant: NC codes are the majority in both waves |
| A12 hourly / median / winsorised / excluding ambiguous / by sex | −0.20 / −0.38 / −0.26 / −0.26 / −0.30 and −0.20 | **Robust** |

