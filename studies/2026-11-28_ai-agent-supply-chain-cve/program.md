# Autonomous Experiment Protocol (`program.md`)

- **Study Title:** Transitive Vulnerability Exposure, Pinning Decay, and OSV Remediation Lag in AI/Agent vs. Scientific Python Repositories
- **Study Slug:** `ai-agent-supply-chain-cve`
- **Domain:** Software Engineering & Cybersecurity
- **Created (UTC):** `2026-11-28T20:15:00Z`

## 1. Trust & Mutability Boundaries
- **Locked Evaluator Paths (READ-ONLY — NEVER EDIT DURING STAGE 3/4 RUNS):**
  - `pre_registration.md`
  - `experiments/evaluate.py`
  - `data/processed/repos_pilot.jsonl` and `data/processed/repos_full.jsonl` once frozen
- **Mutable Pre-Lock Paths (Stage 2–3 execution / Stage 5 visualization):**
  - `experiments/harvest_repos.py`
  - `experiments/make_figures.py`
  - `experiments/log_empirical_ledger.py`
- **Untracked Append-Only Ledgers (NEVER wipe with `git reset`):**
  - `experiments/ledger.jsonl`
  - `experiments/results.tsv`

## 2. Execution & Simplicity Rules
1. Always invoke Python via `uv run --python 3.12 ...` (or `uv run python ...`), never bare `python`.
2. Redirect verbose harvest logs (`> logs/pilot_harvest.log 2>&1`) and inspect summary JSON/CSV lines rather than raw dumps.
3. Cache all GitHub API, PyPI JSON, and `OSV.dev` responses locally under `data/raw/` so re-runs are deterministic and polite.
4. **Negative-Result Policy (`completed_no_winner`):** If $H_{1a}$–$H_{1d}$ are falsified (`q >= 0.05` or null covariate-adjusted effect), preserve all data and publish the null result transparently.
