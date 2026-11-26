# Research by Agent (RBA-Lab): Institutional Charter & Architecture

**Organization:** Research by Agent (`RBA-Lab`)  
**Workspace:** `c:\Users\Hamza Imran\Desktop\Research by Ai Agents`  
**Operating Standard:** \$20,000 Institutional Research Lab Benchmark (Google DeepMind / Anthropic Calibre)  
**Platform:** Antigravity 2.0 (`agy` CLI + Desktop App + Workspace Plugin Architecture)  
**Version:** 1.0.0 (`2026-11-26`)

---

## 1. Mission & Institutional Mindset

**Mission:** Operate an autonomous, multi-domain computational research laboratory inside Antigravity 2.0 capable of selecting high-leverage scientific problems, triangulating primary literature without hallucination, executing falsifiable empirical experiments on verifiable public data, surviving cross-model adversarial review, and publishing reproducible research artifacts (Overleaf-ready LaTeX, BibTeX, codebases, and evidence ledgers).

The **\$20k Lab Benchmark** is a **rigor standard**, not a license to burn tokens. Our meta-research across 191 verified sources ([`meta_research/sources.jsonl`](../meta_research/sources.jsonl)) proves that unconstrained multi-agent loops burn ~15x tokens while still scoring only **16.9%–26.6%** on end-to-end replication benchmarks (`PaperBench`, `MLE-bench`, `CORE-Bench`, `ResearchClawBench`) due to the **Verification Gap** (`arXiv:2608.05179`). RBA-Lab closes this gap through **structural determinism**: locked evaluators, untracked experiment ledgers, live API citation verification, and cross-model adversarial critics.

---

## 2. The Fused RBA-OS 6-Stage Research Engine

RBA-Lab fuses the strongest verified mechanisms from **Google DeepMind AI Co-Scientist** (`arXiv:2502.18864`), **Anthropic Multi-Agent Research System**, **Karpathy `autoresearch`** (`100,658★`), **Sakana `AI-Scientist-v3`** (`arXiv:2610.18933`), **Google Research `paper-orchestra`** (`arXiv:2604.05018`), **`AutoResearchClaw`** (`arXiv:2605.20025`), **`Arbor`** (`arXiv:2606.11926`), **`ARA-Labs`** (`arXiv:2604.24658`), and **FutureHouse `PaperQA2`**:

```mermaid
flowchart TD
    S0["Stage 0: Portfolio Gate & Pre-Registration\n(6 Kill-Gates + 100-pt Rubric + pre_registration.md)"] --> S1
    S1["Stage 1: Multi-API Literature Triangulation\n(OpenAlex + arXiv + Crossref + PubMed/EPMC + Retraction Screen)"] --> S2
    S2["Stage 2: Hypothesis Generation & Elo Tournament\n(STORM Perspectives + DeepMind Proximity & Pairwise Elo)"] --> S3
    S3["Stage 3: Git-Ratchet Experimentation\n(Locked Eval + Mutable Code + Untracked ledger.jsonl + Negative Controls)"] --> S4
    S4["Stage 4: Cross-Model Adversarial Audit\n(Carbon/Neon Read-Only Critic + Deterministic audit_study_ledger + <=2 Rounds)"] --> S5
    S5["Stage 5: Publication & 4-Layer ARA Packaging\n(Overleaf LaTeX/BibTeX + Matplotlib/SVG + VerifiedRegistry + Repo)"]
    S4 -->|"Falsified / Kill-Gate Triggered"| N0["Publish Verified Negative Result\n(completed_no_winner Policy)"]
```

### Stage-by-Stage Architecture & Lineage

| Stage | Core Mechanism | Primary Lineage Adopted | Deterministic Enforcement |
| :--- | :--- | :--- | :--- |
| **Stage 0: Selection & Lock** | Evaluate topic against 6 Kill-Gates + 100-pt rubric; lock `pre_registration.md` & `program.md` before touching data. | DARPA Heilmeier Catechism, `HindSight` (`arXiv:2603.15164`), `FAROS` `PlanPackage` | `score_research_topic` MCP tool + immutable `pre_registration.md` |
| **Stage 1: Triangulation** | Parallel breadth-first search ("start wide, then narrow") across OpenAlex, arXiv, Crossref, PubMed; live retraction & OA PDF checks. | Anthropic `Subagent` fan-out, `PaperQA2`, Antigravity `scientific-literature` | `sources.jsonl` + `evidence.jsonl` (SHA-256 PDF hash + page locators) |
| **Stage 2: Elo Tournament** | Generate multi-perspective hypotheses (`Bit-Flip-Spark`); cluster via proximity; rank via pairwise Elo (init 1200) debates. | DeepMind Co-Scientist (`arXiv:2502.18864`), `stanford-oval/storm`, `HypoGen` | Separate `Generator` vs. `Ranking Judge` (`gemini-4-carbon-high`) |
| **Stage 3: Git Ratchet** | Edit only target experiment module; keep evaluator & held-out split read-only; redirect logs (`> run.log 2>&1`); commit improvements or `git reset`. | `karpathy/autoresearch`, `Arbor` worktrees, `AI-Scientist-v3` sealed evaluators | `record_experiment_run` -> untracked `ledger.jsonl` & `results.tsv` |
| **Stage 4: Adversarial Audit** | Fresh-context cross-model critic (`Carbon` / `Neon`) checks method-code alignment, FDR (`q < 0.05`), and numeric parity (`<=2` rounds). | Anthropic `CitationAgent`, `AutoResearchClaw` `VerifiedRegistry`, `EvoMap`, `groundtruth` | `audit_study_ledger` + `pytest` + `ruff` + `tools/verify_lab.py` |
| **Stage 5: Publication** | Compile 4-layer ARA bundle (`PAPER.md`, `logic/`, `src/`, `trace/`, `evidence/`) + Overleaf-ready `.tex`/`.bib` + `matplotlib`/SVG plots. | `paper-orchestra`, `ARA-Labs`, `PaperBanana` visual critique | Score-gated rollback; zero `TODO`s; 100% citation key parity |

---

## 3. Three-Tier Multi-Model Routing Architecture

Verified against `agy models` on `2026-11-26`. Explicit model pinning eliminates the **Subagent Model-Inheritance Trap** (subagents silently burning frontier quotas on file search) and **Same-Model Self-Ratification Bias**:

| Tier | `agy` Model ID | Human Name | Assigned Lab Roles | Operational Guardrails |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Orchestrator** | `gemini-4-neon-xhigh` | Gemini 4 Neon (XHigh) | Head of Research, Plan Author, Hypothesis Synthesis, Final Publication Packager | Owns `pre_registration.md`, `program.md`, conflict resolution, and final Go/No-Go decisions. |
| **Tier 2: High-Velocity Workers** | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | Literature & Prior-Art Scouts, Data Harvesters, Experiment Engineers, Plotting Workers | Dispatched via subagents or `tools/dispatch_worker.py` (concurrency cap `<=3`); returns bounded files/summaries, never raw dumps. |
| **Tier 3: Adversarial Critic & Judge** | `gemini-4-carbon-high` (paired w/ `gemini-4-neon-xhigh`) | Gemini 4 Carbon (High) | Pairwise Elo Judge, Statistical & Reproducibility Auditor, Read-Only Red-Team Reviewer | Runs in a **fresh read-only context** comparing only `pre_registration.md`, code diff, `ledger.jsonl`, and draft; capped at **<=2 revision rounds**. |

---

## 4. Antigravity 2.0 Platform Maximization

RBA-Lab leverages Antigravity 2.0's native customization stack without bloating context windows:

1. **Workspace Plugin (`.agents/plugins/research-by-agent-lab/`):** Packages our lean 12-tool MCP server (`mcp_config.json`), lifecycle hooks (`hooks.json`), concise always-on invariants (`rules/AGENTS.md` < 3 KB), and 6 progressive-disclosure skills (`skills/`).
2. **Official Google Science Plugins (Already Installed — Zero Duplication):** RBA-Lab delegates biomedical, chemical, genomic, and structural tasks directly to Antigravity's 46 pre-installed science skills (`scientific-literature`, `chemistry`, `genomics`, `structural-biology`) rather than re-wrapping their 30+ databases in our MCP server.
3. **Deterministic Lifecycle Hooks:** `SessionStart` injects active lab state and `uv run --python 3.12` discipline; `PostToolUse` audits file mutations inside `studies/` to `logs/audit_trail.jsonl`.
4. **Windows Python Isolation:** Bare `python` hits the Microsoft Store stub; all lab code and MCP servers execute deterministically through `uv` (`Python 3.12.13` in `.venv`).
5. **Scheduled Overnight Loops:** Antigravity 2.0's `schedule` / `/automation` capability supports bounded unattended `autoresearch`-style sweeps using `tools/dispatch_worker.py` with strict max-iteration and timeout ceilings.

---

## 5. Non-Negotiable Institutional Invariants

1. **No Fabricated Citations or Metrics:** Every citation must resolve via live API (`Crossref`, `OpenAlex`, `arXiv`, `PubMed`) and pass retraction screening (`is_retracted == false`). Every number in prose/tables must trace to a logged `ledger.jsonl` / `evidence.jsonl` record.
2. **Evaluator Isolation (`evaluator != generator`):** An experiment engineer never modifies held-out evaluation scripts or ground-truth scorers during a ratchet loop.
3. **Mandatory Negative Results & Dead Ends:** Failed hypotheses (`discard` / `crash` / falsified $H_1$) remain permanently in untracked `ledger.jsonl` / `results.tsv` and are reported honestly under the `completed_no_winner` policy.
4. **Context Hygiene:** Root `AGENTS.md` stays strictly `< 200` lines (`< 24 KB` hard cap); long outputs redirect to `logs/` and return bounded paths + metrics.
