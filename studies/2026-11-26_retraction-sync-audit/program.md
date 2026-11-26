# Autonomous Experiment Protocol (`program.md`)

- **Study Title:** Post-Fix Retraction Sync Lag, Publisher Heterogeneity, and Shadow Preprint Exposure Between Crossref Retraction Watch and OpenAlex (2024–2026)
- **Study Slug:** `retraction-sync-audit`
- **Domain:** Science-of-Science & Bibliometrics
- **Created (UTC):** `2026-11-26T19:26:00+00:00`

## 1. Trust & Mutability Boundaries
- **Locked Evaluator Paths (READ-ONLY — NEVER EDIT AFTER PRE-REGISTRATION):**
  - `pre_registration.md`
  - `experiments/evaluate.py` (deterministic statistical analyzer over `data/processed/`)
- **Data Harvest & Plotting Paths:**
  - `experiments/harvest_data.py`
  - `experiments/make_figures.py`
- **Untracked Append-Only Ledgers (NEVER wipe with `git reset`):**
  - `experiments/ledger.jsonl`
  - `experiments/results.tsv`

## 2. Execution & Simplicity Rules
1. Always invoke Python via `uv run --python 3.12 ...` or `.venv\Scripts\python.exe` (never bare `python`).
2. Redirect verbose output (`> logs/run.log 2>&1`) and inspect only summary metrics or `tail -n 50`.
3. Record EVERY run—including `pilot_001`, `discard`, and `crash`—via `lab_core.record_experiment_run`.
4. Respect API rate limits: polite `User-Agent` with `mailto:`, `0.25s` pacing between OpenAlex batches, `3.0s` pacing between arXiv Atom calls.
5. **Negative-Result Policy (`completed_no_winner`):** Preserve all null/falsified results honestly.
