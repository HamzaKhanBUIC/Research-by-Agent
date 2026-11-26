---
name: rba-experiment-ratchet
description: Run Stage 3 computational experiments using locked evaluators, branch/worktree isolation, log redirection, and untracked ledger ratchets (Karpathy autoresearch + AI-Scientist-v3 + Arbor). Use when implementing and iterating on study experiments.
---

# RBA-Lab Stage 3: Git-Ratchet Experimentation

## Invariants
1. **Runtime:** Always execute Python via `uv run --python 3.12 ...` or `.venv\Scripts\python.exe`.
2. **Evaluator Isolation (`evaluator != generator`):** Never edit locked evaluation scripts, held-out splits, or `pre_registration.md` during an optimization loop.
3. **Branch & Ledger Separation:** Work on an isolated experiment branch (`exp/<slug>`). Keep `experiments/ledger.jsonl` and `experiments/results.tsv` untracked by `git reset` so discarded/crashed trials remain permanently recorded.
4. **Log Redirection:** Run commands with `> logs/run_<id>.log 2>&1` and extract only target metrics or tail errors (`tail -n 50`) to prevent context rot.
5. **Statistical Discipline:** Run minimum 3 seeds for stochastic pipelines, test negative controls alongside primary arms, apply Benjamini–Hochberg FDR (`q < 0.05`) across all `m` runs in `ledger.jsonl`, and log every run via `record_experiment_run` (`keep | discard | crash`).
6. **Circuit Breaker:** Stop after 3 consecutive identical failures, document the blocker in `HANDOFF.md`, and escalate to `gemini-4-neon-xhigh`.
