# Response to the pre-submission review of 24 Nov 2026

The review found 3 critical, 16 major and 59 minor issues (recommendation: revise before sending to referees; contribution
rated significant, borderline). This note records what was done for each, where the paper changed, and where the review
was not followed and why. New analyses are scripts 236-242 (analysis log #81-#89); all are post hoc and labelled so.

## A correction found while checking the review

Checking Table 7 (older cohort: 18.6% at university but only 13.0% reaching grade 12) exposed a coding error. The older
cohort's Round 5 education history covers only the four school years before the interview, so members who finished grade
12 before 2012/13 were not flagged; the "highest grade 12" clause also read the grade at 15. Fixed in `education_flags`
(script 190); the full chain was re-run against a new snapshot. Consequences:

| Quantity | Before | After |
|---|---|---|
| Reached end of grade 12, OC -> YC | 13.0 -> 31.8% | 20.3 -> 31.8% |
| Opening fact | "more than doubled" | "rose by more than half" |
| Divergence in reaching grade 12 | +17.3 | +7.8 [2.2, 13.4] |
| Tertiary given grade 12 | -36.3 | -28.5 [-40.6, -16.4] |
| Waiting group, OC | 1.0% | 2.1% (YC 12.6%) |
| Shapley, NEET among not enrolled | 5.1 of 7.6 | 5.8 of 7.7 (999 draws) |
| Headline divergence | 7.9 [3.4, 12.4] | unchanged |

The adjacent-grade test's progression check (reaching grade 12) now shows the same +22 points in the placebo grades 7 vs 8
as in the main cut 6 vs 7, so Section 9 no longer presents it as evidence of a discontinuity at the reform.

## Critical

| # | Review | Response |
|---|---|---|
| 1 | Demand or crowding? | **Done (236).** Sites: the NEET divergence rises (ns) with job loss reported by the other cohort (+3.0 per site SD, RI p 0.15) and not with the site's grade-12 expansion (-2.7), grade at 15 (+2.4, RI 0.24) or farm exit (+0.6). DHS zones (34 units; deviation from the pre-stated 13-unit version recorded): men's NEET +1.8 per SD of the schooling rise (WCR p 0.21). 2023 entrant-incumbent pay gap: Ethiopia -0.41, India -0.21, Peru -0.47. New subsection 7.3 "Demand or crowding?": the data favour a general fall in demand but cannot exclude a crowding effect of a few points. |
| 2 | Schooling protection outside the exam gate | **Done (237).** Never reached grade 12: NEET slope +2.09 [0.30, 3.87]; waiting group excluded +0.99 [-0.88, 2.86]; low predicted P(grade 12), no outcome conditioning: +2.55 [1.19, 3.91]. Work: slopes -0.27 to +1.38, protection up to 7-13 pp not excluded. DHS work gradient at 25-29 narrowed (men -2.5, women -5.8, ns). New paragraph in Section 8; the title is kept because the NEET result is stronger outside the gate, and the text now says that work cannot exclude moderate protection. |
| 3 | Men's age profile before the shocks; attrition | **Done (238).** DHS synthetic cohort 2011 -> 2016: +0.1 [-1.8, 1.9] over 7 years; cross-sections -0.4, -0.9: all below the 1.8 breakdown. Attrition: 129 of 427 men lost between 22 and 29 (30 phone, 20 abroad, 9 died, 70 other); the cohort component stays negative unless they had NEET at 29 below 6.1% (observed 10.7%). National period effect for men 1.2 [-1.6, 4.0] against the YL bound 8.6-14.2: the magnitude is local (Tigray sites 11.3, others 8.5). Age-period interaction runs the conservative way (national change 21-23 +3.4 vs 28-30 +2.0). New rows in Table 3. |

## Major

| Review | Response |
|---|---|
| Single most valuable change: make credential dilution the single argument (contribution assessment) | **Tested, not adopted.** The dilution test (239 L) points the expected way (pay: grade -0.16, maths +0.13 per SD; NEET: +1.5 vs -2.6) but neither difference is significant (p 0.12, 0.23). Restructuring the paper around an insignificant test would overclaim; the test is reported in Section 8 as consistent but imprecise. |
| Harsher exam created the waiting group | Reworded everywhere (abstract, intro, Sections 9, 12, 13, highlights): removing the grade-10 filter while places did not keep pace; the harsher exam's role is not identified. Both exam-reform tests (C3 ITT, W10) are now reported with estimates; the NEET class gradient is flagged as confounded with time since the exam. |
| Pay test pairs employee prices with total quantities; reservation wages composition; deflator | Abstract and Section 7 reworded; preparation-adjusted gap -0.32 [-0.50, -0.15]; break-even inflation 17.4% a year vs CPI 21.4%; reservation wages "did not rise" (not working last week 1,150 -> 1,030; -13 log points reweighted), the NEET comparison (27 vs 64) kept as secondary; the site-level pay test that does not support the demand reading is reported. GDP deflator not obtained (World Bank API timed out). |
| Conflict null overstated | Rewritten: YL war-exposed sites diverge 15.7 vs 5.9 elsewhere (241); national zone test "no detectable relation", men alone -0.04 (SE 0.43), local effects up to ~3.6 not excluded, thinner coverage of exposed zones noted, continuous-DiD caveat (Callaway et al. 2024). |
| Numeracy "protected", "specific to numeracy" | "Associated"; falsification paragraph (within sites -6.4; never reached grade 12 -12.6; waiting group excluded -10.6; India -1.2; Peru not computable); maths vs vocabulary difference not significant, so "specific to numeracy" withdrawn; grade contrasts with CIs in Table 5; older-cohort check (242) reported as weak. |
| Conclusion drops qualifiers | Conclusion rewritten: "for men", own-account ambiguity, local magnitude, work protection not excluded, numeracy vs achievement. |
| "Small" protection overstates the bounds | Replaced by what the intervals rule out (NEET) and what they allow (work), in abstract, intro, Section 8 and conclusion; LIC/LMIC panel result described as imprecise. |
| Work-item crosswalk | Done (240 M1-M2): non-household and own-account items worded alike; any non-farm item -10.5 [-18.0, -3.0] of the -12.3; reworded farm item -5.4 (ns). Section 3 extended, including what a farm undercount would do to NEET. |
| Wage test robustness | Done (240 W1-W3), see above. |
| Women | National age profile reported (synthetic +15.1 [6.5, 23.7]; cross-sections +2.3, +6.9; breakdown 22.5) with attrition bounds; the women's attribution stays weaker and is not claimed with the men's confidence. |
| Table 7 University vs grade 12 | Explained by the coding error above; band definitions added (TVET admitted grade-10 completers in the older cohort's time). |
| What Delta holds fixed | Intro and Section 5 corrected; overlap illustrated with grade at 15 (6.1 vs 5.5). |
| P1 falsification test | Section 4: P1 is tested by the sign of the divergence in each band; the slope measures protection through rank net of dilution. |
| P3 not derived from the model | Section 4: P3 is stated as a market argument outside the queue model; numbering kept. |
| Missing SEs/CIs | Table 3 (job-loss shares and differences), Table 6 (2011-16), Table 7 Panel B, Table C1; Figure 3(b) intervals. |
| Exam-reform estimate 0.0 vs raw p 0.025 | Two different pre-specified tests; both now reported with estimates in Section 9 and Table B2 (C3 ITT -10.6; W10 family added). |

## Minor (selection)

Fixed: NEET replication order; younger cohort at 15 in Round 5 (2016); "five largest regions"; women's bounds "wider"
(they include zero; the 22.5 row now sits beside the national age profile); 37.0 vs 29.2 (seven-day vs 12-month NEET);
23.8 Holm p (W10 family, now in B2); Section 10 Holm p (<0.001, 0.005); 30 vs 32% (31.8 reached, 23.2 completed); eight
categories (residual code); DHS fieldwork months (Aug 2024-Mar 2025) and the July-September exclusion (2.4 [0.3, 4.5]);
Appendix F men 6.2 vs 7.0 (pooled vs sex-specific model); Appendix F sign convention; trimming bounds explained; t(G-1)
and Shapley bootstrap unit; Table 2 p-value definition; Table B1 notes; B2 abbreviations; captions of Figures 2-5;
minus signs, ranges and thousands separators in all generated tables; bibliography (Franklin year, page ranges,
McKenzie asterisk, Molina and Duc names, registry misspellings "Tuc" and "Woldenhanna", three data studies now cited,
duplicate Callaway entry); "inactivity" -> NEET; "graduates" -> those who reached grade 12; dangling modifiers; "spared";
CI wording; duplicate "National evidence" heading; review-process wording in Appendices C and G and the Table 5 note;
unannualised comparisons (population growth, acceleration); equation numbers now referenced; post-hoc labels on the
sector split, overlap and phone bounds; priority assertions softened; Peru caveats in Section 6; phone surveys for the
younger cohort (flat 38-40% across calls, cannot date the divergence).

Literature added after Crossref verification: Genda, Kondo and Ohta (2010), von Wachter (2020), Altonji, Kahn and Speer
(2016), Pop-Eleches and Urquiola (2013), Juerges, Schneider and Buechel (2005), Donovan, Lu and Schoellman (2023),
Bandiera et al. (2022), Abebe, Caria and Ortiz-Ospina (2021), de Mel, McKenzie and Woodruff (2008), Callaway,
Goodman-Bacon and Sant'Anna (2024); Endale et al. (2026), Blattman and Miguel (2010), Verwimp et al. (2019) and Raleigh
et al. (2010), already in the bibliography, are now cited. Kahn (2010) and Oreopoulos et al. (2012) are described
accurately (college graduates; heterogeneity by predicted earnings).

## Where the review was not followed

- **"At most 3.6" and "6.9" from rounded bounds.** Not changed: from the unrounded bounds the products are 3.55 and 6.85,
  which round to 3.6 and 6.9.
- **Reframe the title around years versus learning.** Not adopted: the NEET result is stronger outside the gate, and the
  numeracy contrast is not shown to be specific to mathematics, so "learning versus years" would claim more than the data.
- **Mains (2012), Mangal, Krishna et al.** Not added: no sentence in the paper needs them, and each would need its own
  verification.
- **Women's age profile from time use and family trajectories.** The national age profile is reported; time-use evidence
  (script 221) is unchanged in Appendix F.

## Still open

The author's placeholders (affiliation, e-mail, funding, competing interests, acknowledgements, repository link); the
2.2pt overfull box on the title page, which comes from the placeholder footnote; ESS microdata (FC-1); DHS publication
copy (FC-4).

## Second review (27 Nov 2026)

A second reading recommended submission after a short list of fixes. Each was done, and the points it said referees would
still raise were tested where data allow (script 243, analysis log #90).

| Review | Response |
|---|---|
| "The war roughly tripled the divergence" is causal; conclusion says conflict "accounts for" the war sites | Now "about 2.7 times as large"; the contrast's Holm failure stated next to it; conclusion reworded. |
| How do the Amhara phone sites enter the six-site figure? | Stated: Tigray's four sites carry 263 in-person members and a divergence of 17.1 [11.6, 22.5]; in the two Amhara sites 120 of 161 were phone-interviewed and excluded, leaving 41. |
| "Created a group" (abstract, conclusion), "created a stock" (Discussion) | Removed everywhere, including the highlights: the share waiting grew from 2 to 13 percent; the data do not separate the reform from the growth in candidates. |
| Intro says men's NEET "rose in every schooling band" | The intro no longer makes the claim; Section 8 states that the rise is significant in the lowest and highest bands. |
| Abstract 236 words | 188 words. The reviewer's 180-word draft was used as a base, with one hedge restored (attrition) and "numeracy" replaced by "mathematics achievement", since the vocabulary test does not single out numeracy. |
| Introduction 1,900 words, about fifteen numbers in one paragraph | About 1,480 words; one number per claim; the war-site and poverty results added. |
| "Local" is an assumption | Tested. Among the poorest two-fifths of households nationally the men's period effect is 6.3 [1.1, 11.5], overlapping the Young Lives range; it is no larger in rural areas (0.2) or the five Young Lives regions (0.9). The text now says poverty fits the gap and that the check is post hoc. |
| Round 7 measurement shift | On the separate last-week items the NEET divergence is 6.4 [2.5, 10.3]. A shift common to every Round 7 item is not testable within Ethiopia; the India and Peru comparisons use the same Round 7 instrument. Stated in Section 6. |
| Last-week employment flat (62 -> 64) while 12-month NEET rose | Reconciled in Section 7: men's last-week employment rose (71 -> 81) and 12-month work was flat while enrolment fell 38 -> 4, so school leavers became NEET; women's employment fell on both measures. The pooled last-week rate averages the two. |
| War accounts for part of the headline | Added to the introduction: 17 points in Tigray, 5.9 elsewhere. |
| Schooling result is a bounded null | Kept as stated: the NEET bound is the tight one; work leaves room for some protection (introduction, Section 8, conclusion). |
| Lower trimming bound equals the raw rate | A coincidence: across 50 random draws of the trimmed observations it ranges from 6.7 to 7.2. Stated in Section 6. |

Going further than the review asked: the conclusion's comparison of a national cross-section with the Young Lives 22-29
change was replaced by a like-for-like statement; the farm-work paragraph now distinguishes the main-activity view from
the item view, which had read as contradictory; and long sentences and semicolons were cut throughout the main text
(analysis log #90).

## Third review (30 Nov 2026)

The third reading (3 critical, 11 major and 60 minor findings after verification) recommended revising before sending to
referees, and rated the contribution significant. Every finding was acted on. The new analyses are in scripts 244-246
(analysis log #91-#93); the text changes are logged as #94. All new analyses are post hoc, with their readings written into
the script headers before the estimates were computed.

### Critical

| Finding | Response |
|---|---|
| The men's period bounds treat D_OC and Delta as known; the age bound comes from a different transition | Confidence sets added (Imbens-Manski, joint site jackknife, correlation 0.59). The period effect is positive at 95 percent (4.4 to 18.2) and accounts for at least about 60 percent of the men's divergence; the cohort component's set (-10.5 to 2.0) cannot be signed, and the paper now says so in the abstract, introduction and conclusion. The upper age bound is now scaled to seven years (0.47; the national profile was already scaled), which moves the bounds to [8.4, 14.2] and [-7.2, -1.3]. Age profiles for schooled men are flat or falling (9+ years -2.3; weighted to the older cohort's schooling -0.6), and within the older cohort the 22-29 rise appears among men already out of school at 22 (+6.0, against -7.4 in India), so the move out of school does not explain it. |
| The insurance claim rests on the NEET margin, which the paper itself calls a poor measure | Claims are now margin-specific. NEET: protection above about half the gap ruled out. Work among the not enrolled: slope -0.30, protection above 6.9 points (60 percent of the shortfall) ruled out. Overall work: the protective point estimate (+1.66) comes from those still enrolled (+3.9); the more schooled were less often enrolled than predicted (-3.8). Incumbents: job loss 22-29 did not fall with grade more in Ethiopia than in India (-1.1, n.s., wide). Title kept; abstract and introduction state each margin. |
| No results outside the war-exposed sites | New Appendix Table C.2 re-estimates everything on the 14 sites away from the war and the 16 outside Tigray. The divergence (5.9), the period set, job loss, pay and the waiting group hold. Three results weaken and the paper says so where each is discussed: the achievement contrast (-6.4, n.s.), the NEET-among-not-enrolled link, and the NEET slope, which falls to zero while the work slope becomes protective (+3.1, 0.03 to 6.25). |

### Major

| Finding | Response |
|---|---|
| Restructure around the insurance claim | Introduction opens with the question; old Sections 6-7 merged into one section that establishes the divergence and the period shock; old Sections 8-9 merged into one section on schooling, the gate and the waiting group, and achievement; the "second contribution" paragraph removed; the discussion closes on years against achievement and the cross-country informality test (script 246). |
| Schooling-insurance wording overstates a reduced form | "The more schooled were hit no less"; slopes described with their intervals; sector exposure of the more schooled (51 to 88 percent non-farm) brought into the main text as the offsetting channel. |
| Pay is not independent evidence for the period | Pay now presented as evidence on demand against queueing, conditional on the period. Added the older cohort's own pay growth 22-29 (Ethiopia 0.25, India 0.74, Peru 0.53) and producer-price deflators (non-farm value added: -0.13, n.s.; GDP deflator -0.22). Abstract and conclusion state the producer-price caveat; the conclusion now says crowding of a few points cannot be excluded. |
| Exam-gate causation stated as fact | Removed ("shaped who waited", "examination design affects the labour market", "places did not expand"); now "post-secondary entry did not keep pace", and the exam-design point is labelled a hypothesis. |
| Job-loss contrast rests on 26 men and a reworded item | Holds on the last-week items (15.7), in urban sites (17.3) and on non-farm work alone (19.2 against 7.5 in India and 3.2 in Peru). The Round 7 farm wording is identical in Ethiopia and India. No Ethiopian 22-29 job-loss benchmark exists in the data available, which the text states. |
| Deflator and period isolation for pay | See above; reservation-wage intervals added (mean log gap -0.08, -0.28 to 0.13). |
| 7-12 times gap with national data rests on one split | DHS reweighted to the older cohort's region, urban and schooling composition: 0.5, so composition alone does not explain it; within the poorest two-fifths: 8.4 (-0.3 to 17.2). Still post hoc; the text says the sites' wealth position cannot be measured directly. |
| Achievement or broader capability | Agency and pride at 15 (same items in both cohorts) leave the contrast unchanged (-6.35 within sites) and show no contrast of their own. Round 7 business outcomes were not analysed. Incumbents' job loss falls with maths rank (-20.9; against Peru significant, against India not). |
| A more powerful crowding test | A zone shift-share design was built; its first stage fails (-0.2, p 0.93), so it cannot test crowding. Reported in Appendix F. |
| Waiting-group size misstated | Corrected everywhere: 12.6 percent reached grade 12 without a post-secondary place; its NEET members are 3.7 points, a quarter of NEET. |
| Post-hoc labels missing | Section 7 states that the schooling slopes are post hoc and names the pre-specified tests; own-account earnings (Appendix C) and the July-September exclusion (Section 8) are labelled. |
| War-site numbers do not fit together | Explained and replaced: in the headline model the six sites average 14.6 and the other 14 average 5.7, which average to 7.9; the 7.4 contrast weights sites equally (pre-specified); the earlier 15.7/5.9 came from refitted models. |

### Minor (60) and notes on the reviewers' own claims

All wrong numbers were corrected (men's interval now jackknife; phone respondents 126, 120 in Amhara, 115 with preparation data in the bound; trimming share explained; maths and vocabulary contrasts on the common sample; Table 4 sample and the residual category; Table 5 Holm row; Table 7 university route; Appendix A 22.7 vs 25.2; exact grade 6; randomisation p as 1/(R+1)). Tables 1 and D.1 have notes; Tables 5-7 and Figure 3(a) report N and intervals; Table D.2 gives the 2011 levels and DHS cell sizes; the pre-war conflict placebo (+0.35, p 0.72) and the dose regression without schooling-band controls (+0.04) are reported; Peru's national figures are given with their source. Notation: predictions renamed H1-H4, site index renamed, H1 and H2 restated, the simulation's fixed weights disclosed, the doubly robust estimator displayed. Style: numerals, units, hyphenation, signs on intervals and dangling participles fixed; "numeracy" labels replaced by "mathematics achievement". Literature: 21 references added after verification (Crossref, OpenAlex, RePEc), including the Young Lives report of the NEET rise, Endale et al. differentiated in the introduction, Oaxaca and Blinder for the estimator, and Imbens and Manski for the confidence sets.

Not done: the zone-level food-price channel test (no zone-level price series is on disk; kept as future work in the conclusion); Mangal's work on government-job exam preparation (not cited because its details could not be verified); renaming the figure files to match their compiled numbers (done after the reproduction run, see the analysis log). Where a reviewer's claim was itself incomplete it is noted in the relevant row above (the conclusion already noted own-account withdrawal; the 19-22 benchmark existed; Section 7 already reported the older cohort's Ethiopian pay growth).

## Items left open after the third review (3 Dec 2026)

- **Zone-level food-price channel: done (script 247, App E).** WFP market prices for Ethiopia (HDX, CC BY-IGO) were found and placed in the OCHA zones by market coordinates. Only 16-40 exposure units have prices in both periods. Youth NEET did not rise more where maize prices rose most (-2.7 pp per SD, wild bootstrap p 0.27) or where real casual wages fell most (p 0.57). The 2020-based price measure fails its placebo and is not used. One sentence in Section 7 and a paragraph in App E. The conclusion's future-work line now points to a labour-force survey linked to WFP's wider post-2020 market panel.
- **Mangal: done.** Both papers were verified through Crossref and the author's CV: Mangal (2024), JDE 171, 103331 (long-run costs of competitive government-job exams; Tamil Nadu hiring freeze) and Mangal (2024), WBER 38(3), 443-465 (value of government jobs, Pune exam candidates). They are cited in the introduction, in Section 7 on the public-sector queue, in the discussion on the exam gate and in the conclusion. Their data cannot be used here: the setting is Indian state civil-service exams, and Young Lives India has no exam-candidate data.
- **Round 7 business module: done (script 247, App F, Section 8).** Business income does not rise with mathematics or grade at 15, in either cohort. The channel paragraph now reports this result instead of the untested customers-reward-ability hypothesis: achievement went with having work, not with what it paid.
- **Tone.** Each limitation is now stated once, with its numbers, where the analysis is reported, and the discussion's Limitations paragraph is short. Repeated trailing caveats were removed from the abstract, introduction and conclusion. The full list of post-hoc analyses is in Appendix G.
