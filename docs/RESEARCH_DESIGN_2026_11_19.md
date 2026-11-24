# Research design: preparation, opportunity and cohort divergence in Young Lives

**Status:** design document, written 19 November 2026 **before** any confirmatory analysis.
Frozen once committed. Any later deviation is logged in §12 with its date and reason.

**Honesty clause.** An exploratory pilot (scripts 160–161) has already been run on Ethiopia, India and Peru, using non-official outcome definitions. Its results motivated this design. They are *not* evidence for it. §9 lists which analyses are genuinely out-of-sample, meaning data or contrasts we have not yet looked at. Only those count as confirmatory tests of the predictions written here.

---

## 1. Question

**Primary question.** When a cohort of adolescents arrives at age 15 better prepared than the cohort seven years ahead of it, does that preparation turn into better early-adult opportunity? Where it does not, *at which transition* does the gain leak away, and is the leak a feature of the cohort or of the period?

**Why it matters.** Development policy invests in adolescent schooling and learning on the premise that individual-level returns aggregate. If a better-prepared cohort ends up *worse off* at 22, then one of four things must be true:
1. the returns were never causal;
2. returns to preparation are positional (they do not aggregate);
3. a period shock overwhelmed them;
4. an institutional gate (for example tertiary rationing) cut the path.

Each reading has different policy implications. Telling them apart is the contribution. Documenting the deterioration is not new: Young Lives' own March 2025 factsheets do that.

**Setting.** Two Young Lives cohorts, same sentinel sites, observed at identical ages seven years apart:

| | Age 15 | Age 19 | Age 22 | Later |
|---|---|---|---|---|
| Older cohort (OC), born 1994–95 | 2009 (R3) | 2013 (R4) | 2016 (R5) | ~26 in 2020–21 (COVID calls); 29 in 2023–24 (R7) |
| Younger cohort (YC), born 2001–02 | 2016 (R5) | 2020–21 (calls 1–5) | 2023–24 (R7) | — |

- Ethiopia is the focal country. Peru and India are comparison environments, not replications.
- Key calendar facts:
  - COVID school closures began in March 2020.
  - The Tigray war began on 4 November 2020. COVID calls 1–2 (June–October 2020) are pre-war and cover Tigray; Tigray drops out from call 3.
  - ESDP VI and the 2021 reform changed the system: the Grade 10 exam was abolished, and university entrance was reportedly restructured from 2022. **The exact dates and rules must be verified from Ministry of Education primary sources (task A9).**
  - Round 7 fieldwork ran from October 2023 to April 2024.

---

## 2. Estimands, and what each can and cannot identify

| Code | Estimand | Definition | Identifies | Does **not** identify |
|---|---|---|---|---|
| **E0** | Raw cohort change | E[Y_YC,22] − E[Y_OC,22] | Descriptive change at a fixed age, in the same sites | Cause; cohort vs period |
| **E1** | Predictive residual ("divergence") | E[Y_YC,22] − E[m_OC(X_YC)], where m_OC(x) = E[Y_OC,22 \| X15 = x, site] | How far the YC departs from the OC's *conditional* preparation–outcome relationship | A change in causal returns; the reason for the departure |
| **E2** | Composition | E[m_OC(X_YC)] − E[Y_OC,22] | The change implied by better preparation *if* the OC relationship held for the YC | The aggregate effect of preparation (it is a partial-equilibrium extrapolation; see H6) |
| **E3** | Link-specific divergence | For each pipeline transition k, P_YC(pass k \| X, reached k) − P_OC(·) | *Where* along the pipeline the YC departed | Why it departed at that link |
| **E4** | Period component | Change in Ethiopian OC outcomes from 22 (2016) to 29 (2023), net of a reference age profile | A 2016–23 shock common across ages | Clean separation (the age–period–cohort identity binds; we state the identifying assumption in §6.4) |

**Language rule.**
- E1 is always called a *predictive divergence*.
- "Conversion broke" and "returns fell" are banned unless §6 identifies a causal channel.
- A null association is reported as "no detectable association with indicator Z across N clusters", never as "Z does not explain".

---

## 3. A simple model: what theory says should happen

The model gives the restrictions the data can reject, in the spirit of Shiller's variance bounds.

At the end of lower secondary, individual i with preparation x_i draws a sequence of outcomes:
- **Progression:** completes Grade 12 with probability π(x_i, d_t), where d_t is schooling disruption in period t (COVID, conflict).
- **Tertiary gate:** among Grade 12 completers, admitted to tertiary if their exam score s_i = σ(x_i) + ε_i ≥ c_t, where c_t is the cutoff, a policy choice. TVET is the fallback with capacity κ_t.
- **Labour market:** anyone not studying finds work at rate λ(x_i, D_t), where D_t is labour demand (inflation, FX crisis, conflict economy).
- **Household:** with probability h_i(x, marriage, child), the person exits to care work.

NEET at 22 = not studying, not training, no work in the last 12 months.

**Comparative statics.** These are the "fingerprints". Each hypothesis moves a *different* parameter, and so leaves a different pattern:

| Hypothesis | Parameter moved | Link where the YC departs (E3) | Distribution of E1 over predicted tertiary probability p̂(x) | Older cohort at 29 in 2023 (E4) | Other fingerprint |
|---|---|---|---|---|---|
| **H1** Period labour-demand shock | D_t ↓ | School-exit → work | Largest at **low** p̂ (marginal workers); present even among people who never reached Grade 12 | **Also deteriorates** | Men affected as much as women; job quality falls; national LFS youth NEET rises |
| **H2** Tertiary rationing (exam or entrance reform) | c_t ↑, κ_t | Grade 12 → tertiary | **Hump-shaped**: largest for people *near the new cutoff*, not at the top. Zero for people who never reach Grade 12 | Unaffected (most were past the gate) | Onset aligned with exam year ≥ reform year; diverted people move to work if D_t is fine, to NEET if not |
| **H3** Schooling disruption (COVID or conflict closures) | d_t ↑ | Grade 9–12 progression (delays) | Spread across mid-p̂ | Unaffected | More people still enrolled in secondary at 22 (delay), or more dropouts; scales with closure length |
| **H4** Household formation | h ↑ | Exit to care | Concentrated among women with partners or children | Not informative | **Already counter-indicated:** marriage at 22 fell (20% → 13%) and parenthood fell (14% → 9%), and men's NEET rose (2% → 9%). Kept as a formal check. |
| **H5** Local conflict | D_t, d_t ↓ locally | All links, in exposed sites | Not specific | Exposed sites only | Sites diverge **after** November 2020 and not before (pre-trend at calls 1–2) |
| **H6** Credential inflation (positional returns) | The return to grade, not to skill | — (coefficients change) | — | — | In the YC, the coefficient on *grade completed* falls while the coefficient on *maths skill* holds. E2 overstates the aggregate gain. |
| **H0** Artefact | — | — | — | — | E1 shrinks or vanishes under official definitions, baseline-site clustering, attrition bounds and flexible models |

Several hypotheses can be true at once. The design is built to apportion the residual (§6.2), not to name one winner.

---

## 4. Gate A: measurement. A hard prerequisite: nothing downstream runs until A passes.

| ID | Task | Pass criterion | If it fails |
|---|---|---|---|
| A1 | Rebuild the **official YL outcomes**: work = ≥1 hour of labour-market work in the last 12 months (R7 work history, because the constructed `work_12` covers only 8%); study = enrolled in the current academic year; training (R7 training file); NEET = none of the three. Phone interviews excluded as in YL. | Ethiopia NEET at 22 matches **OC 7% / YC 16%** within ±1.5pp. Last-week employment matches YC 54%. Shares of working only / working and studying / studying only match 51/14/18 within ±2pp. | Diagnose the definition mismatch. Do not proceed on our own definition without a written justification. |
| A2 | Replicate the education factsheet: Grade 12 completion 18.9 → 25.7; ever university 17.6 → 13.6; ever TVET 18.3 → 14.8. | Within ±1.5pp | As above |
| A3 | Repeat A1–A2 for **India and Peru** (published R7 factsheets) | Within ±1.5pp | Comparison countries unusable until fixed |
| A4 | **Site audit:** there are 20 sentinel sites per country but 21–22 `clustid` codes. Rebuild the cluster as the **Round 1 baseline site**, which is fixed in time and determined before treatment, and record movers separately. | Exactly 20 baseline sites per country; mover share reported | Stop. Clustering and site fixed effects would be wrong. |
| A5 | **Questionnaire comparability** between R5 and R7 activity modules: wording, recall period, the activity grid, and the treatment of unpaid family work. | A written crosswalk; differences flagged | Restrict to the comparable core, or treat the item as non-comparable |
| A6 | **Mode:** quantify the share of phone interviews and the items absent from the phone instrument | Documented | Phone cases kept only in sensitivity analyses |
| A7 | **Interview timing:** age at outcome (done: 22.03 vs 22.09) and interview months, R5 vs R7 (seasonality of agricultural work) | Month distributions overlap, or a seasonal adjustment is specified | Add month fixed effects or restrict to overlapping months |
| A8 | **Validity of the preparation measures:** our equated IRT maths shows the YC ahead at 15 (412 → 456), while Pankhurst et al. (2017) report *no* learning improvement at 15. Reconcile using the official equating documentation (TN on 7483), PPVT, and the reading score. | Agreement, or an explained difference | If the "better prepared" premise is fragile, the project's first sentence changes. **This is the most important sanity check in the whole design.** |
| A9 | **Institutional chronology** from primary sources: dates of the COVID closures and reopenings; the regional conflict timeline; the date of the exam reform and the first cohort it affected; national tertiary intake by year (MoE Education Statistics Annual Abstract) | Every date sourced | Hypotheses without a sourced date cannot be tested on timing |
| A10 | **Attrition taxonomy**, from 15 to 22, per cohort, region and baseline characteristics: died / migrated abroad / refused / not found | Reconciles with the YL Round 7 attrition report (Ethiopia 25.6% overall) | Stop and reconcile |

**Gate A deliverable:** `GATE_A_MEASUREMENT_REPORT.md`, plus a replication table with our figures, the official figures and the gap.

---

## 5. Gate B: is the divergence real?

### 5.1 Primary specification (fixed now)

| Element | Choice |
|---|---|
| Outcome | Official NEET at 22 (A1) |
| Country, group | Ethiopia, all respondents |
| Preparation X15 | Equated maths score; enrolled at 15; highest grade at 15; wealth index; female; urban; caregiver education |
| Fixed effects | Baseline-site FE |
| Estimator | OLS linear probability model, OC reference |
| Inference | Wild-cluster bootstrap by baseline site, Webb weights, 9,999 draws |

Everything else is secondary.

### 5.2 Estimator suite and specification curve

1. **Reference group:** OC-reference vs pooled-reference (Neumark) vs YC-reference. Shows whether the result depends on the index number chosen.
2. **Functional form:** LPM, logit, and cross-fitted flexible regression (gradient boosting or LASSO with interactions; 5-fold cross-fitting within the OC).
3. **Reweighting:** the DFL estimator reweights the OC to the YC's distribution of X, so the counterfactual comes from observed OC outcomes rather than extrapolation.
4. **Common support:**
   - Estimate the propensity of being in the YC given X. Report the share of the YC outside the OC's support.
   - Re-estimate on the trimmed common-support sample.
5. **Preparation set:** core set; core plus PPVT, reading, aspirations at 12 (not 15, where the question horizon differs), height-for-age and self-efficacy.
   - Logic (Altonji–Elder–Taber): if adding richer predictors barely moves E1, an omitted-predictor explanation becomes less plausible.
6. **Report** the full specification curve, with the share of specifications that have the same sign and at least 50% of the primary magnitude.

### 5.3 Sanity checks for the method itself (does it find effects that are not there?)

| ID | Check | Expected result if the method is sound |
|---|---|---|
| S1 | **Within-OC cross-fit placebo:** split the OC randomly in two, fit on one half, predict the other. Repeat 500 times. | Mean residual ≈ 0 (\|·\| < 1.5pp). The calibration slope gives the overfitting null used in S5. |
| S2 | **Injection test:** in the real YC covariates, simulate outcomes from the OC model plus a known shift δ ∈ {0, 5, 10}pp. Add a known **hump-shaped** shift to mimic H2. Rerun the full pipeline. | δ is recovered with no bias. **Wild-bootstrap 95% CIs cover δ at 93–97% with 20 clusters.** If coverage fails, switch inference to CR2 / Bell–McCaffrey or randomisation inference. |
| S3 | **Placebo life stage:** apply the method to an earlier transition, preparation at 12 → status at 15: OC 2006 → 2009 vs YC 2013 → 2016. | Small divergence. A large one means the method generates breaks easily, or the period effect is general. |
| S4 | **Placebo countries:** Peru, and India after composition | Peru E1 ≈ 0. Ethiopia − Peru tested *directly* with a joint bootstrap. |
| S5 | **Calibration curve:** binned E1 against p̂, compared with the S1 null band | Under no change, it lies inside the band |
| S6 | **Independent re-implementation:** the primary estimate recomputed by separate code (statsmodels formula API vs our numpy code) | Identical to 3 decimals |
| S7 | **Determinism:** fixed seeds; hashes of the input files recorded | Reruns reproduce the outputs byte for byte |

### 5.4 Selection

1. **Target population:** cohort members alive at 22. People who died are reported separately and excluded. Migrants abroad *are* in the target population.
2. **IPW:** response propensity from age-15 X, R1 baseline characteristics and site, estimated separately by cohort.
3. **Lee bounds** on E1, trimming the cohort with higher retention.
4. **Scenario bounds for migrants abroad:**
   - all employed;
   - all NEET;
   - the employment rate of observed migrants within Ethiopia.
5. **Breakdown point:** the NEET rate among attritors at which E1 = 0. It is judged plausible or implausible against the YL attrition report.

### 5.5 Inference with about 20 clusters
- Primary: wild-cluster bootstrap with Webb weights.
- Cross-checks: CR2 with Satterthwaite degrees of freedom; randomisation inference permuting cohort labels within site (exact under the sharp null of no cohort difference given X).
- **Leave-one-site-out** jackknife, plus the **fragility count**: the minimum number of sites whose removal makes the CI include 0.
- Site-level exposure tests have **N ≈ 20**, and region-level tests N = 5. Region-level contrasts are descriptive only.

### 5.6 Multiplicity
- **Primary family** (one test): Ethiopia, official NEET, all respondents.
- **Secondary family**: {employment (12-month), enrolment, any tertiary entry, job quality} × {Ethiopia} × {all, women, men}. Corrected with Romano–Wolf step-down.
- **Comparison countries:** a separate family.

### 5.7 Gate B decision rule

**Pass** if all of the following hold:
1. Primary E1 > 0 with a wild-bootstrap CI excluding 0.
2. Lee bounds exclude 0, *or* the breakdown point needs an attritor NEET rate above 2× the observed YC rate.
3. At least 80% of specifications give the same sign and at least 50% of the magnitude.
4. S1, S2 and S4 pass.
5. The Ethiopia − Peru difference has a CI excluding 0.

**Partial** if E0 is robust but E1 is not. The paper then becomes descriptive. Gate C can still run, but only on E0.

**Fail:** document it as a methods note (how definitional choices manufacture "breaks"). This is still a useful contribution.

---

## 6. Gate C: where and why

### 6.1 The pipeline

Build person-level trajectories:
- YC: R7 education history, year by year;
- OC: R4/R5 education-history modules;
- both: work histories.

Each person's path runs through these stages:

S0 at age 15 → S1 Grade 10 done → S2 Grade 12 done → S3 tertiary entry, either university (S3u) or TVET (S3t) → S4 status at 22, one of {study, work, training, NEET}.

The exit branches at every stage lead into work, care or NEET.

### 6.2 Sequential counterfactual decomposition (E3)

- For each link k, estimate the OC transition model P_OC(pass k | X, site, reached k).
- Simulate YC trajectories in which *only link k* follows OC behaviour, and compute the implied NEET at 22.
- **Shapley-average** over the order of links, so that shares do not depend on the order chosen.
- Output: the share of E1 attributable to each link, with bootstrap intervals.

**Threat: dynamic selection** (Cameron and Heckman 1998). People who reach Grade 12 are selected on unobservables, and selection can differ by cohort.
- Mitigation 1: condition on the rich age-15 X and the maths score.
- Mitigation 2: a one-factor sensitivity model (unobserved ability ~ N(0,1) loading on all links), reporting how much cohort-differential selection would be needed to move each link's share by 50%.
- Mitigation 3: also report an **intention-to-treat** version that does not condition on stage completion, by predicting stage attainment from age-15 X only.

### 6.3 Discriminating tests (each tied to §3)

| Test | Construction | H2 predicts | H1 predicts | H3 predicts |
|---|---|---|---|---|
| **T1 Accounting bound** | Split E1 between people who reached Grade 12 (about 26% of the YC) and people who did not. | Excess NEET ≈ 0 among those who never reached Grade 12 (they never meet the gate). **H2 alone can explain at most** the excess among reachers plus their diversion spillovers. | Excess present in both groups | Excess concentrated in the mid-secondary group |
| **T2 Shape** | E1 by decile of OC-predicted tertiary probability p̂(x), with the S1 null band | Hump near the post-reform cutoff | Monotone decreasing in p̂ | Mid-range |
| **T3 Exam timing (ITT)** | Among the YC, *predicted* exam year from grade at 15 (fixed in 2016) and normative progression: on track → sits ≤ 2021, delayed by 1–2 grades → sits ≥ 2022 (dates from A9). Compare the tertiary-entry gap relative to OC-predicted rates for predicted pre-reform vs post-reform sitters, controlling for X. | A drop for post-reform sitters only | No step at the reform year | — |
| **T4 Aggregate capacity** | National first-year tertiary intake, 2016 vs 2022/23 (MoE abstracts), compared with the size of the Grade 12 cohort | Intake per Grade 12 completer falls | — | — |
| **T5 Period co-movement** | Both cohorts in the COVID calls (2020–21) and in R7 (2023): employment of the OC (aged 25–29) and the YC (aged 18–22) by calendar date, each relative to its own predicted age profile | — | **Both cohorts dip at the same calendar dates** | YC only |
| **T6 Conflict pre-trend / event study** | Site-level YC outcomes at calls 1–2 (pre-war), call 3+ and R7, by baseline-site conflict exposure. Exposure is defined *from pre-specified external timing* (the Tigray region, and Amhara sites with phone fieldwork) rather than from self-report. | — | — | H5: exposed sites track others pre-war and diverge after |
| **T7 Coefficient stability by component** | YC × X interactions estimated separately for grade, maths and wealth | — | Level shift; slopes stable | H6: the grade slope falls and the maths slope holds |
| **T8 Household channel** | E1 among women with or without a partner or child, and among men | — | — | H4: concentrated in women with children (expected to fail) |
| **T9 Job quality** | Written contract, hours over 48, earnings, sector, for the employed. Primarily descriptive. | Diverted graduates in informal work | Quality falls for everyone | — |

### 6.4 Cohort vs period (E4): stated assumptions

Age, period and cohort are linearly dependent, so E4 needs a restriction. We use **three different** restrictions and look for agreement:
- **(a) A cross-country age profile.** The OC's change from 22 to 29 in Peru and India is the "normal" age profile. Ethiopia's excess over that profile is the period shock. Assumes common age profiles; we check the plausibility with the 19 → 22 profiles, which are observable for both cohorts in all three countries.
- **(b) The OC's own earlier trajectory.** Its 19 → 22 change (2013 → 2016) is a pre-period benchmark.
- **(c) External period data.** Ethiopian LFS 2013 and 2021 youth NEET and unemployment by age (ILOSTAT microdata or tabulations), plus the annual urban employment-unemployment surveys.

The period share is reported only as a range across (a)–(c).

### 6.5 Gate C claim rule

A mechanism is called "supported" only if:
- **at least two** independent fingerprints in §6.3 match its prediction;
- its falsification restriction (for H2, T1) is not violated;
- it survives the dynamic-selection sensitivity analysis.

Otherwise it is called "consistent with" or "not supported".

---

## 7. Priors: what I expect to find, stated in advance

Written so that later surprise can be measured.

| Analysis | Expectation | Prior | Reasoning |
|---|---|---|---|
| A1 replication | Matches official figures within ±1.5pp after switching to 12-month work | 0.75 | Training has only 116 records; the reference period explains most of the 6–7pp level gap |
| A4 site audit | The extra codes are movers' current sites; baseline sites = 20 | 0.85 | `clustid` is the household's current site |
| A8 preparation premise | The equated maths gap holds but is smaller than our 44-point raw gap. Some of "better preparation" is grade attainment rather than skill. | 0.55 | Conflicts with Pankhurst et al. |
| Gate B: E1 on official NEET | Positive, roughly +6 to +10pp; survives bounds | 0.70 | Raw official change +9pp; composition was small in the pilot |
| S3 placebo life stage | Small divergence | 0.65 | 2013–16 was a stable period |
| T1 accounting bound | A **majority** of the excess NEET among people who never reached Grade 12 | 0.65 | Men's NEET rose 2% → 9%, and only 26% reached Grade 12 |
| T5 period co-movement | Both cohorts deteriorate together after 2020 | 0.60 | OC at 29 has 26% NEET (age confounds) |
| T3 exam timing | A real but **partial** effect on tertiary entry; explains under 40% of E1 | 0.50 | Plausible from the factsheet; bounded by T1 |
| T6 conflict | Tigray and Amhara diverge after November 2020 beyond the national shift; no pre-trend | 0.60 | Region contrasts in the pilot; calls 1–2 provide the pre-period |
| T7 credential inflation | The grade slope falls in the YC | 0.40 | Speculative |

**Most likely overall picture:** a nationwide period component (H1) plus a tertiary-gate component (H2) that matters for the minority who reach Grade 12, amplified in conflict regions (H5).

**The finding with the most impact,** if it holds: the cohort's gains in preparation were real, but they were absorbed at two choke points, the labour market and the tertiary gate, so that in aggregate preparation at 15 bought *no* protection. This would come with a quantified split between the two choke points.

---

## 8. Challenge protocol (applied after every result)

For every result, before it enters a write-up, record:
1. **What the test can rule out, and what it cannot.**
2. **Rival explanations:** measurement, selection, period, power, the cluster count.
3. **Is it already published?** Check Young Lives outputs from 2024–26 and the Ethiopian education and labour literature.
4. **Does it hold under the two most damaging alternative specifications?**
5. **Plain-language claim strength:** "shows", "is consistent with" or "does not detect".

Results go in a ledger: `CHALLENGE_LEDGER.md`, one row per claim.

---

## 9. What is genuinely out-of-sample (confirmatory)

Not yet examined, so their predictions above are real tests:
- official-definition outcomes (A1–A3);
- the OC at 29 (R7);
- the call-by-call co-movement (T5);
- education-history trajectories (§6.1–6.2, T1–T3);
- the pre-war conflict event study (T6);
- job quality (T9);
- the placebo life stage (S3);
- injection coverage (S2).

Already seen in the pilot, so **exploratory**: E1 under the pilot definitions; the regional and site gradients from script 161.

---

## 10. Execution plan

| Script | Content | Gate |
|---|---|---|
| 170 | Official outcomes; replication tables (A1–A3) | A |
| 171 | Baseline sites; attrition taxonomy; mode; timing (A4, A6, A7, A10) | A |
| 172 | Reconcile preparation measures (A8) | A |
| — | Source document for the institutional chronology (A9); questionnaire crosswalk (A5) | A |
| 173 | Estimator suite and specification curve (5.1–5.2) | B |
| 174 | Method sanity checks S1–S7 | B |
| 175 | Selection: IPW, Lee bounds, breakdown (5.4) | B |
| 176 | Pipeline construction and sequential decomposition (6.1–6.2) | C |
| 177 | Discriminating tests T1–T9 | C |
| 178 | Cohort vs period, with external data (6.4) | C |

**Reproducibility:**
- Every script writes aggregate outputs only.
- Fixed seeds; hashes of the input files go into a manifest.
- Restricted data never leave `data_raw/restricted/`.

**Power:** pilot site-bootstrap SE for E1 ≈ 2.2pp, so the minimum detectable E1 at 80% power and α = 0.05 is about 6pp. Link shares (§6.2) and site-level slopes (N ≈ 20) will be imprecise; intervals are reported regardless of significance.

---

## 11. Possible papers, by how results land

| Result | Paper | Contribution |
|---|---|---|
| B passes; T1 + T5 point to the period; H2 is partial | "Better prepared, worse off: preparation did not protect Ethiopia's 2016 adolescents from the 2020–23 shocks" | Shows that individual-level preparation gradients do not insure cohorts against aggregate shocks. Gives a quantified split between the labour market and the tertiary gate. |
| B passes; H2 dominant with T3 timing | "Rationing at the gate: tertiary entrance reform and the early-adult outcomes of a better-prepared cohort" | Gives the causal timing of a policy, with a bounded share |
| B passes; T7 credential inflation | "When credentials stop aggregating" | Evidence on positional returns |
| B fails | Methods note: outcome definitions, mode and attrition can manufacture cohort breaks in longitudinal LMIC panels | A useful caution for the field |

---

## 12. Deviation log

**19 Nov 2026: literature and fact check after the design was written** (web searches; sources listed at the end of this section). The deviations below come from that check.

| ID | Change | Reason |
|---|---|---|
| D1 | **Primary estimator → doubly robust** counterfactual mean for E1: an AIPW combination of a logit propensity for YC vs OC given X (DFL weights) and a linear-probability outcome model, cross-fitted. OLS Oaxaca and ML-nuisance versions become secondary. | Oaxaca is a reweighting estimator under linearity (Kline 2011). Recent work gives doubly robust and DML decompositions (Mao, Raiola & Yang 2025, *Econ. Letters*; Flachaire & Picard 2025, arXiv 2511.13433). That literature warns the Neumark pooled reference is sensitive to irrelevant covariates, so it is downgraded to a robustness check. ML nuisances are not primary because OC n ≈ 700. |
| D2 | **Inference → follow MacKinnon, Nielsen & Webb (2023, *J. Econometrics* 232(2)):** CV3 cluster jackknife plus the restricted wild cluster bootstrap (WCR) as primary. For tests with **few treated clusters** (T6 has about 6 exposed sites), the wild bootstrap is unreliable (MacKinnon & Webb), so randomisation inference is primary there. | Up-to-date small-cluster practice |
| D3 | **E4 cohort vs period:** use the formal partial-identification approach (Fosse & Winship 2019, *Annu. Rev. Sociol.* 45; *Demography* 56(5)). The three restrictions in §6.4 become explicit bounds on the linear components; non-linear components are point-identified. | The standard APC treatment; avoids ad hoc restrictions |
| D4 | **§6.2 pipeline: the ITT version becomes primary**, and the conditional-on-stage transitions become secondary with sensitivity analysis. Frame the link shares as interventional (path-specific) counterfactuals. | Dynamic selection (Cameron & Heckman 1998; Holm & Jæger; Karlson). Recent work proposes counterfactual estimands that remove differential selection (arXiv 2401.07000), and notes that sequential ignorability is hard to meet in transition decompositions (arXiv 2508.13366). |
| D5 | **Exam-reform facts (secondary sources; Ministry of Education primary sources still required in A9).** From 2022 the 50% university-entry mark was enforced and exams were held on university campuses. In 2022, 3.3% of 896,520 candidates passed; in 2023, 3.2%; in 2025, 8.4%. **Implication for T3:** treatment = first sitting in October 2022 or later. A9 must also document what happened to candidates scoring below 50% (remedial programmes, private institutions, TVET), because that defines the diversion channel. | Verified in press and academic reporting; the primary decree is not yet obtained |
| D6 | **A8 becomes a kill test.** The YL Round 5 factsheet (2017) reports *no* improvement in maths at 15 between 2009 and 2016, based on three common items, while our IRT-equated scores show a gain (412 → 456). If the equated gain does not hold up, the premise "better prepared" becomes "**more schooled, not more skilled**", which reframes E2 and strengthens H6. | Direct conflict with a published finding |
| D7 | **Novelty is narrowed.** No formal cohort decomposition of YL education-to-work outcomes was found. But the YL cohort profile (Favara et al. 2026, *Int. J. Epidemiol.* 55(3)) already attributes the decline in Ethiopian enrolment to "armed conflict and a change in the university entrance exam". Related: Favara et al. 2022 *JDS* (short-term COVID effects); Scott et al. 2025 *Rev. Dev. Econ.* (COVID gender employment gap); Endale et al. 2025 *J. Youth Stud.* (conflict, YL pilot data, n = 140); the YL Qual-6 crises report (2026). **The contribution must be the quantified apportioning plus the falsification tests, not the identification of the mechanisms.** All of these must be read in full before Gate C (task L1). | Literature check |
| D8 | **Prior update for T5 / period:** the IJE profile Table 3 gives Ethiopian NEET of 16.2% for the YC at 22 vs 25.5% for the OC at 29 in the same round; India 20.9 vs 19.0; Peru 5.8 vs 7.5. The prior that the period component is at least a third of E1 stays at 0.60, because age-29 NEET mixes in childcare. | New descriptive evidence |
| D9 | **External period data are directional only.** The 2021 Labour Force and Migration Survey **excludes Tigray**. Youth NEET of 23.9% (2021) comes from a secondary source. Graduate unemployment was reported rising from 18% (2015) to 29% (2020) in a Ministry of Education report cited secondarily. Definitions differ from YL. | Comparability limits |

**Not yet verified (open tasks):**
- **L1:** read the D7 papers in full, plus the YL Education & Skills and Employment legacy reports (2026).
- **L2:** obtain Ministry of Education primary documents on the 2022 exam rules and national tertiary intake.
- **L3:** anchor the §3 model in the published school-to-work and rationing literature. It is a stylised model written for this design, and has not been checked against a specific published model.
- **L4:** the YL Round 7 attrition report and fieldwork report (TN59). The YL profile reports Ethiopian Round 7 retention of 74.4% since Round 1, and phone interviews in two Amhara sites.
- **L5:** the YL 7483 IRT equating documentation (needed for A8).

Sources:
- [MacKinnon, Nielsen & Webb 2023](https://econpapers.repec.org/RePEc:eee:econom:v:232:y:2023:i:2:p:272-299)
- [Flachaire & Picard 2025](https://arxiv.org/html/2511.13433v1)
- [Mao, Raiola & Yang 2025](https://ideas.repec.org/a/eee/ecolet/v255y2025ics0165176525003623.html)
- [Fosse & Winship 2019, *Demography*](https://ideas.repec.org/a/spr/demogr/v56y2019i5d10.1007_s13524-019-00801-6.html)
- [arXiv 2401.07000](https://www.arxiv.org/pdf/2401.07000)
- [arXiv 2508.13366](https://arxiv.org/pdf/2508.13366)
- [Holm & Jæger](https://www.vive.dk/en/publications/selection-bias-in-educational-transition-models-theory-and-empirical-evidence-kx045ovl/)
- [Exam results (AACRAO)](https://www.aacrao.org/edge/emergent-news/mass-failure-in-ethiopias-national-exam-calls-for-urgent-intervention)
- [UNESCO-IIEP on exam results](https://etico.iiep.unesco.org/en/higher-education-feel-impact-shocking-school-leaving-exam-results)
- [YL Round 5 education factsheet 2017](https://www.younglives.org.uk/sites/default/files/migrated/ETHIOPIA-Education%26Learning-Factsheet-Oct17_1.pdf)
- [YL cohort profile, IJE 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13271239/)
- [Favara et al. 2022, *JDS*](https://ideas.repec.org/a/taf/jdevst/v58y2022i6p1063-1080.html)
- [Endale et al. 2025](https://ora.ox.ac.uk/objects/uuid:8403ada1-784f-4b70-9309-8678a66c91d8)
- [LMS 2021 key findings](https://www.ena.et/en/?p=27505)
- [Graduate unemployment](https://www.frontiersin.org/articles/10.3389/feduc.2025.1546457/full)

**19 Nov 2026, after the full-text reading (`LITERATURE_AND_MODEL_2026_11_19.md`):**

| ID | Change | Reason |
|---|---|---|
| D10 | The §3 model is replaced by **model v2 (gates, queues and shocks)**. It adds **H7, queue congestion**: educated youth wait for rationed good jobs, so NEET can *rise* with preparation (Serneels 2007; Duflo, Dupas & Kremer 2021/24). It adds **H8, credential dilution**: the Grade 10 exam was abolished in 2021, so Grade 12 completion rose mechanically. | Full-text literature |
| D11 | H4 is revised to **H4′, domestic labour absorption**. It is no longer "counter-indicated": 57% of NEET YC give domestic or childcare reasons, even though marriage and parenthood fell. | YL factsheet; this challenges my own earlier conclusion |
| D12 | New restrictions **M1–M7**, which test NEET components, wealth gradients, the skill of Grade 12 completers, exam-failure reports, the OC at 29, call trajectories and the accounting bound. They run after Gate A. | Model v2 |
| D13 | Inference updated to MNW (2023) as read: **CV3 + t(G−1) and WCR (B = 9,999, Rademacher)**, plus a cluster-size table, partial leverage, effective G and leave-one-cluster-out estimates. RI follows Hagemann (at least 4 treated and 4 control clusters). | Full text |

**20 Nov 2026, Gate A completed (`GATE_A_PROGRESS_2026_11_20_FINAL.md`):**

| ID | Change | Reason |
|---|---|---|
| D14 | The primary outcome is official 12-month NEET, replicated within ±1.5pp in all 3 countries. Enrolment becomes secondary: Peru's study split is off by about 4pp. | A1, A3 |
| D15 | Cluster and fixed effects use the **R1 baseline site** (always 20). `clustid` tracks current residence: it differs from R1 for 29–41% of people at 22 in Ethiopia. | A4 |
| D16 | No cross-cohort maths levels in the preparation vector. Use within-cohort percentiles; an interpolated OC score at 15 and within-language PPVT are sensitivities. | A8: the OC's score falls from 12 to 15, so the level gap is probably a test-form artefact |
| D14a | Enrolment for Peru uses "currently in full-time education, attending regularly" (`ENRSCHR5`, `curredur7`), which replicates the official split within ±1.8pp. Ethiopia and India keep constructed `enrol`. | A3 follow-up |
| D14b | "Completed G12" is reported two ways: passed (codes 1, 7) and reached the end of G12 (codes 1, 2, 7). The definitions diverge in the YC because self-reported G12 failure rose (121 of 517 YC vs 5 of 124 OC G12 records). | A2 follow-up |
| D17 | Attrition bounds as in §5.4. Migrants abroad are 5–6% in Ethiopia in both cohorts. | A10 |

**20 Nov 2026, Gate B run (`GATE_B_RESULTS_2026_11_20.md`):**

| ID | Change | Reason |
|---|---|---|
| D18 | The secondary family uses Holm rather than Romano–Wolf. | Only 2 secondary tests; Holm is conservative and simpler. |
| D19 | The drought-adjusted specification is dropped as **not identified**: community rainfall is collinear with the site fixed effects. | Found at estimation (the estimate exploded), so the specification is reported as invalid. |
| D20 | External period benchmark added: ILOSTAT youth NEET (ETH 2013/2021; IND, PER annual). | Requested use of outside data for the cohort-vs-period problem (E4). |
| D21 | **National validation moves to the DHS (§13): Ethiopia 2011, 2016, 2024–25 and Nigeria 2018, 2023–24.** The ESS labour-force microdata (FC-1) stay requested but are no longer the main national check. | 23 Nov 2026. The DHS bracket the YL comparison (2016 vs 2024–25), use one instrument with a 12-month work item, cover Tigray in every round, and give a season-matched pre-period (2011 vs 2016). The published LFS tables were season-confounded (#58–#59). |
| D22 | (Recorded in script 198 and ANALYSIS_LOG #31.) The national shift-share (Bartik) design is demoted to the appendix. | Reasons in 198; reason (i) updated in #59 (season, not a definition break). |
| D23 | **DHS NEET is defined for ages 15–24 only.** The household school-attendance item (hv121) is asked for ages 5–24 and coded 'no' for everyone older in all six surveys, so NEET at 25–29 would be manufactured. Ages 25–29 get work-only outcomes. | Found in the metadata check before any outcome was read (measurement trap C22). |
| D24 | **The Nigeria 2025 interim DHS is excluded from comparisons** (descriptive only). | DHS's own published employment of married women jumps from 66.3% (2023–24) to 82.8% (2025) in about 18 months, which points to an instrument or design difference in the interim round. |
| D25 | **Zone-level conflict analysis (§14): the former SNNP (Central and South Ethiopia regions) is excluded, and four groups of zones are pooled.** Pooled: Tigray with the Contested areas; the Gojam zones; Borena with Guji and East Borena; the Sidama zones. Afar Zone 6 is dropped. | 23 Nov 2026, before any outcome was linked to exposure. ACLED's HRP file records zero events in the former SNNP in every year from 1997 to 2026, while Sidama and South West are back-coded to 1997, so the SNNP zeros are missing data, not peace. New OCHA zones have no ACLED code and their parent zone is uncertain, so they are pooled with all candidate parents. Sensitivity check: SNNP included with exposure set to 0. |
| D26 | **Revision diagnostics (226-229) are post-hoc relative to §14**, each with its reading stated before running. The §14 primary results stand as reported; 225's border-distance robustness uses the full boundary (1 of 622 clusters reclassified). A25 is restated at fixed ranks of the schooling distribution (C26). | 23 Nov 2026, after a full methodological revision (#73-#74). |

*(Record every further change here, with its date and reason.)*

## 13. National validation with DHS (added 23 Nov 2026; binding version in the docstring of script 224)

**Purpose.** Test, on nationally representative data with one instrument, whether the YL findings hold for Ethiopia's youth: (Q1) did NEET rise between 2016 and 2024–25, and did it rise at every level of schooling (no insurance)? Did it accelerate relative to the pre-shock trend (2011 → 2016)? Family formation (B35) and Nigeria (A22) are secondary.

**Data.** DHS women's (IR) and men's (MR) recodes linked to the household-member recode (PR) by cluster, household and line number. Ethiopia 2011 (Dec 2010 – Jun 2011), 2016 (Jan – Jun 2016), 2024–25 (mostly Aug 2024 – Jan 2025); Nigeria 2018 (Aug – Dec) and 2023–24 (Dec – May). Tigray is covered in all Ethiopia rounds. The 2024–25 southern regions are re-aggregated to the 2016 SNNPR.

**Measurement (fixed before any outcome was read).**
- Work: worked in the last 12 months (v731 ∈ {in the past year, currently working, on leave}); the 12-month reference is the guard against the season difference between 2016 and 2024–25. Current work (v714) is secondary and season-sensitive.
- School attendance: attended at any time in the current school year (hv121), asked for ages 5–24 only (D23).
- NEET (ages 15–24): not working in the last 12 months and not attending.
- Education: years completed (v133) in four bands, 0–4, 5–8, 9–11 and 12+ (with 12 and 13+ split as a secondary cut), so that the bands do not depend on the level labels (v106), which can shift with system reforms.
- Family formation (women 20–24): in union now; married or in union by 18 (v511); first birth by 20 (v212).
- Sample: women 15–29 and men 15–29 in each round; primary age 20–24 (YL is observed at 22).

**Replication gate (must pass first).** Reproduce DHS's published share of currently married women and men (15–49) employed in the last 12 months (EM_EMPM_W_EMP, EM_EMPM_M_EMP) in all six surveys within ±0.5pp. If any fails, nothing else is computed until the difference is explained.

**Estimation and inference.** Weighted domain means (DHS weights) with Taylor linearisation by cluster within strata, computed jointly for all domains of a survey (so contrasts across education bands use their covariance); survey rounds are independent samples. A cluster bootstrap checks the linearised standard errors for the headline. Normal-based tests.

**Pre-specified tests.**
- Primary (Holm over six): P1, the change in NEET at 20–24, 2016 → 2024–25, by sex; P3, the insurance gradient by sex (change at 12+ years minus change at 0–4 years; education insures if negative); P4, acceleration by sex (2016 → 2024–25 change minus 2011 → 2016 change).
- P2: the change by education band and sex (all bands rising is an intersection–union claim, so each band is tested at 5% without adjustment; Holm-adjusted p-values are reported too).
- Secondary: 12-month work at 20–24 and 25–29 by band; a within-band vs composition decomposition; family formation; Nigeria 2018 → 2023–24 by band; conflict regions (Tigray, Amhara, Afar) vs the rest (coarse; the zone-level GPS analysis is planned separately).
- Robustness: ages 21–23; usual residents only; education by level labels (v106); excluding interviews in the school vacation (Jul–Aug 2024); reweighting 2024–25 to the 2016 region × urban composition; unweighted; current work in place of 12-month work, with its interview-month pattern within 2024–25.

**Readings (stated in advance).**
- National support for Q1: P1 > 0 for both sexes, no band with a significant fall, and P3 not significantly negative.
- Education insured nationally: P3 significantly negative.
- If P1 is about 0, the YL divergence is specific to the YL sites (poorer, conflict-exposed), and the paper says so.
- If P4 is about 0 (2011 → 2016 rose as much as 2016 → 2024–25), the rise is a trend, not a period shock, which would weaken A3.

**What it cannot show.** DHS gives no wages, no job type for men beyond broad occupation, and no learning measure, so A16 and A23 cannot be tested nationally. Different months between 2016 and 2024–25 remain a caveat for current work.

## 14. Zone-level conflict exposure (added 23 Nov 2026; binding version in the docstring of script 225)

**Purpose.** B57 found the men's NEET rise was no larger in the conflict regions (Tigray, Amhara, Afar) than elsewhere, but regions are coarse. With DHS GPS, ask whether youth outcomes worsened more between 2016 and 2024–25 in zones with more conflict deaths (a local demand-shock channel), and whether schooling protected less there.

**Linkage.** DHS cluster coordinates are placed in OCHA COD-AB zones (2025 map) by point-in-polygon. In 2024–25 the DHS displacement stays within the zone, so assignment is exact; in 2011/2016 it can cross a zone border (robustness drops 2016 clusters within 5 km of one). Zones become exposure units under D25. ACLED political-violence fatalities are summed by unit over Nov 2020 – Jun 2024, ending before the 2024–25 fieldwork.

**Design.** A difference-in-differences with a continuous treatment, estimated on individuals: unit and round fixed effects, age and education-band fixed effects, sex × round, urban, and β on Post × log(1 + fatalities). Pooled DHS weights. Standard errors are clustered by exposure unit, with a wild cluster bootstrap (null imposed, B = 999). Primary (Holm over two): NEET 15–24 and 12-month work 15–29. Placebo: the same model on 2011 → 2016. Secondary: by sex; Post × E × (12+ years); events; fatalities per km²; terciles. Robustness: region × round FE; Tigray excluded; border clusters excluded; SNNP at zero.

**Readings (stated in advance).** If β(NEET) > 0 and β(work) < 0 with a null placebo, outcomes worsened more where conflict was worse (a local channel). If both are about 0, the deterioration was national (B57), and conflict is not visible at zone level. A non-null placebo means exposure tracks earlier trends, so no causal reading.

**What it cannot show.** Spillovers across zones (prices, roads, national demand, displacement) are differenced out, so a null does not mean conflict had no effect. ACLED undercounts in blackout areas (Tigray 2020–22). Exposure is not population-normalised. Conflict is not randomly assigned.
