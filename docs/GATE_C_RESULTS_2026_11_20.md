# Gate C: where and why. Results and challenges

> **Superseded in part (20 Nov, scripts 181–194).** See `FINDINGS_REGISTRY_2026_11_20.md` v2 (revision log) and `COMPLETION_CHECKLIST_2026_11_20.md`. Changes:
> - H1's "supported" label now also satisfies the selection-sensitivity condition (Oster δ = 9.4 for E1; −112 for L3b), and the period reading survives a cleaner churn test (A3c).
> - "Preparation did not insure" is revised to **partial, weak insurance at the top**; the divergence peaks mid-distribution.
> - The H4′ women's reading is revised: divergence is largest among partnered women and mothers.
> - The exam-reform and conflict results are **not robust to multiplicity** (Holm 0.18 / 0.36).

20 Nov 2026.
- Script: `scripts/190_gateC_mechanisms.py` (seed 20261121; RI with 9,999 draws; jackknife-t, G = 20).
- Output: `gateC_results_2026_11_20.json`.
- Specification as in Gate B main (official NEET, R1 sites, within-cohort maths rank, etc.).
- **Claim rule (§6.5):** a mechanism is "supported" only if ≥ 2 independent fingerprints match and its falsification restriction holds.

## 1. Cohort vs period (E4): the deterioration is mostly a PERIOD shock
**Official NEET (%)**

| | OC at 22 (2016) | YC at 22 (2023) | OC at 29 (2023) |
|---|---:|---:|---:|
| Ethiopia, all | 7.2 | 15.7 | **26.6** |
| Ethiopia, men | 2.1 | 8.5 | **10.9** |
| Ethiopia, women | 12.7 | 23.2 | **43.9** |
| India, all | 21.3 | 19.4 | 18.8 |
| Peru, all | 7.7 | 6.1 | 7.5 |

- **Cross-country age profile, 22 → 29** (India and Peru OC average): all −1.3, men −3.2, women +0.4pp.
- **Under a common age profile**, the Ethiopian 2016→2023 shift at age 29 is **+20.8pp overall and +12.0pp for men**. That is larger than the YC's raw change at 22 (+8.5 overall, +6.3 for men).
- **Men are the cleanest test**, because their NEET is not driven by childcare. In India and Peru, men's NEET *falls* between 22 and 29. In Ethiopia it rose from 2.1% to 10.9%.
- **External benchmark (ILOSTAT, ages 15–24):** 10.5% → 17.5% (2013–2021); men 5.7 → 9.9, women 15.1 → 24.9. **[21 Nov, #59: same 13th-ICLS concept in both years, but June 2013 vs Jan–Feb 2021 (season, flagged by ESS); different years and ages from YL. Direction only; method (c) is not a magnitude estimate.]**
- **Phone calls (E4b), employment last week:**
  - OC (about 26): 63.4% before COVID, 49.1% in Aug–Oct 2020, 55.3% in Nov–Dec 2020, 52.7% in Oct–Nov 2021. **The OC lost about 10pp of employment in 2020 and had not recovered by late 2021.**
  - YC (about 19): 40.7 → 39.9 → 38.1 → 39.5, flat; most were students.

**Reading:** both cohorts deteriorated in the same calendar window, across ages. With the stated assumption (a common age profile from India and Peru), the period component can account for **all** of the YC divergence. The cohort-specific component is ≤ 0, so it is not distinguishable from zero.

**Challenge:**
- The age-profile assumption is strong. Ethiopian women's transition into childcare between 22 and 29 may differ from India's and Peru's, so the women's figure (+30.9) is not credible as pure period.
- The men's figure (+12.0) is more credible but still assumption-laden.
- The 2016 OC benchmark was a drought year (S8).
- We have the formal APC bounds approach (Fosse & Winship) only as an abstract, so these are stated-assumption point estimates, not formal bounds.

## 2. The pipeline: two links broke, and only one is the exam gate
**Link-specific divergences** (YC actual minus OC-model prediction given X15; jackknife 95% CI):

| Link | OC | YC | Divergence |
|---|---:|---:|---|
| L1: reached the end of Grade 12 by 22 | 13.0 | 31.8 | **+17.3 [10.5, 24.1]** (partly definitional: the YC "end of G12" includes failing and automatic promotion; also reflects abolition of the G10 exam) |
| L2: ever tertiary, given reached G12 | 92.3 | 62.6 | **−36.3 [−51.0, −21.7]** |
| L2b: ever university, given reached G12 | 79.1 | 41.8 | **−43.5 [−63.3, −23.7]** |
| L3: NEET, given not enrolled at 22 | 10.8 | 23.1 | **+11.4 [5.1, 17.7]** |
| L3b: NEET, given not enrolled **and never reached G12** | 10.3 | 20.4 | **+11.2 [5.4, 16.9]** |

**T1 accounting bound (falsification restriction for H2):**
- **73% of the YC's NEET divergence occurs among people who never reached Grade 12** (they are 68% of the YC). Mean residual: 8.5pp for non-reachers vs 6.6pp for reachers.
- The tertiary gate cannot directly affect people who never reached it. **So H2 cannot be the main driver of the NEET divergence.** The restriction rejects it as the primary explanation.

**T2 shape:** NEET divergence by tercile of OC-predicted P(reach G12):

| Tercile | Divergence [95% CI] |
|---|---|
| Low | +9.1 [2.0, 16.3] |
| Mid | +8.9 [3.8, 14.0] |
| High | +6.2 [−0.6, 13.0] |

This is flat to slightly decreasing: **no hump near the admission cutoff**, which is the pattern expected under a general labour-market shock (H1) rather than rationing (H2). The tercile differences are not significant.

## 3. The exam gate is real for those who reach it, but about half of the raw collapse is selection
**YC Grade 12 classes:**

| G12 class (school year starting) | n | Ever university | Ever tertiary | Self-reported G12 failure | Mean maths percentile at 15 |
|---|---:|---:|---:|---:|---:|
| 2018 | 34 | 71% | 94% | 3% | 0.82 |
| 2019 | 67 | 72% | 84% | 9% | 0.79 |
| 2020 | 119 | 40% | 70% | 28% | 0.67 |
| 2021 (first reformed exam) | 94 | 30% | 55% | 38% | 0.63 |
| 2022 | 71 | 10% | 14% | 42% | **0.51** |

**Post-reform (≥ 2021) minus pre-reform:**

| Outcome | Raw | Holding X15 and site fixed |
|---|---|---|
| University | −30.8pp | **−13.7 (p = 0.11)** |
| Tertiary | −33.4 | **−13.0 (p = 0.06)** |
| G12 failure | +15.4 | **+7.5 (p = 0.29)** |

- **The skill of each Grade 12 class falls steeply** (maths percentile 0.82 → 0.51): credential dilution (H8). Holding preparation fixed, about half of the raw collapse disappears. The remaining reform-period effect, about −13pp on tertiary entry, is **marginal**.
- The 2022 class is partly right-censored (see Gate A).
- **H8 is supported** by two fingerprints: M3 (completers come from lower in the skill distribution) and the falling class skill seen here.
- **H2 is "consistent with" but not "supported"** by the claim rule: one marginal fingerprint, and the T1 restriction fails for NEET.

## 4. The labour-market link deteriorated for non-students across education levels (H1 and/or H4′)
- Among non-students, NEET is 11pp above prediction **even among those who never reached G12**, people the exam gate cannot touch. This matches H1 (a period demand shock), and together with section 1 it gives **two fingerprints for H1**: the OC deteriorated too, and non-reachers diverge. **H1 is supported.**
- **Women (H4′):**
  - NEET among women with **no partner and no child: 5.9% → 15.4%** (about ×2.6).
  - NEET among women with a partner or child: 22.8% → 46.0%.
  - The share of women with a partner or child fell from 34% to 21%. That compositional shift would *lower* NEET, so the rise is within groups.
  - The NEET reasons (Gate A): childcare or domestic is the largest single reason in both cohorts.
  - **H4′ (domestic labour absorption without family formation) is consistent with the data**, but it cannot be separated from H1. A demand shock and domestic absorption produce the same pattern for unpartnered women.
- **Wealth gradient (M2):** small and of mixed sign; uninformative. Queue congestion (H7) is not supported by this test. The "no work matching qualifications" code (new in R7) is about 0.7pp of the YC.

## 5. Conflict amplifies the national shift (H5); no pre-trend
> **[23 Nov, #73 supersedes: partly corroborated nationally. Tigray women 20-24 NEET +16.6 vs the rest with a flat 2011-16 pre-trend (B60); Tigray children -0.74 years of schooling (B61); no zone death-dose gradient (B58). Earlier #72 note follows.]** **[#72] Not corroborated nationally.** In DHS 2016 → 2024–25 data linked by GPS to ACLED zone fatalities, conflict intensity does not predict where youth NEET rose (β = +0.12pp per log-unit, WCR p 0.80; placebo null; B58). H5 is a YL-site result (6 treated clusters, Holm 0.36) and is presented as such.
- **Exposed sites:** Tigray R1 sites 17–20 plus Amhara phone-interview sites 5 and 7. YC divergence at 22 is **+7.4pp higher than in other sites (RI p = 0.065)**.
- **Pre-war placebo:** the change in YC employment from before COVID to call 2 (Aug–Oct 2020, before the war) is **−2.0pp (RI p = 0.66)**, so there is no pre-trend.
- Exposure is under-measured (Amhara phone cases are excluded from R7 outcomes), and there are 6 treated clusters (Hagemann's minimum is 4).
- **H5: "consistent with" amplification** (borderline p, valid placebo). This is an add-on to the nationwide shift, not the main driver: Gate B's divergence excluding Tigray and Amhara was still about +9pp in the pilot.

## 6. COVID schooling support (outside-the-panel confounder, UKDS 9007)
- The site crosswalk was verified: school-survey sites 1–20 match the YL R1 sites by region, 20 of 20.
- Sites where schools reached more students during the 2020 closures show slightly smaller divergence: −0.95pp per 10pp of students reached (RI p = 0.14, 20 sites). Across the observed range (6–94% reached), that is about −8pp.
- **Not detectable; the direction is consistent with COVID learning disruption mattering.** The proxy is noisy (2 schools per site).

## Synthesis (claim strength per §6.5)
| Hypothesis | Verdict | Fingerprints |
|---|---|---|
| **H1: period labour-demand shock** | **Supported** | The OC also deteriorated at 29 (men +8.8pp vs −3.2pp in IN/PE); the OC lost employment in 2020 without recovery; NEET rose among non-students who never reached G12; national youth NEET rose 7pp; no cutoff hump |
| **H8: credential dilution** | **Supported** | Completers come from lower in the skill distribution (M3); the skill of G12 classes falls 0.82 → 0.51; half of the tertiary collapse is selection |
| H2: tertiary rationing | Consistent with, for G12 reachers (about −13pp tertiary, p = 0.06); **rejected as the main NEET driver** (T1: 73% of the divergence among non-reachers) | — |
| H5: conflict | Consistent with amplification (+7pp, p = 0.065, no pre-trend) | — |
| H4′: domestic absorption (women) | Consistent with; not separable from H1 | — |
| H3: COVID schooling disruption | Not detected (head-teacher proxy p = 0.14; direction consistent) | — |
| H7: queue congestion | Not supported (M2 uninformative; small qualification-mismatch share) | — |
| H4 (classic family formation) | Rejected as the driver: NEET rose among women without a partner or child | — |

**Most defensible headline:**

> Ethiopia's better-schooled 2016 adolescents reached 22 about 8pp more often NEET than earlier relationships predict. The evidence points mainly to a period-wide collapse in youth labour demand, which hit 29-year-olds too, plus a tertiary bottleneck that mostly reflects more marginal students reaching Grade 12. The 2022 exam reform plays only a secondary role. Preparation at 15 did not insure against an aggregate shock.

## What could still overturn this
1. **The age-profile assumption in E4.** Ethiopia-specific transitions from 22 to 29 could differ from India's and Peru's. Mitigation: the men-only results, and the OC's own 19 → 22 trajectory (2013 → 2016) as a second benchmark (to do).
2. **The 2016 drought benchmark.** If drought raised OC employment at 22, the period shock is overstated at 22. It does not affect the 29-year-old comparison.
3. **Dynamic selection** in the L2 and L3 links (conditioning on stage). The ITT results (T1, T2) do not rely on it.
4. **The 20-cluster limit** for all site-level tests (T6, CF).
5. **Novelty.** The YL team has published descriptives on the same patterns. Our contribution is the quantified apportioning and the falsification tests (T1, E4 for men, the exam ITT with selection adjustment).
