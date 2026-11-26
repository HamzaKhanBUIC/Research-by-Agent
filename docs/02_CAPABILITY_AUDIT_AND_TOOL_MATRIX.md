# RBA-Lab Capability Audit & Tool Matrix

**Audit Date:** `2026-11-26`  
**Host Environment:** Windows (`c:\Users\Hamza Imran\Desktop\Research by Ai Agents`)

---

## 1. Local Hardware & Software Profile (Verified)

| Component | Verified Specification | Operational Implication for RBA-Lab |
| :--- | :--- | :--- |
| **CPU** | AMD Ryzen 5 5600 (6 Cores / 12 Threads) | Strong for concurrent async `httpx` I/O, `NetworkX` graphs ($\le 10^6$ edges), `SciPy`/`Statsmodels`, `SymPy`, and `RDKit`. |
| **RAM** | 15.9 GB Physical RAM | Keep live Pandas DataFrames $\le 4\text{ GB}$; use **DuckDB** out-of-core Parquet/JSONL streaming for $10^5$–$10^7$ row cohorts. |
| **GPU** | AMD Radeon RX 9060 XT (No NVIDIA CUDA) | **Local PyTorch/JAX CUDA = Zero.** No local LLM fine-tuning or AlphaFold weights locally; offload to Colab/Kaggle or use precomputed DBs/APIs. |
| **Python Runtime** | `Python 3.12.13` via `uv` (`C:\Users\Hamza Imran\.local\bin\uv.exe`) | **Pitfall:** Bare `python`/`python3` hits the WindowsApps stub and fails. Always invoke `uv run --python 3.12 ...` or `.venv\Scripts\python.exe`. |
| **Installed Lab Packages** | `mcp 2.3.0`, `httpx`, `pydantic`, `pypdf`, `beautifulsoup4`, `numpy`, `scipy`, `pandas`, `matplotlib`, `seaborn`, `statsmodels`, `scikit-learn`, `networkx`, `sympy`, `duckdb`, `pytest`, `ruff` | Full scientific, statistical, graph, symbolic, plotting, PDF-parsing, and MCP stack verified in `.venv`. |
| **CLI Tools** | `agy`, `git`, `gh` (authenticated as `HamzaKhanBUIC`), `node`/`npm`/`npx`, `uv`/`uvx`, `ffmpeg`, `claude` | Missing locally: `docker`, `pdflatex`, `tectonic`, `pandoc`, `jq`, `rg`, `Rscript`, `julia`. |
| **Document Compilation** | No local `pdflatex`/`tectonic` | Generate Overleaf-ready `.tex` + `references.bib` + `matplotlib`/SVG figures + high-rigor Markdown reports. |

---

## 2. Antigravity 2.0 Plugin & MCP Ecosystem

### 2.1 Custom Workspace Plugin (`research-by-agent-lab`)
Located at [`.agents/plugins/research-by-agent-lab/`](../.agents/plugins/research-by-agent-lab/):
- **Custom MCP (`rba-lab-mcp`):** 12 typed tools over `stdio` covering live scholarly search (`search_arxiv`, `search_openalex`, `search_semantic_scholar`, `search_europe_pmc`), Crossref DOI/retraction verification (`resolve_doi`), SHA-256 PDF text extraction (`extract_pdf_text`), provenance ledger enforcement (`log_source`, `log_evidence`, `log_claim`, `audit_study_ledger`), topic scoring (`score_research_topic`), and experiment ratcheting (`record_experiment_run`).
- **Remote HuggingFace MCP (`rba-huggingface`):** Streamable HTTP endpoint `https://huggingface.co/mcp` (verified HTTP 405 on GET) for Hub models, datasets, papers, and Spaces.
- **Lifecycle Hooks (`hooks.json`):** `SessionStart` context injection + `PostToolUse` study mutation audit trail (`logs/audit_trail.jsonl`).
- **6 Progressive-Disclosure Skills:** Literature triangulation, hypothesis Elo tournament, git-ratchet experimentation, adversarial audit, topic portfolio scoring, and Overleaf publication packaging.

### 2.2 Official Google Science Plugins (Pre-Installed — Enable Live via UI Links)
Direct inspection confirmed **46 unique skills** already installed locally across 4 science plugins (currently disabled globally; do not duplicate in `rba_lab_mcp.py`):
- **[Scientific Literature](customization://scientific-literature):** 11 skills (`literature_search_arxiv`, `literature_search_biorxiv`, `literature_search_europepmc`, `literature_search_openalex`, `pubmed_database`, `clinical_trials_database`, `openfda_database`, `predictingthepast`, plus utilities).
- **[Chemistry](customization://chemistry):** 14 skills (`chembl_database`, `pubchem_database`, `rdkit_general`, `cheminformatics_core`, `cheminformatics_ml`, `cheminformatics_physics`, `cheminformatics_reactions`, `cheminformatics_cofolding`, `cheminformatics_doc2mol`, etc.).
- **[Genomics](customization://genomics):** 18 skills (`alphagenome_variant_impact_score`, `alphagenome_single_variant_analysis`, `gtex_database`, `gnomad_database`, `clinvar_database`, `encode_ccres_database`, `ensembl_database`, `opentargets_database`, `quickgo_database`, `ucsc_conservation_and_tfbs`, etc.).
- **[Structural Biology](customization://structural-biology):** 16 skills + `structural-biology_structure_viewer_mcp` Mol* 3D viewer (`alphafold_database_fetch_and_analyze`, `pdb_database`, `uniprot_database`, `string_database`, `foldseek_structural_search`, `reactome_database`, `pymol`, etc.).
- *Note:* Keep `data-agent-kit-plugin` disabled unless running Google Cloud BigQuery/Dataflow tasks, as its 11 MCP servers add high schema token overhead.

### 2.3 Active Global Tools & Optional Browser Accounts
- **Active Global Plugins/MCPs:** `chrome-devtools-plugin`, `gemini-api` (`gemini_search_docs`), `google-antigravity-sdk`, `modern-web-guidance`, `ui-ux-pro-max-plugin`, `docs-context7`, `web-playwright`, `gdrive` (OAuth not signed in yet).
- **Optional Browser / Key Upgrades (User-Granted):**
  - **Google Colab / Kaggle:** Enables GPU offload for >1B ML/DL studies if needed.
  - **Google Drive (`gdrive` plugin):** Cloud backup & sharing of study manuscripts/datasets.
  - **Free API Keys (`.env`, never logged):** `OPENALEX_API_KEY` (required in 2026 for deep cursor paging beyond page 1), `SEMANTIC_SCHOLAR_API_KEY` (avoids shared-IP HTTP 429s), `NCBI_API_KEY` (3 -> 10 req/s), `FRED_API_KEY` (macroeconomics), `UNPAYWALL_EMAIL` (OA PDFs).

---

## 3. Live-Verified Open Science & Empirical APIs (`2026-11-26`)

| Domain | API / Source | Live Probe Status | Auth & Key Constraints |
| :--- | :--- | :--- | :--- |
| **Literature** | **OpenAlex** (`api.openalex.org`) | **HTTP 200** (295.68M works; 91,765 retracted) | Singleton DOI lookups free; API key needed for deep cursor paging (`mailto` deprecated in 2026). |
| **Literature** | **arXiv** (`export.arxiv.org`) | **HTTP 200** | Keyless; pace ~1 req / 3s. |
| **Literature** | **Crossref** (`api.crossref.org/works/{doi}`) | **HTTP 200** (189.2M works; 82,153 retractions) | Keyless; polite `User-Agent` w/ `mailto:`; `/works?rows=1` throttles (429). |
| **Literature** | **PubMed / bioRxiv / Unpaywall** | **HTTP 200** | `Unpaywall` requires `?email=`; `PubMed` 3 req/s keyless (10 w/ key). |
| **Literature** | **Semantic Scholar / Europe PMC** | **429 (S2 unauth)** / **Timeout/503 (EPMC local)** | Use `SEMANTIC_SCHOLAR_API_KEY` + jittered backoff; fallback EPMC -> PubMed/OpenAlex. |
| **Biomed / Chem** | **ChEMBL 37, PubChem, UniProt, PDB, AlphaFold v6, GTEx v11, STRING v12.5, NCBI GEO** | **HTTP 200** | All keyless REST/GraphQL (`NCBI_API_KEY` optional for GEO/E-utilities speedup). |
| **AI & Code** | **GitHub (`gh` + REST), HuggingFace Hub, OSV.dev** | **HTTP 200** | `gh` authenticated (`HamzaKhanBUIC`); `HF_TOKEN` optional; `OSV.dev` keyless. |
| **Econ & Climate** | **World Bank v2, SEC EDGAR XBRL, Open-Meteo, NOAA NWS** | **HTTP 200** | **SEC EDGAR** requires strict custom `User-Agent`; `NOAA CDO v2` requires free `token` header (400 without). |

---

## 4. Explicit Capability Boundaries

| Category | Capability Status |
| :--- | :--- |
| **Fully Autonomous Now** | Computational biology & cheminformatics (ChEMBL/AlphaFold/GTEx/STRING/RDKit); AI agent evaluation & RAG audits (`agy` APIs + public traces); software supply-chain & security mining (`gh` + `OSV.dev` + PyPI); science-of-science & retraction graph analysis (OpenAlex + Crossref); SEC EDGAR + World Bank + Open-Meteo econometrics; NetworkX/SymPy algorithmic & symbolic studies. |
| **Requires Cloud/Auth Sign-In** | Training/fine-tuning >1B neural models (Colab/Kaggle GPU); Google Scholar scraping (CAPTCHA/403-prone — avoid as primary source); FRED macro series (free API key); NOAA station CDO v2 (free token). |
| **Out of Scope (Hardware Impossible)** | Wet-lab bench validation (cell lines, organoids, PCR, assays), physical synthesis, or local Docker-only OS benchmarks (`OSWorld`, full `SWE-bench` containers). |
