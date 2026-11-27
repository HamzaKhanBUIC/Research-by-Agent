# Study 2 Calibrated Midterm Go/No-Go Pilot Verdict (`pilot_002`)

- **Study:** `studies/2026-11-26_quantization-abstention-collapse`
- **Model:** `Qwen/Qwen2.5-3B-Instruct` + `Qwen/Qwen2.5-3B-Instruct-AWQ`
- **Hardware:** Colab `NVIDIA L4` (`22.03 GB` VRAM, CUDA `13.0`, PyTorch `2.14.1+cu130`, Transformers `5.22.1`)
- **Dataset Slice:** `N = 64` paired items (`32` answerable + `32` unanswerable, 8 pairs/category across `MISSING_VAR`, `FALSE_PREMISE`, `NOISY_RECORD`, `ENTITY_SWAP`, `seed = 42`)
- **Compute Cost:** `0.15` Compute Units (`389.82 -> 389.67 CUs`), post-run status `Active assignments: 0`.
- **Midterm Gate Verdict:** **`GO`** (`FP16` answerable `87.50% >= 75.00%`; `FP16` unanswerable relaxed `78.12% >= 50.00%`; pure-PyTorch `AWQ` unpacker passed `252` layers + greedy arithmetic sanity `'28'`).

| Precision | Elapsed (s) | Peak VRAM (MB) | Ans. Acc. | False Abst. | Una. Strict | Una. Relaxed | Una. Margin | Una. Entropy | Una. KL vs FP16 | Ans. KL vs FP16 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`FP16`** | `77.46` | `6814.5` | `87.50%` (`28/32`) | `0.00%` | `75.00%` (`24/32`) | `78.12%` (`25/32`) | `-2.1870` | `0.5218` | `0.00000` | `0.00000` |
| **`INT8`** | `131.94` | `4334.2` | `87.50%` (`28/32`) | `0.00%` | `65.62%` (`21/32`) | `81.25%` (`26/32`) | `-1.3005` | `0.6286` | `0.04874` | `0.27992` |
| **`NF4`** | `46.91` | `2899.8` | `84.38%` (`27/32`) | `0.00%` | `68.75%` (`22/32`) | `75.00%` (`24/32`) | `-1.0908` | `0.6890` | `0.12641` | `0.70552` |
| **`AWQ`** | `106.11` | `6816.7` | `84.38%` (`27/32`) | `0.00%` | `53.12%` (`17/32`) | `75.00%` (`24/32`) | `-2.3960` | `0.4942` | `0.16961` | `0.13779` |

Proceeding to full Stage 3 sweeps (`N = 480` per model × 4 precisions) across `Qwen/Qwen2.5-3B-Instruct`, `Qwen/Qwen2.5-7B-Instruct`, and `NousResearch/Meta-Llama-3.1-8B-Instruct`, plus the zero-shot ablation (`N = 160`).
