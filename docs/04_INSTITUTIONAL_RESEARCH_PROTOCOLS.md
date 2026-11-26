# RBA-Lab Institutional Research Protocols

**Status:** Mandatory Standard Operating Procedures for all studies under `studies/`  
**Grounded In:** Track 1–5 Meta-Research (`arXiv:2608.05179`, `arXiv:2502.18864`, `arXiv:2502.14297`, `arXiv:2610.18933`, `arXiv:2604.05018`, `arXiv:2605.20025`, Anthropic Engineering)

---

## Protocol 1: Study Initialization & Immutable Pre-Registration

Before running any data harvest or experiment:
1. Scaffold the study directory with:
   ```powershell
   uv run python tools/new_study.py --slug <slug> --title "<Title>" --domain "<Domain>"
   ```
2. Complete `pre_registration.md` with:
   - **Primary Hypothesis ($H_1$) & Null Hypothesis ($H_0$)**
   - **Explicit Negative Controls** (at least one placebo, permutation, or matched control arm)
   - **Primary & Secondary Quantitative Metrics** + statistical test + significance threshold
   - **Compute, API & Iteration Budget** (`max_runs`, timeout per run, allowed attempts $n$)
   - **Midterm Go/No-Go Exam** (5–10% pilot sanity gate before full-scale execution)
3. Complete `program.md` defining **Editable Target Files**, **Locked Evaluator Paths** (never modified during optimization), and **Stop Conditions**.
4. Commit `pre_registration.md` and `program.md` to Git **before** running Stage 3 experiments so post-hoc HARKing is auditable in Git history.

---

## Protocol 2: Evidence Grading & Citation Integrity Law

### Evidence Hierarchy (Required on Every `log_source` Entry)
- **E1 (Primary Empirical / Official Registry):** Peer-reviewed primary paper with raw metrics/tables, official API registry (`OpenAlex`, `Crossref`, `ChEMBL`, `GTEx`, `OSV.dev`, `SEC EDGAR`), or host-executed `ledger.jsonl` measurement.
- **E2 (Preprint / Technical Specification):** `arXiv` / `bioRxiv` / `medRxiv` preprints, official engineering documentation, verified open-source repository codebases.
- **E3 (Practitioner / Engineering Write-Up):** Credible engineering blogs, detailed GitHub issue postmortems, reproducible community benchmarks.
- **E4 (Secondary Commentary):** News, social summaries, unverified blog commentary — **never sufficient alone to support a major factual or scientific claim.**

### Citation Integrity Rules (Zero-Tolerance)
1. **Live API Resolution Mandatory:** Every academic citation must be verified via `resolve_doi`, `search_openalex`, `search_arxiv`, or `search_europe_pmc` (or official Google Science plugin scripts) and logged in `sources.jsonl`.
2. **Retraction Screening:** Check `is_retracted` (OpenAlex) and `update-to` / `retraction` notices (Crossref). Retracted works may only be cited as subjects of meta-analysis (e.g., Study T07), never as valid supporting evidence.
3. **3-Source Triangulation for Major Claims:** Core claims require support from independent sources logged in `evidence.jsonl` with exact page/table/section `locator` strings and PDF SHA-256 hashes (when extracted via `extract_pdf_text`).
4. **No Orphan Claims:** Every study must pass `audit_study_ledger(study_dir)` returning `passed: true` (0 orphan claims, 0 orphan evidence records, 0 unscreened citations) before publication.

---

## Protocol 3: Experiment Ratchet & Statistical Rigor

1. **Git Branch / Worktree Ratchet:** Run experimental sweeps on a dedicated branch (`exp/<study_slug>`) or worktree. Keep `experiments/ledger.jsonl` and `experiments/results.tsv` **untracked by `git reset`** (or append-only on `main`) so discarded/crashed runs are permanently preserved.
2. **Evaluator Isolation (`evaluator != generator`):** Lock evaluation scripts and held-out splits before optimization. Any optimization run may only edit the designated mutable module.
3. **Log Redirection:** Redirect verbose command logs (`> logs/run.log 2>&1`) and inspect only targeted metric lines (`grep`) or failure tails (`tail -n 50`) to prevent context rot.
4. **Deterministic Seeds & Variance:** Report multi-seed variance (minimum 3 seeds for stochastic pipelines), 95% confidence intervals (bootstrap or analytical), and standardized effect sizes alongside $p$-values.
5. **Multiple-Testing Guardrail:** When testing $m > 1$ hypotheses, subgroups, or hyperparameter configurations, apply **Benjamini–Hochberg False Discovery Rate (FDR)** control ($q < 0.05$) across all $m$ trials recorded in `ledger.jsonl`.
6. **Negative-Result Preservation (`completed_no_winner`):** If $H_1$ is falsified or improvements fall below noise margins, publish the verified negative result transparently. Never delete failed runs or cherry-pick lucky seeds.

---

## Protocol 4: Cross-Model Adversarial Audit (`<=2` Revision Rounds)

1. **Separation of Powers:** The model that drafted a codebase or manuscript (`Hydrogen` / `Neon`) must never be the sole reviewer.
2. **Fresh-Context Read-Only Critic (`Carbon` / `Neon`):** Route `pre_registration.md`, `git diff`, `experiments/ledger.jsonl`, `claims.jsonl`, and the manuscript draft to a fresh critic via `tools/dispatch_worker.py --tier carbon --mode plan`.
3. **Method-Code Alignment Audit:** The critic explicitly verifies that the executed code implements the exact algorithm/statistics claimed in the paper (preventing `Scientist-Bench`-style silent substitutions).
4. **Numeric Whitelist Check (`VerifiedRegistry`):** Every numerical result in text, tables, and figure captions must match a logged execution output in `ledger.jsonl` or `evidence.jsonl`.
5. **Hard Revision Cap:** At most **2 writer-critic revision rounds**; unresolved disagreements are surfaced transparently as `Contested` items in the study's `Limitations` section and human handover brief.

---

## Protocol 5: Publication & 4-Layer ARA Packaging

Every completed study delivers:
1. **`PAPER.md`** (clean, prose-first executive & technical manuscript index)
2. **`paper/main.tex` + `paper/references.bib`** (Overleaf-ready LaTeX using `booktabs` + `[capitalize]{cleveref}`, zero `TODO`/`FIXME`, 100% `\cite{}` key parity with `references.bib`)
3. **`evidence/`** (`figures/` generated via `matplotlib`/`seaborn`/SVG at 300 DPI + `tables/` CSV/JSON + `sources.jsonl` + `evidence.jsonl` + `claims.jsonl`)
4. **`experiments/`** (`ledger.jsonl` + `results.tsv` + deterministic `pytest` verification suite)
5. **`trace/`** (`exploration_tree.md` or JSONL preserving failed/discarded branches `×`)
