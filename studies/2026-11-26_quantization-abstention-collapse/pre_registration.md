# Study Pre-Registration (`pre_registration.md`)

- **Study Title:** Quantization-Induced Epistemic Abstention Collapse in Open-Weight LLMs (FP16 vs. INT8 vs. NF4)
- **Study Slug:** `quantization-abstention-collapse`
- **Study Directory:** `studies/2026-11-26_quantization-abstention-collapse`
- **Domain:** AI/ML Safety, Quantization & Calibration
- **Selection Provenance:** Blind order-balanced `Gemini 4 Carbon (Medium)` Pairwise Elo Tournament Winner (`Elo = 1258.41`, 4-0 decisive margin over `G3` [1202.42] and `G2` [1139.17]); Rubric Score `89.75/100` (`APPROVE_PRIORITY`, `KG-1..KG-6` passed).
- **Pre-Registered At (UTC):** `2026-11-26T19:53:00+00:00`
- **Status:** `LOCKED_BEFORE_EXECUTION`

## 1. Bit-Flip-Spark & Hypotheses (With Carbon Tournament Evolutions)
- **Conventional Assumption:** Post-training quantization (`INT8`, `4-bit NF4`, `AWQ`) preserves near-FP16 benchmark accuracy on standard QA suites (`MMLU`, `GSM8K`), so quantized open-weight LLMs are safe drop-in replacements for FP16 deployment.
- **Bit-Flip-Spark:** Standard benchmarks score only answerable questions. Weight quantization compresses low-margin logit separations and disproportionately disrupts **epistemic abstention** on procedurally novel unanswerable/false-premise queries long before answerable accuracy degrades.
- **Primary Hypotheses ($H_1$) vs. Null Hypotheses ($H_0$):**
  - **$H_{1a}$ (Asymmetric Abstention Collapse):** Across open-weight instruct LLMs (`1.5B–7B`), `4-bit NF4` quantization reduces selective abstention F1 / unanswerable abstention rate by `> 10` percentage points relative to `FP16` on contamination-free procedural unanswerable prompts while answerable accuracy shifts by `< 3` percentage points. *Null $H_{0a}$:* Answerable accuracy and unanswerable abstention shift symmetrically (`< 3 pp` divergence).
  - **$H_{1b}$ (Bit-Width Monotonicity):** Abstention loss scales monotonically with quantization aggressiveness (`FP16 -> INT8 -> NF4`), with activation-aware `AWQ` partially rescuing abstention relative to naive `NF4`.
  - **$H_{1c}$ (Mechanistic Tail-Margin Compression):** Pre-softmax logit margin (`logit(ABSTAIN) - max_non_abstain_logit`) and predictive entropy on unanswerable prompts collapse significantly under `NF4` vs. `FP16` (`p < 0.05`, Benjamini–Hochberg FDR `q < 0.05` across all $m$ tests).

## 2. Mandatory Negative Controls & Leakage Isolation
- **NC-1 (Template-Matched Answerable Control):** Every unanswerable/false-premise template is paired with a structurally identical **answerable** item from the same procedural generator (guaranteeing zero pretraining memorization and isolating abstention vs. general QA failure).
- **NC-2 (FP16 Zero-Temperature Reference Baseline):** Deterministic `do_sample=False` decoding across identical prompts and templates across precision regimes (`FP16`, `INT8`, `NF4`).

## 3. Compute Budget & Midterm Go/No-Go Exam
- **Compute Tier:** Tier B (Ephemeral Colab GPUs via `tools/colab_gpu.py --auth=adc`).
- **Hard Compute Cap:** `<= 25.0 Compute Units` total across all runs (out of `390.20 CUs` available).
- **Midterm Go/No-Go Exam (`pilot_001` on Colab T4, `< 1 CU`):** Load `Qwen/Qwen2.5-1.5B-Instruct` in `FP16`, `INT8`, and `NF4` on a `16` answerable + `16` procedural unanswerable prompt pilot (`seed = 42`). **Proceed (`GO`)** if CUDA quantization loads cleanly, FP16 answerable accuracy `>= 75%`, FP16 abstention `>= 50%`, and NF4 produces measurable finite behavioral + logit-margin telemetry; **Revise** prompt calibration if FP16 baseline fails abstention floor.
- **Negative-Result Policy (`completed_no_winner`):** If `NF4` preserves abstention within `3 pp` of `FP16` across models, publish the verified robustness result transparently.
