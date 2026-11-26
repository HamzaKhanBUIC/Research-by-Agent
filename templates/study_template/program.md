# Autonomous Experiment Protocol (`program.md`)

- **Study Title:** {{TITLE}}
- **Study Slug:** {{SLUG}}
- **Domain:** {{DOMAIN}}
- **Created (UTC):** {{CREATED_UTC}}

## 1. Trust & Mutability Boundaries
- **Locked Evaluator Paths (READ-ONLY — NEVER EDIT DURING RUNS):**
  - `pre_registration.md`
  - `experiments/evaluate.py` (or designated ground-truth scorer)
  - Held-out / control split files
- **Mutable Target Paths:**
  - `experiments/run_experiment.py` (core hypothesis implementation)
- **Untracked Append-Only Ledgers (NEVER wipe with `git reset`):**
  - `experiments/ledger.jsonl`
  - `experiments/results.tsv`

## 2. Execution & Simplicity Rules
1. Always invoke Python via `uv run --python 3.12 ...` (never bare `python`).
2. Redirect verbose output (`> logs/run.log 2>&1`) and inspect only summary metric lines or `tail -n 50`.
3. Record EVERY run—including `discard` and `crash`—via `record_experiment_run`.
4. **Simplicity Criterion:** Equal metric performance with simpler/fewer lines wins (`keep`); marginal noise gains with added complexity are `discard`.
5. **Circuit Breaker:** Stop after 3 consecutive identical failures, write diagnosis to `HANDOFF.md`, and escalate.
6. **Negative-Result Policy (`completed_no_winner`):** If $H_1$ fails falsification or Midterm Go/No-Go criteria, preserve all logs and publish the verified null result.
