# Research by Agent (`RBA-Lab`)

Institutional multi-domain computational research laboratory built for **Antigravity 2.0** (`$20k` Google DeepMind / Anthropic rigor standard).

## RBA-OS 6-Stage Research Engine
1. **Stage 0 — Portfolio Gate & Pre-Registration:** 6 Hard Kill-Gates + 100-point rubric (`score_research_topic`) + locked `pre_registration.md` & `program.md`.
2. **Stage 1 — Multi-API Literature Triangulation:** Parallel breadth-first search across OpenAlex, arXiv, Semantic Scholar, Crossref, and Europe PMC/PubMed with mandatory retraction screening and `sources.jsonl` -> `evidence.jsonl` -> `claims.jsonl` provenance.
3. **Stage 2 — Hypothesis Generation & Elo Tournament:** Multi-perspective `Bit-Flip-Spark` hypotheses ranked via blind pairwise Elo (`init=1200`) debates.
4. **Stage 3 — Git-Ratchet Experimentation:** Isolated branches, locked evaluators (`evaluator != generator`), log redirection, multi-seed variance, Benjamini–Hochberg FDR (`q < 0.05`), and untracked `experiments/ledger.jsonl` + `results.tsv` preserving negative results (`completed_no_winner`).
5. **Stage 4 — Cross-Model Adversarial Audit:** Fresh-context `gemini-4-carbon-high` red-team review (`<=2` rounds) + deterministic `audit_study_ledger` + `pytest`/`ruff`.
6. **Stage 5 — 4-Layer ARA Publication Packaging:** Overleaf-ready `main.tex` & `references.bib`, 300-DPI `matplotlib`/SVG plots, `PAPER.md`, and `trace/` dead-end logs.

## 3-Tier Model Routing (`agy`)
- **Tier 1 (Orchestrator & Synthesis):** `gemini-4-neon-xhigh`
- **Tier 2 (Scouts & Experiment Engineers):** `gemini-4-hydrogen-high`
- **Tier 3 (Elo Judge & Adversarial Critic):** `gemini-4-carbon-high` + `gemini-4-neon-xhigh`

## Quick-Start Commands (Windows)
> Always run Python via `uv run --python 3.12 ...` or `.venv\Scripts\python.exe` (never bare `python`).

```powershell
# Scaffold a new study
uv run python tools/new_study.py --slug my-study --title "Study Title" --domain "Science-of-Science"

# Dispatch a model-pinned worker
uv run python tools/dispatch_worker.py --tier hydrogen --mode plan --inline "Summarize ..."

# Run an ephemeral Colab A100 GPU script via WSL2 Debian
uv run python tools/colab_gpu.py run experiments/train.py --gpu A100

# Run full verification suite
uv run ruff check mcp_server tools tests
uv run pytest -v
uv run python tools/verify_lab.py
```

## Directory Layout
- `docs/` — Institutional charter, meta-research synthesis (191 verified sources), capability audit, rubric & Top 10 portfolio, SOPs, and 8-role prompt library
- `mcp_server/` — 12-tool `rba-lab-mcp` server (`mcp 2.3.0` `MCPServer` over stdio)
- `.agents/plugins/research-by-agent-lab/` — Antigravity 2.0 plugin (MCP config, `SessionStart`/`PostToolUse` hooks, rules, and 6 progressive-disclosure skills)
- `templates/study_template/` — Pre-registration, `program.md`, and ledger templates
- `tools/` — `new_study.py`, `dispatch_worker.py`, `colab_gpu.py`, `verify_lab.py`
- `studies/` — Active and archived research studies
