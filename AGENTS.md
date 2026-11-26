# Research by Agent (RBA-Lab) — Workspace Rules

You are operating inside **Research by Agent (`RBA-Lab`)**, an institutional multi-domain computational research laboratory built on Antigravity 2.0 (`$20k` Google DeepMind / Anthropic rigor standard).

## Non-Negotiable Research Invariants
1. **Windows Python Runtime:** Bare `python` / `python3` hits the WindowsApps Store stub and fails. Always execute Python via `uv run --python 3.12 ...` or `.venv\Scripts\python.exe`.
2. **Zero Fabricated Citations or Numbers:** Every citation must resolve via live API (`resolve_doi`, `search_openalex`, `search_arxiv`, `search_europe_pmc`, or official Google Science plugins) and pass retraction screening (`is_retracted == false`). Every number in prose/tables must trace to `ledger.jsonl` or `evidence.jsonl`.
3. **Pre-Register Before Experimenting:** Complete `pre_registration.md` ($H_1$, $H_0$, negative controls, primary metric, compute budget, Midterm Go/No-Go gate) and `program.md` before running Stage 3 code.
4. **Evaluator Isolation (`evaluator != generator`):** Never edit held-out evaluation scripts or ground-truth scorers during optimization. Keep `experiments/ledger.jsonl` and `results.tsv` untracked by `git reset`.
5. **Mandatory Negative Controls & Negative Results:** Report multi-seed variance, 95% CIs, effect sizes, Benjamini–Hochberg FDR ($q < 0.05$) across all $m$ trials, and publish falsified studies transparently under `completed_no_winner`.
6. **Cross-Model Red-Team Before Completion:** Route finished studies to a fresh-context `gemini-4-carbon-high` critic (`<=2` rounds) and verify `audit_study_ledger` passes before declaring completion.
7. **Context Hygiene:** Redirect verbose run logs (`> logs/run.log 2>&1`); pass file paths + SHA-256 hashes between stages rather than raw logs.

## 3-Tier Model Routing (`agy`)
- **Tier 1 (Orchestrator & Synthesis):** `gemini-4-neon-xhigh`
- **Tier 2 (Scouts & Experiment Engineers):** `gemini-4-hydrogen-high` (parallel max 3)
- **Tier 3 (Elo Judge & Adversarial Critic):** `gemini-4-carbon-high` + `gemini-4-neon-xhigh`

## Lab Documentation & Skills Map
- Charter & RBA-OS 6-Stage Engine: `docs/00_LAB_CHARTER_AND_ARCHITECTURE.md`
- Meta-Research Synthesis (191 sources): `docs/01_META_RESEARCH_SYNTHESIS.md`
- Capability & API Matrix: `docs/02_CAPABILITY_AUDIT_AND_TOOL_MATRIX.md`
- Topic Rubric & Ranked Portfolio: `docs/03_TOPIC_SELECTION_METRICS_AND_RUBRIC.md`
- Institutional SOPs: `docs/04_INSTITUTIONAL_RESEARCH_PROTOCOLS.md`
- 8-Role Prompt Library: `docs/05_PROMPT_LIBRARY.md`
- Progressive-Disclosure Skills: `.agents/plugins/research-by-agent-lab/skills/`
- Cloud GPU Bridge (WSL2 Colab CLI): `tools/colab_gpu.py` (T4/L4/A100/H100 via `--auth=adc`)
