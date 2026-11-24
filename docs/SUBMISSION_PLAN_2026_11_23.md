# Submission plan: target journal and requirements (23 Nov 2026)

## Decision

**Primary target: *Journal of Development Economics* (JDE, Elsevier). Fallback: *World Development* (Elsevier).**

**Why JDE:**
- It is the leading field journal for this question. It values quantitative identification, pre-specification and careful inference, and it routinely publishes papers built on Young Lives and DHS data.
- Regular papers have no word limit, so the paper can carry its robustness and measurement-trap material.
- Review is single-anonymized.
- The guide states roughly 1,300 submissions a year, about 6–8% published and only 1 in 4 sent to review. So the desk screen is the main hurdle.

**Desk risk to manage.** The aims and scope say JDE does not publish "in-depth studies of a specific country… whose findings are unlikely to be of great interest" to general readers. The paper must therefore lead with the general question (does schooling insure young people against a collapse in labour demand, and what do exam gates do to that insurance?). Ethiopia is the test case. The general reach comes from:
- the India/Peru contrast;
- the 128-country panel;
- the national DHS validation;
- the methodological point on conflict-exposure designs (pre-trends).

**Why not a general-interest or AEJ journal first.** The core estimand is a predictive divergence. Its causal reading rests on stated bounds (A3d) and on 20 site clusters, and the mechanisms are partly post-hoc. That fits a top field journal better than AER/QJE or AEJ: Applied, where the identification bar for causal claims is higher.

**Why World Development as fallback.** The format and statements are almost the same (same publisher), it has a broader policy readership, and it allows an article transfer. It does require cutting the paper to 10,000 words or fewer.

## JDE requirements (read 23 Nov 2026 from the Guide for Authors, ScienceDirect)

| Item | Requirement | Status / action |
|---|---|---|
| Review | Single anonymized | Title page with authors allowed |
| Fee | USD 50 (students USD 25). Full waiver if the corresponding author is based in a low- or middle-income economy (AEA country designation); request the code via the journal's chat before submitting | Check eligibility |
| Abstract | ≤ 250 words, stand-alone, with main findings and significance | To draft |
| Keywords | 1–7 | To draft |
| JEL | Up to 6 codes | Proposed: I25, J13, J24, J64, O15, D74 |
| Highlights | Required: 3–5 bullets, ≤ 85 characters each including spaces, separate editable file named with 'highlights' | To draft |
| Graphical abstract | Encouraged (TIFF/EPS/PDF/Office) | Optional |
| Source files | .tex or .docx (PDF not accepted as source); Elsevier LaTeX template encouraged | Use elsarticle |
| Competing interests | Declaration (Word file) at upload; 'I have nothing to declare' option | To prepare |
| Funding | Standard funding statement, or the no-specific-grant sentence | To prepare |
| **Generative-AI declaration** | **Required when AI tools were used in preparing the manuscript.** A section before the references: 'Declaration of generative AI and AI-assisted technologies in the manuscript preparation process'. Authors stay accountable for verifying all output, including references | Required here, because AI tools were used in analysis and drafting. All references in the .bib are registry-verified (see the bib header) |
| Research data | Elsevier Option C: deposit data in a repository and link it, or state why sharing is not possible (the statement is published). The guide also references JDE's Mandatory Replication Policy | YL (UK Data Service) and DHS microdata cannot be redistributed. Deposit code, derived aggregates and access instructions; state the licensing |
| References | Any consistent style, author–year in text; include DOIs; 'every reference must correspond to a real, existing source' | `paper/references.bib` (62 entries, each verified) |
| Preprints | Allowed (SSRN posting service offered) | Optional |
| Registered Reports | Pre-results track available | Not for this paper. Consider registering the pending ESS-2021 microdata analysis (OSF or AEA registry) before the data arrive |
| Short papers | ≤ 6,000 words, ≤ 5 exhibits | Not suitable (paper too large) |

## World Development requirements (fallback; read 23 Nov 2026)

- **Length:** regular papers 4,500 to about 10,000 words, excluding abstract, title page, references, endnotes, figures and tables.
- **Review:** double anonymized. Submit the title page and an anonymized manuscript as separate files, with no acknowledgements in the manuscript.
- **Abstract and keywords:** abstract ≤ 250 words; 3–6 keywords.
- **Replication:** data, code and computational details at revision, published with the article. **If data are proprietary or cannot be shared, notify the editors at submission; exceptions are not considered later.** This applies to us (YL and DHS licences).

## Before submission (from the checklist)

1. Re-run the full chain from raw data (#74 run).
2. Restate A25, A13, B58 and B59 per the revision.
3. Send the PDF to DHS (FC-4, a licence term).
4. Write the data-availability statement covering UKDS SN 6852–9543 and the DHS licences.
5. Write the AI-use declaration.
6. Run the anonymization check if transferring to World Development.
