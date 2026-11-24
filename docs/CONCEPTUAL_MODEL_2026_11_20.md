# Conceptual framework: queues, signals and gates (draft, 20 Nov 2026)

**Purpose.** Organise the evidence around the paper's two questions:
- (Q1) Does schooling protect young people when labour demand collapses?
- (Q2) Do the returns to an education expansion depend on labour demand and on how the education system is built?

The framework is deliberately minimal. It must generate predictions that could have failed, and every prediction is mapped to a registry result (IDs refer to `FINDINGS_REGISTRY_2026_11_20.md`). Where the data contradicted an idea, the idea was dropped (see the last section).

## 1. Setup

A cohort of $N_t$ young entrants leaves the education system at ages 19–22 in period $t$. Each entrant $i$ has years of schooling $s_i$ and learning (productivity) $a_i$.

**Hiring is a queue (job competition).** Entry jobs are rationed; their number $J_t$ is labour demand in period $t$. Employers fill them from the top of a ranking of applicants by expected productivity (Thurow 1975):

$$\hat a_i = \mathbb{E}[a_i \mid s_i, z_i] = \lambda_s\, s_i + \lambda_z\, z_i, \qquad z_i = a_i + \varepsilon_i ,$$

where $z_i$ is a noisy signal of learning (tests, interviews, referrals). Those not hired take the household-farm option where they have one, wait at an education gate where one is pending (Section 3), or are NEET.

**The hiring threshold rises when demand falls.** The threshold $k_t$ clears the queue:

$$J_t = N_t \cdot \Pr(\hat a_i \ge k_t) \quad\Rightarrow\quad \frac{\partial k_t}{\partial J_t} < 0 .$$

When labour is slack, employers raise hiring standards (Modestino, Shoag & Ballance 2019; Devereux 2000). The classic statement is Reder (1955, p. 834): employers lower minimum hiring standards when applicants are scarce, "and vice versa when applicants become plentiful". Skill margins narrow in shortages and widen again in slumps (p. 842).

**Credential dilution.** When schooling expands across the whole cohort, $s$ carries less information about $a$ within the cohort, so $\lambda_s/\lambda_z$ falls. This is what A8 documents: the maths percentile of G12 classes fell from 0.82 to 0.51. In Spence's (1973, p. 358) terms, a signal separates applicants only if its cost is negatively correlated with productivity. Automatic promotion and the abolition of the G10 exam lowered the cost of years of schooling for everyone, which weakens that correlation.

**Wages attach to job rank.** A fall in $J_t$ moves everyone down the job ladder ("bumping down"). Real wages fall, most at the bottom.

## 2. Propositions on schooling and aggregate demand (Q1)

**P1. Schooling insures against individual risk, not aggregate risk.**
- A fall in $J_t$ raises $k_t$ for everyone. Raising *everyone's* $s$ does not change ranks, so NEET rises at every schooling level. Schooling protects only by improving one's position *relative to the same queue*.
- *Could have failed if:* the divergence were concentrated among the least schooled; or TVET or post-secondary youth were insulated; or, across countries, unemployment of the educated were much less cyclical.
- *Evidence:*
  - divergence at every attainment level (A5, F7);
  - TVET +8.2 ≈ G8-or-less +8.6 (A18);
  - 128 countries: youth unemployment responds equally at every education level, advanced minus basic −0.003 (A19);
  - only weak insurance from preparation (A9);
  - the within-cohort NEET gradient on grade is unchanged (C-5).
- **Consistent.**

**P2. Under dilution, learning becomes the margin.**
- With a more schooled cohort and a lower $\lambda_s/\lambda_z$, rank *among the more schooled* is driven by $z$. When $k_t$ rises, the more-schooled with low learning fall below the threshold first.
- Among the less schooled, who queue for different jobs and, in this cohort, often re-enrol late (214), learning matters less. (The "farm option" reading was dropped: farm/family task hours fell, 214 Q3.)
- *Could have failed if:* maths at 15 had no protective effect among the more schooled; or grade, not maths, carried the protection.
- *Evidence:*
  - high grade / low maths +14.3, the worst-hit cell; high grade / high maths +4.4 (ns);
  - maths effect within the high-grade half −9.9, Holm 0.030; no maths effect among the low-grade (A16);
  - the wage return per grade at 15 fell from 0.099 to 0.023, while maths rose (ns) (A16).
- **Consistent**, and robust (script 213): within exact grade −9.95 (p 0.059); a continuous maths × grade interaction (p 0.035); maths terciles (p 0.037).
- **Where the protection sits (219, post-hoc):** in non-farm self-employment, where low achievers lost their work and high achievers held it (+15.6pp [3.1, 28.0]). Own-account work has no employer ranking applicants, so the 'queue' here is market selection on skill (customers and survival), with the same comparative statics as the employer queue. This strengthens 'learning, not credentials': a credential signals nothing to a customer.
- **The protection is specific to maths:** receptive vocabulary (PPVT) gives −4.4, ns. In the paper, $z$ is therefore "maths (numeracy) achievement", not learning in general.
- **Channel test, queue vs gate (script 214).** The four-state decomposition sums to 0 exactly. Among the more schooled, the maths contrast in NEET (−9.9) is matched by **WORK +24.2 (p 0.001)**, not by post-secondary (POST −13.5: high achievers lost *more* post-secondary relative to expectation). Among youth not enrolled, P(work) rises with maths by +15.5 (p 0.003). Expected → realised for high maths: POST 50 → 36, WORK 38 → 45, NEET 8 → 13. For low maths: POST 22 → 14, WORK 69 → 61, NEET 7 → 21. **The protection operates in the labour queue (P2).**
- *Caveat:* maths is a within-cohort rank, so the model's $z$ is *relative* achievement, which is exactly what a queue rewards.

**P3. A demand collapse lowers wages without compressing premia.**
- Bumping down cuts wages at every rank and pushes the lowest ranks out. The attainment ranking survives, so premia need not compress.
- Waiting by choice (a queue for good jobs held for by those who can afford to wait) would instead raise reservation wages.
- *Could have failed if:* real wages had held up while employment fell; or reservation wages had risen; or premia had collapsed.
- *Evidence:*
  - real wages of paid employees −0.25 log points, with Lee bounds excluding 0 (A12);
  - G8-or-less wages −0.48 log points, with the premium widening (+0.25, ns) (A18);
  - reservation wages fell (B21);
  - the validated displaced say they would have worked (A10b).
- **Consistent.**

## 3. Propositions on education-system design (Q2)

The education system is a sequence of gates $g$ at ages $\tau_g$ with pass rates $\pi_g$. A youth who fails gate $g$ compares entering the queue now, with value $V_L(J_t)$ that increases in $J_t$, against **waiting** to retake or re-enter:

$$V_W = \pi_g^{\text{retake}}\, V_{\text{post}} - c_W .$$

Waiting is chosen when $V_W > V_L(J_t)$. This is the economic content of "waithood" (Honwana 2012).

**P4. Moving the selection point later and making it harsher creates a waiting stratum, which grows when labour demand falls.**
- (i) Abolishing an early gate (the G10 national exam, 2019/20) sorts youth later and raises the number reaching the final gate.
- (ii) A harsh final gate (exit-exam pass rate about 3%) with a retake or remedial route generates a stock of waiters who are neither in school nor at work.
- (iii) A fall in $J_t$ lowers $V_L$ and enlarges that stock. So **the system shock and the demand shock reinforce each other.**
- *Could have failed if:* the G12-no-post-secondary group were small or mostly working; or its NEET were labour-market NEET, i.e. they would have worked absent the shocks; or the pattern were a Young Lives sampling quirk.
- *Evidence:*
  - reaching G12 jumped among youth with grade 6 at 15: DiD +23.8, Holm 0.006 (B32);
  - the G12-only stratum grew from 1% to 12.6%; 29% of it is NEET; two-thirds of those NEET want to return and believe they can; only 9.5% would have worked (A17);
  - nationally, G12-only NEET at 20–24 is 38.2% (YL 37.0%), "awaiting admission" is the main reason, and 85% plan to study next year (A20);
  - **national before/after (2015/16 → 2021/22, comparable education items):** the G12-only share of 20–24 rose 1.8% → 4.8% (p 0.001). Youth out of school and "awaiting admission" rose 0.54% → 2.17% of all 20–24 (p 0.009; corrected for the denominator bug X7); among G12-only, 5.5% → 35.7% (A21).
- **(i) confirmed in Young Lives (B32) and consistent nationally (A21; not separable from the delayed exam calendar). (ii) confirmed in Young Lives (A17; waiting rose across G12 classes 22 → 29 → 39% with the reform). The national data predate the reformed exam and do not test (ii).** (iii) is not detected: +0.7pp per 10pp site job loss, p_ri 0.58, 18 sites (B39). Power is low.
- **Timing (corrected reading).** The national 2021/22 household visits (Apr–Jun 2022) came *before* the first reformed, university-campus exam (Oct 2022, 3% pass).
  - The national rise in the G12-only and waiting stock therefore reflects (i) the abolition of the G10 filter and (ii) the COVID- and conflict-delayed exam and placement calendar: the 2019/20 class sat from 8 Mar 2021 (ministry announcement, secondary), with results on 30 Mar 2021, cut-offs on 8 Apr and placement on 29–30 Apr 2021 (exams agency channel, primary); the Nov 2021 sitting had results on 23 Feb 2022, with placement after.
  - It does not reflect the 3% gate itself.
  - The reform then tightened the gate further. YL (interviewed Oct–Dec 2023) shows waiting rising across G12 classes: 22% (2020 class, old exam) → 29% (2021 class, reformed exam) → 39% (2022 class).
  - The 2022 class is partly transitional.
  - So the selection point moved to G12 and the waiting stock grew before the reform; the reform deepened it.

**G1 (new). Gate–queue spillover: tightening the gate pushes displaced high achievers into the queue and bumps low achievers out.** *[Model prediction; the empirical bumping link is not shown by the direct test (219), see below.]*
- A higher gate difficulty $g$ lowers POST and raises the share of high-$a$ youth in the job queue. With fixed $J$, the hiring threshold rises, so low-$a$ queuers lose jobs.
- *Could have failed if:* high achievers who lost post-secondary places had become NEET rather than working, or low achievers' work had not fallen.
- *Evidence (214, expected vs realised among the more schooled):* high maths POST −14pp vs expected, but WORK +7pp; low maths WORK −8pp and NEET +14pp vs expected. Among G12 reachers, the exam became strongly selective on maths: post-secondary 93% (OC, both maths halves) vs YC 68% (high maths) and 41% (low maths); gradient change +28pp, p 0.004.
- **Revised by the direct test (219, #65): partly consistent.** The gate did displace high achievers (POST −17 among high maths), but mostly into non-rival family-farm work (+6.2pp, post-hoc), not into the jobs low achievers lost. Low achievers lost non-farm self-employment (−13.9pp) while high achievers in that sector held theirs. The pre-specified bumping tests are not supported (salaried +7.4, p 0.21; lower-tier +7.3, Holm 0.15). Reading: the gate and the demand contraction acted as two parallel forces on the more schooled; the bumping link that makes them a spillover is not shown. The model's G1 remains a prediction, with its rivalry assumption flagged (all work is rival in the model; family-farm work is not).

**The least schooled (corrected, script 214).** Grade 0–4 at 15 lost work (WORK −11.7, p 0.034) but were more often still enrolled (OTHER +11.4, p 0.065), mostly catching up in grades 7–11, so NEET is flat (+3.3, ns). Time-use data (no wording drift) show family farm/business task hours *fell* (−0.9 h/day, p 0.09). **This is late, catch-up enrolment, not a farm buffer.**

## 4. Accounting: how much of the YC's NEET each channel covers

- **Waiting stratum.** G12 completers without post-secondary: 12.6% of the YC × 29.2% NEET ≈ 3.7pp of the YC's 14.6% NEET, so **about a quarter of YC NEET are waiting at the final gate**. In the OC this stratum hardly existed (1% of the cohort).
- **Labour-market NEET.** The rest, about three-quarters, are in the demand channel (P1–P3). Shapley assigns 67% of the divergence to the NEET-given-not-enrolled link (A6), and the validated displacement channel accounts for about half of E1 (A10b).
- *Caveats:* this is a descriptive accounting, not a causal decomposition, and the two channels overlap through P4(iii).

## 5. What the framework does *not* contain, and why

- **The exposure channel (schooling moves youth into the sectors that collapsed) is a minor add-on, not a core proposition** (re-tested in script 206 with 4 definitions, B34 v5).
  - In Ethiopia, schooling clearly moves *employed* youth out of the farm buffer: the non-farm share rises 51% → 88% across grade bands, and farm work did not contract. The NEET divergence rises with predicted non-farm exposure (+2.8pp per quintile, p 0.027).
  - But a shift-share implies only about a 2.6pp larger loss for the most schooled, and the hardest-hit sector (non-farm self-employment) is not more schooled.
  - Across 101 countries, at the broad-sector level, the educated's sector mix implies no larger employment losses in downturns (B40). An apparent effect was a leave-out artefact (C15).
  - Reading: context-specific (an Ethiopian shock concentrated off-farm), not a general law.
- **A family-formation channel was dropped.** Early marriage and motherhood *fell* (B35). Young mothers' larger exclusion (B4) is a selection and constraint story outside the model.
- **The "hump" is not a model prediction.** It is fragile to the choice of ranking variable (B20). P2 predicts a *threshold* among the more schooled, not a hump.
- **The exam reform as the main NEET driver is not implied.** P4 governs the composition at the top; P1 governs the bulk (A5: 73% of the divergence lies among non-G12 reachers).

**Implications tested after drafting (script 206/207, pre-specified):**
- **P2 by area: not supported.** Maths protection among the more schooled is −12.5 in rural areas (p 0.008) and −5.3 in urban areas (ns); the difference is ns (B38). Learning protects in rural non-farm queues too, so the "urban queue" refinement is dropped.
- **P4(iii): not detected** (B39; underpowered).
- **P4(i), nationally: consistent** (A21), but not separable from the COVID/conflict-delayed exam calendar (see Section 3).

## 6. Policy content of the framework (tags as in the synthesis)

1. **Aggregate shocks need demand-side responses** (P1, P3). Supply-side programmes change ranks within the queue, not the number of jobs.
2. **Learning, not years, is what protects inside the queue** (P2). Expansion without learning manufactures the most exposed group.
3. **Gate design is labour-market policy** (P4). Where the system sorts youth, and with what second-chance capacity, decides how many wait outside school and work. In a downturn that stock grows.

## 7. Formal version (validated by simulation, script 215)

**Primitives.**
- Achievement $a \sim N(0,1)$.
- Schooling $s \in \{L, H\}$ with $\Pr(H \mid a) = \Phi(a + \kappa)$; $\kappa$ is the expansion and dilution parameter.
- **Gate:** $H$-youth pass with $\pi(a) = \Phi((a-g)/\sigma_g)$; passers enter POST.
- **Waiting:** failers wait (NEET) iff $\rho\,\pi(a)V_{post} - c_W > V_L$.
- **Queue:** everyone not in POST and not waiting competes for $J$ jobs, ranked by $z = \lambda_s 1[H] + \lambda_z(a+\varepsilon)$; the top $J$ are hired.
- $V_L = J/\text{queue size}$ is the equilibrium job probability. It is solved by bisection: the mapping is monotone, so the solution is unique.

**Comparative statics** (all hold at the baseline; share of a 54-point grid over $\sigma_g$, $c_W$, $\mathrm{sd}(\varepsilon)$ and the demand levels):

| | Statement | Grid share |
|---|---|---|
| **P1** | $\partial\,\text{NEET}/\partial J < 0$ for both $s$ (no group insured) | 100% |
| **P2** | With dilution ($\kappa\uparrow$, $\lambda_s/\lambda_z\downarrow$), the low-$a$ vs high-$a$ NEET gap inside $H$ widens when $J$ falls | 100% |
| **G1** | $g\uparrow$ lowers POST and the job probability of low-$a$ $H$-youth (bumping) | 100% (model property; the empirical bumping link is not shown, 219) |
| **P4** | The waiting stock rises with $g$, by more when $J$ is low | weakly 100%, strictly 50% |

At the other half of the grid points for P4, nobody waits, because $c_W$ exceeds the gate payoff. So the interaction requires an active waiting margin, which the Ethiopian data show exists ("awaiting admission", plans to return).

**Mapping to tests.**

| Proposition | Test | Result |
|---|---|---|
| P1 | A5, A18, A19, A22 | ✓ |
| P2 | A16 and the 214 decomposition (via WORK) | ✓ |
| G1 | 214 expected vs realised; the G12-reacher gate gradient | ✓ |
| P4(i)/(ii) | A17, B32 (YL); A21 (national, (i) only, calendar-confounded) | ✓ (YL); consistent (national) |
| P4(iii) | B39 | not detected (power) |

## 8. Limitations to state (not fixable with these data)
- **Signs, not levels (222, #68).** A calibration of g and J per cohort fails the pre-set fit rule (worst moment off by 9.6–22pp in all 14 fits). The model lacks (i) a non-maths route through the gate (TVET), (ii) NEET among high achievers (retake-waiting and search frictions; its waiting margin is inactive when job chances are high), and (iii) outside options for the less schooled (late enrolment, the family farm). It also treats all work as rival, while displaced high achievers went mainly to non-rival family-farm work (219). The model is therefore used for comparative statics only, and no decomposition shares are claimed.
- **Women's cohort vs period split.** It assumes $P_{women} = P_{men}$. Breakdown framing (214 Q5): the women's cohort component is ≤ 0 whenever the women's period effect is at least 0.73–1.21 × the men's. ILO data (with the definitional-break caveat) indicate a *larger* shock for women, so the assumption is conservative.
- **The three national shocks (conflict, COVID-19, inflation) cannot be separated.** [#72: at zone level, local conflict intensity does not predict the 2016 → 2024–25 change in youth NEET (B58). Any conflict contribution therefore runs through national channels (prices, demand, budgets), which remain inseparable from COVID-19 and inflation. #73 refines: local effects exist but not as a NEET dose: reallocation from school to family work (B62), and in Tigray a NEET rise for young women and a schooling loss for children (B60, B61).]
- **Labour items are not comparable across the ESS3 and ESPS-5 waves (C16).** National before/after evidence uses education items only.
- **Exam calendar: verified (primary).** The NEAEA/EAES official channel gives:
  - the 2013 E.C. cohort sat 8–11 Nov 2021, with a second sitting on 1–4 Feb 2022 for those displaced by insecurity;
  - results 23 Feb 2022 and placement 25 Apr 2022;
  - the reformed exam's results 26 Jan 2023 and placement from 12 Feb 2023.
  ESPS-5's Apr–Jun 2022 visits fell in that cohort's placement and pre-entry window.

## References (verification status)

- **Verified in OpenAlex (20 Nov):**
  - Thurow, L. (1975). *Generating Inequality: Mechanisms of Distribution in the U.S. Economy*. Basic Books.
  - Devereux, P. J. (2000). Task assignment over the business cycle. *Journal of Labor Economics*.
  - Modestino, A., Shoag, D. & Ballance, J. (2019). Upskilling: do employers demand greater skill when workers are plentiful? *Review of Economics and Statistics* (doi 10.1162/rest_a_00835).
  - Serneels, P. (2007). The nature of unemployment among young men in urban Ethiopia. *Review of Development Economics*.
  - Honwana, A. (2012). *The Time of Youth: Work, Social Change, and Politics in Africa*.
- **Verified earlier:**
  - Favara, Freund & Pérez-Alvarez (2023), IZA DP 16417.
  - Oreopoulos, von Wachter & Heisz (2012).
- **Verified from the full texts (via CAPES/JSTOR, 20 Nov):**
  - Reder, M. W. (1955). The theory of occupational wage differentials. *American Economic Review*, 45(5), 833–852. JSTOR 1821382. Passages used: p. 834, p. 842.
  - Spence, M. (1973). Job market signaling. *Quarterly Journal of Economics*, 87(3), 355–374. doi 10.2307/1882010. Passage used: p. 358.
