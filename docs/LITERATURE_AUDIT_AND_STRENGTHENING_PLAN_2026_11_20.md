# Literature audit of models and methods, and a plan to strengthen the paper (20 Nov 2026)

**Sources.** OpenAlex abstracts verified for every entry marked ✔. Full texts read earlier are listed in `LITERATURE_AND_MODEL_2026_11_19.md`. Entries marked ☐ need full text through Unicamp/CAFe access (§4).

## 1. Model and predictions, checked against the literature
| Our element | Literature anchor | What the literature predicts | Our evidence | Verdict |
|---|---|---|---|---|
| Period shock to youth demand (H1) | ✔ Oreopoulos, von Wachter & Heisz 2012 *AEJ: Applied*; ✔ Schwandt & von Wachter 2019 *JOLE* 37(S1); ✔ UNDP 2023 (Ethiopia 2020–23 compound shocks); WDI (inflation 6.6% → 33.9%; GDP-per-capita growth 6.5–7.5% → 2.6–3.9%) | Entry or exposure to bad conditions gives persistent losses, **"substantial and unequal"**: the more advantaged recover faster through upgrading; the less advantaged suffer cyclical downgrading | E1 +8pp; period share 66–100%; churn test A3c; **real reservation wages fell** (N3: −10% for non-workers, −25% for NEET), which is the "downgrading" signature, not waiting | **Consistent**; adds a downgrading mechanism |
| Heterogeneity by advantage | Same papers | The less advantaged hurt more | Top maths tercile protected (+4.5, inside the null band); **but the least-schooled (grade 0–4 at 15) are also little affected (+2.8)**. The divergence peaks mid-distribution (B20) | **Partly inconsistent.** A candidate reconciliation is an agricultural buffer for the least schooled (mostly rural, farm work); test N5 |
| Queueing for good jobs (H7) | Serneels 2007 *RDE* (abstract ✔; 2004 WP blocked, 403); Mains 2011 *Hope Is Cut* (☐ book); Duflo, Dupas & Kremer 2026 (full text) | NEET concentrated among the educated and urban, with **high reservation wages** and long waits | Urban ≈ rural (N2: +7.3 vs +8.3); **real reservation wages fell** (N3); "no work matching qualifications" is only 0.7pp | **Rejected as the main mechanism** (two fingerprints against) |
| Credential dilution (H8) | ✔ Al-Samarrai & Bennell 2007 *JDS*; Hoddinott et al. 2024; Rolleston et al. 2025 ("rising access, falling outcomes"); MoE ESAA 2021/22 | Expansion without skill growth lowers the selectivity of credentials | Maths rank of G12 classes 0.82 → 0.51; about half the tertiary collapse is selection | **Consistent and supported** |
| Tertiary gate (H2) | Duflo, Dupas & Kremer 2026 (Ghana contrast: slots expanded); CGD 2023; MoE | Rationing hurts those near the cutoff; diversion to work or NEET | ITT −10.6 tertiary (Holm 0.18); hump in the middle of P(tertiary) (exploratory) | **Consistent, not robust to multiplicity** |
| **Cohort crowding (new H9)** | ✔ Bloom, Freeman & Korenman 1988 *EJP*; ✔ Bandiera et al. 2022 *JEP* ("less likely to have a salaried job, especially when the size of their cohort is large") | Larger entry cohorts get fewer salaried jobs, independent of the cycle | **Not yet tested.** Testable with UN WPP cohort sizes (open) plus the 2021/22 EHEECE candidate surge (948k). It cannot be separated from the period at country level, but can be bounded | **New hypothesis to add** |
| Conflict amplification (H5) | Endale et al. 2025 (abstract ✔, pilot data); UNDP 2023 | Losses in combat zones | +7.4 (p = 0.065; Holm 0.36); no pre-trend | Consistent; weak |
| Gender (H4′) | Scott et al. 2025 *RDE* (care mediates 16–21% of COVID gender gaps in other YL countries) | Care responsibilities drive women's exit | Divergence largest among partnered women and mothers (+23.1); also +8.9 for unpartnered women | **Consistent**; extends Scott et al. to 2023 and to Ethiopia |

## 2. Econometric approach, checked against the literature
| Choice | Recommended in | Done | Gap or addition |
|---|---|---|---|
| Oaxaca–Blinder as reweighting; DR | ✔ Kline 2011 *AER P&P*; Fortin, Lemieux & Firpo 2011 *Handbook* (☐); Chernozhukov et al. 2018 DML | OB, DFL, AIPW, cross-fitted boosting DR | None |
| Few-cluster inference | MacKinnon, Nielsen & Webb 2023 *JoE* (full text) | CV3, WCR, CR2 / Imbens–Kolesár, RI | None |
| Selection on unobservables | ✔ Oster 2019 *JBES*; ✔ Diegert, Masten & Poirier (arXiv 2206.02303); Cinelli & Hazlett 2020 *JRSSB* | Oster δ 9.4; **Cinelli–Hazlett RV = 0.107** (RV_α = 0.066) vs a cohort partial R² of 0.013 (N4) | **Add Diegert–Masten–Poirier** (allows endogenous controls; our controls, e.g. grade at 15, may themselves be affected by cohort conditions). Open access, so feasible |
| APC identification | ✔ McKenzie 2006 *OBES* (second differences identified; break detection); Fosse & Winship 2019 (☐); Bell & Jones 2013 | Stated-assumption restrictions (a)–(c); pre-shock validation; churn triple difference | **Reframe A3c as a McKenzie-type break test**; Fosse–Winship bounds need the full text |
| Entry-conditions designs | ✔ Schwandt & von Wachter 2019 (entry-cohort × state unemployment) | N1 by exit year (descriptive) | Exit timing is endogenous. A cleaner version uses **predicted** exit year from grade at 15 (like C3). Feasible |
| Mediation / decomposition paths | Cameron & Heckman 1998; arXiv 2401.07000; 2508.13366 | Shapley over 3 links; Oster on links | None |
| Multiplicity | Romano & Wolf 2005; Holm | RW (Gate B), Holm (Gate C) | None |

## 3. Further analyses, prioritised (with existing or open data)
| ID | Analysis | Data | Value | Status |
|---|---|---|---|---|
| N1 | Divergence by year of leaving school | R7 history | Shows the divergence is not confined to recent leavers (pre-2019 leavers +15.8) | ✅ done |
| N2 | Urban vs rural | Have | Rules out an urban-only queue | ✅ done |
| N3 | Real reservation wages | Have + WDI CPI | **New mechanism evidence: downgrading, not waiting** | ✅ done |
| N4 | Cinelli–Hazlett robustness value | Have | Robustness | ✅ done |
| N5 | **Agricultural buffer:** E1 for the least-schooled by rural/urban; share in household farm work, OC vs YC | Have | Reconciles B19 with the scarring literature | ☐ next |
| N6 | **Predicted-exit-year ITT** (entry conditions without endogenous timing) | Have | Cleaner version of N1 | ☐ next |
| N7 | **Diegert–Masten–Poirier sensitivity** | Have + arXiv full text | State-of-the-art selection check | ☐ next (read the paper on arXiv) |
| N8 | **Cohort crowding (H9):** national cohort size at 20–24, 2016 vs 2023 (UN WPP) and G12 candidates per tertiary place | UN WPP (open API); MoE | Adds a theory-motivated competing explanation | ☐ needs WPP download (open) |
| N9 | Mental health (GAD-7 / PHQ-8 in calls) by later NEET status | Have (9070) | Side finding: welfare costs | ☐ optional |
| N10 | India and Peru: same N2/N3 tests | Have | Comparison | ☐ optional |
| N11 | Earnings of wage employees, deflated (pre-specified deflator now available) | Have + WDI | Job-quality dimension | ☐ optional |

## 4. Data and papers to obtain
### 4a. Fetched now (open, saved with provenance)
- WDI CPI and GDP-per-capita growth (ETH, IND, PER): `data_raw/open_source/wdi/`.
- ILOSTAT employment-to-population by age (ETH 1994–2021): `data_raw/open_source/ilostat/`.
  - 20–24: 77.6 → 59.9.
  - 25–29: 85.4 → 72.7 (2013 → 2021).
  - **Comparability caveat:** possible ICLS-19 definitional break in 2021. **[Resolved 21 Nov (#58): no break; both years use the 13th-ICLS concept. The remaining confound is season (June 2013 vs Jan–Feb 2021).]**
- ILOSTAT unemployment by age and education: **API failed** (HTTP 400). Retry from the ILOSTAT bulk download, or via library access.

### 4b. Needs Unicamp/CAFe access (Web of Science / Scopus / CAPES Periódicos). **Highest value first.**
1. **Fosse & Winship (2019)** *Demography* 56(5), DOI 10.1007/s13524-019-00801-6: the formal APC bounds (X-2).
2. **Schwandt & von Wachter (2019)** *JOLE* 37(S1), DOI 10.1086/701046: entry-conditions design and heterogeneity.
3. **Endale et al. (2025)** *J. Youth Studies*, DOI 10.1080/13676261.2025.2488790: novelty and conflict.
4. **Serneels (2007)** *RDE* 11(1), DOI 10.1111/j.1467-9361.2007.00389.x: queueing test details. The open 2004 WP returns 403 to me.
5. **McKenzie (2006)** *OBES* 68(4), DOI 10.1111/j.1468-0084.2006.00173.x: the exact second-difference test.
6. **Fortin, Lemieux & Firpo (2011)**, *Handbook of Labor Economics* 4A, ch. 1: decomposition reference.
7. **Mains (2011)** *Hope Is Cut* (book; library): qualitative anchor for urban waiting.
8. **Bloom, Freeman & Korenman (1988)** *EJP*, DOI 10.1007/BF01796774: crowding.

Open access: Oreopoulos et al. 2012, Bandiera et al. 2022, Al-Samarrai & Bennell 2007, UNDP 2023, Diegert–Masten–Poirier.

### 4c. Data needing registration or accounts
| Source | What it adds | Access |
|---|---|---|
| **Ethiopia LFS 2013 + Labour Force and Migration Survey 2021 microdata** (ESS / ILO catalogue) | Harmonised national NEET by single year of age, sex, education and region: the **strongest external period test**, and it resolves the ICLS break | Free registration request (ESS microdata portal or ILO) |
| **World Bank Ethiopia High-Frequency Phone Survey (2020–23)** | National monthly employment by age through COVID, the war and inflation: period timing | Free account at microdata.worldbank.org |
| **ACLED Ethiopia events (2018–2023)** | Conflict intensity by region-month for a dose-response | Free account (acleddata.com) |
| **Young Lives sentinel-site coordinates** (or zone codes) | Would allow CHIRPS drought exposure for 2018–23 (X-3) | Only via a Young Lives data request |
| **MoE EMIS higher-education abstracts 2016–2023** | Tertiary intake (X-1, T4) | Possibly via a library or a direct MoE request |

### 4d. Open data available without accounts
- UN World Population Prospects (cohort sizes 2016–2023; for N8).
- The ILOSTAT bulk files (unemployment by age and education).
- The Ethiopia LMS 2021 key-findings report (to check the ICLS definition).
