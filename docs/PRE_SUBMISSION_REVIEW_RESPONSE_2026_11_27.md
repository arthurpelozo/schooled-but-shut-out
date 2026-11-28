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
