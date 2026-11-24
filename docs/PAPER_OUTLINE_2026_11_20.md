# Paper outline (draft 1, 20 Nov 2026)

**Working title:** *Better Schooled, Worse Off: Cohort Preparation, Period Shocks and the School-to-Work Transition in Ethiopia*

**Alternative title:** *Did Adolescent Preparation Insure Against an Aggregate Shock? Evidence from Two Young Lives Cohorts*

**Target journals:** *Journal of Development Economics*, *World Development*, *Journal of Human Resources*, *Economic Development and Cultural Change*. Fallback: *Journal of African Economies*.

**Core contribution (one paragraph).**
- A better-schooled Ethiopian cohort reached 22 about 8pp more often NEET than earlier preparation–outcome relationships predict. This holds under official definitions, attrition bounds, small-cluster inference and placebo tests, and does not appear in India or Peru.
- Separating cohort from period with a second, older cohort observed in the same year shows the divergence is mainly a **period-wide collapse in youth labour demand**.
- Two falsification tests reject the popular explanation, the 2022 university-entrance exam reform, as the main NEET driver. The tertiary bottleneck that does exist is about half **credential dilution**, after the abolition of the Grade 10 exam.
- Preparation at 15 did not insure the cohort against the aggregate shock.

## Structure
1. **Introduction.** Motivation, the puzzle (more schooling, worse outcomes), the Ghana contrast (B8), the contributions, and the headline numbers (A1, A3, A5, A8).
2. **Context.** Ethiopia 2016–2023: abolition of the Grade 10 exam (B7), COVID closures, the 2020–22 war, the 2022 exam reform, and the 2015–16 El Niño drought (B13). Timeline figure.
3. **Data.** Young Lives cohorts, rounds and sites. Official outcome replication (Gate A table). Attrition taxonomy. **Box 1: measurement traps** (C1 maths artefact, C2 NEET definitions, B3 the changing meaning of "completed G12", C3 site codes).
4. **A model of gates, queues and shocks.** Model v2 and its fingerprint table: each hypothesis predicts a different pattern.
5. **Empirical strategy.** E1 decomposition (OB, DFL, DR); inference with 20 clusters; the challenge protocol; pre-specified decision rules.
6. **Results I: the divergence is real** (Gate B). Figure 1: E1 by country with CIs. Specification curve; attrition bounds; placebos (C7).
7. **Results II: cohort or period** (E4). Figure 2: NEET by cohort and age, by country and sex. OC trajectory in the 2020–21 calls (B1). ILOSTAT (A4; direction only: season-confounded, see #59). Pre-shock age-profile validation (A3b).
8. **Results III: where the path broke** (Gate C). Figure 3: the pipeline links (L1–L3). The T1 falsification bound (A5). The T2 shape. The labour-market link (A6).
9. **Results IV: the exam gate and credential dilution.** Figure 4: G12 classes, showing skill at 15, tertiary entry and self-reported failure (A7, A8, B2).
10. **Heterogeneity and amplifiers.**
    - 10.1 Conflict (B5, B6), with the pre-war placebo. National check (#72): DHS × ACLED at zone level finds no local conflict effect on youth NEET (B58; bounds stated), [#73 revised:] the zone death-dose shows no NEET gradient (B58) because conflict reallocates youth from school to family work (B62) and phases cancel (B63); the clean national signatures are Tigray women's NEET (B60, corroborating B5) and Tigray children's schooling (B61); methods point: battlefield contrasts fail pre-period placebos (B65).
    - 10.2 Gender (B4).
    - 10.3 COVID schooling support (B11).
    - 10.4 Reasons for NEET (B12).
    - 10.5 India and Peru (B9, B10).
11. **Discussion.** Insurance value of preparation; the policy contrast with Ghana; limits (age-profile assumption, drought benchmark, 20 clusters, phone exclusion, sentinel-site representativeness).
12. **Conclusion.**

**Appendices:**
- A. Gate A replication tables.
- B. Inference with few clusters and injection tests (C6).
- C. Specification curve.
- D. Selection and attrition.
- E. Data linkage (UKDS 9007, 9251, 8358; crosswalk verification).
- F. External data (ILOSTAT, MoE; ESS urban series 2013–2022, B49; national LFS comparability and the season caveat, X15).
- G. Deviation log.

## Figure and table plan
| ID | Content | Source | Status |
|---|---|---|---|
| Fig 1 | E1 by country: OB, DFL, DR, with CIs | gateB_estimates | Data ready |
| Fig 2 | NEET by cohort × age × sex, 3 countries | gateC E4a + script 191 | Data ready |
| Fig 3 | Pipeline link divergences | gateC C2 | Data ready |
| Fig 4 | G12 classes 2018–2022: maths percentile, tertiary entry, failure | gateC T3 | Data ready |
| Fig 5 | OC/YC employment across the 2020–21 calls | gateC E4b | Data ready |
| Fig 6 | Timeline of shocks and policies | MoE, news, YL | To draw |
| Tab 1 | Official replication | gateA_replication_check_all | Ready |
| Tab 2 | Gate B decision-rule checklist | GATE_B_RESULTS | Ready |
| Tab 3 | Hypothesis-fingerprint verdicts | GATE_C_RESULTS | Ready |

**Writing workflow.**
- LaTeX source in `paper/` (`main.tex`, `refs.bib`, `figures/`, `tables/`). Figures and tables are generated by scripts, so every number traces to code.
- Overleaf (upload or Git sync); TinyTeX for local builds.
