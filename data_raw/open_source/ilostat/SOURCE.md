# ILOSTAT youth NEET (15-24), EIP_NEET_SEX_RT_A

Source: https://rplumber.ilo.org/data/indicator/?id=EIP_NEET_SEX_RT_A&ref_area=ETH+IND+PER&format=.csv
Retrieved 2026-11-20. SHA-256 (first 16): 7a8f9b850d08fc53. Open data; national LFS-based; Ethiopia only 2013 and 2021 (2021 LMS excludes Tigray).

# EMP_DWAP_SEX_AGE_RT_A (employment-to-population ratio by sex and age), ETH
Source: https://rplumber.ilo.org/data/indicator/?id=EMP_DWAP_SEX_AGE_RT_A&ref_area=ETH&format=.csv (retrieved 2026-11-20).
Years: 1994 (AA:1125), 1999, 2005, 2013, 2021 (BA:1126).
**Comparability caveat:** the 2021 Labour Force and Migration Survey may apply the 19th ICLS work definition (own-use production excluded from employment). If so, 2013 vs 2021 changes are partly definitional. Young Lives' work items include household-farm work in both rounds and are unaffected. To verify from the LMS 2021 methodology report (open item). **[Resolved #58: the LMS 2021 uses the 13th ICLS; no definition break. Season differs (June vs Jan–Feb).]**
Failed: UNE_TUNE_SEX_AGE_RT_A, UNE_TUNE_SEX_EDU_RT_A, EIP_WDIS_SEX_AGE_RT_A (HTTP 400).

# Added 2026-11-20 (rplumber.ilo.org, ref_area=ETH, format=.csv)
- UNE_DEAP_SEX_AGE_RT_A: unemployment rate by sex and age (1984, 1994, 1999, 2005, 2013, 2021). 20-24: 5.0 -> 8.7; 25-29: 3.1 -> 6.0 (2013 -> 2021).
- UNE_DEAP_SEX_EDU_RT_A: unemployment rate by sex and education. Advanced: 5.5 -> 10.6; intermediate: 7.9 -> 7.7; basic: 3.2 -> 4.5.
- EIP_NEET_SEX_AGE_RT_A: NEET by youth age bands (2013, 2021). 20-24: 13.9 -> 23.6 (men 6.8 -> 11.4; women 20.3 -> 33.8).
Same comparability caveat (2021 definition) applies.

# Added 2026-11-20 (rplumber.ilo.org, ref_area=ETH, format=.csv; copied from the fetch tool's saved responses)
- EMP_TEMP_SEX_ECO_NB_A_ETH.csv: employment by sex and economic activity (thousands; 1999, 2005 ISIC3; 2013, 2021 ISIC4 + aggregates). SHA-256 (first 16): 0745248f41a35473.
- EMP_TEMP_SEX_STE_NB_A_ETH.csv: employment by status in employment. SHA-256 (first 16): 33971f1bab274af1.
- POP_XWAP_SEX_AGE_NB_A_ETH.csv: working-age population by sex and age. SHA-256 (first 16): 8a930b32c3ca1e84.
2013 -> 2021 (thousands): agriculture 25,216 -> 23,511; manufacturing 1,817 -> 1,175; construction 811 -> 738; market services 3,465 -> 4,092; public and other services 3,833 -> 7,105. Employees 4,071 -> 5,281; contributing family workers 14,147 -> 11,355. Same ICLS-19 caveat as above (agriculture and family work most affected). **[#58: the ICLS-19 caveat is resolved (no break); the season caveat applies.]** Not used in the main analysis (D22).

# UNE_DEAP_SEX_AGE_EDU_RT_A, all countries, youth 15-24, both sexes, 2000+ (added 2026-11-20)
File: UNE_DEAP_SEX_AGE_EDU_RT_A_Y15-24_all_2000plus.csv (SHA-256 first 16: eb0a51034d00a6f4; 27,302 lines; 198 countries).
Source: https://rplumber.ilo.org/data/indicator/?id=UNE_DEAP_SEX_AGE_EDU_RT_A&sex=SEX_T&classif1=AGE_YTHADULT_Y15-24&timefrom=2000&format=.csv (retrieved 2026-11-20). Used by script 204 (ED-3).

# Added 2026-11-20 (exposure re-test, script 208)
- EMP_TEMP_SEX_ECO_EDU_NB_A_broadsector_all_2000plus.csv: employment (thousands, all ages 15+) by broad sector (AGR/IND/SER/TOTAL) x aggregate education, both sexes, all countries, 2000+. SHA-256 (first 16): 541e52a79bee9b54. URL: https://rplumber.ilo.org/data/indicator/?id=EMP_TEMP_SEX_ECO_EDU_NB_A&sex=SEX_T&classif1=ECO_SECTOR_AGR+ECO_SECTOR_IND+ECO_SECTOR_SER+ECO_SECTOR_TOTAL&classif2=EDU_AGGREGATE_LTB+EDU_AGGREGATE_BAS+EDU_AGGREGATE_INT+EDU_AGGREGATE_ADV+EDU_AGGREGATE_TOTAL&timefrom=2000&format=.csv (the full table exceeded the 10 MB fetch limit). Not youth-specific (no age breakdown in this table).
- ilostat_indicator_toc.csv: ILOSTAT indicator catalogue (rplumber metadata/toc). SHA-256 (first 16): e8cc3de496657809.

# Added 2026-11-20 (Nigeria benchmark, script 209)
- EIP_NEET_SEX_AGE_RT_A_NGA.csv (SHA-256 first 16: 175bb853088f637d), EMP_DWAP_SEX_AGE_RT_A_NGA.csv (SHA-256 first 16: 0c45beb827a71d1b). rplumber, ref_area=NGA. Note: NBS changed LFS methodology in 2022 (new series BA:8313).

# Added 2026-11-20 (interim national check, script 216)
- EMP_DWAP_SEX_AGE_EDU_RT_A_ETH.csv: rplumber.ilo.org ?id=EMP_DWAP_SEX_AGE_EDU_RT_A&ref_area=ETH&format=.csv; SHA-256 (first 16) b91823b529ec0c97  [corrected 2026-11-20: the files were saved under each other's names; swapped back after an indicator-column check]
- EAP_DWAP_SEX_AGE_EDU_RT_A_ETH.csv: rplumber.ilo.org ?id=EAP_DWAP_SEX_AGE_EDU_RT_A&ref_area=ETH&format=.csv; SHA-256 (first 16) d3b2c227552e5b4e  [corrected 2026-11-20: the files were saved under each other's names; swapped back after an indicator-column check]
- POP_XWAP_SEX_AGE_EDU_NB_A_ETH.csv: rplumber.ilo.org ?id=POP_XWAP_SEX_AGE_EDU_NB_A&ref_area=ETH&format=.csv; SHA-256 (first 16) e1d960b070353e12

# Comparability evidence (#56, script 216, PH3)
- Both years: note_source R1:3513 = 'Repository: ILO-STATISTICS - Micro data processing' (decoded from rplumber metadata/dic, var=note_source, 20 Nov 2026).
- National/ILO unemployment ratio 2.00 (2013) vs 2.03 (2021); men 1.64 / 1.70; women 2.21 / 2.22. **[Corrected, #57: this ratio cannot detect a break that both series share.]**
- ~~Definition break confirmed (#57)~~ **RETRACTED (#58):** the full 2021 statistical report (methodology pp. 40–41; questionnaire col. 301; 41% of the employed are subsistence farmers) uses the 13th-ICLS concept, like 2013. ILOSTAT 2021 EPR equals the report in all 12 age × sex cells. The 'comparability caveat' above (possible ICLS-19 use) is resolved: there is no break. **Remaining confound: season** (June 2013 vs Jan–Feb 2021; ESS §1.5).
- Season differs: NLFS June 2013 vs LFMS Jan–Feb 2021 (ENA, 17 Aug 2021).

# EMP_TEMP_SEX_STE_NB_A (employment by status in employment, thousands), all countries, both sexes (added 2026-11-30)
File: EMP_TEMP_SEX_STE_NB_A_all.csv (SHA-256 first 16: 7efba420e9211509). Source: https://rplumber.ilo.org/data/indicator/?id=EMP_TEMP_SEX_STE_NB_A&sex=SEX_T&format=.csv
Retrieved 2026-11-30; 299 reference areas, 1948-2025. Own-account share = STE_ICSE93_3 / STE_ICSE93_TOTAL. The percentage
indicator EMP_2EMP_SEX_STE_RT_A is retired ("deprecated or invalid dataset id"). Used by script 246.
