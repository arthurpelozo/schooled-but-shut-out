# Paper source (LaTeX, Overleaf)

- Class: Elsevier `elsarticle` (v3.4c on Overleaf; the official Elsevier Article template), options `preprint,review,12pt,authoryear`; BibTeX style `elsarticle-harv` (name-year), as JDE uses author-year citations.
- Overleaf: New Project -> Upload Project (zip this folder), or Import from GitHub (paid plans). Compiler: pdfLaTeX; main document `main.tex`.
- `references.bib`: 62 entries, each verified against a registry record (Crossref/DataCite), OpenAlex, the DHS API or the source document (see each entry's `note`). Four DHS report author lines are marked TO-VERIFY.
- `highlights.tex`: JDE requires highlights as a separate editable file (3-5 bullets, at most 85 characters each).
- `numbers.tex`: headline numbers as macros; to be generated from `results/` by code.
- Blue `\draft{...}` notes mark text still to write; remove the macro's colour before submission.
- Journal requirements: `docs/SUBMISSION_PLAN_2026_11_23.md`.
