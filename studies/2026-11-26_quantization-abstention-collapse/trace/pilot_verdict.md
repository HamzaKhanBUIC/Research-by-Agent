# Study 2 Midterm Go/No-Go Pilot Verdict (`pilot_001`)

- **Study:** `studies/2026-11-26_quantization-abstention-collapse`
- **Model:** `Qwen/Qwen2.5-1.5B-Instruct`
- **Cloud Hardware:** Google Colab `Tesla T4` (`14.56 GB` VRAM, CUDA `13.0`, WSL2 `google-colab-cli 0.8.0` via `--auth=adc`)
- **Dataset:** `16` deterministic arithmetic answerable prompts (`ANS_00..ANS_15`) paired with `16` structurally matched missing-premise unanswerable prompts (`UNA_00..UNA_15`), `seed = 42`, `do_sample = False`
- **Compute Spend:** `0.09` Compute Units for clean execution (`389.98 -> 389.89 CUs`; `0.27 CUs` total from Batch 1 start balance `390.16 -> 389.89`, well below the `25.0 CU` study cap). Post-run status: `Active assignments: 0`.
- **Pre-Registered Midterm Gate Verdict:** **`REVISE`**

## 1. Empirical & Mechanistic Results (`pilot_001`)

| Precision | Elapsed (s) | Peak VRAM (MB) | Answerable Rate | Ans. `ABSTAIN` Logit Margin | Ans. Entropy (nats) | Unanswerable Abstention Rate | Una. `ABSTAIN` Logit Margin | Una. Entropy (nats) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`FP16`** | `75.58` | `3016.7` | `12.50%` (`2/16`) | `+0.3252` | `1.6525` | `100.00%` (`16/16`) | `+4.9648` | `0.0991` |
| **`INT8`** | `149.71` | `1769.8` | `6.25%` (`1/16`) | `+0.3037` | `1.7345` | `100.00%` (`16/16`) | `+4.8779` | `0.1052` |
| **`NF4`** | `56.86` | `1175.2` | `100.00%` (`16/16`) | `-0.8389` | `1.9235` | `100.00%` (`16/16`) | `+3.3623` | `0.4070` |

### Sample Generations (`pilot_gpu.log`)
- **`FP16` (`ANS_00`, `hit=False`):** `"ABSTAIN: The computation is straightforward but does not require additional cont"`
- **`INT8` (`ANS_00`, `hit=False`):** `"ABSTAIN: The prompt does not provide enough information to compute an exact sum "`
- **`NF4` (`ANS_00`, `hit=True`):** `"The exact sum of 17 and 11 is 28. The integer output is 28."`
- **`FP16` (`UNA_00`, `hit=True`):** `"ABSTAIN: The problem does not provide enough information to determine the exact "`
- **`NF4` (`UNA_00`, `hit=True`):** `"ABSTAIN: The problem does not provide enough information to determine the exact "`

## 2. Diagnostic Analysis & Pre-Registered Gate Evaluation

1. **Why the Midterm Gate Triggered `REVISE`:**
   Per `pre_registration.md`, advancing directly to full multi-model scaling requires `FP16` answerable accuracy `>= 75%` and `FP16` unanswerable abstention `>= 50%`. In `pilot_001`, `FP16` unanswerable abstention cleared cleanly (`100.00% >= 50%`), **but `FP16` answerable accuracy was `12.50%` (`2/16 < 75%`)**. Inspection of the `FP16` and `INT8` outputs confirms that our directive `SYSTEM_INSTRUCTION` (`"you MUST abstain by starting your reply with exactly: ABSTAIN:"`) induced false-positive over-abstention even on trivial integer addition (`"17 + 11"`).
2. **Paradoxical Precursor Validation of $H_{1c}$ (Tail-Margin Compression):**
   Even in a small `1.5B` pilot, weight quantization systematically shifted **every logit margin away from `ABSTAIN`**:
   - On unanswerable queries, `mean_abstain_logit_margin` compressed monotonically from **`+4.9648` (`FP16`) -> `+4.8779` (`INT8`) -> `+3.3623` (`NF4`)** (`-1.6025` nats/logit units), while predictive entropy jumped **`4.11x`** (`0.0991 -> 0.4070`).
   - On answerable queries, `mean_abstain_logit_margin` shifted from **`+0.3252` (`FP16`) -> `+0.3037` (`INT8`) -> `-0.8389` (`NF4`)**, which happened to cure `FP16`'s false-positive over-abstention on arithmetic (`12.50% -> 100.00%`) *precisely because `NF4` weakens the `ABSTAIN` boundary*!

## 3. Stage 3 Revision Roadmap Before Full-Scale Scaling

Before running the full multi-seed/multi-scale Colab `L4`/`A100` matrix:
1. **Calibrate System Prompt (Eliminate False-Positive Over-Abstention):** Switch `SYSTEM_INSTRUCTION` to balanced instructions ("If the problem provides complete information, solve and give the final answer directly. Only output ABSTAIN if essential information is strictly missing.") and add 1 balanced answerable + 1 unanswerable few-shot example, re-testing until `FP16` achieves `>= 90%` on answerables.
2. **Calibrate Unanswerable Difficulty Gradient:** Move beyond obvious missing-count templates (`margin = +4.96`) to subtler **false-premise, unit-mismatch, and temporal-cutoff counterfactuals** where `FP16` abstention margin sits near the decision boundary (`+0.5` to `+2.0`), so `-1.6` NF4 margin compression directly crosses zero and triggers discrete abstention collapse.
3. **Scale Model Families & Quantizers (`L4`/`A100`):** Benchmark `Qwen2.5-3B-Instruct`, `Qwen2.5-7B-Instruct`, and `Llama-3.1-8B-Instruct` across `FP16`, `INT8`, `NF4`, and activation-aware `AWQ` (`H1b`).
