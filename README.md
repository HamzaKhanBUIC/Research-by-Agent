# Research by Agent (`RBA-Lab`)

**Human-directed, agent-executed computational research laboratory built on Antigravity 2.0** — where every study is **pre-registered before experimentation**, every citation is **API-verified and retraction-screened live**, every quantitative claim traces cryptographically to **immutable JSONL ledgers**, and every finished manuscript undergoes **fresh-context cross-model adversarial peer review** before human sign-off.

- **Principal Investigator & Human Approver:** **Hamza Imran**
- **Autonomous Execution Engine:** AI Research Agents (Orchestrator, Scouts, Experiment Engineers, Elo Judge, and Fresh-Context Adversarial Critic) running the **RBA-OS 6-Stage Pipeline**
- **Verification Standard:** Zero fabricated citations or numbers · Evaluator Isolation (`evaluator != generator`) · Mandatory Negative Controls & Benjamini–Hochberg FDR (`q < 0.05`) · Honest Null Publication (`completed_no_winner`)

---

## Published & Audited Studies

| Study | Domain | Status / Outcome | Verified Scale & Key Empirical Finding | Artifacts & Audit Proof |
| :--- | :--- | :--- | :--- | :--- |
| **Study 1:** [Post-Fix Retraction Sync Lag Between Crossref Retraction Watch and OpenAlex (2024–2026)](./studies/2026-11-26_retraction-sync-audit/PAPER.md) | Science-of-Science | `completed_no_winner` (Falsified primary sync-failure hypotheses) | `N = 1,500` stratified 2024–2026 Retraction Watch DOIs + `N = 500` `NC-1` controls. **`1,493/1,500` (`99.53%`)** indexed with **`0/1,493` (`0.00%`)** `is_retracted` misses across all 13 major publishers (`0/1,277`); exposed **`7/1,500` (`0.47%`, 6/7 Elsevier)** unindexed DOIs and **`2/2` (`100%`)** unflagged arXiv shadow preprints (`2012.13627v1`, `2502.01469v2`). | [Pre-Reg](./studies/2026-11-26_retraction-sync-audit/pre_registration.md) · [PAPER.md](./studies/2026-11-26_retraction-sync-audit/PAPER.md) · [LaTeX](./studies/2026-11-26_retraction-sync-audit/paper/main.tex) · [Overleaf/arXiv ZIP](./studies/2026-11-26_retraction-sync-audit/paper/overleaf_arxiv_bundle.zip) · [Review (`7/10`, 0 Critical + Revisions)](./studies/2026-11-26_retraction-sync-audit/trace/review_response.md) · Ledger `16/16/4` (`passed: true`) |
| **Study 2:** [Asymmetric Format Erosion and Task-Dissociated Epistemic Abstention Under LLM Weight Quantization](./studies/2026-11-26_quantization-abstention-collapse/PAPER.md) | LLM Safety & Quantization | `partially_confirmed` (`Verdict: PASS`, `8/10` Overall) | **`6,400` GPU evaluations** (`FP16`/`INT8`/`4-bit NF4`/bit-exact `AWQ`) across `Qwen2.5-3B`, `Qwen2.5-7B`, and `Meta-Llama-3.1-8B` (`240` pairs = `480` items/model + `80`-pair zero-shot ablation; **`9.99` Colab CUs**). `m = 72` BH-FDR (`29` sig `q < 0.05`): dual-clause aggregate `H1a` refuted, while `strict` `ABSTAIN:` drops `-12.50 pp` to `-17.50 pp`, exploratory `MISSING_VAR` drops up to `-40.00 pp`, and `AWQ` inverts with scale (`+6.67 pp` rescue at `7B` vs. `-38.33 pp` `FALSE_PREMISE` answerable drop). | [Pre-Reg](./studies/2026-11-26_quantization-abstention-collapse/pre_registration.md) · [PAPER.md](./studies/2026-11-26_quantization-abstention-collapse/PAPER.md) · [LaTeX](./studies/2026-11-26_quantization-abstention-collapse/paper/main.tex) · [Overleaf/arXiv ZIP](./studies/2026-11-26_quantization-abstention-collapse/paper/overleaf_arxiv_bundle.zip) · [Carbon Round 2 (`PASS`, `8/10`)](./studies/2026-11-26_quantization-abstention-collapse/trace/carbon_review_round2.md) · Ledger `19/22/6` (`passed: true`) |
| **Study 3:** [The Pinning Paradox: Strict Direct Constraints Coexist with Amplified Transitive CVE Burden and Lockfile Staleness in AI/Agent Python Repositories](./studies/2026-11-28_ai-agent-supply-chain-cve/PAPER.md) | SE & Security (`T05`) | `partially_confirmed` (`Verdict: PASS`, `9/10` Overall) | **`N = 142` caliper-matched `2021–2026` repos** (`71` `AI_AGENT` vs. `71` `SCI_PYTHON`, `99.95%` PyPI resolution, `95.47%` eligible parse rate). `m = 21` BH-FDR (`19` sig `q < 0.05`): reverses $H_{1a}$ (`6.5x` higher exact pins `27.18%` vs. `4.16%`, `q = 0.000293`), yet `2.73x` larger 2-hop DAGs (`91.83` vs. `33.63`) sustain **`50.70%` vs. `5.63%` latest** (`OR = 17.23`, `q = 6.95e-9`) and **`67.61%` vs. `26.76%` active** CVE prevalence (`HC3` adjusted `q <= 0.0398`). Across `49` lockfiles, static pins trap **`67.24` vs. `4.14` CVEs** (`q = 2.03e-7`; `109.42` vs. `6.67` in `AI_AGENT`), with `4.5x` staleness (`310d` vs. `69d`) and lower remediation (`66.28%` vs. `83.85%`, `q = 1.40e-99`). | [Pre-Reg](./studies/2026-11-28_ai-agent-supply-chain-cve/pre_registration.md) · [PAPER.md](./studies/2026-11-28_ai-agent-supply-chain-cve/PAPER.md) · [LaTeX](./studies/2026-11-28_ai-agent-supply-chain-cve/paper/main.tex) · [Overleaf/arXiv ZIP](./studies/2026-11-28_ai-agent-supply-chain-cve/paper/overleaf_arxiv_bundle.zip) · [Carbon Round 1 (`PASS`, `9/10`)](./studies/2026-11-28_ai-agent-supply-chain-cve/trace/carbon_review_round1.md) · Ledger `19/10/6` (`passed: true`) |

---

## Visual Highlights (300-DPI Audited Figures)

<p align="center">
  <img src="./studies/2026-11-28_ai-agent-supply-chain-cve/evidence/figures/fig1_pinning_vs_exposure.png" width="49%" alt="Study 3 Pinning Paradox vs CVE Exposure" />
  <img src="./studies/2026-11-28_ai-agent-supply-chain-cve/evidence/figures/fig3_lockfile_stale_pin_trap.png" width="49%" alt="Study 3 Lockfile Stale-Pin Trap" />
</p>
<p align="center">
  <img src="./studies/2026-11-26_quantization-abstention-collapse/evidence/figures/fig1_abstention_vs_accuracy.png" width="49%" alt="Study 2 Abstention vs Accuracy Trade-offs" />
  <img src="./studies/2026-11-26_retraction-sync-audit/evidence/figures/fig1_concordance_by_year.png" width="49%" alt="Study 1 OpenAlex Retraction Sync Concordance" />
</p>

---

## RBA-OS 6-Stage Research Engine

1. **Stage 0 — Portfolio Gate & Pre-Registration:** 6 Hard Kill-Gates + 100-point anchored rubric ([`03_TOPIC_SELECTION_METRICS_AND_RUBRIC.md`](./docs/03_TOPIC_SELECTION_METRICS_AND_RUBRIC.md)) + Git-locked `pre_registration.md` & `program.md` prior to data collection.
2. **Stage 1 — Multi-API Literature Triangulation:** Live parallel verification across OpenAlex, arXiv, Semantic Scholar, Crossref, and Europe PMC with `is_retracted == false` checks and `sources.jsonl -> evidence.jsonl -> claims.jsonl` provenance.
3. **Stage 2 — Hypothesis Generation & Elo Tournament:** Multi-perspective `Bit-Flip-Spark` hypotheses ranked via blind pairwise Elo (`init = 1200`) debates.
4. **Stage 3 — Git-Ratchet Experimentation:** Locked evaluators (`evaluator != generator`), untracked optimization ledgers, log redirection, multi-seed variance, Benjamini–Hochberg FDR (`q < 0.05`), and transparent `completed_no_winner` publishing for falsified hypotheses.
5. **Stage 4 — Cross-Model Adversarial Audit:** Fresh-context `gemini-4-carbon` red-team peer review (`<= 2` rounds) + deterministic zero-LLM `audit_study_ledger` + `pytest`/`ruff`.
6. **Stage 5 — 4-Layer ARA Publication Packaging:** Overleaf/arXiv-ready `overleaf_arxiv_bundle.zip` (`main.tex` + `references.bib` + `figures/`), 300-DPI PNG/SVG figures, `PAPER.md`, and `trace/` audit logs.

---

## 3-Tier Model Routing (`agy`)

- **Tier 1 (Orchestrator & Synthesis):** `gemini-4-neon-xhigh`
- **Tier 2 (Scouts & Experiment Engineers):** `gemini-4-hydrogen-high`
- **Tier 3 (Elo Judge & Adversarial Critic):** `gemini-4-carbon-high` / `gemini-4-carbon-medium` + `gemini-4-neon-xhigh`

---

## Independent Verification & Quick-Start (Windows / Python 3.12 via `uv`)

Anyone cloning this repository can verify code formatting, tests, lab invariants, and study reproducibility deterministically:

```powershell
# Run lint, formatting, root tests, study reproducibility tests, and lab health checks
uv run ruff format --check mcp_server tools tests
uv run ruff check mcp_server tools tests
uv run pytest -v
uv run pytest studies/2026-11-26_retraction-sync-audit/tests -v
uv run pytest studies/2026-11-26_quantization-abstention-collapse/tests -v
uv run pytest studies/2026-11-28_ai-agent-supply-chain-cve/tests -v
uv run python tools/verify_lab.py

# Scaffold a new study or build an Overleaf/arXiv zip bundle
uv run python tools/new_study.py --slug my-study --title "Study Title" --domain "Domain"
uv run python tools/build_arxiv_bundle.py --study-dir studies/2026-11-26_quantization-abstention-collapse
```

Every finished study is also verified with `audit_study_ledger` (via [`mcp_server/lab_core.py`](./mcp_server/lab_core.py)) confirming zero orphan evidence/claims and zero retracted citations.

---

## Repository Architecture

- [`docs/`](./docs/) — Institutional charter ([`00`](./docs/00_LAB_CHARTER_AND_ARCHITECTURE.md)), 191-source meta-research synthesis ([`01`](./docs/01_META_RESEARCH_SYNTHESIS.md)), API matrix ([`02`](./docs/02_CAPABILITY_AUDIT_AND_TOOL_MATRIX.md)), topic rubric & Top-10 portfolio ([`03`](./docs/03_TOPIC_SELECTION_METRICS_AND_RUBRIC.md)), SOPs ([`04`](./docs/04_INSTITUTIONAL_RESEARCH_PROTOCOLS.md)), and 8-role prompt library ([`05`](./docs/05_PROMPT_LIBRARY.md))
- [`mcp_server/`](./mcp_server/) — 12-tool `rba-lab-mcp` verification & provenance server (`mcp` over stdio)
- [`.agents/plugins/research-by-agent-lab/`](./.agents/plugins/research-by-agent-lab/) — Antigravity 2.0 plugin (MCP config, lifecycle hooks, safety rules, and 6 progressive-disclosure skills)
- [`templates/study_template/`](./templates/study_template/) — Pre-registration, `program.md`, and ledger schemas
- [`tools/`](./tools/) — [`new_study.py`](./tools/new_study.py), [`dispatch_worker.py`](./tools/dispatch_worker.py), [`colab_gpu.py`](./tools/colab_gpu.py), [`build_arxiv_bundle.py`](./tools/build_arxiv_bundle.py), [`verify_lab.py`](./tools/verify_lab.py)
- [`studies/`](./studies/) — Complete versioned studies, data manifests, locked evaluators, figures, Overleaf/arXiv bundles, and audit traces
