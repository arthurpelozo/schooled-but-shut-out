# Results

Aggregate outputs (JSON and CSV) written by `scripts/`; each file name matches the script that writes it, and each script's docstring states what was pre-specified. No file here contains individual-level data (checked 23 Nov 2026), in line with the UK Data Service and DHS licences.

`REPRODUCIBILITY_REPORT_<tag>.json` records each full re-run of the chain from raw data: the 23 Nov 2026 run after reorganisation (`2026_11_23_reorg`) found 49/49 scripts exiting cleanly and 66/66 outputs numerically identical to the snapshot taken before the run. The 30 Nov 2026 run after the third review (`2026_11_30_third`, 65 scripts) found every script exiting cleanly and 83/85 outputs identical; the two others are explained in the paper's Appendix G (one reads the rescaled age bound, one held undefined values that script 244 now records as not computable).
