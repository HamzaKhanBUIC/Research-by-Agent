# RBA-Lab Topic-Selection Metrics, Kill-Gates & Ranked Portfolio

**Purpose:** Eliminate "metric hacking", buzzword-driven novelty traps (`HindSight` `arXiv:2603.15164` shows static LLM novelty judges negatively correlate with real citation impact at $\rho \approx -0.29$), and infeasible compute bets. Every study must pass **6 Hard Kill-Gates** and achieve a qualifying score on the **100-Point Institutional Rubric** before compute is committed.

---

## 1. Mandatory Hard Kill-Gates (Pass/Fail Pre-Screen)

If **any** gate below evaluates to `False`, the topic receives an immediate **`REJECT_KILL_GATE`** verdict (0 compute allocated):

| Gate ID | Name | Pass Condition |
| :--- | :--- | :--- |
| **KG-1** | **Compute & Hardware Tractability** | Executes on **Tier A** (Ryzen 5 5600 / 15.9 GB RAM + DuckDB + `agy` API inference) OR **Tier B** (ephemeral Colab GPU/TPU via `tools/colab_gpu.py` within Google AI Pro Compute Unit budget), without requiring local CUDA, Docker, or local `pdflatex`. |
| **KG-2** | **Programmatic Data Determinism** | Primary datasets/APIs are publicly accessible, ToS-compliant, and cacheable to immutable local Parquet/JSONL snapshots (no paywalls, CAPTCHA gates, or Google Scholar scraping). |
| **KG-3** | **Falsifiability & Negative Control** | Defines an explicit null hypothesis ($H_0$) and at least one quantitative negative control (placebo arm, permutation null, matched non-treated cohort, or synthetic perturbation). |
| **KG-4** | **Contamination & Leakage Isolation** | Prevents temporal leakage and Search-Time Contamination (`arXiv:2508.13180`) via strict time splits, held-out partitions, or isomorphic perturbations. |
| **KG-5** | **Prior-Art Non-Duplication** | Verified via live OpenAlex + arXiv search (never LLM memory alone) that the exact hypothesis/measurement has not already been published identically. |
| **KG-6** | **Midterm Go/No-Go Viability** | Can run a 5–10% pilot sanity check within 24h (Quick-Win) or 72h (Flagship) to confirm signal, API throughput, and data completeness (DARPA Heilmeier Midterm Exam). |

---

## 2. The 100-Point Weighted Topic-Selection Rubric

Implemented deterministically in `mcp_server/lab_core.py` (`score_research_topic`). Each axis is scored **0.0 to 10.0** using anchored definitions:

$$\text{Total Score} = 1.5\cdot\text{FutureScope} + 1.5\cdot\text{Impact} + 2.0\cdot\text{GapValidity} + 2.0\cdot\text{Tractability} + 2.0\cdot\text{Falsifiability} + 1.0\cdot\text{ProfileLeverage}$$

| Axis | Weight | 0-Point Anchor | 5-Point Anchor | 10-Point Anchor |
| :--- | :---: | :--- | :--- | :--- |
| **Future Scope** | **15%** | Dead-end one-off artifact; dataset retiring. | Active 1–2 year relevance in subfield. | Opens a multi-study research line in a fast-growing 2026+ frontier (agents, bio-atlas, AI supply chain). |
| **Scientific / Real-World Impact** | **15%** | Trivia or synthetic toy benchmark only. | Useful empirical measurement for practitioners. | Changes how researchers trust data, tools, models, or clinical/security pipelines ("Who cares?"). |
| **Unsolved Gap Validity** | **20%** | Already solved; minor hyperparameter tweak. | Extends known audit to a new 2026 release (`ChEMBL_37`, `GTEx v11`). | Explicit **Bit-Flip-Spark** (`HypoGen`): overturns an unverified assumption or exposes a hidden systemic flaw. |
| **Agent-Capability Tractability** | **20%** | Brittle scraping, missing keys, or >16 GB RAM OOM. | Runs in 1–2 weeks with clean batching/pagination. | Pure Python 3.12 + DuckDB/SciPy/NetworkX/SymPy; fast deterministic `pytest` checks; zero-CUDA fit. |
| **Empirical Falsifiability** | **20%** | Pure correlation; no baseline or control arm. | Single baseline + standard hypothesis test. | Multi-arm negative controls, permutation/placebo tests, BH-FDR correction, and clear falsification criteria. |
| **Profile & Publication Leverage** | **10%** | Narrow script with no reusable artifact. | Clean repo + technical report. | High-visibility Overleaf manuscript + reusable open dataset/audit tool for GitHub & Google Scholar profile. |

### Decision Verdicts
- **$\ge 80.0$ pts:** `APPROVE_PRIORITY` — Flagship or Priority Quick-Win; schedule immediately.
- **$65.0\text{–}79.9$ pts:** `APPROVE_BACKLOG` — Validated candidate; queue for next slot or portfolio balancing.
- **$50.0\text{–}64.9$ pts:** `REVISE` — Strengthen negative controls, sharpen Bit-Flip-Spark, or narrow scope.
- **$< 50.0$ pts or any Kill-Gate = False:** `REJECT` / `REJECT_KILL_GATE` — Archive with rationale.

---

## 3. Popularity-Tier Portfolio Strategy ("The Barbell Portfolio")

To build a standout research profile without chasing overcrowded hype or obscure dead ends, RBA-Lab balances studies across three Popularity Tiers:
1. **High-Popularity / High-Visibility (~35%):** Core debates where large communities care (`Zombie Citations`, `AI/Agent CVE Supply Chain`, `AgentErrorBench Verifier Blindspots`), differentiated by superior causal/negative-control rigor.
2. **Medium-Popularity / Underserved Bottleneck (~35%):** Recognized infrastructure gaps lacking systematic quantification (`Crossref-OpenAlex Sync Lag`, `LLM Bound Verification via SymPy`, `Search-Time Contamination`, `Heat-Shock XBRL DiD`).
3. **Low-Popularity / Hidden-Gem Frontier (~30%):** Uncrowded niches with zero-crowd first-mover advantage (`Dark-Target Assay Variance in ChEMBL 37 + AlphaFold v6`, `OSV vs. PyPI Yanked-Release Mismatch`, `Graph Symmetry Permutation Bias`).

---

## 4. Ranked Candidate Research Portfolio (Initial Top 10)

All 10 topics below pass **KG-1 through KG-6** based on live `2026-11-26` API probes ([`track_5_domains_and_metrics.md`](../meta_research/tracks/track_5_domains_and_metrics.md)). *Scores below are computed using the unified 6-axis formula (preliminary expert calibration pending Midterm pilots):*

| Rank | ID | Topic Title | Domain | Scope | Popularity Tier | Verified APIs / Tools | Score |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- | :---: |
| **1** | **T07** | **Post-Retraction "Zombie Citation" Half-Life in AI/CS vs. Biomedicine (2020–2026)** | Sci-of-Sci | Flagship (2–3w) | **High** | OpenAlex (`91,765` retracted), Crossref (`82,153`), DuckDB, Statsmodels | **89.0** |
| **2** | **T05** | **Transitive Vulnerability Exposure & Pinning Decay in AI/Agent Python Repos** | SE / Security | Flagship (2–3w) | **High** | `OSV.dev`, `gh` CLI, PyPI JSON, NetworkX, DuckDB | **87.0** |
| **3** | **T08** | **Crossref-to-OpenAlex Retraction Sync Lag & Unlinked Preprint Exposure** | Sci-of-Sci | Quick-Win (2–3d) | **Medium** | OpenAlex API, Crossref API, DuckDB | **85.5** |
| **4** | **T02** | **Dark-Target Assay Variance & Low-pLDDT Promiscuity Audit (ChEMBL 37 + AlphaFold v6)** | Comp. Bio | Quick-Win (2–3d) | **Low (Gem)** | ChEMBL 37, AlphaFold DB v6, RCSB PDB, RDKit | **85.0** |
| **5** | **T11** | **Vertex-Permutation & Automorphism Sensitivity in Greedy Graph Heuristics** | Algorithms | Quick-Win (2–3d) | **Low (Gem)** | NetworkX, 11th DIMACS, `tsplib95`, SciPy | **84.5** |
| **6** | **T06** | **OSV Advisory Version-Boundary vs. PyPI Yanked-Release Coverage Audit** | SE / Security | Quick-Win (2–3d) | **Low (Gem)** | `OSV.dev`, PyPI JSON, `packaging.version`, DuckDB | **84.0** |
| **7** | **T03** | **AgentErrorBench Verifier Blindspots: Cheap vs. Frontier Judges on Tool Traces** | AI/ML Agents | Quick-Win (2–3d) | **High** | `AgentErrorBench` (`arXiv:2509.25370`), `agy` CLI, Statsmodels | **83.0** |
| **8** | **T12** | **Automated SymPy Falsification of LLM-Proposed Optimization & Graph Bounds** | Algorithms | Flagship (2w) | **Medium** | SymPy, NetworkX, `agy` CLI, DuckDB | **82.0** |
| **9** | **T01** | **Drug-Repurposing Triangulation Across GTEx v11, STRING v12.5 & ChEMBL 37** | Comp. Bio | Flagship (2–3w) | **High** | GTEx API v2, STRING v12.5, ChEMBL 37, RDKit | **81.5** |
| **10** | **T09** | **Extreme Heat-Shock Impacts on Firm CapEx & 10-K Risk Disclosures (DiD)** | Econ / Climate | Flagship (2–3w) | **Medium** | SEC EDGAR XBRL, Open-Meteo Archive, Statsmodels | **80.5** |

*(Additional valid candidates `T04` Search-Time Contamination [Medium, Flagship] and `T10` Reanalysis vs. Station Attenuation Bias [Low-Gem, Quick-Win, requires free NOAA CDO token] sit in the extended backlog in Track 5.)*
