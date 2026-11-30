# Paper source (LaTeX, Overleaf)

**The Limits of Schooling as Insurance: Evidence from Two Ethiopian Cohorts** -- full draft (revised after the third pre-submission review, 30 Nov 2026), target *Journal of Development Economics*.

- **Class:** Elsevier `elsarticle`, two-column layout (`final,5p,times,twocolumn,authoryear`). JDE permits double-column formatting for LaTeX submissions (Guide for Authors, checked 24 Nov 2026). For the single-column review format, swap the `\documentclass` line as shown at the top of `main.tex`. BibTeX style `elsarticle-harv` (author-year).
- **Overleaf:** New Project -> Upload Project (zip this folder). Compiler: pdfLaTeX; main document `main.tex`. The draft also compiles with XeTeX (Tectonic 0.17), which is how it was checked locally.
- **Structure:** `frontmatter/` (title, abstract of 246 words, keywords, JEL), `sections/01`-`08`, `10`, `12`, `13` (files 06 and 07 form one section, the divergence and the period shock; 08 holds schooling, the examination gate and achievement), `declarations/` (data availability, competing interests, funding, acknowledgements, generative-AI declaration), `appendix/A`-`G`.
- **Exhibits:** `tables/tab2`-`tab7`, `tabB1`-`tabB2`, `tabC2`, `tabD2` and `figures/fig1`-`fig5` are generated (fig6 and `tab_conflict_paper` belong to the separate conflict paper) by `scripts/231_paper_exhibits.py` from `results/`; do not edit them by hand. Figure files are numbered as they compile (fig4 is the conflict figure, fig5 the DHS schooling bands). Table 1 (data sources) is descriptive and lives in `sections/03_data.tex`; Tables C.1 and D.1 are inline in their appendices.
- **`references.bib`:** each entry verified (Crossref/DataCite by DOI, OpenAlex, RePEc, the DHS Program's recommended citation, or the source document). Verification details are kept in a `verification` field, which BibTeX ignores, so they do not print.
- **`highlights.tex`:** JDE requires highlights as a separate editable file (3-5 bullets, at most 85 characters each).
- **Before submission:** fill the blue `\draft{...}` placeholders (affiliation, e-mail, competing interests, funding, acknowledgements, repository link) and the bracketed affiliation fields; review the generative-AI declaration; re-run the full chain (`scripts/run_all_reproduce.py`).
- Journal requirements: `docs/SUBMISSION_PLAN_2026_11_23.md`.
