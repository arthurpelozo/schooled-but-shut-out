# Results

Aggregate outputs (JSON and CSV) written by `scripts/`; each file name matches the script that writes it, and each script's docstring states what was pre-specified. No file here contains individual-level data (checked 23 Nov 2026), in line with the UK Data Service and DHS licences.

`REPRODUCIBILITY_REPORT_2026_12_03_final.json` records the last full re-run of the chain from raw data (67 scripts, 3 Dec 2026), file by file: all 69 result files were rewritten by the run and all 69 are numerically identical (tolerance 1e-9) to the snapshot taken before it. A file the run does not rewrite would be reported as NOT REWRITTEN. Earlier re-runs are recorded in `docs/ANALYSIS_LOG.md`.
