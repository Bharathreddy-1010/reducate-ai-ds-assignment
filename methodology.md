# Methodology — Part C: AI-Enabled Campus Readiness Ranking

**Access Date:** 27 December 2026  
**Scope:** 25 private and private deemed-to-be universities in India  
**Total Score:** 100 points across 6 weighted criteria  
**Data Policy:** Publicly available sources only — zero fabricated statistics, partnerships, or unverified claims.

---

## 1. Research Process

1. **Candidate Verification & Campus Scoping:** All 25 candidate institutions were verified against UGC/MoE/State Act disclosures, NAAC records, and official university websites. Every institution qualifies under the private-sector scope:
   - **10 Private State Universities** (e.g., Chandigarh University, LPU, UPES, Bennett, Mahindra, Plaksha, SRM University-AP, Manipal University Jaipur, PES University, Amity University Noida)
   - **1 Private University with Institution of Eminence (IoE) status:** Shiv Nadar Institution of Eminence (legally UP Act No. 12 of 2011; IoE conferred August 2022)
   - **14 Private Deemed-to-be Universities** (including **2 conferred IoE**: BITS Pilani and MAHE Manipal; plus 3 noted explicitly as UGC Category-I in public disclosures)
   - **Zero government/public universities.** Satellite campuses were deliberately separated from main campuses to prevent double-counting (e.g., BITS Goa/Hyderabad hardware separated from Pilani; MIT Bengaluru H200 lab separated from Manipal; VIT Chennai H100 lab separated from Vellore; GEHU separated from GEU Deemed; Lucknow CU separated from Gharuan CU).
2. **Coding Pro Partner Overlap Check:** Cross-checked against `codingpro.online` on 2026-12-27. **None** of the 25 universities appear among Coding Pro's 11 publicly listed partner campuses (Gandhinagar, JG, Jaipur National, SAM Global, Jagadguru Kripalu, NIILM, Sanskriti, Bhagwan Mahavir, Rai, Vidhyadeep, Madhav), making all 25 net-new prospects.
3. **Evidence Collection:** Five parallel public-web research batches gathered **479** initial evidence citations covering official university sites, NIRF 2025 Engineering filings (`nirfindia.org`), NAAC grades, PIB press releases, and credible industry announcements.
4. **URL Resolution & Accessibility Audit:** All **477** unique search redirect links were resolved programmatically and checked via HTTP:
   - **427 live evidence rows** (**416 unique canonical public URLs**) passed and are included in `university_scoring.xlsx` (`349` HTTP `200 OK`, `1` `202 Accepted`, `67` `403`, `3` `406`, `2` `401` WAF/bot-protected pages verified via search, and `5` SSL-check errors on university servers).
   - **51** expired search-redirect tokens and **1** dead `404` event link were excluded. Every single one of the **150** university × criterion assessments (`25 × 6`) retains at least one resolved live canonical URL.
5. **Cross-Batch Calibration:** Before finalizing ranks, all 25 universities were audited side-by-side so one uniform standard governs every score.

---

## 2. Scoring Methodology

Each criterion is scored from **0 to 5** and converted using:

`Weighted Score = (Raw Score / 5) × Criterion Weight`  
`Final Score = Sum of all 6 Weighted Scores (out of 100)`

| Criterion | Weight | Key Sub-Factors | Primary Source Priority |
|---|---:|---|---|
| **AI & Data Science Programs** | 25 | Dedicated AI/ML/DS degrees, AI research centres/labs, specialized electives, faculty/research | Official program & dept pages |
| **Technology Infrastructure** | 20 | GPU/HPC/supercomputing, AI/ML labs, cloud infra, innovation facilities | Official HPC/lab pages, PIB, vendor announcements |
| **Student Ecosystem** | 15 | Student strength, AI/ML clubs, hackathons/SIH, entrepreneurship & incubators | Official club/TBI pages, DST/MeitY/AIM portals |
| **Industry Partnerships** | 15 | Tech company partnerships, industry-sponsored CoEs/labs, internships, research collabs | Official MoU/CoE pages & press releases |
| **Placement Ecosystem** | 15 | Official placement reports & NIRF median salary, tech recruiters, transparency | NIRF 2025 Engineering PDFs cross-checked vs university claims |
| **Digital Learning Readiness** | 10 | LMS, smart classrooms, digital libraries/MOOCs, campus-wide digital/GenAI services | Official LMS/ERP, library, NPTEL/Coursera notices |
| **Total** | **100** | | |

### 0–5 Raw Score Rubric
- **0:** No verifiable public evidence found *(missing data ≠ proof of absence)*.
- **1:** Very limited evidence.
- **2:** Basic capabilities.
- **3:** Good capabilities with supporting evidence *(also used for Placement when NIRF median < ₹7.5 LPA, or when NIRF filing could not be verified)*.
- **4:** Strong capabilities with multiple supporting sources *(e.g., NIRF median ₹7.5–11.99 LPA, strong multi-partner MoUs, or flagship cluster without full unit/FLOPS disclosure)*.
- **5:** Excellent, well-documented capabilities *(e.g., verified NIRF median ≥ ₹12.0 LPA, or spec-disclosed flagship DGX/HPC cluster)*.

### Cross-Batch Calibration Log (4 Transparent Adjustments)

| University | Criterion | Initial | Calibrated | Rationale |
|---|---|---:|---:|---|
| Thapar Institute of Engineering and Technology | Placement Ecosystem | 5 | **4** | NIRF 2025 UG median ₹10.00 LPA; score `5` standardized to ≥ ₹12.0 LPA verified NIRF median. |
| Shiv Nadar Institution of Eminence | Placement Ecosystem | 4 | **5** | NIRF 2025 UG 4-yr median ₹12.62 LPA (~90–93% reported placed), meeting the ≥ ₹12.0 LPA bar. |
| Bennett University | Technology Infrastructure | 5 | **4** | DGX H200 unveiled May 2026, but unit count/FLOPS undisclosed; score `5` reserved for spec-disclosed clusters. |
| Siksha 'O' Anusandhan | Placement Ecosystem | 4 | **3** | NIRF 2025 median ₹6.00 LPA (< ₹7.5 LPA band); strong 94.7% conversion explicitly preserved in notes. |

### Confidence Levels
- **High (18 universities):** Official NIRF filing, NAAC status, and primary disclosures verified across all 6 criteria.
- **Medium (7 universities):** Young institution without NAAC/NIRF yet (e.g., Plaksha), pending accreditation cycle, unverified NIRF median (e.g., Bennett), or large gap between marketed claims and NIRF filings (e.g., Chandigarh University).
- **Low (0 universities):** None.

---

## 3. Summary of Scores

Across all 25 evaluated institutions: **mean = 77.64 / 100**, **min = 57.0** (SOA), **max = 89.0** (Thapar).  
Full executive summary, KPI cards, filterable 25-university table, 2 charts, 25 clickable primary source links, and pre-computed cached formula values (`38` formulas, `0` blank cached values for Google Drive / Numbers preview) are in [university_scoring.xlsx](university_scoring.xlsx) (1-sheet `5-Min Summary` dashboard). Full tabular datasets are in [universities_simple.csv](universities_simple.csv) (10-second `25 × 9` summary) and [university_research.csv](university_research.csv) (full `25 × 24` raw/weighted scores and Buyer-Fit rationale).

### Simple 1-Sheet Layout & `universities_simple.csv`
[university_scoring.xlsx](university_scoring.xlsx) presents a single-sheet Vice Chancellor and sales-lead dashboard (`5-Min Summary`) with KPI cards, the 100-point rubric, 3 key insights, a color-coded Buyer-Fit legend, an auto-filterable 25-university table (`Rank`, `University`, `City / Campus`, `Score (/100)`, `Confidence`, `Coding Pro Buyer Fit`, `Plain-English Reason`, `Primary Verified Source`), and 2 charts. [universities_simple.csv](universities_simple.csv) exports the clean 9-column, 25-row summary as evaluated values (with raw canonical source URLs).

### Coding Pro Commercial Buyer-Fit Tier Rule (Separate from /100 Score)
To distinguish academic AI maturity from near-term B2B SaaS buying intent without distorting the 100-point Academic AI Readiness Score or `RANK.EQ` order, a deterministic **Coding Pro Buyer Fit** tier is applied alongside the `/100` score in [university_scoring.xlsx](university_scoring.xlsx), [universities_simple.csv](universities_simple.csv), and [university_research.csv](university_research.csv). Rules are evaluated strictly top-down (first match wins):

1. **`Tier 3 — Build-In-House / Low Near-Term Fit` (6 universities):** `Flagship Self-Build = "Yes"` — conferred **IoE** status (BITS Pilani, Shiv Nadar IoE, MAHE Manipal), **AI-native founding charter** with Penn Engineering MS AI (Plaksha), **spec-disclosed flagship DGX/HPC cluster** with `Placement >= 4` (Thapar, Shiv Nadar IoE), or **full-stack 2026 campus GenAI OS** rollout (UPES: 22,000 ChatGPT Edu + 10,000+ Gemini Enterprise licenses). High academic AI readiness, lower near-term B2B replacement likelihood.
2. **`Tier 1 — Strong Partner Fit` (9 universities):** Not Tier 3 **AND** `Placement Raw <= 4` **AND** (`Tech Infra Raw <= 3` **OR** `Industry Raw <= 3` **OR** (`Placement Raw <= 3` **AND** `Digital Raw <= 3`)). Captures growing/large private and regional campuses with active AI/CS demand and verified infrastructure, CoE, or digital-learning adoption gaps (Bennett, Amity Noida, KIIT, Manipal University Jaipur, SRM University-AP, JIIT Noida, Amrita Coimbatore, JAIN Bengaluru, SOA).
3. **`Tier 2 — Selective / CoE Fit` (10 universities):** Remaining campuses (not Tier 3 and not Tier 1) — established universities with partial AI labs, strong placement brand, or large ecosystems suited to modular pilots such as AI-proctored exams, interview prep, or specialized CoEs (Symbiosis, VIT Vellore, PES University, Graphic Era, LPU, Chandigarh University, SASTRA, Karunya, SRMIST, Mahindra University).

Live Excel formula in `University Rankings!W5:W29` (summarized in `Scoring Methodology` rows 35–41):
```excel
=IF(V5="Yes","Tier 3 — Build-In-House / Low Near-Term Fit",IF(AND(J5<=4,OR(G5<=3,I5<=3,AND(J5<=3,K5<=3))),"Tier 1 — Strong Partner Fit","Tier 2 — Selective / CoE Fit"))
```

---

## 4. Why the Top Five Ranked Highest (Ranks 1–5, Including Ties)

No institution was pre-selected; Excel `RANK.EQ` produces natural ties at **#3 (85.0)** and **#5 (83.0)**, so all **6 institutions occupying Ranks 1–5** are documented transparently below.

### #1 — Thapar Institute of Engineering and Technology (Patiala, Punjab) — **89.0 / 100** (`High`)
*Scores: AI/DS 5/5 (25) · Infra 5/5 (20) · Ecosystem 4/5 (12) · Industry 4/5 (12) · Placements 4/5 (12) · Digital 4/5 (8)*
- **AI/DS & Compute leader:** Dedicated **Thapar School of Advanced AI and Data Science (TSAAI)** created with NVIDIA, B.E. in AI&ML and AI&DS, joint Ph.D. via TIET-UQ CoDSAI, and mandatory 9–12 credit AI literacy across disciplines. Houses the strongest publicly spec-disclosed AI cluster in this set: **NVIDIA DGX H100/A100** data center (**227 petaflops**, ~8 TB GPU memory, stated >500 PF roadmap) plus **500 Jetson Nano** kits.
- **Ecosystem, Placements & Digital:** VentureLab Thapar (MeitY TIDE 2.0, SISFS), active CCS/IEEE/Microsoft chapters, NIRF 2025 UG 4-yr median **₹10.00 LPA** (`1,708/2,082` = 82.0% placed), Moodle `THAPAR-LMS` + NPTEL/SWAYAM.
- **Gaps:** Individual H100 vs A100 unit counts, >500 PF upgrade status, and VentureLab cumulative startup totals are undisclosed; no campus-wide paid Coursera/edX license documented.

### #2 — BITS Pilani (Pilani Main Campus, Rajasthan) — **86.0 / 100** (`High`)
*Scores: AI/DS 4/5 (20) · Infra 4/5 (16) · Ecosystem 4/5 (12) · Industry 5/5 (15) · Placements 5/5 (15) · Digital 4/5 (8)*
- **Placements & Industry benchmark:** Highest verified NIRF 2025 Engineering median (**₹18.00 LPA**, `2,458/2,759` = 89.1% placed; combined AY 2024–25 median **₹19.05 LPA**, average **₹22.28 LPA**). Signature **Practice School (PS-I/PS-II)** embeds students directly inside tech firms, reinforced by an alumni-led 2025 AI initiative with practitioners from OpenAI, NVIDIA, Microsoft, and Google teaching 2,500+ students.
- **AI/DS, Infra & Ecosystem:** B.E. Mathematics & Computing + Data Science/AI minors, CSIS AIM lab, cross-campus School of AI (APPScAI), Lenovo/AMD/NVIDIA **L40S** HPC upgrade (**5.8 PFLOPS GPU**), PIEDS incubator at RKIC, Nalanda Moodle LMS + Impartus lecture capture.
- **Gaps:** Pilani lacks a standalone regular 4-year on-campus B.E. titled "AI & DS" (served via MnC/CSE/minors/WILP), and public docs do not cleanly separate Pilani hardware from Goa (APPCAIR H100 NVL) and Hyderabad (*Sharanga*).

### #3 (tie) — Shiv Nadar Institution of Eminence (Greater Noida, UP) — **85.0 / 100** (`High`)
*Scores: AI/DS 4/5 (20) · Infra 5/5 (20) · Ecosystem 4/5 (12) · Industry 4/5 (12) · Placements 5/5 (15) · Digital 3/5 (6)*
- **Disclosed HPC + High Placements:** Runs **Magus/Magus02** HPC cluster with fully disclosed specs (**9,000+ cores, 8×NVIDIA A100 GPUs, 320.4 TFlops peak, ~42 TB RAM, 750 TB storage**). NIRF 2025 UG 4-yr median **₹12.62 LPA** (rising to ₹12.70 LPA in the subsequent window).
- **AI/DS, Industry & Ecosystem:** M.Tech DS&AI, CSE AI&ML/DS tracks, B.Sc. (Research) Computational Math & AI, AI CoE (healthcare/water initiatives), 5,000 sq. ft. Dassault Systèmes 3DEXPERIENCE CoE, and AIM/NITI Aayog-backed **AIC-SNU** incubator.
- **Gaps:** No standalone B.Tech titled solely AI/DS; NAAC Cycle 1 validity ended April 2025 (Cycle 2 pending verification); Blackboard LMS present but no verified UGC online degree wing or central public GenAI policy.

### #3 (tie) — Symbiosis International (Deemed University) (Pune, Maharashtra) — **85.0 / 100** (`Medium`)
*Scores: AI/DS 5/5 (25) · Infra 4/5 (16) · Ecosystem 4/5 (12) · Industry 4/5 (12) · Placements 4/5 (12) · Digital 4/5 (8)*
- **Broadest multi-discipline AI stack:** SIT Pune's Dept. of AI & ML (B.Tech/M.Tech AI&ML + Macquarie 2+2 dual degree), **Symbiosis Artificial Intelligence Institute (SAII, launched 2025)** offering B.Sc. (AI) & BBA (AI), SIG M.Sc. Data Science & Spatial Analytics, and **SCAAI** interdisciplinary AI research centre.
- **Infra, Industry & Digital:** SIT HPC/DL NVIDIA labs, DGX environment at DST-supported incubator **SCEI**, Bajaj Engineering Skills Training Centre, Apple/QNX/DeepCytes labs, NIRF 2025 Engineering median **₹9.50 LPA**, Moodle LMS + SSODL + SWAYAM/Coursera integration.
- **Gaps (`Medium` confidence):** Exact GPU counts/FLOPS undisclosed; NIRF overall enrollment aggregates 6+ campuses; no single unified SIU-wide central GenAI policy verified publicly.

### #5 (tie) — Vellore Institute of Technology (Vellore Main Campus, Tamil Nadu) — **83.0 / 100** (`High`)
*Scores: AI/DS 4/5 (20) · Infra 4/5 (16) · Ecosystem 5/5 (15) · Industry 4/5 (12) · Placements 4/5 (12) · Digital 4/5 (8)*
- **Largest verified engineering & startup ecosystem:** **35,957** UG 4-year students (NIRF 2025 `IR-E-U-0490`), graVITas/Riviera fests, ACM-VIT, IEEE, **VIT-TBI** (150+ startups since 2003, DST/MeitY/BIRAC backed), SCOPE AI/DS/ML tracks with FFCS flexibility, **DGX-1 (ARC)**, Dual RTX A5000, and 72-system SCOPE HPC lab.
- **Placements & Digital:** NIRF 2025 UG 4-yr median **₹8.99 LPA** (`4,031/5,964` placed), unified VTOP ERP + Moodle LMS + Koha/MyLOFT 24/7 digital library.
- **Gaps:** Newer H100 ADAPT lab belongs to **VIT Chennai** (excluded from Vellore score); CDC headline offer totals mix multi-campus internships and FTEs.

### #5 (tie) — Plaksha University (Mohali, Punjab) — **83.0 / 100** (`Medium`)
*Scores: AI/DS 5/5 (25) · Infra 4/5 (16) · Ecosystem 4/5 (12) · Industry 4/5 (12) · Placements 4/5 (12) · Digital 3/5 (6)*
- **AI-native curriculum design:** Harish and Bina Shah School of AI & CS, B.Tech CSAI and DSEB, compulsory 3-semester Freshmore computing/data foundation for all students, and a **1-year MS in AI co-created with Penn Engineering (2025)**. Backed by **Axis Bank's ₹80+ crore CSR commitment (Dec 2025)** for the 104,000 sq. ft. FutureTech Building.
- **Founding Outcomes & Ecosystem:** Founding B.Tech Class of 2025 (81 students) reported ₹17 LPA median / ₹20 LPA average (Software Engineering 25%, Data Science & Analytics 16%, AI/ML Engineering 14%), LEAP AI club, Hack Plaksha, PIC incubator, Moodle LMS, and published GenAI academic-integrity rules.
- **Gaps (`Medium` confidence):** Founded 2021 — no NAAC or NIRF filing yet, small founding cohort (`n=81`), undisclosed total headcount and exact HPC GPU models/counts.

---

## 5. Key Limitations & Assumptions

- **Public disclosures only:** Private universities vary widely in how openly they publish GPU counts, cloud credits, and branch-wise placement breakouts. Where missing, figures are labeled `Not publicly disclosed` rather than estimated.
- **NIRF cycle:** Latest broadly indexed statutory Engineering data across all campuses is **NIRF 2025** (2023–24 graduating batch). Several universities report much higher marketing peak/average packages than their NIRF median — NIRF anchors our placement rubric consistently.
- **Campus boundaries:** Main-campus evaluations exclude sister-university and satellite-campus hardware/metrics wherever public disclosures separate them. Where NIRF aggregates campuses (e.g., BITS Pilani, Amrita, Symbiosis, SASTRA, PES), that aggregation is flagged explicitly.
- **Static snapshot:** Academic announcements, GenAI license rollouts (e.g., UPES OpenAI/Google Cloud 2026), and NAAC renewals evolve rapidly; all sources reflect public availability as of **27 December 2026**.
- **WAF-protected sites:** Some Indian university portals return HTTP `403`/`406` to automated header checks; those links are retained only when resolved to a real canonical URL and corroborated during web search, and are explicitly tagged `Protected/WAF` in `university_scoring.xlsx`.
