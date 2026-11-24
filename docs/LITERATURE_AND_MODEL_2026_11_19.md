# Literature check and model v2: gates, queues and shocks

19 November 2026. This updates `RESEARCH_DESIGN_2026_11_19.md` (§3 model, §6 tests) and is cross-referenced from its §12 deviation log.

## 1. What was read, and how

"Full text" means the whole document was read, from the PDF or a verbatim web version. "Abstract only" means the claims rest on abstracts or listings and are flagged as such.

| Source | Venue | Access | Key content for this project |
|---|---|---|---|
| Favara, Freund, Porter, Sánchez & Scott (2022) "Young Lives, Interrupted" | *J. Development Studies* 58(6) | **Full text** (accepted manuscript) | Cross-cohort DiD with **cohort-specific age trends** (ages 12, 15, 19), comparing YC 2013/16/20 with OC 2006/09/13; the closest precedent to our design. The authors note two problems for interpretation: events between rounds other than the shock of interest, and phone vs in-person comparability. **Ethiopia, YC at 19 in 2020:** crisis-related dropout under 1%; only about 1 in 10 enrolled students engaged in any formal learning during closures; employment share "little change" (41% before the pandemic). |
| Scott, Freund, Favara, Porter & Sánchez, published 2025 in *Rev. Dev. Econ.* 29(4); read in IZA DP 14829 (2021) | *Rev. Dev. Econ.* | **Full text of the working paper** | Ethiopia is excluded from the main analysis (no national lockdown). Appendix A.1: Ethiopian youth employment fell **10–13pp** in Aug–Dec 2020 relative to before the pandemic, with no gender difference in recovery. |
| Abebe, Caria, Fafchamps, Falco, Franklin & Quinn, published 2021 in *REStud*; read in Stanford King Center WP 590 (2016) | *REStud* | **Full text of the working paper** | Young job seekers in Addis Ababa: only 16% have ever had a permanent job; jobs are mostly temporary and informal; job seekers cannot signal their skills. Search and signalling interventions raise permanent and formal employment, **most for the less educated**. Permanent employment among the less educated in the control group shows no upward trend. |
| Serneels (2007) "The nature of unemployment among young men in urban Ethiopia" | *Rev. Dev. Econ.* 11(1) | **Abstract only** | **Queueing / segmented labour market.** The unemployed are mostly relatively well-educated first-time job seekers from middle-class households. Mean unemployment duration is about 4 years, longer for those aspiring to public-sector jobs. |
| Duflo, Dupas & Kremer, "Free secondary education: Ghana" (NBER WP 28937, 2021; 2024 revision) | NBER WP | **Abstract and listing only** | Dual labour market. Secondary graduates enter the labour market gradually because many **repeatedly try to qualify for government jobs or tertiary entry**, some still trying 10 years later. Gains run through access to **rationed public-sector jobs**. |
| Kline (2011) "Oaxaca-Blinder as a reweighting estimator" | *AER P&P* 101(3) | **Abstract only** | Oaxaca–Blinder is a propensity-reweighting estimator under a linear model for the odds, and is doubly robust. This supports keeping OB as a transparent primary, alongside an AIPW estimator. |
| MacKinnon, Nielsen & Webb (2023) | *J. Econometrics* 232(2) | **Verbatim arXiv v1** (part of it summarised) | Default: **CV3 with t(G−1), or the WCR bootstrap (B ≥ 9,999)**, and report at least one other method. Rademacher weights are fine at G ≈ 20 (2^20 draws); Webb weights help when G is very small. Report G, the min/median/max cluster size, partial leverage, the effective number of clusters, and leave-one-cluster-out estimates. **Few treated clusters:** WCR *under-rejects*, so use randomisation inference (Hagemann needs at least 4 treated and 4 control clusters). Cluster heterogeneity ("5 large + 15 tiny ≈ 5") is the main threat. |
| Mao, Raiola & Yang (2025, *Econ. Letters*); Flachaire & Picard (2025, arXiv) | — | Abstract only | DML and doubly robust decompositions. Neumark's pooled reference is sensitive to irrelevant covariates. |
| Fosse & Winship (2019) | *Demography* 56(5) | **Not accessed** (403; Springer paywall) | Abstract: linear APC components are not identified, non-linear ones are; bounds come from restricting the feasible parameter region. **Must be read before E4 is run.** |
| Bedasso & Rossiter (2023) CGD blog, citing a Ministry of Education press release | Think tank | Full text (not peer-reviewed) | From 2022, students were bussed to universities to sit the exam. **The Grade 10 selection exam was dropped in 2021, and Grade 12 candidature leapt** (to about 900,000, from under 100,000 in 2010). Only 3% scored at least 50% in 2022, and 43% of regular schools had zero passers. A remedial "second chance" route exists for some students (news-sourced). The 50% threshold itself predates the reform (ESDP 2015). |
| YL Round 7 factsheets (March 2025); YL cohort profile (Favara et al. 2026, *IJE* 55(3)) | YL / *IJE* | Full text / partial | Official definitions; NEET YC 22 = 16.2%, OC 29 = 25.5%. **Among NEET YC, the most common reasons are domestic and childcare (57%) and disability or illness (11%).** Women's NEET rose from 12% to 24%, men's from 2% to 9%. Enrolment decline attributed to "armed conflict and a change in the university entrance exam". |
| Endale et al. (2025) | *J. Youth Studies* | **Not accessed** (403) | Abstract: battlefield occurrence and conflict shocks are related to disruption of education and employment; YL *pilot* data (n = 140). |
| Blattman & Dercon (2018) | *AEJ: Applied* 10(3) | **Not accessed** (NBER fetch blocked) | Abstract: industrial jobs offered no lasting income gain, and most hires quit within months. Not central here. |

**What the literature changes in my previous reasoning.** I am challenging my own earlier conclusions here.
1. **"H4 (household formation) is counter-indicated" was too strong.** Marriage and parenthood at 22 *fell*, yet 57% of NEET YC give domestic or childcare reasons. The care channel can work **without** a partner or child, through domestic work in the parental household. H4 is revised to H4′ (below) and stays live.
2. **"Better preparation should lower NEET" is not what the leading Ethiopian labour model predicts.** Under queueing (Serneels), more credentials and family resources *raise* the option value of waiting, so NEET can *rise with* preparation. The OC-based prediction already embeds the queueing incentives of 2016. A **lengthening queue** would show up in E1 as a "divergence".
3. **Part of the YC's "better preparation" is mechanically produced by policy.** Dropping the Grade 10 gate (2021) lets more students reach Grade 12 without any change in skill. This sharpens A8 and adds H8.
4. **COVID did move employment in Ethiopia in 2020** (−10 to −13pp, Scott et al.), even though the 19-year-olds' net employment share changed little (Favara et al.). The two statements use different samples and windows, so they are not a contradiction. Whether the 2020 fall *persisted* to 2023 is an open, testable question (T5).

## 2. Model v2: gates, queues and shocks

**Agents:** individual i in cohort c, with skill a_i (equated maths at 15), credentials g_i (grade attained), household resources w_i (wealth), sex, and site s.

**Stage 1. Progression.** P(reach Grade 12) = F(a, w, sex; G10gate_c, d_c). Here G10gate_c = 1 for the OC (the Grade 10 exam filtered progression) and 0 for most of the YC (abolished in 2021). d_c is disruption from COVID closures and conflict closures.

**Stage 2. Tertiary gate.** Among Grade 12 sitters, the score is s = σ(a) + ε. A sitter is admitted to university if s ≥ c_t. The effective c_t (or the effective pass rate) collapsed in 2022 under new exam security. Below the cutoff, a sitter can take a remedial route (capacity-rationed), TVET, private higher education, **re-sit**, or exit.

**Stage 3. Post-school allocation.** A non-student either:
- accepts informal work: arrival rate λ_I(D_t, s), wage ω_I; or
- **queues** for a good (formal or public) job: arrival rate λ_G(D_t, Q_t, g), where Q_t is the queue length, wage ω_G > ω_I. Queueing is affordable only with household support (w), and eligibility depends on credentials (g); or
- does household or care work: probability h(sex, w, partner, child, household demand for domestic labour).

**NEET at 22** = queueing (searching) ∪ re-sitting / preparing for an exam ∪ care or inactive (not searching) ∪ ill or disabled. Each component is separately observable in R7: `ynlkwrkr7` (reason for not looking for work), `lkwrklst12r7` (searched while without work), `whyenrlr7_9` / `whymredur7_9` ("I would not have failed my exams"), and care and domestic hours (`carehrr7`, `dmstchrr7`).

### Fingerprints: each shock moves a different parameter

| Hypothesis | Parameter | NEET component that rises | Wealth gradient of NEET among Grade 12 completers | Skill at 15 of Grade 12 completers (YC vs OC) | OC at 29 in 2023 | Where on p̂(x) |
|---|---|---|---|---|---|---|
| H1 Demand shock | D_t ↓ | Discouraged and searching, across all education levels; men too | Flat or negative | Unchanged | **Worse** | Monotone, larger at low p̂ |
| H2 Tertiary rationing | c_t ↑ | **Re-sitting or exam-related**, searching among Grade 12 completers | Positive (only those who can afford to wait re-sit) | Unchanged | Unaffected | Concentrated just below the cutoff |
| H3 Schooling disruption | d_t ↑ | Dropouts (inactive), or still in lower grades at 22 | Negative | — | Unaffected | Mid-range |
| H4′ Domestic labour absorption | h ↑ for young women | Care and domestic, women, *including the unmarried and childless* | Negative | — | Partly | Women at low and mid p̂ |
| H5 Local conflict | D, d ↓ locally | All components, in exposed sites, after Nov 2020 | — | — | Exposed sites worse | — |
| **H7 Queue congestion (new)** | Q_t ↑ (graduate influx; public hiring) | **Searching**, among credentialed urban youth, with long durations | **Ambiguous:** Serneels finds a *negative* within-urban wealth gradient (see the correction below). | — | Partly (queues persist) | Upper-middle p̂ |
| **H8 Credential dilution (new)** | G10gate 1 → 0 | — (operates through E2) | — | **Lower in the YC** (more marginal students reach Grade 12) | — | E2 overstated; the grade coefficient falls (H6) |

### Restrictions to check against the data (all new, out-of-sample)

| ID | Restriction | Data | Rejects |
|---|---|---|---|
| M1 | NEET composition (searching / exam / care / ill) by cohort and sex, and its change OC → YC | R5 OC and R7 YC activity modules (crosswalk in A5) | Mono-causal stories (H1 predicts searching and discouraged; H4′ predicts care) |
| M2 | Sign of the wealth gradient in NEET among Grade 12 completers, YC vs OC | R5/R7 | H1 and H3 if the gradient is positive and steepening; H7 and H2 if it is negative |
| M3 | Distribution of maths at 15 among Grade 12 completers, YC vs OC (equated IRT) | 7483 + education histories | **H8** if YC completers are no less skilled |
| M4 | Share of YC NEET citing exam failure (`whyenrlr7_9`), and its location on p̂ | R7 | Bounds H2's share from above |
| M5 | OC at 29 in 2023 vs OC at 22 in 2016: change in NEET components, net of care | R7 OC | H1 (period) if nothing changes beyond care |
| M6 | Employment trajectories by calendar call (2020–21) for both cohorts, relative to their own pre-pandemic status | 9070 | H1 if the 2020 fall persists into R7 for both cohorts |
| M7 | T1 accounting bound: the share of E1 among non-completers of Grade 12 | R7 education history | H2 as the main driver if most of E1 is among non-completers |

**Order of execution:** Gate A first (official outcomes, baseline sites, questionnaire crosswalk), because M1–M7 all rely on comparable definitions of NEET components across R5 and R7. M3 is part of A8.

## Correction, 19 Nov, from the OpenAlex and Wiley connectors
- **Serneels (2007), full abstract.** Unemployment is concentrated among well-educated first-time job seekers who aspire to public-sector jobs, with spells of close to 4 years. Within urban areas, household welfare has a **negative** causal effect on the incidence and duration of unemployment, and part of that effect works through childhood malnutrition. My earlier "positive wealth gradient" prediction for H7 was wrong. M2 must be estimated within urban and rural areas separately, and the sign of the gradient does not by itself discriminate between hypotheses.
- **A Wiley secondary source (a review of African labour markets in the 1990s) citing Serneels (2004):** about half of young unemployed men in urban Ethiopia search for public-sector jobs, and most have never held paid work.
- **Scott et al. (2025, RDE), full text via Wiley:** confirms that Ethiopia is excluded from the main analysis. The published version studies only India, Peru and Vietnam.
- **Endale et al. (2025, *J. Youth Stud.*), DOI 10.1080/13676261.2025.2488790:** 140 participants aged 21–23 and 27–29 from the R7 pilot. Uses battlefield occurrence and the number of conflict shocks. Closed access.

## Added 19 Nov: Duflo, Dupas & Kremer (Sept 2026 WP), full text read
- **Design.** In 2008, Ghanaian youths who had qualified for secondary school were randomly awarded scholarships, and followed for 15 years. Winning raised secondary graduation from 45% to 73% and tertiary enrolment from 18% to 25%, and increased public-sector jobs (12.6% vs 8.7%) and earnings (+11%).
- **Slow entry and queueing.** Graduates entered the labour market slowly, "repeatedly" seeking tertiary admission. Ten years after graduation, 22% had enrolled and a further 17% were still planning to. Short-run Mincerian returns are biased by sorting into queueing (Rankin et al. 2010; Mangal 2024), and individual and social returns can diverge because graduates join the queue.
- **General-equilibrium section (§7).** Ghana's 2017 free secondary education policy raised first-year enrolment by about 35%. Because the government **expanded tertiary places at the same time** (teacher-college allowances, more public-university admissions), admission rates did not fall, youth NEET did not rise, and the graduate premium held in the short run.
- **Implication for this project.** Ghana is the **contrast case**. Ethiopia expanded entry to Grade 12 (Grade 10 exam abolished in 2019/20, per ESAA 2021/22) and then **tightened** tertiary entry (2022). Our design can test whether congestion followed. Outcomes at 22 also capture youth mid-queue, which supports using the OC at 29 for longer-run comparisons.
- **Not yet read:** Mangal (2024), on queueing for government jobs in India. To check via OpenAlex.

## 3. Remaining reading gaps (to close before Gate C conclusions)
- Fosse & Winship (2019): needs a library copy.
- Endale et al. (2025): needs a library copy.
- Serneels (2007): full text, via the CSAE WP 2004-01 version.
- Duflo, Dupas & Kremer (2024 revision): full text.
- Ministry of Education primary documents on the 2022 exam rules and remedial routes.
- Ministry of Education EMIS intake statistics.

Sources:
- [Favara et al. 2022](https://eprints.lancs.ac.uk/id/eprint/168261)
- [Scott et al. 2025 RePEc](https://econpapers.repec.org/RePEc:bla:rdevec:v:29:y:2025:i:4:p:2693-2705)
- [IZA DP 14829](https://docs.iza.org/dp14829.pdf)
- [Abebe et al. WP 590](https://kingcenter.stanford.edu/sites/g/files/sbiybj16611/files/media/file/590wp_0.pdf)
- [Serneels 2007](https://econpapers.repec.org/RePEc:bla:rdevec:v:11:y:2007:i:1:p:170-186)
- [Duflo, Dupas & Kremer NBER 28937](https://nber.org/papers/w28937)
- [Kline 2011](https://econpapers.repec.org/RePEc:aea:aecrev:v:101:y:2011:i:3:p:532-37)
- [MacKinnon, Nielsen & Webb arXiv](https://arxiv.org/abs/2205.03285)
- [Fosse & Winship 2019](https://link.springer.com/article/10.1007/s13524-019-00801-6)
- [CGD 2023](https://www.cgdev.org/node/3133168)
- [YL cohort profile](https://pmc.ncbi.nlm.nih.gov/articles/PMC13271239/)
- [Endale et al. 2025 ORA](https://ora.ox.ac.uk/objects/uuid:8403ada1-784f-4b70-9309-8678a66c91d8)
- [Blattman & Dercon NBER](https://www.nber.org/papers/w22683)
