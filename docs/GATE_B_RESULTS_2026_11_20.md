# Gate B: is the cohort divergence real?  Verdict: **PASS for Ethiopia**

20 Nov 2026.
- Script: `scripts/180_gateB_divergence.py` (seed 20261120; bootstrap B = 999; WCR B = 9,999; S1 and S2 200 reps each).
- Outputs: `gateB_estimates_2026_11_20.csv`, `gateB_checks_2026_11_20.json`.
- External benchmark: `data_raw/open_source/ilostat/` (ILOSTAT youth NEET).

**Specification** (fixed in the design, D1–D17):
- Outcome: official 12-month NEET.
- Sites: R1 baseline sites (G = 20).
- Preparation at 15: within-cohort maths percentile, grade (not Peru), enrolment, wealth, sex, urban, caregiver education.
- Ethiopian R7 phone interviews excluded.

## Primary result: E1 = predictive divergence in NEET at 22 (percentage points)
| | OC mean | YC mean | Oaxaca–Blinder [95% jackknife-t] | DFL | Doubly robust [95%] | Pooled δ: CV3 p / WCR p |
|---|---:|---:|---|---:|---|---|
| **Ethiopia** | 6.7 | 15.0 | **+7.9 [3.4, 12.4]**; bootstrap [3.7, 11.8] | +7.9 | **+8.0 [3.3, 12.7]** | +7.7: **0.0012 / 0.0012** |
| India | 22.2 | 19.3 | −3.7 [−8.5, 1.2] | −5.9 | −5.2 [−10.1, −0.2] | −1.8: 0.36 / 0.38 |
| Peru | 7.3 | 6.1 | −0.8 [−4.2, 2.5] | −0.4 | −0.5 [−3.6, 2.6] | −1.0: 0.46 / 0.46 |

**Ethiopia minus Peru: +8.7pp [3.2, 14.3], p = 0.004. Ethiopia minus India: +11.6 [5.0, 18.1], p = 0.002.** These are tested directly, as pre-specified.

## Gate B decision rule (§5.7), checked item by item
| Criterion | Result | Pass |
|---|---|---|
| Primary E1 > 0 with CI excluding 0 | +7.9 [3.4, 12.4]; all three estimators agree within 0.1pp; WCR p = 0.001 | ✅ |
| Lee bounds exclude 0, or breakdown > 2× | Retention among survivors with complete X: OC 86.8%, YC 76.0% (YC phone cases counted as not observed). Trimming the OC by 12.5% gives **[6.7, 15.0]** | ✅ |
| ≥ 80% of specifications have the same sign and ≥ 50% of the magnitude | NEET across main, no-maths, interpolated maths, +PPVT, rich (height-for-age, household size, ethnicity), +interview month: **7.8 to 9.7 (100%)** | ✅ |
| S1: OC split-sample placebo ≈ 0 | Mean −0.03pp, SD 1.8, 95% range [−3.8, 3.2] | ✅ |
| S2: injection with known shifts; bias and coverage | Ethiopia: bias +0.3 to +0.4pp, **coverage 0.96–1.00** at δ = 0, 5 and 10pp | ✅ |
| S4: placebo country ≈ 0, and the contrast tested directly | Peru −0.8 [−4.2, 2.5]; Ethiopia − Peru p = 0.004 | ✅ |
| S3: placebo life stage (preparation at 12 → enrolled at 15) | Ethiopia −0.3 [−3.6, 3.1]. The method does not manufacture breaks at the earlier stage. | ✅ |
| S6: independent re-implementation | statsmodels: 7.899 vs numpy: 7.899 | ✅ |
| Fragility | 6 of the most influential sites must be dropped before the CI covers 0. Leave-one-site-out range [7.2, 9.3]. | Robust |

Further checks on the Ethiopian NEET estimate:
- **IPW for response:** +8.2 (OB and DR).
- **Migrants abroad added back:** +7.2 if all counted as not NEET, +10.0 if all counted as NEET.
- **Overlap:** no YC member has a propensity above 0.95; the largest normalised OC weight is 0.6%.

## Secondary outcomes, Ethiopia (Holm-adjusted; D18)
- **Work in the last 12 months: −12.3pp [−19.6, −4.9], Holm p = 0.005.**
- **Enrolment: −4.6 [−12.4, 3.2], Holm p = 0.23. NOT significant.**

**A prediction confirmed (A8).** The pilot's enrolment "divergence" (−13pp) **disappears** once cross-cohort maths levels are dropped. It was the maths test-form artefact, as predicted in Gate A before this estimate was run.

## Challenge: what Gate B does not establish
1. **Cohort vs period.** E1 is a predictive divergence, not a causal effect. **External benchmark (ILOSTAT, national LFS):** youth NEET (ages 15–24) in Ethiopia rose from **10.5% (2013) to 17.5% (2021)**, a rise of 7.0pp, comparable to the Young Lives raw rise of 8.5pp. The national rise suggests the deterioration is **not specific to the Young Lives sites or cohort**. That is consistent with a period shift, though the national data compare different cohorts too, and the 2021 survey excludes Tigray. In India, national NEET fell (2018: 30.8% → 2023: 23.5%), in line with our negative E1. In Peru, national NEET rose (2016: 19.2% → 2022: 22.8%) while the Young Lives Peru figure fell, so the samples diverge there. E4 must address this. **[Correction, 21 Nov, #58 (replaces a #57 note that was wrong): both surveys use the 13th-ICLS concept (no definition break), but the 2013 survey ran in June (peak season, end of school year) and the 2021 survey in Jan–Feb (slack season), a confound ESS itself flags. The national NEET rise is therefore a direction, not a magnitude benchmark, for the Young Lives rise. Urban areas, where season matters least, deteriorated modestly (B46). The YL comparison uses the same work items in both rounds and is unaffected.]**
2. **The OC benchmark year was a drought year (S8).** The 2015 kiremt rains were below normal in every community. The **employment** divergence (−12.3) is the result most exposed to distress work in the benchmark year; NEET is less exposed. The drought-adjusted specification is **not identified**, because community rainfall is collinear with the site fixed effects (the estimate exploded to 155pp). It is dropped as invalid rather than reported.
3. **Differential attrition** is substantial: 76% vs 87% retention among survivors, partly because Amhara phone cases are excluded. The Lee bounds exclude 0, but they are wide (6.7 to 15.0).
4. **Excluding the phone interviews probably *understates* E1.** The pilot showed phone respondents in Amhara had the largest residuals.
5. **Peru inference:** S2 coverage is 0.82–0.89, with a bias of +1.2pp. At low NEET prevalence, linear-probability predictions fall below 0. Peru's CIs may be too narrow, which would only strengthen the Ethiopia–Peru contrast. A logit outcome model is a robustness item.
6. **India:** the DR and DFL estimates (−5 to −6) are larger in magnitude than OB (−3.7), with some overlap strain (2.4% of the YC have propensity > 0.95). India's YC did *better* than predicted on NEET and enrolment (+5.8 [1.6, 10.0]). This is a separate finding for Gate C, not a placebo.

## Verdict
**Ethiopia's divergence survives every pre-specified Gate B test.** It is about **+8pp of NEET** beyond what age-15 preparation predicts (about +8.5pp raw), with **−12pp in 12-month work**, and **no enrolment divergence** once the artefact is removed. It is robust across estimators, specifications, attrition bounds and inference methods, and it differs significantly from Peru and India.

What remains open is *why*, and *how much is period rather than cohort*: Gate C and E4.
