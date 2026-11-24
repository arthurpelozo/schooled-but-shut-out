# Young Lives conversion pilot — results

19 November 2026. **Exploratory bounded pilot**, aggregates only. Code:
`scripts/160_young_lives_conversion_pilot.py` (seed 20261119, 999 site-cluster
bootstrap draws). Raw outputs:
- `conversion_pilot_estimates_2026_11_19.csv`
- `conversion_pilot_preparation_means_2026_11_19.csv`
- `conversion_pilot_sample_flow_2026_11_19.json`

## Question
Did the conversion of age-15 preparation into age-22 activity change between
two cohorts growing up in the same sentinel sites seven years apart?

| | Preparation at 15 | Outcome at 22 |
|---|---|---|
| Older cohort (OC) | 2009 (Round 3) | 2016 (Round 5) |
| Younger cohort (YC) | 2016 (Round 5) | 2023 (Round 7) |

## Method
- Fit the OC model Y22 = X15'b + site FE (linear probability model).
- Predict YC outcomes with OC coefficients.
- Split the raw gap into two parts:
  - **composition**: mean predicted YC minus mean actual OC;
  - **conversion**: mean actual YC minus mean predicted YC.
- Stability test: joint Wald test of YC × X interactions, with bootstrap p-values.

**X15:**
- maths IRT score, equated across rounds and cohorts (7483), standardised within country;
- enrolled at 15;
- highest grade at 15 (main specification only, and not in Peru, where it is absent for the OC);
- wealth index;
- female;
- urban;
- caregiver schooling (harmonised years).

Aspirations are excluded because the question horizon differs ("about 20" vs "about 25").

**Outcomes:**
- employed last week (or has a job);
- enrolled;
- NEET (not employed and not enrolled; training not yet included);
- active (= 1 − NEET).

**Sample:** complete cases on shared sites (Ethiopia 21, India 21, Peru 21 of 22).
- Ethiopia: OC 698, YC 1,340–1,371.
- India: OC 829, YC 1,800.
- Peru: OC 583, YC 1,608.
- 4 Ethiopian records lacked a site ID and were dropped.

## Preparation at 15 improved in every country (cohort means)
| | Maths IRT (OC → YC) | Enrolled at 15 | Wealth index | Caregiver schooling |
|---|---|---|---|---|
| Ethiopia | 412 → 456 | 0.89 → 0.92 | 0.37 → 0.42 | 2.2 → 2.9 |
| India | 468 → 492 | 0.78 → 0.88 | 0.52 → 0.63 | 2.7 → 3.8 |
| Peru | 514 → 531 | 0.94 → 0.97 | 0.59 → 0.63 | 7.0 → 7.6 |

## Main results — all respondents (percentage points; 95% bootstrap CI for conversion)
| Country | Outcome | OC | YC | Raw gap | Composition | **Conversion** [95% CI] | Stability p |
|---|---|---:|---:|---:|---:|---|---:|
| Ethiopia | Employed | 66.5 | 53.8 | −12.6 | −5.3 | **−7.3** [−14.5, −0.2] | 0.003 |
| Ethiopia | Enrolled | 37.5 | 34.7 | −2.8 | +10.2 | **−13.0** [−20.1, −5.9] | <0.001 |
| Ethiopia | NEET | 12.3 | 21.7 | +9.4 | −1.4 | **+10.8** [+6.5, +15.4] | 0.035 |
| India | Employed | 58.6 | 53.4 | −5.2 | −4.7 | −0.5 [−5.3, +4.5] | 0.033 |
| India | Enrolled | 22.8 | 31.9 | +9.1 | +5.3 | +3.8 [0.0, +7.2] | <0.001 |
| India | NEET | 26.9 | 23.8 | −3.1 | +0.3 | −3.5 [−8.2, +2.0] | 0.015 |
| Peru | Employed | 69.0 | 67.7 | −1.2 | −1.7 | +0.4 [−5.5, +6.3] | 0.93 |
| Peru | Enrolled | 40.7 | 47.6 | +6.9 | +6.1 | +0.8 [−4.0, +6.1] | 0.032 |
| Peru | NEET | 12.9 | 12.1 | −0.7 | −2.0 | +1.3 [−2.7, +5.2] | 0.28 |

**By sex, Ethiopia:**
- Women: employment conversion −15.5 [−26.2, −5.4]; NEET conversion +12.1 [+4.3, +19.3].
- Men: NEET 6.3% → 15.0%, conversion +9.8 [+5.7, +13.8]; enrolment conversion −18.6 [−25.6, −10.9].

**Robustness (dropping highest grade at 15 in all countries):** Ethiopia NEET
conversion +10.7 [+6.5, +15.3], employment −7.3 [−14.9, −0.4]. Other countries
are essentially unchanged.

## Interpretation (exploratory)
> **Wording correction (19 Nov, after external review):** read "conversion broke down" as follows: *the Ethiopian YC had markedly worse age-22 outcomes than the OC's 2016 preparation–outcome relationships predict*. This is a predictive residual. It is not a change in causal returns, and cohort is confounded with period. The outcomes here are not the official Young Lives definitions (see `ETHIOPIA_SHOCK_MECHANISMS_2026_11_19.md`, Correction). Peru's stability shows the method does not mechanically produce a break. It does not show that the method can identify mechanisms.

1. **Ethiopia: conversion broke down.** Better-prepared 15-year-olds should, on the OC pattern, have been ~10pp more enrolled and slightly less NEET at 22. Instead enrolment fell and NEET rose ~11pp beyond prediction. "Longer schooling" (the legacy report's leading account) cannot explain the Ethiopian change.
2. **India: composition.** Falling employment is almost fully predicted by better preparation (more schooling). Mean conversion is near zero. The interaction test still rejects, so individual coefficients shifted in offsetting ways. Investigate before claiming full stability.
3. **Peru: stable.** Changes are small and predicted by composition; the employment stability test is not rejected (p = 0.93). Peru is the natural benchmark: a country whose conversion function held.

## Not yet established
- **Mechanism in Ethiopia.** COVID at 19/20, the 2020–22 conflict and drought are bundled. Next test: site-level variation in Round 6 COVID shocks (9070), conflict exposure (R7), drought shocks (constructed `shenv1`), and Tigray vs other regions.
- **Attrition selectivity** by baseline characteristics within cohort (bounds if it differs).
- **Training** in the NEET definition. **Multiplicity:** 4 outcomes × 3 countries × 3 groups; the Ethiopia NEET and enrolment results would survive Bonferroni at these CI distances, but formal correction is still to be applied.
- **About 21 clusters per country.** A wild-cluster bootstrap comparison is still to be run.
- **Novelty** against Young Lives 2025–26 outputs (the legacy report lists NEET predictors and COVID/conflict effects as planned work).
