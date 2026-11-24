# Response to the review of 24 Nov 2026 ("Referee Report and Writing Review", 62/100)

Point-by-point: what was changed, where, and where the review was not followed and why. New analyses: `scripts/234_referee_checks.py`
(results/referee_checks_2026_11_24.json), analysis log #79, and `scripts/235_self_employment_earnings.py` (#80). All are post hoc relative to the original design and labelled so.

## Five headline changes

| # | Review | Response | Where |
|---|---|---|---|
| 1 | Cut to one argument; conflict section is a second paper; 128-country panel, Nigeria, welfare out | **Accepted, with one exception.** Tigray, the school-to-family-work reallocation, phases and the battlefield placebo lesson moved to `paper_conflict/`. The zone-level dose test stays (one paragraph, one equation, Fig. 5), because it answers the review's own point 7 ("what is the period shock?"): local conflict intensity does not explain the national rise in NEET. 128-country panel and Nigeria moved to Appendix F; welfare paragraph dropped | Sections 7, 10; App. E, F |
| 2 | Abstract around one claim, ~150 words, end on implication | Rewritten as an arc (fact, design, one magnitude with CI, attribution, schooling vs numeracy, exam gate, implication); opens on a fact, not on a question that presupposes a demand collapse. 183 words: kept the method clause and the implication that the review also asked for | Abstract |
| 3 | Introduction as an argument | Rewritten: fact and puzzle; premise with citations; two reasons it may fail; why Ethiopia is a hard test; design in words; one headline estimate; period/demand evidence; bounded schooling result; exam gate; two literature paragraphs built on a gap; specific roadmap | Section 1 |
| 4 | Bound "schooling did not insure"; show the 2016 gradient | **Done, and the review was right that it matters.** In 2016 NEET at 22 had no schooling gradient (+0.11 pp per grade, CI -1.16 to 1.37), so NEET levels say nothing about insurance at that age. The insurance test is now the slope of the divergence in grade at 15: +0.74 pp per grade (CI -1.18 to 2.67); across the interquartile range (grades 5-8) the data rule out protection larger than 3.6 pp, under half of the 7.9 pp divergence. Same for NEET among the not enrolled (at most 6.9 pp). For 12-month work the CI is too wide to rule out large protection, and the text says so. DHS men: "every band rose", not "did not insure" (gradient +2.1, CI -4.4 to 8.6) | Section 8, Table 5 Panel A, Table 6 |
| 5 | Make "pre-specified" verifiable or drop it | Wording changed: plans were written in dated design documents and script headers before outcomes were computed, are in the replication package, but were not registered with a third party, so timing cannot be verified independently. New Appendix Table B2 lists every pre-specified test, its family, correction and result, failures included. Registration is not possible retroactively; the pending ESS-2021 analysis can still be registered (checklist FC-9) | Section 5.5, App. B, G |

## Title, abstract, introduction, voice

- **Title.** Adopted the review's first choice: *The Limits of Schooling as Insurance: Evidence from Two Ethiopian Cohorts* (11 words). It is now backed by the bounded schooling result.
- **"Weather whatever the economy throws at it".** Removed. **Partly not followed:** the review asked for a policy document stating the cohort-level premise. I did not find one I could verify that makes that claim, and citing a source for a claim it may not make is worse than a straw man. The premise is attributed to the individual-level evidence (Hoynes, Miller and Schaller 2012; Kahn 2010; Oreopoulos et al. 2012; Schwandt and von Wachter 2019) and stated explicitly as an extrapolation the paper tests.
- **"I" vs "we".** "I" kept throughout.
- **Repetitive structure.** "Rather than" 16 -> 1; "signature" and "clearest" removed; paragraph-final aphorisms and personified methods rewritten ("the method does not manufacture divergences" -> "the estimator returns zero where it should: ..."); verdict sentences replaced by the evidence they summarised. The generative-AI declaration that the journal requires is unchanged.
- **Methods presentation.** Section 5 now follows: idea in words; one display equation for the estimand (renamed Delta); Assumption 1 (overlap) and Assumption 2 (measurement invariance), each with diagnostics; OB formula and reweighting factor (DR in App. C); APC algebra with the breakdown threshold replacing "at least 98 percent"; one primary interval (site jackknife) and one primary p-value (WCR), others in App. Table B1; the zone dose design written as an equation.
- **Framework.** Cut to half a page; each prediction has its test statistic (P1 = slope of Delta in grade at 15, not "NEET rises at every level"); simulation and failed calibration in App. G.

## Substantive points

| # | Review point | Response |
|---|---|---|
| 1 | 2016 baseline insurance | Done (above). Flat in 2016 for NEET; work falls with grade because the schooled are still studying |
| 2 | Bound the null | Done (above) |
| 3 | NEET mixes enrolment | Added work and NEET among the not enrolled to Table 5 |
| 4 | Farm wording change undercuts the sector mechanism | Moved into Section 3 (Measurement). If the new wording missed farm work, farm work would fall short of prediction; it does not (+0.3 pp, CI -5.9 to 6.4), and the whole work shortfall is non-farm (-12.3). Sector results are stated as conditional on the farm question measuring the same thing; an undercount up to about 6 pp cannot be excluded. The Round 5 share of farm work on rented land was **not** computed: the activity item records no tenure |
| 5 | Rank-based preparation holds relative, not absolute, skill | Stated in Section 3, with the explicit link to the period-cohort bounds |
| 6 | Wage test covers a minority; deflator | Acknowledged in Section 7.2 (paid employees ~30 percent; no regional deflator covers both years). Added the argument that sticky nominal wages under inflation lower real pay but would raise employment along an unchanged demand curve. **Self-employment earnings examined (script 235, analysis log #80).** The review was right to ask, and the answer is less favourable than for employees: among non-farm own-account workers the median fell (1,610 to 1,098 birr) but the mean log gap is +0.24 (CI -0.30 to 0.78; trimming bounds -0.35 to 0.70), with about 65 earners per cohort. The two rounds also ask different questions (2016: cash payment received; 2023: net earnings; the 2016 net-earnings item exists in the questionnaire but not in the released data), and the 2023 figure fails a check against annual business income (median ratio 0.47). Section 7.2 now says that for own-account work the demand reading rests on weaker evidence (falling reservation wages, enterprises moving out of commercial premises); the abstract now says employees' real pay. All cash earners: -0.13 (CI -0.27 to 0.00) |
| 7 | What exactly is the period shock? | New Section 7.3: output kept growing (real value added +42/+82/+69 percent in agriculture/manufacturing/services, 2016-2023), inflation above 20 percent a year 2020-2024, Tigray cut off from markets; channels cannot be separated; COVID alone cannot explain an Ethiopia-specific gap; local conflict intensity does not explain it (zone test) |
| 8 | Women's attribution weaker | Abstract says "for men"; Section 7.1 states the weaker women's bounds; conclusion does not claim the period attribution for women |
| 9 | Excluded Amhara phone interviews | Checked: the 126 phone respondents have no 12-month work or enrolment data, so they cannot be included. Bounds: Delta between 7.0 (none NEET) and 15.6 (all NEET). The draft's claim that the exclusion "probably understates" the divergence was unsupported and is removed |
| 10 | Many tests, few clusters | App. Table B2 |
| 11 | Two papers | See headline change 1 |
| 12 | Weak side analyses | Panel and Nigeria to App. F; welfare dropped |
| -- | Overlap (methods section) | Done: propensities 0.10-0.93, none outside [0.05, 0.95], largest weight 0.6 percent, effective sample 487 of 698, trimming changes nothing |
| -- | Shapley 7.6 vs 7.9 | Note added to Table 7: the link model is estimated link by link |
| -- | One primary inference procedure | Section 5.4 and App. Table B1 |

## Exhibits, copy-edits, references

- One question and one source per table: Table 3 (cohort vs period, YL), Table 4 (prices and sectors, YL), Table 5 (schooling and numeracy, YL), Table 6 (DHS by schooling), Table 7 (exam pipeline, YL). National LSMS numbers are in the text. Notes define NEET, sample, estimator, interval and clusters.
- Consistency: India's job loss is 2.9 percent everywhere (2.95 rounds to 2.9); the 12.3 vs 11.8 work shortfall is explained (11.8 is on the 1,195 respondents with the counterfactual module).
- Copy-edits fixed: "Appendix Appendix" (\ref already prints "Appendix"); the broken "Section efsec" reference was a carriage return introduced by an editing script, found by a scan of every source file for control characters (one instance); the \pp macro now uses xspace; run-in headings no longer end in "?."; reference capitalisation protected (Colombia, Tajikistan, UCDP, Israeli-Palestinian, West Bank, ...); Nielsen's name encoded as {\O}; URL fields removed (the "lkv011URL" artefact); Young Lives dataset authors cleaned of institution strings (including "Analisis ... Desarollo"); Duflo, Dupas and Kremer (2026) given its date and earlier NBER version.
- References added, each verified (Crossref by DOI, OpenAlex for the book): Hoynes et al. 2012; Hanushek and Woessmann 2008; Pritchett 2013; World Bank 2018 WDR; Arellano-Bover 2022 (the first DOI tried belonged to another paper and was corrected); Franklin 2018; Blattman and Dercon 2018; Carranza et al. 2022; Assaad 1997; Lucas and Mbiti 2014; Bishop 1998 (the review's Bishop 1997 AER P&P is not indexed; the 1998 JEE article makes the same argument); Bertrand et al. 2021; Filmer and Fox 2014. Alfonsi et al. 2020 was not added because no sentence needs it.
- Ghana "little sign of congestion" now points to the paper's own reading (Section 7 of the 2026 working paper: the government expanded university places).

## Not adopted

- **JDE short-paper track.** Not now. The bounds, the overlap and measurement checks and the national evidence are what make the claims credible, and they do not fit 6,000 words and five exhibits. The standard track (no word limit) is the target; a short version remains possible if JDE declines.
- **Abstract at 150-160 words.** 183 words, inside JDE's 250, to keep the design clause and the implication.

## Still open

Confirming that every recent working paper cited matches its published version; filling the author's placeholders; the full chain re-run before submission (FC-3); the review's two automated passes (/econ-research-stack:review-paper and review-paper-checks), which only the author can start.
