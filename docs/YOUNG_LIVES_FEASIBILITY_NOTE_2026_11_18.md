# Young Lives feasibility note — task P0.2

18 November 2026. This continues task P0.2 of the 18 November project plan. It is a
**documentation-level** audit. No Young Lives microdata are held locally, and
the UK Data Service licence has not been accepted. Every sample-support claim
below is therefore PROPOSED until the data are accessed.

Sources: `data_raw/open_source/young_lives_documentation/TN62_Data_Inventory_FINAL.pdf`
(SHA-256 in the adjacent `SOURCE.md`), the Young Lives employment legacy report
(Dec 2025), and searches for the closest papers. Item-level map:
`variable_wave_inventory.csv` in this folder.

## 1. Verified design facts (from the inventory)

| Fact | Consequence |
|---|---|
| Younger Cohort (YC) is observed at ages 1, 5, 8, 12, 15, 19/20, 22. Older Cohort (OC) is observed at 8, 12, 15, 19, 22, 26/27, 29 | **Both cohorts are observed at 12, 15 and 22**, seven years apart, in the same sentinel sites |
| Round 7 (2023–24) covers Ethiopia, India (Andhra Pradesh and Telangana) and Peru. **No Vietnam Round 7** | Confirms the plan. A YC age-22 comparison covers three countries |
| Round 6 (2020/21) was a COVID-period round, YC age 19/20 | The YC labour-market entry window overlaps COVID. The OC entry window (19→22, 2013→2016) does not |
| Job aspirations/expectations of the index child: YC 8, 12, 15; OC 12, 15, 19. **Not asked after 19.** Caregiver aspirations: YC 5–15; OC 12–15 | Pre-entry aspirations exist. Adult re-elicitation does not |
| The inventory lists **no probabilistic or subjective-probability expectation items** | See kill test K1 |
| The inventory lists **no first-job date and no retrospective work-history calendar** | See kill test K2 |
| "How found current job" exists only for OC at 19 and 22. Search, unemployment length and reservation wage exist for YC at 22 and OC at 19/22/29 | Search channels are not cohort-matched |
| Maths: YC 8/12/15, OC 12/15/19. PPVT: YC 5–15, OC 12/15. **PPVT changed to a "receptive vocabulary" test in ET/IN/VN from Round 4** | YC 15 (R5) and OC 15 (R3) vocabulary scores are **not directly comparable** in Ethiopia and India |
| Agency and pride indices: YC 5–15 and 22; OC 12–19 (**OC age 15 not in India**). Items "varied by respondent, round and country" | Cross-cohort socio-emotional comparison at 15 needs an item-level check |
| Written contract: OC age 22 refers to **last year**, YC age 22 refers to **last week** | Job-quality outcomes at 22 need harmonisation. "Worked last week" and "worked last year" are matched at 22 |
| Time use (care, domestic, paid work, school): YC 5–15 and 22; OC 12–22 and 29 | Care constraints observed before and at the transition |
| Movement history every round | Residence at the time of exposure is observable, unlike in GEM (plan, F1) |
| Peru: participation in Beca 18 and in youth training programmes (Jóvenes Productivos and predecessors) is recorded | A possible eligibility design, see §5 |

## 2. Kill tests against the plan's proposed Young Lives questions

**K1. The Shiller-style expectations calibration test, E[(Y − p)Z] = 0 (plan §C1): FAILS at documentation level.**
The restriction needs a stated probability p for the same event and horizon. The
inventory shows job *aspirations/expectations* (an occupation named) at ≤ 19 and
no probabilistic items. A desired or modal occupation versus realised
occupation is exactly the comparison the plan warns is not a rationality test
(§H21). The only way to recover this variant is to confirm, in the
questionnaires, that the item asks for an expectation (not a wish) and to adopt
an explicit model of how a modal answer maps to beliefs. Recommendation: drop
it as the primary object.

**K2. A transition-timing (hazard) model of "first opportunity": FAILS at fine resolution.**
There is no first-job date. YC status is observed at 15, 19/20 (phone survey)
and 22. Entry is interval-censored over gaps of three to five years. A
discrete-interval model is possible but cannot separate search duration from
entry timing.

**K3. A comparison of explanations (skills vs information/search vs care vs absorption): PARTIAL.**
Skills before entry (maths, self-efficacy at 12/15, schooling) and care (time
use) are observed. Information about one's own skills is not. Search is observed
asymmetrically across cohorts. Absorption (labour demand) varies across cohorts
and sites, not across individuals.

## 3. The design the data support best — candidate design card

**Question.** Did the rate at which age-15 preparation turns into age-22 work
change between two cohorts growing up in the same communities seven years
apart? How much of the change in age-22 outcomes between cohorts comes from
different preparation (composition) and how much from a different conversion
of preparation into work?

**Why it is not just descriptive.** The legacy report (§3, verified against the
preserved PDF) states that employment at 22 shows "a declining trend … as more
young people stay in education longer, particularly in Ethiopia and India".
It also states that in Ethiopia the NEET share at 22 "has increased over the past
seven years" while working has declined, which "may be related to multiple
crises … COVID-19 pandemic, armed conflict and severe droughts". India has the
highest NEET rates of the three countries. The report gives no magnitudes for
the cross-cohort change. It cites Favara, Chang and Sánchez (2018) for numeracy
at 15 predicting enrolment at 22. These are descriptive statements, and the report
itself names the competing explanations without discriminating between them.
(An earlier draft of this note said "more than doubled". That figure came from
a search-engine summary, not from the report, and has been removed.)
Explanations that compete:

| Explanation | Prediction that discriminates |
|---|---|
| (a) Preparation shift: more schooling delays entry | Employment at 22 falls **and** enrolment at 22 rises. NEET does not rise. Conversion conditional on enrolment status stays stable |
| (b) Absorption shock: COVID at 19/20, Ethiopian conflict, drought | NEET rises conditional on preparation. Effect concentrated where sites had larger Round 6 COVID shocks or conflict exposure (Ethiopia, R7). Caveat: the report finds *higher* employment in conflict-affected Tigray (64% vs 54% nationally) with 3% written contracts, so the shock may act on job quality or schooling rather than on employment |
| (c) Care and marriage | Gap concentrated among women. Time spent on care at 22 rises conditional on preparation |
| (d) Measurement artefact | Change disappears under harmonised definitions (same reference period, same respondent type) |

**Object.** For country c, with outcome Y at 22 (worked last week, paid
employment, NEET, log earnings) and preparation vector X measured at 15
(maths with linked scores, schooling, caregiver aspiration, household wealth,
and agency index only where items match), the model restriction is

  H0 (stable conversion): E[Y | X, site, cohort = YC] = E[Y | X, site, cohort = OC].

The test is a cohort out-of-sample prediction. Fit the conversion function on
the OC (15 in 2009 → 22 in 2016) and predict the YC (15 in 2016 → 22 in 2023).
A reweighting decomposition (DiNardo–Fortin–Lemieux) then splits the cohort
difference into a composition term and a conversion term.

**What a result would mean.** Not rejecting H0 with precision would attribute
the outcome change to preparation. Rejecting it would locate the change in
conversion, and contrasts (a)–(d) would discriminate between channels. This is a
model test under protocol lane 1. It is **not** a causal effect of skills, and
the paper must say so.

**Threats that must be resolved before any pilot.**
1. *Measurement comparability at 15.* PPVT is broken in ET/IN, and agency index items vary. The decomposition can only use items verified identical, or scores linked between rounds (Revollo and Scott 2022 is cited in the inventory for maths/PPVT linking).
2. *Differential attrition.* The YC reaches 22 after 21 years of follow-up, the OC after 14. Retained counts and attrition by baseline characteristics are needed per cohort. Use bounds if they differ.
3. *Clusters.* There are 20 sentinel sites per country, so roughly 60 clusters across three countries and 20 within each country. Within-country inference needs wild-cluster bootstrap and honest power.
4. *Scope.* The India sample is two states. The design is pro-poor by construction (oversampled). Results transport only to similar populations.
5. *Novelty (not yet cleared — material risk).* Same-age, cross-cohort Young Lives comparisons are common for education outcomes. The closest work found (Favara 2017, *J. African Economies*, on aspirations and schooling in Ethiopia; Favara, Chang and Sánchez 2018; the employment legacy report) does not appear to test stability of the conversion from preparation to work at 22. However, the legacy report's research agenda lists "the life-course predictors of being a young adult … NEET" and "the subjective effects of the COVID-19 pandemic and the conflict in Ethiopia on labour market participation". **The data owners' own team plans to work on adjacent questions with privileged early access.** The contribution has to be the formal stability test and the decomposition that discriminates between channels, and it must be checked against any Round 7 papers that appear. This search was limited. Before investing, read the Young Lives 2024–26 working papers, the country employment factsheets (Campos and Lopez 2025; Tamina 2025a, 2025b) and the "Young Lives at Work" outputs in full.

**Precision (PROPOSED).** At baseline there were about 2,000 YC and 1,000 OC
children per country (12,000 across four countries). Retained counts at 22 are
unknown until access. With about 20 clusters per country, only large shifts in
conversion (several percentage points on NEET) are likely to be detectable
within one country. Pooling three countries helps only under a common-restriction hypothesis.

## 4. What remains blocked, and on whom

| Step | Blocker | Who |
|---|---|---|
| Joint sample support, attrition, retained N at 22 by cohort | Microdata through the UK Data Service (registration, end-user licence, possibly a special-licence tier for site identifiers) | **Researcher:** registration is a personal or institutional act |
| Exact item wording (aspiration vs expectation; reference periods) | Round 3/5 child questionnaires and Round 5/7 adult questionnaires are public (younglives.org.uk/household-and-child-survey) | Executable next, without access |
| Novelty clearance | Full-text reading of the closest papers | Executable next |

## 5. A causal option inside Young Lives (low priority, speculative)

Peru records participation in Beca 18 and youth training programmes. Beca 18
eligibility depends on poverty classification and academic merit. If the
public files carry the running variable (or allow it to be reconstructed),
there could be a local eligibility contrast. With about 2,000 YC in Peru, the
sample near any cutoff is probably far too small. Treat this as a note, not a
direction.

## 6. Decision on P0.2

The Young Lives route **survives in narrowed form**. The expectations
calibration test and fine-grained timing models fail on the documentation. A
same-age, cross-cohort test of conversion stability is supported by the design,
and it addresses an observed fact (the Ethiopia NEET increase). It needs
questionnaire verification (next), novelty clearance (next), and microdata
access before a bounded pilot.
