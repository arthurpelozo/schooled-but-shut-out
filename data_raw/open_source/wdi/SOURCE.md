# World Bank WDI extracts (retrieved 2026-11-20 via api.worldbank.org/v2, sourceid 2, lastupdated 2026-11-11)
- FP.CPI.TOTL.ZG (CPI inflation, annual %): ETH/IND/PER 2010-2024 (subset transcribed from the API JSON; full precision).
- NY.GDP.PCAP.KD.ZG (GDP per capita growth): ETH/IND/PER selected years.
- SL.UEM.1524.ZS (youth unemployment 15-24, ILO modeled estimate): ETH.
- SE.TER.ENRR (tertiary GER) for ETH is null 2015-2024 -> not usable.
URLs: https://api.worldbank.org/v2/country/ETH;IND;PER/indicator/<CODE>?format=json&date=2010:2024&per_page=200
- Added 2026-11-20: SP.POP.2024.MA.5Y, SP.POP.2024.FE.5Y (share aged 20-24), SP.POP.TOTL.MA.IN, SP.POP.TOTL.FE.IN for ETH 2010-2024 (values in wdi_population_eth.csv).

# Sector real value added (constant 2015 US$), Ethiopia 2013-2023 (added 2026-11-20)
File: wdi_value_added_sector_eth_2013_2023.csv (SHA-256 first 16: ee404a6ec9020145)
Source: https://api.worldbank.org/v2/country/ETH/indicator/NV.AGR.TOTL.KD;NV.IND.MANF.KD;NV.IND.TOTL.KD;NV.SRV.TOTL.KD?source=2&date=2013:2023&format=json&per_page=200
Retrieved 2026-11-20 (WDI lastupdated 2026-11-11). 44 rows, no nulls. Transcribed verbatim from the JSON response by the fetch tool.
Growth 2016 -> 2023: agriculture +42.3%, manufacturing +81.7%, industry +101.9%, services +68.7%. Used for deviation D22 (shift-share demoted: no cross-sector contrast).

# NY.GDP.PCAP.KD.ZG (GDP per capita growth, %), all countries, with country metadata (income group) (added 2026-11-20)
Folder: gdppc_growth_zip/ (zip SHA-256 first 16: e81500776bbc1edd; extracted with member-name checks: the data CSV, Metadata_Country, Metadata_Indicator).
Source: https://api.worldbank.org/v2/en/indicator/NY.GDP.PCAP.KD.ZG?downloadformat=csv (retrieved 2026-11-20). Income groups are the current WDI classification (not historical). Used by script 204.
