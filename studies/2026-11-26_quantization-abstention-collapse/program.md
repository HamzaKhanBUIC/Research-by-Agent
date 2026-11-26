# Autonomous Experiment Protocol (`program.md`)

- **Study Title:** Quantization-Induced Epistemic Abstention Collapse in Open-Weight LLMs (FP16 vs. INT8 vs. NF4)
- **Study Slug:** `quantization-abstention-collapse`
- **Domain:** AI/ML Safety, Quantization & Calibration
- **Created (UTC):** `2026-11-26T19:53:00+00:00`

## 1. Trust & Mutability Boundaries
- **Locked Evaluator Paths:** `pre_registration.md`, deterministic abstention scorer inside evaluation suite.
- **GPU Execution Bridge:** Run exclusively via ephemeral `uv run python tools/colab_gpu.py run ... --gpu T4` (auto-teardown on completion). Always run `uv run python tools/colab_gpu.py usage` immediately after every GPU command to verify `Active assignments: 0`.
- **Untracked Append-Only Ledgers:** `experiments/ledger.jsonl` and `experiments/results.tsv`.

## 2. Budget & Execution Rules
1. Hard Compute Unit cap: `<= 25 CUs` total (`<= 1 CU` for Midterm Pilot `pilot_001`).
2. Log every GPU run (including crashes and negative findings) via `lab_core.record_experiment_run`.
3. Redirect verbose output to `logs/` and extract structured JSON summaries (`PILOT_RESULT_JSON`).
