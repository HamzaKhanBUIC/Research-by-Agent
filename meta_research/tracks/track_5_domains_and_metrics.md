# Track 5 Deep Meta-Research: Capability-Grounded Domain Landscape & Quantitative Topic-Selection Metrics

> **Epistemic Tagging Convention:** Throughout this report, **Verified Facts** (directly observed from live API probes on 2026-11-26, `export.arxiv.org`, `gh` CLI, `pyproject.toml`, or `search_web` summaries) are strictly separated from **Inferences / Recommendations** (architectural bounds, scoring weights, preliminary topic estimates, and experimental designs synthesized for RBA-Lab). All source IDs `[S01]`–`[S41]` map to `meta_research/tracks/track_5_sources.jsonl`.

---

## 1. Hardware, Runtime & Tooling Capability Envelope

### 1.1 Verified Baseline Inventory
- **Compute & OS (Task Baseline):** Windows host with AMD Ryzen 5 5600 (6 cores / 12 threads), 15.9 GB system RAM, AMD Radeon RX 9060 XT (no NVIDIA CUDA stack), no local Docker daemon, and no local `pdflatex`/`tectonic` binary. Optional free Colab/Kaggle GPU is available only with manual user sign-in.
- **Python 3.12 Stack (`pyproject.toml`):** Pre-pinned dependencies include `duckdb>=1.1.0`, `pandas>=2.2.0`, `numpy>=2.0.0`, `scipy>=1.14.0`, `statsmodels>=0.14.0`, `scikit-learn>=1.5.0`, `networkx>=3.3`, `sympy>=1.13.0`, `matplotlib>=3.9.0`, `seaborn>=0.13.0`, `httpx>=0.27.0`, `pydantic>=2.7.0`, `beautifulsoup4>=4.12.0`, `pypdf>=5.0.0`, and `mcp>=1.2.0`, plus `pytest>=8.3.0` and `ruff>=0.7.0`.
- **Agentic & External Access:** Antigravity 2.0 subagents + `agy` multi-model CLI, GitHub CLI `gh` v2.92.0 (authenticated, verified `2026-11-26`), Playwright browser automation, official Antigravity Science plugins (Scientific Literature, Chemistry/RDKit/ChEMBL/PubChem, Genomics/AlphaGenome/GTEx, Structural Biology/AlphaFold/PDB/STRING), and unauthenticated/keyed public scientific APIs.
- **Live API & Ecosystem Health Probes (Verified 2026-11-26):**
  - `OpenAlex` `[S21]`: HTTP 200 — `295,682,121` total works; `91,765` retracted works (`is_retracted:true`).
  - `Crossref` `[S22]`: HTTP 200 — `189,217,791` metadata records.
  - `ChEMBL` `[S24]`: HTTP 200 — `ChEMBL_37` (released `2026-05-01`), `24,527,044` bioactivities, `2,921,148` distinct compounds, `18,552` targets, `101,100` publications.
  - `AlphaFold DB` `[S23]`: HTTP 200 — `latestVersion=6` (per-residue pLDDT + 3D coordinates).
  - `GTEx Portal v2` `[S25]`: HTTP 200 — hosts `gtex_v7` (48 eQTL tissues), `gtex_v8` (49), `gtex_v10` (50), and `gtex_v11` (50); `54` tissue detail entries.
  - `STRING DB` `[S29]`: HTTP 200 — `string_version 12.5`.
  - `RCSB PDB` `[S27]`: HTTP 200 on `/rest/v1/core/entry/4HHB` (note: `/rest/v1/holdings/status` returned HTTP 400).
  - `PubChem` `[S28]`, `OSV.dev` `[S30]`, `World Bank` `[S31]`, `Open-Meteo` `[S32]`, `SEC EDGAR` `[S33]` (with descriptive `User-Agent`), `11th DIMACS` `[S34]`, `tsplib95` PyPI `[S35]`, `Hugging Face Datasets API` `[S39]`, `AlphaGenome Docs` `[S26]`: all HTTP 200.
  - **Observed Instability / Auth Gates:** `Europe PMC` `[S40]` returned HTTP 503 and a read timeout during probes; `NOAA CDO v2` `[S41]` returned HTTP 400 without a `token` header; `comopt.ifi.uni-heidelberg.de/software/TSPLIB95/` timed out `[S35]`.

### 1.2 Operational Compute & Memory Envelope (Inferences / Recommendations)
| Resource Dimension | Practical Ceiling on RBA-Lab Host | Disqualified Workloads | High-Leverage Sweet-Spot Workloads |
| :--- | :--- | :--- | :--- |
| **System RAM (15.9 GB)** | ~3–5 GB live Pandas DataFrames; ~10–50 GB out-of-core via **DuckDB** streaming Parquet/JSONL queries. | Loading full raw genome FASTA/BAM files or unpartitioned OpenAlex snapshots (>100 GB) in memory. | API-sampled cohorts ($10^3\text{–}10^6$ rows) materialized to Parquet and queried via DuckDB SQL. |
| **CPU (Ryzen 5 5600, 6C/12T)** | Parallel HTTP I/O (`httpx.AsyncClient`), NetworkX graphs up to $\sim 10^5\text{–}10^6$ edges, SciPy/Statsmodels regressions, SymPy symbolic verification. | Exact NP-hard solvers on $N > 10^4$ dense graphs; brute-force all-vs-all molecular docking of $10^6$ ligands. | Stratified graph analytics, exact symbolic proofs/audits, panel econometrics, heuristic scaling sweeps. |
| **GPU (RX 9060 XT, No CUDA)** | Local CUDA-dependent PyTorch/JAX workloads are unavailable; treat GPU compute as **zero** unless Colab/Kaggle is explicitly authorized. | Training/fine-tuning $>1\text{B}$ models locally; running local AlphaFold/AlphaGenome inference; containerized Linux benchmarks needing Docker. | **Precomputed-model & API-first science**: querying AlphaFold DB / AlphaGenome Atlas / ChEMBL / GTEx, or running `agy` API inference audits on small controlled evaluation sets. |
| **Publishing & Reproducibility** | Markdown + SVG/PNG (`matplotlib`/`seaborn`) + `pytest`-verified Python pipelines; no local LaTeX PDF compilation. | Workflows assuming Dockerized OSWorld/SWE-bench execution sandboxes or local `pdflatex`. | Pure-Python reproducible studies with deterministic DuckDB artifacts, automated `pytest` assertions, and Markdown/HTML reports. |

---

## 2. Capability-Grounded Frontier Mapping Across 6 Domains

Below we map **small-compute / API-driven** frontiers across 6 scientific domains, explicitly balancing **Quick-Win (1–3 days)** vs. **Flagship (2–4 weeks)** scopes and **High / Medium / Low-Popularity** niches.

### Domain 1: Computational Biology, Cheminformatics, Structural Biology & Bioinformatics
- **Verified Facts:**
  - `AlphaFold DB` (`latestVersion=6`) exposes programmatic predictions and per-residue `pLDDT` confidence scores (`0–100`) used to separate folded domains from intrinsically disordered regions (IDRs) and map the unannotated "dark proteome" `[S23]`.
  - `ChEMBL_37` (`2026-05-01`) provides `24,527,044` bioactivity records across `2,921,148` compounds and `18,552` targets `[S24]`. Datasets like *Smiles2Dock* (`arXiv:2406.05738`) pair AlphaFold/experimental structures with ChEMBL/BindingDB affinity data `[S16]`.
  - `GTEx v10` & `v11` cover `50` eQTL tissues (`54` tissue site entries) `[S25]`; `STRING v12.5` provides PPI networks `[S29]`; `AlphaGenome` (Nature Jan 2026), `AlphaGenome Atlas` (1PB / 9B SNVs, Sep 2026), and `AlphaGenome 2` (Nov 2026) provide variant-effect predictions (`AVI` scores) for coding and non-coding variants `[S26]`.
  - `RDKit` (`rdkit/rdkit`, 3,706 stars) provides CPU-native Murcko scaffolds, Morgan fingerprints, and physicochemical descriptors `[S38]`.
- **Frontier Map (Inferences):**
  - *High-Popularity:* Multi-database drug-repurposing knowledge graphs (GTEx tissue expression + STRING PPI + ChEMBL bioactivity) and AlphaFold-vs-PDB binding-pocket structural audits.
  - *Medium-Popularity:* Target-class structural confidence audits—measuring whether high-pLDDT vs. IDR-adjacent ChEMBL targets exhibit systematic differences in assay variance or promiscuity across ChEMBL 37.
  - *Low-Popularity Hidden Gem:* **ChEMBL Assay-Curation & Negative-Control Drift**—auditing whether "dark" / orphan human targets with low PDB coverage and low AlphaFold pLDDT show inflated false-hit rates or stereochemistry/salt-normalization anomalies across ChEMBL releases, executable 100% on CPU via ChEMBL API + AlphaFold API + RDKit.

### Domain 2: AI/ML Agents, Evaluation, RAG/Verification & Interpretability
- **Verified Facts:**
  - *Where LLM Agents Fail and How They can Learn From Failures* (`arXiv:2509.25370`, `ulab-uiuc/AgentDebug`, 110 stars) introduces `AgentErrorTaxonomy`, `AgentErrorBench` (annotated rollouts from ALFWorld, GAIA, WebShop), and `AgentDebug` root-cause trace localization `[S05][S06]`.
  - *Search-Time Data Contamination* (`arXiv:2508.13180`) formalizes inference-time retrieval leakage when web-enabled agents surface public benchmarks/answers on Hugging Face or GitHub during evaluation `[S07]`.
  - *SupportChain* (`arXiv:2611.28519`) studies trace-calibrated quote-grounded multi-hop RAG for small reader models `[S09]`; *When Does Uncertainty Measure RAG Hallucination Risk?* (`arXiv:2610.22615`) studies calibration boundary conditions `[S10]`; *Intelligence per Watt* (`arXiv:2511.07885`) benchmarks local/small-model intelligence efficiency `[S08]`.
- **Frontier Map (Inferences):**
  - *High-Popularity:* Automated failure taxonomy & trace-level debugging on public agent rollouts (`AgentErrorBench`); RAG hallucination calibration and quote-grounding audits via API inference.
  - *Medium-Popularity:* **Search-Time Contamination (STC) Auditing**—measuring how often public search APIs return verbatim benchmark items/answers when evaluating research/QA agents across domains without needing GPU weights.
  - *Low-Popularity Hidden Gem:* **Cross-Model Verification Asymmetry ("Verifier Blindspots")**—testing whether cheap/small API verifiers systematically miss specific error classes in `AgentErrorTaxonomy` (e.g., silent state corruption vs. schema violations) when grading multi-step tool traces.

### Domain 3: Software Engineering, Open-Source Ecosystems & Cybersecurity Empirical Studies
- **Verified Facts:**
  - `PyPitfall` (`arXiv:2507.18075`) analyzed ~380,000 PyPI packages, finding thousands requiring known-vulnerable versions and >140,000 permitting vulnerable versions via loose constraints `[S14]`.
  - `PatchRisk` (`arXiv:2609.13719`) forecasts future vulnerability exposure in OSS dependency networks `[S15]`.
  - `OSV.dev` (`google/osv.dev`, 3,094 stars) maps CVEs and GHSAs directly to exact ecosystem package version ranges via an unauthenticated REST API `[S30]`. GitHub CLI (`gh`) enables direct mining of lockfiles, Dependabot PRs, and release timelines.
- **Frontier Map (Inferences):**
  - *High-Popularity:* Multi-ecosystem (PyPI / npm / Cargo) transitive vulnerability persistence and disclosure-to-remediation lag studies via `osv.dev` + GitHub mining.
  - *Medium-Popularity:* **AI/ML Library Supply-Chain Fragility**—auditing transitive CVE exposure and version-pinning decay specifically across top Hugging Face / GitHub AI agent & scientific Python repos.
  - *Low-Popularity Hidden Gem:* **OSV Advisory Boundary & Yanked-Release Mismatch**—comparing `osv.dev` affected version ranges against PyPI JSON release metadata and yanked versions to quantify false-negative/false-positive exposure rates in automated SCA scanners.

### Domain 4: Science-of-Science, Bibliometrics & Knowledge Graph Dynamics
- **Verified Facts:**
  - `OpenAlex` indexes `295,682,121` works and `91,765` retracted works (`2026-11-26` live probe), supports `include_pulled=true`, and complements `Crossref` (`189,217,791` works) `[S21][S22]`.
  - Hauschke & Nazarovets (`arXiv:2403.13339`) uncovered `is_retracted` boolean consolidation errors in OpenAlex (Dec 2023–Mar 2024) despite accurate Crossref source metadata `[S11]`.
  - Thelwall & Jiang (`arXiv:2502.18427`) benchmarked OpenAlex citation indicators for research quality evaluation `[S12]`; Cabezas-Clavijo & Sánchez-Pita (`arXiv:2610.11684`) tracked post-delisting trajectories of Scopus-discontinued journals in OpenAlex `[S13]`.
- **Frontier Map (Inferences):**
  - *High-Popularity:* Post-retraction "zombie citation" diffusion networks and AI/paper-mill anomaly detection across OpenAlex + Crossref.
  - *Medium-Popularity:* **Preprint-to-Journal Retraction Propagation Lag**—tracking how long retracted journal versions remain uncaught or unlinked on arXiv/OpenAlex duplicate work records (`ids.arxiv` vs. `doi`).
  - *Low-Popularity Hidden Gem:* **Bibliometric Metadata Drift & Discontinuity Audits**—extending `arXiv:2403.13339` and `arXiv:2610.11684` to measure silent topic-reclassification, Crossref-vs-OpenAlex retraction sync lag, and "citation laundering" through delisted or hijacked journals using DuckDB + NetworkX.

### Domain 5: Quantitative Economics, Public Policy, Climate & Geospatial Data Science
- **Verified Facts:**
  - `SEC EDGAR` (`data.sec.gov/api/xbrl/companyfacts/`) serves structured XBRL 10-K/10-Q firm fundamentals cleanly via `httpx` with a descriptive `User-Agent` `[S33]`. Recent arXiv work (`arXiv:2606.27525`) demonstrates empirical U.S. metro/SEC 10-K econometric pipelines `[S17]`.
  - `Open-Meteo Historical Weather API` provides gridded historical daily/hourly temperature and precipitation without an API key `[S32]` (unlike `NOAA CDO v2`, which returned HTTP 400 without a token `[S41]`).
  - `World Bank API v2` exposes country-year macroeconomic indicators without authentication `[S31]`.
- **Frontier Map (Inferences):**
  - *High-Popularity:* Difference-in-Differences (DiD) and event-study natural experiments linking extreme weather shocks (Open-Meteo) to firm financial/risk disclosures (SEC EDGAR) or macro development outcomes (World Bank).
  - *Medium-Popularity:* **XBRL Accounting Tag Drift & Regulatory Shock Timing**—testing how staggered SEC XBRL taxonomy updates affect automated corporate climate/risk metric extraction across S&P/Russell firms.
  - *Low-Popularity Hidden Gem:* **Reanalysis-vs-Station Measurement Error in Climate Econometrics**—quantifying attenuation bias when researchers use gridded Open-Meteo reanalysis vs. NOAA weather station observations in county/city panel regressions (`Statsmodels` / `DuckDB`).

### Domain 6: Algorithms, Combinatorial Optimization & Symbolic/Formal Verification
- **Verified Facts:**
  - `NetworkX` (`17,424` stars) `[S36]`, `SymPy` (`15,130` stars) `[S37]`, `tsplib95` `[S35]`, and the `11th DIMACS Implementation Challenge` `[S34]` provide a zero-GPU, deterministic combinatorial and symbolic testbed.
  - Recent arXiv literature includes *Peppy* (`arXiv:2609.35762`, SymPy-backed tight convergence proof workflows) `[S18]`, *Scone* (`arXiv:2611.25273`, symmetry-aware graph coloring optimization) `[S19]`, and phase transitions in random graph isomorphism (`arXiv:2410.00214`) `[S20]`.
- **Frontier Map (Inferences):**
  - *High-Popularity:* Heuristic scaling laws and phase-transition boundaries on TSPLIB / DIMACS / planted SAT/MIS/Graph-Coloring benchmarks.
  - *Medium-Popularity:* **LLM-Generated vs. SymPy-Verified Algorithm Invariants**—systematically testing where LLM-proposed combinatorial bounds, closed-form recurrences, or SDP/LP relaxations fail exact `SymPy` symbolic verification.
  - *Low-Popularity Hidden Gem:* **Graph Symmetry & Order-Sensitivity Bias in Greedy/Local-Search Heuristics**—measuring how vertex-relabelling permutations and automorphism group size affect `NetworkX` approximation algorithms (MIS, vertex cover, coloring) on DIMACS/synthetic graphs near critical density thresholds.

---

## 3. Portfolio Prioritization Best Practices & The RBA-Lab 100-Point Topic-Selection Framework

### 3.1 Evidence-Based Synthesis of Prioritization Frameworks
- **Verified Facts from Literature:**
  - **DARPA Heilmeier Catechism `[S01]`:** Eight qualitative gates requiring jargon-free objective clarity, explicit baseline limits, mechanism of novelty, stakes ("Who cares?"), risk mitigation, cost/schedule realism, and **quantitative Midterm and Final "exams" (Go/No-Go gates)**.
  - **NIH/NSF & Management Matrices:** NIH/NSF balance portfolios across high-risk/transformative vs. foundational/early-win projects; individual labs adapt the **Eisenhower Matrix** (protecting Quadrant 2 deep hypothesis/analysis work from Quadrant 3 urgent busywork) and **RICE scoring** ($\text{Reach} \times \text{Impact} \times \text{Confidence} / \text{Effort}$) to prevent speculative moonshots from starving tractable studies.
  - **Empirical AI-Research Selection Traps (`HindSight` `arXiv:2603.15164`, `AI Idea Bench` `arXiv:2504.14191`, `HypoGen` `arXiv:2504.12976`) `[S02][S03][S04]`:**
    1. **Novelty–Impact Inversion:** `HindSight` documents that static LLM judges negatively correlate with real-world future citation impact ($\rho \approx -0.29$) because they over-reward buzzword-heavy novelty that fails execution `[S02]`.
    2. **Assumption-Flip Grounding:** `HypoGen` structures hypotheses via a **Bit-Flip-Spark** schema (explicitly naming the conventional assumption being flipped and the reasoning chain) `[S04]`.
    3. **Time-Split / Leakage Discipline:** `AI Idea Bench` and `HindSight` enforce strict temporal cutoffs to block hindsight/memorization leakage `[S02][S03]`.

### 3.2 Mandatory Hard Kill-Gates (Pass/Fail Pre-Screen) (Inference / Recommendation)
A candidate topic is **immediately disqualified** (score = 0, do not proceed) if it fails **any** of the following 6 Kill-Gates:
1. **KG-1 (Zero-CUDA & RAM Ceiling):** Requires local GPU training/inference, Docker containers, `pdflatex`, or $>12\text{ GB}$ peak in-memory working set (must fit DuckDB out-of-core + Ryzen 5 5600 CPU).
2. **KG-2 (Programmatic Data Determinism):** Relies on paywalled, scraping-blocked, CAPTCHA-gated, or non-archived data where primary endpoints cannot be cached to immutable Parquet/JSONL locally.
3. **KG-3 (Falsifiability & Negative Control):** Lacks an explicit null hypothesis ($H_0$) and at least one quantitative negative control (placebo group, permutation test, synthetic null, or pre-treatment parallel trends).
4. **KG-4 (Contamination & Leakage Isolation):** Cannot prevent Search-Time Contamination `[S07]` or train/test temporal leakage (if evaluating LLMs/agents, must enforce timestamp cutoffs or synthetic/held-out perturbations).
5. **KG-5 (Legal, ToS & Ethics Compliance):** Violates API rate limits/ToS (e.g., missing SEC EDGAR `User-Agent`), involves PII/deanonymization, or performs offensive exploit generation.
6. **KG-6 (Midterm Exam Viability):** Cannot produce a quantitative Go/No-Go pilot validation check on a 5–10% subsample within 24 hours (Quick-Win) or 72 hours (Flagship).

### 3.3 The 100-Point Weighted Topic-Selection Rubric (Inference / Recommendation)

$$\text{Total Score} = N_{20} + E_{25} + T_{25} + D_{15} + L_{15} \in [0, 100]$$

| Criterion | Weight | 0% Anchor (Fail / Weak) | 50% Anchor (Adequate) | 100% Anchor (Exceptional) |
| :--- | :---: | :--- | :--- | :--- |
| **1. Scientific Novelty & Assumption-Flip ($N_{20}$)** | **20** | Redundant replication of well-known finding; buzzword recombination only. | Extends known method to a new release/cohort (e.g., ChEMBL 37, GTEx v11). | Explicit **Bit-Flip-Spark** `[S04]`: overturns a documented assumption or uncovers a hidden measurement/systemic artifact. |
| **2. Empirical Rigor & Falsifiability ($E_{25}$)** | **25** | Observational correlation only; no control group or statistical power check. | Single baseline comparison + standard hypothesis test ($p$-values/CIs). | Multi-arm negative controls, placebo/permutation tests, effect-size CIs, and pre-registered Midterm/Final exams `[S01]`. |
| **3. Hardware & Tool Tractability ($T_{25}$)** | **25** | Fragile dependencies, heavy compute, or manual steps blocking automation. | Fits CPU/15.9 GB RAM with moderate runtime (days) or minor API pagination. | Native Python 3.12 + DuckDB/SciPy/NetworkX/SymPy execution; automated `pytest` verification; clear wall-clock budget. |
| **4. Data Completeness & API Determinism ($D_{15}$)** | **15** | High-churn or unstable API (e.g., uncached 503-prone source) with high missingness. | Stable REST API with pagination/rate-limit handling and partial missingness. | Immutable versioned snapshots/APIs (`ChEMBL_37`, `GTEx v11`, `OSV`, `OpenAlex`) with deterministic IDs & local caching. |
| **5. Downstream Leverage & Portfolio Fit ($L_{15}$)** | **15** | One-off narrow result with zero reusable code or dataset artifact. | Produces a clean reproducible script + niche domain insight. | Releases reusable benchmark/audit pipeline, cross-domain methodology, or reusable dataset artifact ("Who cares?" `[S01]`). |

**Decision Thresholds & Portfolio Allocation Rules:**
- **$\ge 80$ pts — Flagship Priority:** Greenlight for full multi-agent study execution (requires passing Midterm Exam at 30% budget).
- **$65\text{–}79$ pts — Quick-Win Sprint:** Greenlight if scope is $\le 3$ days and fills a domain/popularity gap in the lab portfolio.
- **$50\text{–}64$ pts — Incubator / Reframe:** Hold; revise hypothesis or strengthen negative controls before committing compute.
- **$< 50$ pts — Reject:** Archive with post-mortem.
- **Anti-Bias Calibration Protocol (Countering `HindSight` Inversion `[S02]`):** Never score $N_{20}$ using raw LLM enthusiasm. Require (a) a negative OpenAlex/arXiv literature-overlap query proving the exact hypothesis is untested, and (b) explicit identification of the *failure mode* that could falsify $H_1$ (`AgentDebug`/Heilmeier Risk Rule).

---

## 4. Twelve Candidate Research Topics Across 6 Domains & 3 Popularity Tiers

> **Note:** Exact APIs, endpoints, datasets, and tool dependencies below are **Verified Facts** (`[S01]`–`[S41]`). All **Illustrative Rubric Scores** and **Estimated Runtimes** are **Inferences / Preliminary Estimates** pending live Midterm Exam pilot checks.

### Portfolio Matrix Overview

| ID | Domain | Short Title | Scope | Popularity Tier | Primary Verified APIs / Tools | Est. Score *(Inference)* |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **T01** | Comp. Bio | Drug-Repurposing Triangulation: GTEx v11 + STRING v12.5 + ChEMBL 37 | Flagship | **High** | GTEx API v2, STRING v12.5, ChEMBL 37, RDKit | **82** |
| **T02** | Comp. Bio | Dark-Target Assay Variance & Low-pLDDT Promiscuity Audit | Quick-Win | **Low (Gem)** | ChEMBL 37, AlphaFold DB v6, RCSB PDB, RDKit | **84** |
| **T03** | AI/ML Agents | AgentErrorBench Verifier Blindspots Across Cheap vs. Frontier Judges | Quick-Win | **High** | `ulab-uiuc/AgentDebug` (`arXiv:2509.25370`), `agy` CLI | **81** |
| **T04** | AI/ML Agents | Measuring Search-Time Contamination in Live Web-Search Benchmarks | Flagship | **Medium** | `arXiv:2508.13180` protocol, Hugging Face API, Playwright/search | **79** |
| **T05** | SE / Security | Transitive Vulnerability Exposure & Pinning Decay in AI/Agent Python Repos | Flagship | **High** | `osv.dev` API, `gh` CLI, PyPI JSON (`arXiv:2507.18075`) | **86** |
| **T06** | SE / Security | OSV Advisory Boundary vs. PyPI Yanked-Release Coverage Audit | Quick-Win | **Low (Gem)** | `osv.dev` API, PyPI JSON API, DuckDB | **83** |
| **T07** | Sci-of-Sci | Post-Retraction "Zombie Citation" Half-Life in AI vs. Biomed (2020–2026) | Flagship | **High** | OpenAlex (`is_retracted:true`, `include_pulled=true`), Crossref | **88** |
| **T08** | Sci-of-Sci | Crossref-to-OpenAlex Retraction Sync Lag & Preprint Unlinked Exposure | Quick-Win | **Medium** | OpenAlex API, Crossref API, `arXiv:2403.13339` baseline | **85** |
| **T09** | Econ / Climate | Climate Heat-Shock Impacts on Firm CapEx & Risk Disclosures (DiD) | Flagship | **Medium** | Open-Meteo Archive API, SEC EDGAR XBRL API, World Bank | **80** |
| **T10** | Econ / Climate | Reanalysis vs. Station Attenuation Bias in Temperature Econometrics | Quick-Win | **Low (Gem)** | Open-Meteo Archive API, NOAA CDO v2 (free token), Statsmodels | **78** |
| **T11** | Algorithms | Vertex-Permutation & Automorphism Sensitivity in Greedy/MIS Heuristics | Quick-Win | **Low (Gem)** | NetworkX, 11th DIMACS instances, `tsplib95` | **84** |
| **T12** | Algorithms | Automated SymPy Verification of LLM-Proposed Convergence & Graph Bounds | Flagship | **Medium** | SymPy, NetworkX, `arXiv:2609.35762` / `arXiv:2611.25273`, `agy` | **81** |

---

### Detailed Candidate Topic Specifications

#### T01. Drug-Repurposing Triangulation Across GTEx v11, STRING v12.5, and ChEMBL 37
- **Domain / Scope / Tier:** Computational Biology | **Flagship (2–3 weeks)** | **High-Popularity**
- **Verified Datasets & APIs:** `GTEx Portal API v2` (`gtex_v11`, 50 eQTL tissues) `[S25]`, `STRING DB v12.5` (`string-db.org/api/`) `[S29]`, `ChEMBL_37` (`ebi.ac.uk/chembl/api/data/`) `[S24]`, `RDKit` `[S38]`, `NetworkX` `[S36]`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Approved/clinical-stage ChEMBL_37 drugs whose targets lie within 1–2 high-confidence STRING v12.5 edges of GTEx v11 tissue-specific eQTL/co-expression modules exhibit significantly higher odds of documented off-label/repurposing clinical trials or secondary ChEMBL indications than degree-matched random drugs.
  - $H_0$: Network proximity on GTEx+STRING has no predictive lift (AUROC $\le 0.50$ / OR $\approx 1$) over target-degree-matched random pairings.
- **Negative Control:** Degree- and target-family-preserving rewiring of the STRING network (100 configuration-model permutations) + decoy compounds matched on RDKit molecular weight and Lipinski properties.
- **Hardware & Tool Fit:** Zero CUDA required; subgraph extraction (e.g., 5–10 disease tissues, $<20\text{K}$ human protein nodes) fits easily in NetworkX + DuckDB within 15.9 GB RAM.
- **Failure Modes & Mitigations:** Literature ascertainment bias (well-studied hubs like TP53 dominate ChEMBL); mitigate via degree-stratified regression and temporal split (predicting post-2022 ChEMBL indications from pre-2022 networks).
- **Illustrative Rubric Score (Inference):** $N_{20}=14,\; E_{25}=22,\; T_{25}=20,\; D_{15}=13,\; L_{15}=13 \implies \mathbf{82/100}$.

#### T02. Dark-Target Assay Variance & Low-pLDDT Promiscuity Audit in ChEMBL 37 + AlphaFold DB v6
- **Domain / Scope / Tier:** Computational Biology | **Quick-Win (2–3 days)** | **Low-Popularity Hidden Gem**
- **Verified Datasets & APIs:** `ChEMBL_37` `[S24]`, `AlphaFold DB` (`latestVersion=6`) `[S23]`, `RCSB PDB` (`data.rcsb.org`) `[S27]`, `RDKit` `[S38]`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Human single-protein targets in ChEMBL_37 lacking experimental RCSB PDB structures and having high fractions of low-confidence AlphaFold residues (`pLDDT < 70`) exhibit systematically higher inter-assay $IC_{50}/K_i$ variance and elevated pan-assay promiscuity (fraction of frequent-hitter Murcko scaffolds) compared to PDB-resolved, high-pLDDT (`> 90`) targets.
  - $H_0$: Inter-assay activity variance and scaffold promiscuity do not differ systematically by PDB resolution or AlphaFold pLDDT disorder fraction after controlling for assay count and target family.
- **Negative Control:** Within-target comparison of ChEMBL assays flagged as biochemical binding vs. cell-based phenotypic (where structural disorder should not drive binding-pocket variance identically), plus permutation of pLDDT labels within protein families.
- **Hardware & Tool Fit:** Pure REST queries for ~3,000–5,000 human UniProt targets + DuckDB aggregation + RDKit Murcko scaffold counts; runs in $<2$ hours on Ryzen 5 5600.
- **Failure Modes & Mitigations:** Assay-type confounding (biochemical vs. functional) and duplicate publication entries in ChEMBL; mitigate by deduplicating by `document_chembl_id` and stratifying by `assay_type`.
- **Illustrative Rubric Score (Inference):** $N_{20}=18,\; E_{25}=21,\; T_{25}=23,\; D_{15}=12,\; L_{15}=10 \implies \mathbf{84/100}$.

#### T03. AgentErrorBench Verifier Blindspots: Cheap vs. Frontier Judges on Multi-Step Tool Traces
- **Domain / Scope / Tier:** AI/ML Agents & Evaluation | **Quick-Win (2–3 days)** | **High-Popularity**
- **Verified Datasets & APIs:** `ulab-uiuc/AgentDebug` / `AgentErrorBench` (`arXiv:2509.25370`) `[S05][S06]`, `agy` multi-model CLI, `SciPy`/`Statsmodels`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Small/cheap API verifier models exhibit non-uniform error localization across the `AgentErrorTaxonomy`—achieving high recall on explicit syntax/tool-schema violations while suffering $>25\%$ recall drop on silent state-management and premature-termination errors compared to human-annotated root-cause steps in `AgentErrorBench`.
  - $H_0$: Verifier localization F1 is invariant across `AgentErrorTaxonomy` error classes once trajectory length is controlled.
- **Negative Control:** Synthetic label-shuffled error steps and truncated trajectories (removing the decisive error step) to measure false-positive localization rate (hallucinated error attribution).
- **Hardware & Tool Fit:** Zero local GPU needed; evaluates static public `AgentErrorBench` JSON traces via `agy` API calls with strict token budgets and `Statsmodels` mixed-effects modeling.
- **Failure Modes & Mitigations:** Judge prompt sensitivity and JSON-parsing failures; mitigate with Pydantic schema validation and 3-seed temperature-0/0.2 runs.
- **Illustrative Rubric Score (Inference):** $N_{20}=15,\; E_{25}=21,\; T_{25}=22,\; D_{15}=12,\; L_{15}=11 \implies \mathbf{81/100}$.

#### T04. Quantifying Search-Time Contamination (STC) Across Public Agent Benchmarks
- **Domain / Scope / Tier:** AI/ML Agents & Evaluation | **Flagship (2 weeks)** | **Medium-Popularity**
- **Verified Datasets & APIs:** STC protocol (`arXiv:2508.13180`) `[S07]`, `Hugging Face Hub Datasets API` `[S39]`, `GitHub` (`gh search code`), Playwright / web search, `DuckDB`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Stratified samples of public reasoning/QA benchmarks hosted on Hugging Face exhibit measurable Search-Time Contamination ($>15\%$ verbatim or answer-adjacent retrieval hits under standard web search queries), and benchmarks with higher STC rates show significantly larger accuracy gaps between search-enabled vs. search-disabled small API models (`SupportChain`-style reader baselines `[S09]`).
  - $H_0$: Search-enabled accuracy gains are uncorrelated with verbatim benchmark exposure on public web/HF indices.
- **Negative Control:** Freshly synthesized/paraphrased isomorphic variants (entity/number swaps) of the exact same benchmark items, which cannot exist on the open web prior to evaluation.
- **Hardware & Tool Fit:** CPU + Playwright/API retrieval + `agy` inference; zero local GPU weights required.
- **Failure Modes & Mitigations:** Rate limiting on web/GitHub code search; mitigate via exponential backoff, local DuckDB caching, and deterministic query templates.
- **Illustrative Rubric Score (Inference):** $N_{20}=17,\; E_{25}=22,\; T_{25}=18,\; D_{15}=10,\; L_{15}=12 \implies \mathbf{79/100}$.

#### T05. Transitive Vulnerability Exposure & Pinning Decay in AI/Agent Python Repositories
- **Domain / Scope / Tier:** Software Engineering & Cybersecurity | **Flagship (2–3 weeks)** | **High-Popularity**
- **Verified Datasets & APIs:** `OSV.dev API` (`api.osv.dev`) `[S30]`, `GitHub CLI` (`gh`) for mining `pyproject.toml` / `requirements.txt` / lockfiles, PyPI JSON API, `PyPitfall` (`arXiv:2507.18075`) `[S14]`, `PatchRisk` (`arXiv:2609.13719`) `[S15]`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Rapidly growing AI-agent/LLM Python repositories on GitHub exhibit significantly shorter median dependency-pinning strictness and slower CVE remediation lag (time from OSV advisory publication to lockfile/manifest patch) than mature non-AI scientific Python repositories of comparable star count and contributor size.
  - $H_0$: AI-agent and non-AI scientific Python repositories show identical transitive CVE exposure half-lives after controlling for dependency graph depth and repository age.
- **Negative Control:** Star- and age-matched non-AI scientific Python repositories (e.g., plotting, bioinformatics, numerical utilities) + placebo advisory dates shifted $-180$ days prior to actual CVE disclosure.
- **Hardware & Tool Fit:** `gh` + async `httpx` to PyPI/OSV + NetworkX dependency DAG construction + DuckDB survival/Kaplan-Meier analysis (`SciPy`/`Statsmodels`); zero GPU/Docker.
- **Failure Modes & Mitigations:** GitHub API rate limits and unpinned `>=` resolver ambiguity; mitigate via `gh` GraphQL batching and explicit min/latest-allowed version resolution bounds.
- **Illustrative Rubric Score (Inference):** $N_{20}=16,\; E_{25}=22,\; T_{25}=22,\; D_{15}=13,\; L_{15}=13 \implies \mathbf{86/100}$.

#### T06. OSV Advisory Version-Boundary vs. PyPI Yanked-Release Coverage Audit
- **Domain / Scope / Tier:** Software Engineering & Cybersecurity | **Quick-Win (2–3 days)** | **Low-Popularity Hidden Gem**
- **Verified Datasets & APIs:** `OSV.dev` PyPI advisories (`osv.dev`) `[S30]`, PyPI JSON metadata (`pypi.org/pypi/<pkg>/json`), `DuckDB`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: A non-trivial fraction ($>5\%$) of PyPI advisories in `osv.dev` contain version-range boundary discrepancies against PyPI's actual release/yanked-version timeline (e.g., missing pre-release tags, yanked intermediate builds, or unclosed upper bounds), creating systematic false-negative or false-positive alerts in deterministic SCA resolution.
  - $H_0$: `osv.dev` PyPI affected-version ranges match PyPI's canonical PEP 440 release and yank records with $<1\%$ boundary discrepancy.
- **Negative Control:** Packages with single-commit exact-version patches and explicit `fixed` tags vs. multi-branch backported releases (where boundary errors should concentrate).
- **Hardware & Tool Fit:** Pure JSON/PEP 440 version-set arithmetic in Python 3.12 + DuckDB; handles thousands of advisories in minutes on 6C/12T CPU.
- **Failure Modes & Mitigations:** Non-standard version strings predating PEP 440; mitigate using `packaging.version` strict parser with logged fallback bucket.
- **Illustrative Rubric Score (Inference):** $N_{20}=18,\; E_{25}=20,\; T_{25}=23,\; D_{15}=12,\; L_{15}=10 \implies \mathbf{83/100}$.

#### T07. Post-Retraction "Zombie Citation" Half-Life in AI/CS vs. Biomedicine (2020–2026)
- **Domain / Scope / Tier:** Science-of-Science & Bibliometrics | **Flagship (2–3 weeks)** | **High-Popularity**
- **Verified Datasets & APIs:** `OpenAlex API` (`is_retracted:true`, `include_pulled=true`; `91,765` retracted works verified) `[S21]`, `Crossref REST API` `[S22]`, `DuckDB`, `Statsmodels`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Controlling for Time-to-Retraction (TTR) and publisher mass-retraction waves, retracted Computer Science / AI papers continue to accrue post-retraction citations ("zombie citations") at a higher relative hazard rate than retracted Biomedical papers, driven by preprint (arXiv) shadow versions lacking synchronized retraction banners.
  - $H_0$: Post-retraction citation decay curves do not differ between AI/CS and Biomedicine after matching on pre-retraction citation velocity and TTR.
- **Negative Control:** Non-retracted propensity-score-matched papers (matched on publication year, primary topic, journal/venue, and pre-retraction citation trajectory) assigned placebo retraction dates.
- **Hardware & Tool Fit:** OpenAlex cursor pagination via `httpx` -> Parquet -> DuckDB survival curves & Cox/DiD regressions; ideal for 15.9 GB RAM out-of-core processing.
- **Failure Modes & Mitigations:** OpenAlex `is_retracted` boolean consolidation artifacts documented in `arXiv:2403.13339` `[S11]`; mitigate by cross-verifying every sampled retraction against Crossref `update-to` / `assertion` metadata.
- **Illustrative Rubric Score (Inference):** $N_{20}=17,\; E_{25}=23,\; T_{25}=21,\; D_{15}=13,\; L_{15}=14 \implies \mathbf{88/100}$.

#### T08. Crossref-to-OpenAlex Retraction Sync Lag & Preprint Unlinked Exposure Audit
- **Domain / Scope / Tier:** Science-of-Science & Bibliometrics | **Quick-Win (2–3 days)** | **Medium-Popularity**
- **Verified Datasets & APIs:** `OpenAlex API` `[S21]`, `Crossref API` `[S22]`, `arXiv:2403.13339` baseline `[S11]`, `DuckDB`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Even after the 2024 OpenAlex `is_retracted` fix (`arXiv:2403.13339`), measurable divergence persists between Crossref retraction assertions and OpenAlex `is_retracted` / arXiv-linked sibling records, especially for 2024–2026 mass-retracted conference/special-issue DOIs.
  - $H_0$: Crossref and OpenAlex retraction states show $>99\%$ concordance and $<7$-day propagation lag across 2024–2026 cohorts.
- **Negative Control:** Random sample of 1,000 non-retracted Crossref DOIs matched by ISSN and year to measure baseline false-positive retraction flagging rate.
- **Hardware & Tool Fit:** Lightweight API cross-join on 2,000–5,000 DOIs; executes in $<3$ hours on CPU.
- **Failure Modes & Mitigations:** Crossref polite-pool throttling; mitigate with `mailto:` header and local JSONL checkpointing.
- **Illustrative Rubric Score (Inference):** $N_{20}=16,\; E_{25}=22,\; T_{25}=24,\; D_{15}=13,\; L_{15}=10 \implies \mathbf{85/100}$.

#### T09. Extreme Heat-Shock Impacts on Firm CapEx & Risk Disclosures (SEC EDGAR + Open-Meteo DiD)
- **Domain / Scope / Tier:** Quantitative Economics & Climate | **Flagship (2–3 weeks)** | **Medium-Popularity**
- **Verified Datasets & APIs:** `SEC EDGAR XBRL API` (`data.sec.gov/api/xbrl/companyfacts/`) `[S33]`, `Open-Meteo Historical Weather API` `[S32]`, `World Bank API` `[S31]`, `Statsmodels`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Public U.S. physical-asset firms (manufacturing/utilities/logistics) headquartered or heavily exposed in regions experiencing $>95\text{th}$-percentile summer heat anomalies (`Open-Meteo` daily $T_{\max}$) exhibit statistically significant increases in subsequent-quarter capital expenditure volatility and climate-risk keyword frequency in 10-K filings compared to unexposed same-sector peers (Staggered Difference-in-Differences).
  - $H_0$: Local extreme heat anomalies produce zero detectable DiD treatment effect on firm CapEx/revenue ratios or 10-K risk-section length.
- **Negative Control:** Placebo treatment timing ($t - 2$ years before actual heatwave) + asset-light software/SaaS firms located in the exact same treated counties (placebo industry control).
- **Hardware & Tool Fit:** Pure REST API ingestion + DuckDB panel assembly + `Statsmodels` two-way fixed effects / event-study regressions on CPU.
- **Failure Modes & Mitigations:** HQ location vs. distributed plant footprint measurement error; mitigate by restricting to single-state utilities/REITs/regional industrials or flagging multi-state exposure.
- **Illustrative Rubric Score (Inference):** $N_{20}=16,\; E_{25}=22,\; T_{25}=19,\; D_{15}=12,\; L_{15}=11 \implies \mathbf{80/100}$.

#### T10. Gridded Reanalysis vs. Station Measurement Error & Attenuation Bias in Climate Econometrics
- **Domain / Scope / Tier:** Quantitative Economics & Climate | **Quick-Win (3 days)** | **Low-Popularity Hidden Gem**
- **Verified Datasets & APIs:** `Open-Meteo Historical Weather API` `[S32]`, `NOAA CDO API v2` (free token required) `[S41]`, `World Bank API` `[S31]`, `SciPy` / `Statsmodels`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Substituting gridded reanalysis temperatures (`Open-Meteo`) for physical ground-station records (`NOAA CDO`) induces systematic spatial smoothing of tail extremes ($>35^\circ\text{C}$ days), causing measurable attenuation bias ($\ge 10\text{–}20\%$ slope compression) in non-linear degree-day econometric regressions across topographically complex U.S. counties.
  - $H_0$: Reanalysis and station temperature series yield statistically indistinguishable regression coefficients on extreme-heat day counts across elevation/coastal strata.
- **Negative Control:** Mean annual temperature in flat, homogeneous Midwest plains counties (where spatial smoothing error should approach zero).
- **Hardware & Tool Fit:** Fast tabular weather time-series comparison across ~100–200 U.S. county centroids; runs locally in minutes after NOAA token registration.
- **Failure Modes & Mitigations:** NOAA CDO token requirement `[S41]` and station missing-day gaps; mitigate by gating on $>95\%$ station completeness and matching exact UTC/local day boundaries.
- **Illustrative Rubric Score (Inference):** $N_{20}=17,\; E_{25}=21,\; T_{25}=20,\; D_{15}=10,\; L_{15}=10 \implies \mathbf{78/100}$.

#### T11. Vertex-Permutation & Automorphism Sensitivity in Greedy & Local-Search Graph Heuristics
- **Domain / Scope / Tier:** Algorithms & Combinatorial Optimization | **Quick-Win (2–3 days)** | **Low-Popularity Hidden Gem**
- **Verified Datasets & APIs:** `NetworkX` `[S36]`, `11th DIMACS Implementation Challenge` `[S34]`, `tsplib95` `[S35]`, `SciPy`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Standard deterministic tie-breaking heuristics in `NetworkX` (e.g., greedy maximum independent set, minimum-degree vertex cover, greedy graph coloring) exhibit variance in solution quality across isomorphic vertex relabellings that scales positively with graph automorphism group symmetry and peaks near random-graph density phase transitions (`arXiv:2410.00214` / `arXiv:2611.25273` context) `[S19][S20]`.
  - $H_0$: Isomorphic vertex permutations produce $<1\%$ solution-size variance across density and symmetry regimes.
- **Negative Control:** Asymmetric (rigid, trivial automorphism group) random regular graphs matched in $n$ and $m$ against planted high-symmetry graphs (e.g., Cayley/circulant/DIMACS instances).
- **Hardware & Tool Fit:** 100% local CPU (`6C/12T` multiprocessing across permutation seeds) with `NetworkX` + `SciPy`; zero external API dependency.
- **Failure Modes & Mitigations:** Exponential runtime on exact MIS/coloring for large $n$; mitigate by bounding exact ground-truth verification to $n \le 60$ or planted-clique/bipartite graphs with known optima, and measuring variance on larger DIMACS graphs ($n \le 2{,}000$).
- **Illustrative Rubric Score (Inference):** $N_{20}=17,\; E_{25}=21,\; T_{25}=25,\; D_{15}=12,\; L_{15}=9 \implies \mathbf{84/100}$.

#### T12. Automated SymPy Verification of LLM-Proposed Optimization & Graph Bounds
- **Domain / Scope / Tier:** Algorithms & Symbolic Verification | **Flagship (2 weeks)** | **Medium-Popularity**
- **Verified Datasets & APIs:** `SymPy` `[S37]`, `NetworkX` `[S36]`, *Peppy* (`arXiv:2609.35762`) `[S18]`, `agy` multi-model CLI, `DuckDB`.
- **Falsifiable Hypothesis ($H_1$ vs. $H_0$):**
  - $H_1$: Coupling `agy` candidate bound generation with an automated **SymPy symbolic counterexample & inequality falsifier** eliminates $>90\%$ of plausible-sounding algebraic/asymptotic errors in LLM-derived graph-spectral and convex-optimization convergence bounds, outperforming LLM self-critique alone (`p < 0.01`).
  - $H_0$: SymPy symbolic verification catches no more invalid bounds than pure LLM self-reflection on a curated testbed of tight vs. perturbed inequalities.
- **Negative Control:** A benchmark suite containing 50% known-valid textbook/Peppy convergence inequalities and 50% subtly corrupted inequalities (sign flips, missing Lipschitz constants, invalid domain assumptions) to measure both false-rejection and false-acceptance rates.
- **Hardware & Tool Fit:** `SymPy` symbolic simplification/SOS/numerical counterexample search on Ryzen 5 5600 CPU + `agy` API calls; zero CUDA/Docker.
- **Failure Modes & Mitigations:** SymPy `simplify()` timeouts on high-degree expressions; mitigate with per-expression 5-second timeout guards plus randomized numerical counterexample probing (`SciPy`) as a fast pre-filter.
- **Illustrative Rubric Score (Inference):** $N_{20}=17,\; E_{25}=21,\; T_{25}=20,\; D_{15}=11,\; L_{15}=12 \implies \mathbf{81/100}$.

---

## 5. Recommended RBA-Lab Initial Execution Portfolio (Inference / Recommendation)

To maximize scientific signal while validating the RBA-Lab pipeline on our Ryzen 5 5600 / 15.9 GB RAM / zero-CUDA baseline, we recommend a **Barbell Portfolio** balancing immediate Quick-Win validation against high-leverage Flagship studies:
1. **Sprint 1 (Quick-Win Validation, 2–3 days each):** Launch **T02** (*Dark-Target Assay Variance*, score 84) or **T08** (*Crossref-OpenAlex Retraction Sync Lag*, score 85) alongside **T11** (*Graph Heuristic Permutation Sensitivity*, score 84, zero external API risk) to stress-test DuckDB/NetworkX/SciPy pipelines and automated `pytest` verification gates.
2. **Sprint 2 (Flagship Anchor, 2–3 weeks):** Commit full multi-agent capacity to **T07** (*Post-Retraction Zombie Citation Half-Life*, score 88) or **T05** (*AI/Agent Python Supply-Chain Vulnerability Lag*, score 86), both scoring $\ge 85$ with ironclad negative controls and direct OpenAlex/OSV/GitHub empirical grounding.
