# The Limits of Schooling as Insurance: Evidence from Two Ethiopian Cohorts

Research repository for the paper (target: *Journal of Development Economics*; fallback: *World Development*).

**Questions.** (1) Did schooling protect young people when labour demand collapsed? (2) Do the returns to an education expansion depend on labour demand and on system design (exam gates)?

## Structure

| Folder | Contents |
|---|---|
| `scripts/` | The analysis chain (54 scripts, 170–234; 231 builds the paper's tables and figures from results/) and `run_all_reproduce.py` (re-runs the chain from raw data and compares every output) |
| `data_raw/open_source/` | Provenance (`SOURCE.md`) for each open source; ILOSTAT and WDI extracts are included |
| `data_raw/restricted/` | Licensed microdata, **not in the repository** (see below) |
| `results/` | Aggregate outputs (JSON/CSV) written by the scripts; no microdata |
| `docs/` | Research design and deviation log, findings registry, analysis log, audits, methodological revision, submission plan |
| `paper_conflict/` | Material for a separate paper on conflict and youth activity (moved out of the main paper after review) |
| `paper/` | Full draft in LaTeX (Elsevier `elsarticle`, two-column, author-year) for Overleaf, with generated exhibits and the verified bibliography |

Historical documents refer to results at `output/research_discovery/young_lives/`; that folder is now split into `results/` (outputs) and `docs/` (documents).

## Data access

Restricted data must be obtained under each provider's licence and placed under `data_raw/restricted/`:
- **Young Lives** (UK Data Service): SN 6852, 6853, 7483, 7931, 8357, 8358, 9007, 9070, 9251, 9538, 9543.
- **DHS** (The DHS Program, registration): Ethiopia 2011, 2016, 2024–25 (with GPS); Nigeria 2018, 2023–24, 2025.
- **World Bank LSMS-ISA**: Ethiopia ESS 2015/16 (ESS3), ESPS-5 2021/22; Nigeria GHS-Panel.

Open sources (ACLED, OCHA boundaries, ESS/DHS reports, literature) are documented in each `SOURCE.md` with URL, retrieval date and file hash.

## Reproduce

Python 3.14 (numpy 2.3.5, pandas 2.3.3, scipy 1.16.3, statsmodels 0.14.6, pyreadstat 1.3.3, shapely 2.2.0, pyshp 3.1.9, openpyxl 3.1.5, scikit-learn 1.8.0) and R 4.5.1 (jsonlite 2.0.0, regsensitivity 0.3.0).

```
cd scripts
python run_all_reproduce.py snapshot   # copy current results
python run_all_reproduce.py run        # re-run the chain from raw data
python run_all_reproduce.py compare    # numeric comparison report
```

## Licence

Code: MIT (see `LICENSE`). Paper text and documents: all rights reserved until publication.
