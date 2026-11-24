# Gate A progress — 19 Nov 2026

## A1 Ethiopia official outcomes: PASS (11 of 12 statistics within ±1.5pp)
Script: `scripts/170_gateA_official_outcomes.py`. Outputs: `gateA_*_ethiopia_2026_11_19.*`.

**Definitions**
- **Work:** any of the three harmonised 12-month work items (household farm, working for others, own account). The wording is identical in R5 (`WRMM12R5`, `WRNO12R5`, `WROW12R5`) and R7 (`lst12frmr7`, `lst12nhsr7`, `lst12bsnr7`).
- **Study:** constructed `enrol`.
- **Training:** no adjustment fits best.
- **Sample:** R7 phone interviews excluded.

| Statistic | Ours | Official | Gap |
|---|---:|---:|---:|
| NEET, OC at 22 (2016) | 7.1 | 7 | +0.1 |
| NEET, YC at 22 (2023) | 15.6 | 16 | −0.4 |
| NEET, OC at 29 (2023) | 26.6 | 25.5 | +1.1 |
| Employed last week, YC 22 / OC 29 | 54.6 / 63.6 | 54 / 64 | +0.6 / −0.4 |
| Working only / working and studying, YC | 50.3 / 14.3 | 51 / 14 | −0.7 / +0.3 |
| Studying only, YC | 19.8 | 18 | **+1.8** (outside tolerance; check how enrolment is defined) |
| NEET, women, OC → YC | 12.7 → 23.1 | 12 → 24 | ok |
| NEET, men, OC → YC | 2.1 → 8.4 | 2 → 9 | ok |

The pilot's last-week NEET (13.9 → 22.6) and the official 12-month NEET (7.1 → 15.6) rise by a similar amount (+8.7 vs +8.5pp). The **level** difference comes almost entirely from the reference period. Training is negligible: 1.4% of the OC and 0.7% of the YC are in training only.

## First model check (M1): NEET composition (descriptive, small n: OC NEET n = 58)
Contribution of each reason to the NEET *rate* (percentage points of the cohort):

| Reason | OC 22 | YC 22 | Change |
|---|---:|---:|---:|
| Searched last week | 2.0 | 4.4 | **+2.4** |
| Housewife / childcare | 3.4 | 5.0 | +1.6 |
| Other | 0.7 | 2.3 | +1.6 |
| "Student", while not enrolled (exam preparation / waiting for placement?) | 0.2 | 1.5 | +1.3 |
| No work matching qualifications (**new code in R7; not in R5**) | — | 0.7 | +0.7 |
| Illness / disability | 0.2 | 0.9 | +0.7 |

**Challenge:** this is not one mechanism. The rise is spread across searching (H1/H7), care (H4′), "student while not enrolled" (consistent with H2 exam re-sitting or waiting) and an unexplained "other". The R7 answer list added the code "no work matching qualifications", so reason shares are not fully comparable (A5). The OC NEET cell (58 people) is too small for precise shares, so read these as patterns, not estimates. The female share of NEET fell (85% → 73%) as men's NEET quadrupled.

## Still to do in Gate A
- **A2:** education statistics.
- **A3:** India and Peru.
- **A4:** baseline sites.
- **A5:** R5/R7 questionnaire crosswalk, including the new code 9 and the "studying only" gap.
- **A7:** interview months.
- **A8:** equated maths vs the 2017 factsheet; credential dilution (M3).
- **A9:** chronology from primary sources.
- **A10:** attrition taxonomy.

---
## A8: the "better prepared at 15" premise is FRAGILE (script 172; `gateA8_preparation_premise_ethiopia_2026_11_19.json`)

**Equated maths (IRT, 7483):**

| | Age 12 | Age 15 | Age 19 |
|---|---:|---:|---:|
| Older cohort | 445 (2006) | **413** (2009) | 488 (2013) |
| Younger cohort | **416** (2013) | 456 (2016) | — |

- The older cohort *falls* by 32 points between ages 12 and 15, which is implausible for a skill measure. YL's own equating note (2022, §4) reports the same R2→R3 decline for the older cohort in Ethiopia, India and Vietnam.
- At 12, the younger cohort is **behind** (−29). Interpolating the older cohort between 12 and 19 gives about 463 at 15, roughly equal to the younger cohort.
- This agrees with the YL 2017 factsheet ("no improvement in learning at 15"). **The +43-point "advantage at 15" is probably mostly an artefact of the older cohort's Round 3 test form.**

**Other evidence:**
- **Vocabulary (PPVT, within language) at 15:** the younger cohort is slightly higher (+0.1, +0.4, +0.1 theta across the three languages). At 12 the picture is mixed (0, +0.4, −0.1). The PPVT administration rules changed after R4, so treat this with caution.
- **Grade at 15 improved modestly:** grades 7–8 rose from 33% to 39%, and grade 9+ from 4% to 7%. Reweighting the older cohort to the younger cohort's grade distribution explains only about 10 of the 43 maths points. The rest is a level shift *within* every grade band, again consistent with a test-form artefact rather than a real skill gain.
- **Test missingness:** older cohort 4.2%, younger cohort 7.8%.

**Revised premise:** the younger cohort was *more schooled* (grade and enrolment) and at most *modestly more skilled*.

**Consequence for the pilot decomposition (challenge):**
- The predicted gains from "composition", especially the +10.2pp in enrolment, rest heavily on the inflated maths gap. The enrolment "divergence" of −13pp may therefore be largely an artefact.
- The NEET result is less exposed, because composition was only −1.4pp. It still needs re-estimation.
- Gate B must use maths specifications that **do not compare levels across cohorts**: within-cohort percentile ranks, an older-cohort score at 15 interpolated from ages 12 and 19, or maths dropped altogether, with grade and PPVT kept.

## M3: credential dilution (H8). SUPPORTED by rank-based evidence
**Grade 12 completed by 22** (constructed `hghschoolgrade`): older cohort 16.6%, younger cohort 22.2%. *A2 not yet passed:* the official figures are 18.9% and 25.7%, so the definition differs. One possibility is that the official figure counts tertiary entrants whose highest school grade is recorded as below 12.

**Where completers sit in their own cohort's maths distribution at 15.** This comparison is robust to the level artefact:

| | Mean percentile of completers | 10th-percentile completer |
|---|---:|---:|
| Older cohort | 0.76 | 0.40 |
| Younger cohort | **0.68** | **0.32** |

Younger-cohort completers come from further down the skill distribution, which is consistent with more marginal students reaching Grade 12 after the 2019/20 abolition of the Grade 10 exam (ESAA 2021/22).

## T3 groundwork: the transition from Grade 12 to university collapses for the 2021/22 Grade 12 class (younger cohort)
Status in the year after a respondent's **first** year in Grade 12, from the R7 education history:

| First year in G12 (school year starting) | n | University | TVET / teacher training | Repeating G12 | None |
|---|---:|---:|---:|---:|---:|
| 2018 | 38 | **63%** | 21% | 3% | 13% |
| 2019 | 82 | 34% | 2% | 40% (COVID year) | 23% |
| 2020 | 128 | 32% | 19% | 22% | 27% |
| 2021 (exam in 2022: first university-campus exam, 3.3% pass) | 106 | **17%** | 22% | 9% | 41% |
| 2022 | 88 | **8%** | 1% | 6% | **72%** |

In 2019/20, 10% of the younger cohort were in Grade 10, the class that was mass-promoted without an exam.

**Challenge, before reading this as an exam effect:**
1. **Right-censoring.** For the 2022 class, the "year after" is 2023/24. Some R7 interviews (Oct 2023 to Apr 2024) may predate university placement.
2. **Selection.** Later Grade 12 entrants are more delayed and less skilled. The comparison must hold maths percentile at 15 and grade at 15 fixed (the ITT design in T3).
3. **The exam calendar is not yet primary-sourced** (A9). Exams were COVID-delayed, so the mapping from school year to exam sitting must be confirmed.
4. There is **no older-cohort benchmark yet.** The older cohort's G12→university transition (about 2011–2014) is needed as the counterfactual.

Even so, the size and timing of the drop (32% → 17% → 8%) line up with the reform more closely than with COVID, which would predict the 2019 class to be worst hit.

## Model update
The evidence now points to **H8 (credential dilution) plus H2 (tertiary gate)** acting together: the system pushed more marginal students into Grade 12 (2019/20) and then tightened the exit gate (2022). The literature provides the contrast: Ghana expanded free secondary education in 2017 **and** expanded tertiary places, and saw no congestion (Duflo, Dupas & Kremer 2026, §7). This is a sharp, testable framing, but it is still provisional until A9, the right-censoring check and the selection-adjusted T3 analysis are done.
