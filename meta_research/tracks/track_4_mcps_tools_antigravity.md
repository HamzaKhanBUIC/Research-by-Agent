# Track 4 Deep Meta-Research: Academic MCP Servers, Open Science APIs & Antigravity 2.0 Capability Maximization

**Date:** 2026-11-26  
**Scope:** GitHub & web audit of academic/execution MCP servers, live HTTP verification of 21 zero-cost scientific/empirical APIs, on-disk inspection of Antigravity 2.0's pre-installed science plugins, and an architectural blueprint for `rba_lab_mcp.py` + `.agents/plugins/research-by-agent-lab/`.  
**Integrity Standard:** Every GitHub star count, `pushedAt` timestamp, license, transport, HTTP status code, and local skill name below was directly observed during this session (`gh search`/`gh api`, `search_web`, `Invoke-WebRequest`/`curl`, and local directory reads). All **Verified Facts** are separated from **Inferences & Architectural Recommendations**.

---

## Executive Summary & Architectural Thesis

1. **Verified Fact — The Context-Bloat Economics of MCP vs. Skills:** Measured benchmarks documented by `54yyyu/zotero-mcp` show that loading an MCP server's full tool schemas injects **7,752 tokens** (38-tool default profile) to **10,971 tokens** (51 tools) into *every single request*, whereas an agent skill loads only **98 tokens** of YAML frontmatter until triggered (2,755 tokens when active).
2. **Verified Fact — Antigravity 2.0's Native Science Pattern:** All 4 pre-installed official Google science plugins (`scientific-literature`, `chemistry`, `genomics`, `structural-biology`) implement **46 unique skills** as lazy-loaded `SKILL.md` guides backed by `uv run /path/to/script.py` (PEP 723 inline dependencies). Across all 4 plugins, only **one** MCP server exists (`structural-biology_structure_viewer_mcp`), reserved strictly for stateful interactive 3D Mol* UI synchronization.
3. **Architectural Recommendation:** RBA-Lab should **never** wrap the 30+ databases already covered by Antigravity's installed science plugins inside `rba_lab_mcp.py`. Instead, reserve MCP connections for **(a)** stateful/interactive systems (Zotero library, Jupyter kernels, Mol* viewer, RBA-Lab's DuckDB claim/experiment ledger), **(b)** remote SaaS ecosystems (Hugging Face `https://huggingface.co/mcp`, GitHub `https://api.githubcopilot.com/mcp/`), and **(c)** cross-source citation verification & white-space empirical data connectors (Crossref, Semantic Scholar, Unpaywall, FRED, World Bank, SEC EDGAR, NCBI GEO, Open-Meteo/NOAA), keeping `rba_lab_mcp.py` lean (<15 tools) and pushing heavy batch pipelines into `.agents/plugins/research-by-agent-lab/skills/` CLI scripts.

---

## Part 1: Academic, Scientific & Execution MCP Servers (GitHub & Web Verified)

All repository metadata below was verified via `gh api repos/{owner}/{repo}` on **2026-11-26**.

| Category | Repository | Stars | Last Push (UTC) | License | Runtime / Install | Transports | Auth / API Keys | Key Architectural Differentiators |
|---|---|---:|---|---|---|---|---|---|
| **Multi-Source Literature** | [`openags/paper-search-mcp`](https://github.com/openags/paper-search-mcp) | 3,171 | `2026-10-02` | MIT | Python 3.10+, `uvx paper-search-mcp` / Docker / Smithery | `stdio` (default), `sse`, `streamable-http` (+ optional `--auth oauth` JWT) | Unpaywall email **required** for Unpaywall; CORE/S2/OpenAlex/IEEE keys optional | Two-layer architecture (unified `search_papers` + `download_with_fallback` vs. 20+ modular connectors); `-s fast`/`fastest` profiles; local `extract_sections` PDF parser; explicit Google Scholar 403/CAPTCHA cooldown (60s–15m). |
| **Multi-Source Literature** | [`lstudlo/ScholarMCP`](https://github.com/lstudlo/ScholarMCP) | 35 | `2026-09-23` | MIT | Node.js >=20, `npx -y scholar-mcp` | `stdio`, HTTP (`/mcp` on port 3000) | Optional `SCHOLAR_MCP_API_KEY` bearer auth for HTTP mode | Federated search (`search_literature_graph` across OpenAlex/Crossref/S2 + Google Scholar scraping), PDF ingestion, citation validation. |
| **Multi-Source Literature** | [`xingyulu23/Academix`](https://github.com/xingyulu23/Academix) | 9 | `2026-02-02` | MIT | Python 3.11+, `uv tool install academix` | `stdio` | `ACADEMIX_EMAIL` (polite pool), optional `SEMANTIC_SCHOLAR_API_KEY` | Async `httpx` aggregator over OpenAlex, DBLP, Semantic Scholar, arXiv, Crossref; DBLP-first BibTeX export. |
| **Multi-Source (Edge)** | [`kyeshmz/academix-mcp`](https://github.com/kyeshmz/academix-mcp) | 1 | `2026-11-17` | None declared | Cloudflare Workers (Node/Wrangler + `mcp-remote`) | Remote HTTP (`/mcp` + R2 PDF + D1 SQLite) | `ACADEMIX_EMAIL`; optional `OPENALEX_API_KEY`, `SERPAPI_API_KEY` ($75/mo) | Serverless remote deployment storing extracted PDFs in Cloudflare R2 and full-text index in D1 (`academic_verify_citation` tool). |
| **arXiv Deep Reading** | [`blazickjp/arxiv-mcp-server`](https://github.com/blazickjp/arxiv-mcp-server) | 3,301 | `2026-11-14` | Apache-2.0 | Python 3.11+, `uvx arxiv-mcp-server` (PyPI `0.8.2`) | `stdio` | Keyless default; optional S2 key for `citation_graph` | **19 tools.** Differentiator: original author-submitted **LaTeX** outline & section reads (`get_paper_outline`, `get_paper_latex_section`), local disk storage (`~/.arxiv-mcp-server/papers`), BibTeX export, and persistent `watch_topic`/`check_alerts`. |
| **PubMed** | [`andybrandt/mcp-simple-pubmed`](https://github.com/andybrandt/mcp-simple-pubmed) | 171 | `2026-11-12` | MIT | Python, `pip install mcp-simple-pubmed` | `stdio` | `PUBMED_EMAIL` **required**; `PUBMED_API_KEY` optional (3 -> 10 req/s) | Ships MCP **Prompts** (`Systematic Review Search`, `PICO Search`, `Author Search`) and returns structured PMC XML for LLM parsing. |
| **PubMed** | [`JackKuo666/PubMed-MCP-Server`](https://github.com/JackKuo666/PubMed-MCP-Server) | 132 | `2025-05-08` | MIT | Python 3.10+ (FastMCP) | `stdio` | Keyless | Basic search/metadata/PDF attempt; slower maintenance cadence (no pushes since May 2025). |
| **PubMed** | [`grll/pubmedmcp`](https://github.com/grll/pubmedmcp) | 123 | `2025-09-02` | MIT | Python 3.12, `uvx pubmedmcp@latest` | `stdio` | Keyless | Lightweight wrapper over `pubmedclient`. |
| **Semantic Scholar** | [`zongmin-yu/semantic-scholar-fastmcp-mcp-server`](https://github.com/zongmin-yu/semantic-scholar-fastmcp-mcp-server) | 166 | `2026-03-20` | MIT | Python 3.10+ (FastMCP) | `stdio` | Optional S2 API key | Modular FastMCP wrapper; author recommends pairing with `zongmin-yu/semantic-scholar-skills` (`/expand-references`, `/trace-citations`, `/paper-triage`). |
| **Semantic Scholar** | [`smaniches/semantic-scholar-mcp`](https://github.com/smaniches/semantic-scholar-mcp) | 30 | `2026-11-23` | MIT | Python 3.11–3.13, `uvx s2-mcp-server` / Docker | `stdio`, `streamable-http` (`--transport http`, v1.5.0+) | Optional `SEMANTIC_SCHOLAR_API_KEY` (conservative 1 req/s unkeyed throttle) | **14 typed tools**; pre-flight validation of 7 ID formats (S2, DOI, arXiv, PubMed, Corpus, ACL, URL); bulk ops (<=500 papers, <=1000 authors); SLSA + PEP 740 + CycloneDX SBOM provenance. |
| **Reference Manager** | [`54yyyu/zotero-mcp`](https://github.com/54yyyu/zotero-mcp) | 6,076 | `2026-11-24` | MIT (server/CLI) / AGPL-3.0 (`plugin/`) | Python 3.10+, `uv tool install zotero-mcp-server` | `stdio` (+ `zotero-cli` skill + `.xpi` Zotero Agent) | `ZOTERO_LOCAL=true` (Zotero 7+/10+ local SQLite/API) or `ZOTERO_API_KEY` + `ZOTERO_LIBRARY_ID` | Reads `zotero.sqlite` directly; semantic search (`[semantic]` ChromaDB/embeddings), PDF page image extraction (`[pdf]` PyMuPDF), Scite tallies/retraction alerts (`[scite]`). |
| **Reference Manager** | [`cookjohn/zotero-mcp`](https://github.com/cookjohn/zotero-mcp) | 1,300 | `2026-11-12` | MIT | Zotero native extension (`.xpi`) | Embedded in Zotero | Local Zotero | Runs directly inside Zotero as an extension rather than external Python CLI. |
| **ML Hub & Compute** | [`huggingface/hf-mcp-server`](https://github.com/huggingface/hf-mcp-server) | 324 | `2026-11-25` | MIT | Hosted `https://huggingface.co/mcp` or `npx @llmindset/hf-mcp-server` / Docker | `streamableHttpJson` (`/mcp`, verified HTTP 405 on GET), `stdio` | Public reads anonymous; OAuth (`?login`) or `Authorization: Bearer <HF_TOKEN>` for writes/Jobs/Sandboxes | Supports `?bouquet=ptc` (53 typed programmatic tool-calling functions linked by `hf://` URIs), `?bouquet=openai`, `hf_fs`, Jobs, Sandboxes, and dynamic Gradio Spaces as tools. |
| **Code & Repos** | [`github/github-mcp-server`](https://github.com/github/github-mcp-server) | 34,784 | `2026-11-26` | MIT | Go v2; hosted `https://api.githubcopilot.com/mcp/` or Docker/binary | `streamable-http` (remote), `stdio` (local) | GitHub PAT or OAuth | Official GitHub server: repo browsing, code search, PRs/issues, Actions CI logs, Dependabot/security alerts, configurable toolset scoping. |
| **Notebook Execution** | [`datalayer/jupyter-mcp-server`](https://github.com/datalayer/jupyter-mcp-server) | 1,333 | `2026-11-21` | BSD-3-Clause | Python (`mcp>=2` in v2.0.0), Docker, or hosted `https://mcp.datalayer.run/mcp` | `stdio`, `streamable-http` (with OAuth 2.1) | `TOKEN` (Jupyter token) or OAuth 2.1 | Yjs/`pycrdt` real-time collaboration sync with JupyterLab; multimodal cell outputs (plots/images); OpenTelemetry hooks; `--sandbox-variant` (`jupyter-server`, `monty`, `e2b`, `modal`, `kaggle`, `google-colab`). |
| **Sandboxed Python** | [`pydantic/mcp-run-python`](https://github.com/pydantic/mcp-run-python) | 193 | `2026-01-30` | MIT | Python + Deno (`uvx mcp-run-python`) | `stdio`, `streamable-http` | None | **RETIRED / ARCHIVED NOTICE:** Maintainers retired it because Pyodide in Deno allows Python to execute arbitrary JS, taint runtimes, access Deno files, and OOM without memory caps. |
| **Sandboxed Python** | [`pydantic/monty`](https://github.com/pydantic/monty) | 9,011 | `2026-11-26` | MIT | Rust Python 3.14 sandbox (`pydantic-monty` PyPI / npm / crates.io) | Embedded library / gRPC sandbox service (integrated into `jupyter-mcp-server`) | None | Successor to `mcp-run-python`: <1ms cold start from pool, strict default isolation of filesystem, env vars, and network. |
| **Local Python** | [`yzfly/mcp-python-interpreter`](https://github.com/yzfly/mcp-python-interpreter) | 104 | `2026-11-01` | `NOASSERTION` | Python, `uvx mcp-python-interpreter` | `stdio` | None (`MCP_ALLOW_SYSTEM_ACCESS=0`) | Directory-scoped local Python interpreter + package/file ops; requires explicit `--python-path` on Windows. |

### Observed Operational Failure Modes & Design Lessons (Verified)
1. **Google Scholar Fragility:** `openags/paper-search-mcp` documents HTTP 403/429/503, CAPTCHA, and consent-page blocks requiring process-local exponential cooldowns (60s -> 15m) and honoring `Retry-After`. **Lesson:** Never make Google Scholar a primary canonical dependency; use OpenAlex + Crossref + Semantic Scholar + arXiv/PubMed.
2. **Windows `uvx` PATH Disconnect:** `blazickjp/arxiv-mcp-server` explicitly warns that desktop MCP hosts on Windows often fail to inherit terminal `PATH` for `uvx` and must be configured with the absolute executable path from `(Get-Command uvx).Source`.
3. **MCP SDK v1 vs. v2 Split:** `datalayer/jupyter-mcp-server` v2.0.0 migrated to `mcp>=2,<3`, whereas our workspace `pyproject.toml` currently pins `mcp>=1.2.0`. **Lesson:** Run external MCP servers in isolated `uvx` / Docker environments rather than installing them into the project `.venv` to prevent `mcp` SDK version collisions.
4. **Pyodide/Deno Sandbox Escape:** `pydantic/mcp-run-python` proved browser/WASM JS host bridging is unsafe for untrusted LLM code. **Lesson:** Use native OS/workspace `uv run` isolation for trusted lab scripts, or `pydantic/monty` / `datalayer/jupyter-mcp-server` when executing untrusted code.

---

## Part 2: Open, Zero-Cost Scientific & Empirical APIs (`httpx` / Python)

Live HTTP reachability was probed from this workspace on **2026-11-26** using PowerShell `Invoke-WebRequest` (10s timeout) and `curl.exe` (25s timeout for Europe PMC).

### A. Scholarly Literature & Citation Graphs

| API | Base / Probe Endpoint Verified | Probe Result (2026-11-26) | Auth & Polite-Pool Rules | Rate Limits & Quotas | RBA-Lab Integration Notes |
|---|---|---|---|---|---|
| **OpenAlex** | `https://api.openalex.org/works?per-page=1` | **HTTP 200** (21,635 B) | **2026 Policy Shift:** Old `mailto=` polite pool is **deprecated**. Free API key (`?api_key=` or `Bearer`) required for production & cursor paging past page 1. | Free account gets **$1.00/day** credit (resets 00:00 UTC): singleton ID/DOI lookups = **Free**; list/filter = `$0.10/1k` (~10k/day); keyword/semantic search = `$1.00/1k` (~1k/day); 30 req/s cap (1–2 req/s for heavy boolean/semantic). | Use `per_page=100` to stretch daily budget; prefer singleton DOI lookups (free) for verification. |
| **arXiv** | `https://export.arxiv.org/api/query?search_query=all:electron&max_results=1` | **HTTP 200** (2,938 B) | Keyless (Atom XML). | Standard polite pacing (~1 req / 3s recommended by arXiv guidelines). | Already covered by Antigravity skill `literature_search_arxiv` & `blazickjp/arxiv-mcp-server` (for LaTeX source). |
| **Semantic Scholar** | `https://api.semanticscholar.org/graph/v1/paper/search?query=transformer&limit=1` | **HTTP 429** (unauthenticated shared IP) | Optional free `x-api-key` header (`SEMANTIC_SCHOLAR_API_KEY`). | Anonymous shared pool is heavily throttled (~1 req/s, frequently 429s under shared IPs); introductory free key grants dedicated 1 req/s (higher with partner approval). | **White-space gap** in installed plugins. Must implement `Retry-After` + jittered backoff + DuckDB cache. |
| **Crossref** | `https://api.crossref.org/works/10.1038/nature12373` (`/works?rows=1` hit 429) | **HTTP 200** (13,648 B on DOI; 429 on bulk list) | Keyless; **Polite Pool** requires `User-Agent: App/Ver (mailto:real@domain)` or `?mailto=`. | Public pool throttles generic queries; Polite Pool gives prioritized queueing. | **White-space gap** in installed plugins. Ideal canonical DOI resolver & BibTeX/funding metadata source. |
| **Europe PMC** | `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=CRISPR&format=json&pageSize=1` | **Timed out** (`HTTP 000` at 10s & 25s from local network) | Keyless; descriptive `User-Agent` with contact email recommended. | No hard published quota; automatic IP 429 throttling under rapid concurrency (pace ~200ms–1s). | Covered by `literature_search_europepmc`. Network timeouts observed locally reinforce need for fallback to PubMed/PMC/OpenAlex. |
| **PubMed E-utilities** | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=crispr&retmax=1&retmode=json` | **HTTP 200** (961 B) | Optional `NCBI_API_KEY` (`api_key=`) + `email=`/`tool=`. | **3 req/s** keyless; **10 req/s** with free `NCBI_API_KEY`. | Covered by `pubmed_database` skill. |
| **bioRxiv / medRxiv** | `https://api.biorxiv.org/details/biorxiv/2026-11-01/2026-11-02/0` | **HTTP 200** (64,282 B) | Keyless JSON REST API. | Narrow date windows recommended (no server-side keyword filter). | Covered by `literature_search_biorxiv` skill. |
| **Unpaywall** | `https://api.unpaywall.org/v2/10.1038/nature12373?email=unpaywall_01@example.org` | **HTTP 200** (4,285 B) | **`?email=` query parameter mandatory** on every call (400/block if missing). | Up to **100,000 req/day** for valid email tier. | **White-space gap** in installed plugins. Essential for legal OA PDF location resolution by DOI. |

### B. Chemistry, Structural Biology & Functional Genomics

| API | Base / Probe Endpoint Verified | Probe Result (2026-11-26) | Auth & Polite-Pool Rules | Rate Limits & Quotas | RBA-Lab Integration Notes |
|---|---|---|---|---|---|
| **ChEMBL** | `https://www.ebi.ac.uk/chembl/api/data/molecule.json?limit=1` | **HTTP 200** (3,815 B) | Keyless REST API. | EMBL-EBI polite pacing. | Covered by `chembl_database` skill. |
| **PubChem PUG REST** | `https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/aspirin/property/MolecularWeight/JSON` | **HTTP 200** (128 B) | Keyless; no bulk scraping. | NCBI PUG REST policy (max ~5 req/s recommended). | Covered by `pubchem_database` skill. |
| **UniProt REST** | `https://rest.uniprot.org/uniprotkb/P04637.json` | **HTTP 200** (848,769 B) | Keyless. | Polite pacing; stream endpoint for bulk. | Covered by `uniprot_database` skill. |
| **RCSB PDB Data API** | `https://data.rcsb.org/rest/v1/core/entry/4HHB` | **HTTP 200** (26,055 B) | Keyless REST + Search API. | Standard polite pacing. | Covered by `pdb_database` skill. |
| **AlphaFold DB API** | `https://alphafold.ebi.ac.uk/api/prediction/P04637` | **HTTP 200** (18,911 B) | Keyless. | Standard EBI polite pacing. | Covered by `alphafold_database_fetch_and_analyze` skill. |
| **NCBI GEO** | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=gds&term=cancer&retmax=1&retmode=json` & `https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE10072&targ=self&form=text&view=brief` | **HTTP 200** (500 B & 7,802 B) | Keyless (`NCBI_API_KEY` raises E-utilities from 3 -> 10 req/s). | 3 req/s keyless / 10 req/s keyed (E-utilities). | **White-space gap** in installed plugins (plugins cover GTEx/ENCODE/HPA, not GEO series/SOFT/matrix downloads). |

### C. AI/Code, Macro-Economics, Corporate Filings & Climate/Earth Sciences

| API | Base / Probe Endpoint Verified | Probe Result (2026-11-26) | Auth & Polite-Pool Rules | Rate Limits & Quotas | RBA-Lab Integration Notes |
|---|---|---|---|---|---|
| **HuggingFace Hub** | `https://huggingface.co/api/models?limit=1` | **HTTP 200** (480 B) | Free `HF_TOKEN` Bearer header avoids strict anonymous limits. | Auth free tier: **1,000 req / 5 min** (Hub APIs); **5,000 req / 5 min** (`/resolve/` file downloads). | **White-space gap** in installed plugins; best accessed via `huggingface/hf-mcp-server` or `httpx`. |
| **GitHub REST API** | `https://api.github.com/zen` | **HTTP 200** (26 B) | Optional PAT (`Authorization: Bearer`). | **60 req/hr** unauthenticated; **5,000 req/hr** authenticated; ~100 concurrent limit. | **White-space gap** in installed plugins; `gh` CLI or `github/github-mcp-server` covers this cleanly. |
| **FRED (St. Louis Fed)** | `https://api.stlouisfed.org/fred/series?series_id=GNPCA&file_type=json` | **HTTP 400** (verified live; requires `api_key`) | Free 32-char `api_key` mandatory (via St. Louis Fed account). | **120 req/min** per API key. | **White-space gap** in installed plugins. Core macroeconomic empirical data source. |
| **World Bank v2** | `https://api.worldbank.org/v2/country/USA/indicator/NY.GDP.MKTP.CD?format=json&per_page=1` | **HTTP 200** (302 B) | Keyless (`?format=json`). | No hard limit; stay **<100 req/min** to avoid throttling. | **White-space gap** in installed plugins. Zero-auth global development/macro indicators. |
| **SEC EDGAR** | `https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json` | **HTTP 200** (3,859,564 B) | Keyless; **strict custom `User-Agent`** (`Company/App Admin@domain.com`) mandatory (default Python/curl UAs blocked). | **Max 10 req/s** per IP/app. | **White-space gap** in installed plugins. Direct XBRL financial statements without paid terminals. |
| **Open-Meteo** | `https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&current_weather=true` | **HTTP 200** (474 B) | Keyless for non-commercial use (CC-BY 4.0). | **10,000/day**, **5,000/hr**, **600/min** per IP. | **White-space gap** in installed plugins. Ideal for climate/environmental empirical studies. |
| **NOAA / NWS** | `https://api.weather.gov/points/39.7456,-97.0892` | **HTTP 200** (3,928 B) | Keyless for `api.weather.gov`; **valid `User-Agent`** with contact info mandatory. *(Legacy NOAA CDO requires free token: 5 req/s, 10k/day).* | Generous undocumented client limits; rapid bursts throttled (~5s recovery). | **White-space gap** in installed plugins. High-authority US meteorological observations/forecasts. |

---

## Part 3: Audit of Pre-Installed Antigravity Science Plugins

Direct filesystem inspection of `C:\Users\Hamza Imran\.gemini\config\plugins\{scientific-literature,chemistry,genomics,structural-biology}\skills\` revealed **59 skill directories** representing **46 unique skills** (3 shared utility skills—`uv`, `credentials`, `workflow_skill_creator`—appear in all 4 plugins, and `literature_search_openalex` + `pubmed_database` appear in both `scientific-literature` and `chemistry`).

### Complete On-Disk Plugin Inventory (Verified)
1. **`scientific-literature` (11 dirs):** `clinical_trials_database` (ClinicalTrials.gov APIv2), `literature_search_arxiv`, `literature_search_biorxiv` (bioRxiv & medRxiv), `literature_search_europepmc`, `literature_search_openalex`, `openfda_database` (28 openFDA endpoints), `predictingthepast` (Aeneas Latin / Ithaca Ancient Greek epigraphy), `pubmed_database` (NCBI E-utilities & PMC BioC) + `credentials`, `uv`, `workflow_skill_creator`.
2. **`chemistry` (14 dirs):** `chembl_database`, `pubchem_database`, `rdkit_general` (2D depictions, interactive grids, ChemDraw `.cdxml`/`.cdx`, IUPAC validation), `cheminformatics_core` (descriptors, PAINS/Brenk, pH 7.4, activity cliffs, `%V_bur`), `cheminformatics_cofolding` (AF3 JSON, Boltz-2 YAML/API, PLIF), `cheminformatics_doc2mol` (patent/literature extraction via OPSIN/PubChem/Google Patents), `cheminformatics_ml` (SAR/QSAR/ADMET, nested CV, MMPA), `cheminformatics_physics` (ETKDGv3, Vina/smina docking, OpenMM MD), `cheminformatics_reactions` (retrosynthesis, reaction SMARTS, prochirality, curved arrows) + `literature_search_openalex`, `pubmed_database`, `credentials`, `uv`, `workflow_skill_creator`.
3. **`genomics` (18 dirs):** `alphagenome_atlas_website_links`, `alphagenome_single_variant_analysis`, `alphagenome_variant_impact_score`, `clinvar_database`, `dbsnp_database`, `embl_ebi_ols` (250+ ontologies), `encode_ccres_database` (SCREEN GraphQL & ENCODE REST), `ensembl_database` (ID mapping, sequences, VEP), `gnomad_database` (allele freq, pLI/LOEUF), `gtex_database` (V2 across 54 tissues), `jaspar_database` (TF PWMs/PFMs), `opentargets_database` (GraphQL target-disease evidence), `quickgo_database` (GO/ECO), `ucsc_conservation_and_tfbs` (`phyloP`/`phastCons`), `unibind_database` + `credentials`, `uv`, `workflow_skill_creator`.
4. **`structural-biology` (16 dirs):** `alphafold_database_fetch_and_analyze`, `biomolecular_structure_viewer` (**backed by `structural-biology_structure_viewer_mcp` Mol* sidecar**), `foldseek_structural_search`, `human_protein_atlas_database`, `interpro_database`, `ncbi_sequence_fetch`, `pdb_database` (RCSB PDB), `protein_sequence_msa` (EBI Clustal Omega), `protein_sequence_similarity_search` (MMseqs2/BLAST), `pymol`, `reactome_database`, `string_database`, `uniprot_database` + `credentials`, `uv`, `workflow_skill_creator`.

### Four Shared Antigravity 2.0 Design Patterns Observed
- **PEP 723 `uv run` Discipline:** Chemistry/science `SKILL.md` files explicitly warn: invoke `uv run /path/to/script.py` directly—**never** `uv run python3 /path/to/script.py`—because inserting `python3` bypasses PEP 723 `# /// script` dependency blocks.
- **License-Ack Gate:** Every domain skill checks `.licenses/<skill>_LICENSE.txt` in the workspace root and prompts/records terms-of-use acknowledgment on first run.
- **Zero-Leak Credentials Protocol:** The `credentials` skill mandates checking `~/.env` or project `.env` for key presence *without printing secret values into terminal output or agent context*.
- **Minimal MCP Footprint:** Only 1 of 46 skills (`biomolecular_structure_viewer`) uses an MCP server, exclusively to manage stateful atomic patches to a sidecar Mol* UI pane.

---

## Part 4: Antigravity 2.0 Capability Maximization & `rba_lab_mcp.py` Blueprint

### 1. Deduplication & Complementarity Matrix (Inferences / Recommendations)

| Capability Area | Already Covered By Installed Plugins? | Recommended Antigravity 2.0 Integration Strategy |
|---|---|---|
| OpenAlex, arXiv metadata/PDF, bioRxiv/medRxiv, PubMed, Europe PMC, ClinicalTrials, openFDA | **Yes** (`scientific-literature`) | **Do not duplicate** in `rba_lab_mcp.py`. Delegate directly to installed skills. |
| ChEMBL, PubChem, RDKit, UniProt, PDB, AlphaFold, Ensembl, gnomAD, GTEx, ENCODE, OpenTargets, PyMOL, Mol* | **Yes** (`chemistry`, `genomics`, `structural-biology`) | **Do not duplicate** in `rba_lab_mcp.py`. Delegate directly to installed skills. |
| arXiv author-submitted **LaTeX** section reading & persistent topic watches | **No** (`literature_search_arxiv` reads PDF/HTML, not section-indexed LaTeX or persistent watches) | Install **`blazickjp/arxiv-mcp-server`** (`stdio` via `uvx` with absolute Windows `uvx` path). |
| HuggingFace Hub, Datasets, Papers, Jobs, Sandboxes & Gradio Spaces | **No** | Connect remote **`https://huggingface.co/mcp?bouquet=ptc`** (Streamable HTTP + `HF_TOKEN` or OAuth) for 53 PTC tools without schema bloat, or standard `https://huggingface.co/mcp`. |
| GitHub repos, PRs, Issues, Actions CI logs | **No** | Connect official **`github/github-mcp-server`** (remote `https://api.githubcopilot.com/mcp/` with PAT) or use `gh` CLI. |
| Personal/Lab Zotero Library & PDF annotation sync | **No** | Use **`54yyyu/zotero-mcp`** via its **98-token `zotero-cli` skill** (`zotero-mcp install-skill`) in Antigravity's shell-capable agent rather than its 7,752-token MCP server. |
| Interactive multi-cell notebook execution & plots | **No** | Use **`datalayer/jupyter-mcp-server`** only when live JupyterLab RTC state is needed; otherwise run scripts via `uv run --python 3.12`. |
| **Citation Cross-Verification, Unpaywall OA, Empirical Macro/Finance/Climate/GEO APIs, & Lab State Governance** | **No (White-Space Gap)** | **Owned by `mcp_server/rba_lab_mcp.py` + `.agents/plugins/research-by-agent-lab/` skills.** |

### 2. Concrete Blueprint for `mcp_server/rba_lab_mcp.py`

Ground Truth from Workspace `pyproject.toml`: The workspace already has `mcp>=1.2.0`, `httpx>=0.27.0`, `duckdb>=1.1.0`, `pydantic>=2.7.0`, `pypdf>=5.0.0`, `scipy>=1.14.0`, `statsmodels>=0.14.0`, `scikit-learn>=1.5.0`, `sympy>=1.13.0`, `networkx>=3.3`, `matplotlib>=3.9.0`, `seaborn>=0.13.0`, and `beautifulsoup4>=4.12.0` locked in `uv.lock`.

**Design Rules for `rba_lab_mcp.py` (FastMCP over `stdio`):**
- **Strict Tool Budget (<=12 typed tools):** Prevent the ~8k–11k token schema tax observed in bloated MCPs. Put heavy bulk harvesters in `.agents/plugins/research-by-agent-lab/skills/*/scripts/` invoked via `uv run --python 3.12`.
- **Resilient `httpx` Client Layer:**
  - Single shared `httpx.AsyncClient` with explicit per-host token-bucket rate limiters (S2: 1 req/s; SEC EDGAR: <=10 req/s; NCBI: 3/10 req/s; Crossref/Unpaywall: polite `User-Agent` + `mailto`).
  - Automatic `Retry-After` + exponential jittered backoff on HTTP 429/502/503 and 25s timeout fallback (critical given the live 429s observed on Semantic Scholar/Crossref and 25s timeout observed on Europe PMC).
  - Read `OPENALEX_API_KEY`, `SEMANTIC_SCHOLAR_API_KEY`, `UNPAYWALL_EMAIL`, `FRED_API_KEY`, `NCBI_API_KEY`, `SEC_EDGAR_USER_AGENT` from environment without ever logging secret values.
- **Proposed 10–12 Core MCP Tools (Stateful & Cross-Cutting Only):**
  1. **Bibliographic & Claim Verification (3 tools):**
     - `verify_citation(doi_or_id, title_hint)`: Cross-checks Crossref + OpenAlex (free singleton lookup!) + Semantic Scholar (`x-api-key`) + Unpaywall OA status, caching canonical metadata into local DuckDB (`logs/rba_cache.duckdb`) to avoid repeat 429s.
     - `resolve_open_access(doi)`: Uses Unpaywall (`?email=`) -> OpenAlex OA URL -> arXiv/PMC fallback to return lawful PDF/full-text URLs.
     - `trace_citation_neighborhood(paper_id, direction, limit)`: Bounded Semantic Scholar + OpenAlex citation/reference traversal returning compact Pydantic-validated nodes/edges (building on `smaniches/semantic-scholar-mcp` pre-flight ID validation).
  2. **RBA-Lab Institutional State & Provenance Ledger (4 tools):**
     - `register_study(study_id, title, hypothesis, domain)` / `log_experiment_run(study_id, script_path, params_json, metrics_json, seed, artifact_paths)`: Persists reproducible experiment runs, git commit SHA, and SHA-256 artifact hashes into DuckDB (`studies/<study_id>/ledger.duckdb`).
     - `record_evidence_claim(study_id, claim_text, source_id, evidence_grade, excerpt)`: Enforces **Verified Fact vs. Inference** separation at the tool schema level (`Literal["verified_fact", "inference", "hypothesis"]`).
     - `audit_study_integrity(study_id)`: Checks that every cited `source_id`/DOI in a draft resolves in `sources.jsonl`/DuckDB and every reported metric matches a logged `experiment_run`.
  3. **White-Space Empirical Data Connectors (3 tools + skill scripts):**
     - `fetch_macro_series(source: Literal["fred", "worldbank"], series_id, start_date, end_date)`: Queries FRED (`api_key`) or World Bank v2 (`?format=json`) and saves Parquet/CSV directly into `studies/<study_id>/data/` (returning schema + summary stats instead of dumping megabytes into LLM context).
     - `fetch_sec_edgar_facts(cik_or_ticker, concept_filter)`: Queries `data.sec.gov/api/xbrl/companyfacts/CIK{10d}.json` with compliant `User-Agent`, writing structured financial tables to disk.
     - `fetch_geo_or_climate_dataset(source: Literal["ncbi_geo", "open_meteo", "noaa"], query_or_coords)`: Writes GEO metadata/SOFT briefs or Open-Meteo/NOAA weather time series to disk for downstream `scipy`/`statsmodels` analysis.
  4. **Statistical & Symbolic Gate (2 tools):**
     - `run_statistical_audit(data_path, test_type, formula_or_cols)`: Executes deterministic `scipy`/`statsmodels` checks (effect sizes, CIs, multiple-testing corrections) rather than letting the LLM estimate p-values in prose.
     - `verify_symbolic_derivation(expr_lhs, expr_rhs, assumptions)`: Uses `sympy` to verify algebraic/calculus identities before inclusion in LaTeX drafts.

### 3. Maximizing `.agents/plugins/research-by-agent-lab/` (Plugin + Rules + Hooks)
- **`skills/`:** Create domain skills for the white-space gaps (`citation-cross-verifier`, `macro-finance-edgar-fred`, `ncbi-geo-transcriptomics`, `climate-openmeteo-noaa`, `statistical-verification-gate`) using the exact `uv run --python 3.12 /abs/path/script.py` + `SKILL.md` frontmatter pattern (~100 tokens idle) so they pair seamlessly with Google's installed science plugins.
- **`rules/`:** Enforce Windows `uv run --python 3.12` (never bare `python`/`python3`), mandatory `User-Agent`/`email` headers, and strict fact-vs-inference labeling.
- **`hooks/`:** Pre/post-execution hooks that validate `.env` key presence safely (mirroring the `credentials` skill) and verify `sources.jsonl` schema integrity before study completion.
