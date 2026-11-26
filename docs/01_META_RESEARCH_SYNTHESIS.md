# RBA-Lab Meta-Research Synthesis (Tracks 1–5)

**Verification Date:** `2026-11-26`  
**Evidence Corpus:** **191 deduplicated canonical sources** consolidated in [`meta_research/sources.jsonl`](../meta_research/sources.jsonl) across five parallel deep-research tracks:
- Track 1: [`track_1_github_ai_scientists.md`](../meta_research/tracks/track_1_github_ai_scientists.md) (33 GitHub & paper sources)
- Track 2: [`track_2_papers_benchmarks_rigor.md`](../meta_research/tracks/track_2_papers_benchmarks_rigor.md) (20 primary institutional papers & benchmarks)
- Track 3: [`track_3_practitioner_workflows.md`](../meta_research/tracks/track_3_practitioner_workflows.md) (56 practitioner workflow & hook sources)
- Track 4: [`track_4_mcps_tools_antigravity.md`](../meta_research/tracks/track_4_mcps_tools_antigravity.md) (42 MCP repos, 21 live API probes, 46 installed plugin skills)
- Track 5: [`track_5_domains_and_metrics.md`](../meta_research/tracks/track_5_domains_and_metrics.md) (41 domain, API, and portfolio-metric sources)

---

## 1. Evolution of Autonomous Research Systems (2024–2026)

Our GitHub and literature audit (`Track 1` & `Track 2`) reveals three distinct architectural generations:

1. **Generation 1 (2024–Early 2025) — Prose-First Monoliths:** `SakanaAI/AI-Scientist` (`15,052★`), `SamuelSchmidgall/AgentLaboratory` (`5,946★`), and `stanford-oval/storm` (`31,963★`). Independent audit `arXiv:2502.14297` documented up to **42% experiment failures**, median **5 citations per paper** (only 5/34 post-2020), placeholder text, and hallucinated metrics.
2. **Generation 2 (2025) — Tree Search & CodeAct Environments:** `WecoAI/aideml` (`1,633★`), `SakanaAI/AI-Scientist-v2` (`7,560★`), `microsoft/RD-Agent` (`15,510★`, leading `MLE-bench` at `30.22 ± 1.5%`), `snap-stanford/Biomni` (`4,115★`), `HKUDS/AI-Researcher` (`5,909★`), and FutureHouse (`paper-qa` `9,673★`, `robin` `765★`, `aviary` `291★`, `ldp` `139★`). Replaced linear loops with BFTS (`Journal`/`Node`) and execution-feedback DAGs (`Co-STEER`), though `SakanaAI` acknowledged lower execution reliability when removing fixed templates.
3. **Generation 3 (2026) — Harness-First Orchestrators & Sealed Evaluators:** Sparked by `karpathy/autoresearch` (`100,658★`, created `2026-03-06`), the 2026 wave—`SakanaAI/AI-Scientist-v3` (`764★`, `arXiv:2610.18933`), `aiming-lab/AutoResearchClaw` (`14,956★`, `arXiv:2605.20025`), `google-research/paper-orchestra` (`6,494★`, `arXiv:2604.05018`), `dwzhu-pku/PaperBanana` (`7,695★`), `sapientinc/PRAXIST` (`5,465★`), `EvoScientist` (`5,114★`), `EvoMap/AutoResearch` (`3,112★`), `OpenNSWM-Lab/FAROS` (`3,051★`), `RUC-NLPIR/Arbor` (`1,156★`), `ARA-Labs/Agent-Native-Research-Artifact` (`713★`), and `K-Dense-AI/scientific-agent-skills` (`58,569★`)—delegates coding to frontier agent CLIs behind **host-sealed evaluators**, **git ratchets**, **numeric whitelists**, and **cross-model critics**.

---

## 2. The Institutional Benchmarks & The Verification Gap

Synthesizing 9 benchmarks and 2 systematic audits (`Track 2`) proves that **claim verification, not generation, is the limiting reagent**:

| Benchmark / Audit | Scope | Frontier Agent Score | Human / Anchor Baseline | Core Failure Mode Exposed |
| :--- | :--- | :--- | :--- | :--- |
| **PaperBench** (`arXiv:2504.01848`) | 20 ICML Spotlight/Oral papers (8,316 rubric items) | 21.0% (Claude 3.5 Sonnet) / 26.6% subset | 41.4% (ML PhDs, 48h) | Long-horizon engineering & experiment completion |
| **MLE-bench** (`arXiv:2410.07095`) | 75 offline Kaggle competitions | 16.9% `pass@1` (AIDE+o1); 30.22% (`RD-Agent`) | Kaggle medals | Pipeline bugs & unrecovered crashes |
| **CORE-Bench** (`arXiv:2409.11363`) | 270 tasks from 90 papers | 21.48% Hard (`CORE-Agent` + GPT-4o) | ~2x speedup w/ HITL (`2606.26158`) | Environment setup, figure verification, shortcuts |
| **LAB-Bench** (`arXiv:2407.10362`) | >2,400 bio MCQs + 41 Cloning | 0.20 Cloning open-answer | PhD biologists | MCQ distractor guessing vs. open-answer collapse |
| **BixBench** (`arXiv:2503.00096`) | 60 bioinformatics notebooks | 17% open-answer | Published study outcomes | Multi-step statistical/Jupyter trajectory errors |
| **ScienceAgentBench** (`arXiv:2410.05080`) | 102 SME-validated tasks | 32.4%–42.2% (`o1-preview` + debug) | SME workflows | High token cost + complex scientific coding |
| **RE-Bench** (`arXiv:2411.15114`) | 7 open-ended ML R&D envs | 4x human at 2h; **0.5x human at 32h** | 61 human experts | Horizon inversion past 8 hours |
| **Scientist-Bench** (`arXiv:2505.18705`) | 22 anonymized AI papers | 93.8% completeness; **2.65/5** correctness | Target human papers | Silent method-code substitution (claimed DiT, coded ViT) |
| **ResearchClawBench** (`arXiv:2606.07591`) | 40 tasks across 10 disciplines | 21.5/100 (Claude Code) | 50.0 (target paper match) | Protocol mismatch & evidence mismatch |
| **Verification Gap Survey** (`arXiv:2608.05179`) | 24 runnable AI scientists | 83% release code; **38% seeds/traces**; **38% novelty** | **0/9 L4 systems** have validated in-loop oracle | Hallucinated citations, cherry-picking, hidden labor |

---

## 3. Fused Design Decisions (Adopt vs. Reject)

Combining **Google DeepMind AI Co-Scientist**, **Anthropic Multi-Agent Research System**, **Track 3 Practitioner Patterns**, and **Track 4 MCP Economics** yields our concrete architectural choices:

### Adopted Patterns
1. **7-Role Co-Scientist + Anthropic Compression Topology:** Orchestrator persists plans externally before context truncation; parallel `Hydrogen` scouts read primary sources and write bounded artifacts directly to disk ("minimizing the game of telephone"); `Carbon`/`Neon` acts as independent Ranking Elo Judge (`init=1200`), `CitationAgent`, and Red-Team Reviewer.
2. **Karpathy + Arbor + AI-Scientist-v3 Ratchet:** Immutable evaluation scripts (`eval/` / `prepare.py`), editable experiment scripts, `> run.log 2>&1` log redirection, untracked `ledger.jsonl` / `results.tsv` (surviving `git reset`), and explicit `completed_no_winner` negative-result preservation.
3. **Lean MCP (<=12 Tools) + Lazy Skills:** Following `54yyyu/zotero-mcp` measurements (`7,752–10,971` MCP schema tokens per request vs. `98` tokens per idle `SKILL.md`), `rba_lab_mcp.py` exposes strictly 12 stateful/verification tools, while all 46 installed Google Science plugin skills and 6 RBA-Lab skills load on demand.
4. **Hooks > Prose (`exit 2` / JSON Gates) + Zero-LLM Audits:** `SessionStart` and `PostToolUse` hooks enforce invariants deterministically; `audit_study_ledger` programmatically blocks orphan claims, orphan evidence, and retracted DOIs without relying on LLM self-attestation.
5. **Anti-Bias Topic Calibration (`HindSight` `arXiv:2603.15164`):** Because static LLM novelty judges negatively correlate with real impact ($\rho \approx -0.29$), every candidate topic must pass 6 deterministic Kill-Gates and a live OpenAlex/arXiv overlap check.

### Explicitly Rejected Anti-Patterns
- **Rejected:** `pickle` / `dill` state files (`AgentLaboratory`, `RD-Agent`) — brittle and opaque; replaced with versioned JSONL/Markdown/DuckDB.
- **Rejected:** Same-model self-review or forced positive wins — replaced with cross-model read-only critics (`<=2` rounds) and mandatory negative-result logging.
- **Rejected:** Bloated `AGENTS.md` ("MD-Creep" > 250 lines) or eager preloading of dozens of MCP servers (such as enabling all 11 GCP MCPs in `data-agent-kit-plugin` globally).
- **Rejected:** Unthrottled Google Scholar scraping or unauthenticated `pydantic/mcp-run-python` (archived upstream due to Pyodide/Deno escape risks).
