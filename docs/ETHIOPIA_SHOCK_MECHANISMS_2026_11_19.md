# Ethiopia conversion break — shock mechanism test

19 November 2026. **Exploratory**, aggregates only. Code:
`scripts/161_young_lives_ethiopia_shock_mechanisms.py`, which reuses the sample, preparation vector and OC model from script 160. Seed 20261119; 999 site-bootstrap draws; 9,999 permutations. Output files `ethiopia_shock_*_2026_11_19.{csv,json}`. The site table is anonymised: ranked, with no site IDs.

## Question
Ethiopia's younger cohort (YC) is about 11pp more NEET at 22 than the older cohort's (OC) conversion pattern predicts. Is that shortfall concentrated where conflict, COVID or drought hit hardest?

## Checks before testing
- **Age at outcome:** OC Round 5 22.03 years, YC Round 7 22.09 years. No timing artefact.
- **Round 7 fieldwork:** October 2023 to April 2024.
- **Phone interviews:** 129 of 1,535 YC Round 7 interviews were by phone, 126 of them in Amhara. Two of the four Amhara sites were 67% and 84% phone.
- **Attrition from age 15 to 22 (YC), by region of the age-15 site:**

| Region | Lost to follow-up | Notes |
|---|---:|---|
| Tigray | 23% | 43 migrated abroad, 11 died |
| Addis Ababa | 22% | |
| SNNP | 19% | 39 migrated abroad |
| Amhara | 10% | |
| Oromia | 10% | |

## Result 1 — the break is nationwide, not confined to conflict regions
Conversion (percentage points, YC actual minus predicted), with 95% site-bootstrap CI:

| Sample | Sites | NEET | Employed | Enrolled |
|---|---:|---|---|---|
| All regions | 21 | **+10.8** [6.4, 15.1] | −7.3 [−15.1, −0.8] | −13.0 [−19.5, −5.9] |
| Drop Tigray | 17 | **+11.4** [6.9, 16.4] | −8.9 [−18.2, −1.6] | −13.1 [−21.7, −3.6] |
| Drop Amhara | 17 | **+9.1** [4.8, 13.3] | −7.3 [−15.1, 0.2] | −9.9 [−17.7, −1.2] |
| Drop Tigray and Amhara | 13 | **+9.2** [4.7, 14.2] | −9.5 [−19.9, −0.2] | −8.1 [−18.7, 4.0] |
| Oromia, SNNP and Addis, in-person only | 13 | **+9.3** [5.2, 14.6] | −9.5 [−19.5, −0.9] | −8.1 [−18.9, 3.0] |

In the regions with little 2020–22 war exposure, NEET still rises about 9pp beyond prediction. Conflict cannot be the main explanation.

## Result 2 — conflict regions add something on top, but it cannot be cleanly identified
Residuals by region (YC-weighted). Exposure columns are the share of YC respondents.

| Region | NEET | Employed | Enrolled | Conflict shock | Phone share |
|---|---:|---:|---:|---:|---:|
| Amhara | +16.7 | −8.7 | −24.6 | 0.76 | 0.41 |
| Tigray | +13.2 | −5.9 | −13.6 | 0.95 | 0.00 |
| SNNP | +9.2 | −18.7 | −2.5 | 0.30 | 0.00 |
| Oromia | +8.0 | −4.6 | −5.9 | 0.34 | 0.00 |
| Addis Ababa | +4.7 | **+8.8** | **−22.9** | 0.31 | 0.02 |

**Site-level slopes:** 21 sites, residual on standardised exposure, randomisation-inference p.
- NEET:
  - conflict +4.6pp per SD (p = 0.056);
  - job-loss shock +3.9 (p = 0.11);
  - violence +2.7 (p = 0.30);
  - COVID job loss +2.4 (p = 0.33);
  - drought +1.3 (p = 0.61);
  - COVID income +1.2 (p = 0.65);
  - COVID schooling +1.0 (p = 0.71).
- Enrolment: violence −6.6 (p = 0.055); job loss −6.8 (p = 0.049).
- **COVID and drought measures show no gradient.** Caveat: `covid19_interrupt` is 0.00 in most Oromia and SNNP sites, which looks like a routing or coverage artefact. Treat the COVID-schooling measure as unreliable.

**Amhara interview mode is confounded with conflict intensity.**
- Phone respondents in Amhara: NEET residual +28.4, employment −18.7.
- In-person respondents in Amhara: NEET +9.3, employment −2.4.
- Enrolment residuals are identical.

Phone interviews were used where fieldwork was insecure, so a mode effect cannot be separated from the hardest-hit places. The Amhara excess is therefore *either* conflict *or* measurement. Dropping Amhara changes the national estimate only from 10.8 to 9.1.

**Within-site individual associations (site FE):**
- Conflict exposure: enrolment −8.5 [−15.9, −0.1]; NEET +2.3 [−3.6, 8.6].
- Self-reported job-loss shock: NEET +7.4 [4.2, 10.3]. This is close to definitional (a reported job loss coincides with not working) and is not evidence of mechanism.

## CORRECTION (added the same day, after external review and checking against the March 2025 Young Lives factsheets)
The interpretation below overclaims. Revised wording:
- **What the tests show:** the residual appears in all sampled regions, not only Tigray and Amhara. They do **not** show that conflict, COVID or drought are unimportant.
  - A shock that hits everyone, such as COVID school closures or war-driven national inflation, leaves no cross-site gradient for these tests to detect.
  - Oromia also had armed conflict during 2019–23, so "drop Tigray and Amhara" does not remove conflict exposure. About 30% of Oromia, SNNP and Addis respondents attribute a shock to conflict.
  - "No detectable association with the selected exposure indicators, on 21 sites" is the strongest defensible statement.
- **The outcome is not the official one.** Official Young Lives NEET uses work in the last 12 months, excludes people in training, and drops phone interviews: OC 7%, YC 16%. Our measure uses work in the last week, ignores training and includes phone interviews: 13.9% and 22.6%. The size of the change is similar, but the levels differ. Official definitions must be replicated before any further modelling (Gate A).
- **Cohort and period are confounded.** The OC at age 29 in 2023 also has 26% NEET (official), which points to a 2023 period component. The residual is a prediction gap relative to the OC's 2016 relationships, not evidence that a structural "conversion" changed.
- **The exam hypothesis is not new.** The Young Lives education factsheet already names post-2021 entrance requirements as a possible factor in the decline in tertiary enrolment (university 17.6% → 13.6%, TVET 18.3% → 14.8%, Grade 12 completion 18.9% → 25.7%).

## Interpretation (exploratory — superseded by the correction above)
1. **The main finding changes.** The Ethiopian break is *not* a war story. About 9pp of excess NEET appears in Oromia, SNNP and Addis Ababa, among in-person interviews. Conflict regions show larger gaps (+13 to +17), but that excess is small relative to the nationwide shift. In Amhara it is also inseparable from phone-interview mode.
2. **The composition of the break differs by region.**
   - Addis: a large move out of study into work (enrolment −23, employment +9).
   - SNNP: a move out of work (employment −19).
   - Amhara and Tigray: out of study and into NEET.

   A single nationwide shock acting through different channels is more plausible than a conflict-only mechanism.
3. **Candidate nationwide mechanisms**, not yet tested and listed as hypotheses only:
   - the higher-education entry bottleneck (Ethiopia reformed the grade-12 national exam in 2022, and pass rates reportedly collapsed; **verify against a primary source**). This fits the enrolment shortfall being largest in Addis;
   - the 2022–24 inflation and foreign-exchange crisis;
   - selective international migration among attritors (SNNP and Tigray).

## What would change these conclusions
- **Attrition bounds.** If YC who migrated abroad would have been employed, the NEET excess is overstated in SNNP and Tigray. Lee or Manski-style bounds by region are needed, with OC attrition handled the same way.
- **Exam bottleneck test.** Round 7 YC education history (`et_r7_yc_educationhistory_arch`) and the reasons for leaving school would show whether the enrolment shortfall concentrates among those who sat grade 12 in 2022–23. Prediction: the break should be largest among the best-prepared 15-year-olds (high maths scores, on-track grade), the opposite of a poverty or shock story.
- **Training** in the NEET definition (`et_r7_yc_training_arch`), so that people in TVET are not counted as NEET.

## Status
Mechanism test complete at pilot level. Conflict is ruled out as the *main* driver; the residual is nationwide. The next highest-value step is the exam-bottleneck test plus attrition bounds.
