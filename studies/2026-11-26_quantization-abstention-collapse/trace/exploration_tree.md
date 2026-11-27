# Study 2 Exploration & Branch Trace (`trace/exploration_tree.md`)

- **Study:** `studies/2026-11-26_quantization-abstention-collapse`
- **Compute Budget Summary:** Hard cap `<= 25.00 CUs`. Start balance `390.16 CUs` -> final balance `380.17 CUs` (**`9.99 CUs` total spend**, `Active assignments: 0` verified after every run).

```
[Elo Tournament G1=1258.41 (Carbon 6-match)] -> Pre-registration LOCKED (pre_registration.md)
  |
  +-- Branch 1: pilot_001 (Colab T4, Qwen2.5-1.5B-Instruct, N=32)
  |     Result: REVISE (FP16 ans=12.50% < 75% gate under abstention-biased prompt;
  |     precursor margin collapse observed: +4.96 FP16 -> +4.88 INT8 -> +3.36 NF4).
  |     Fixes applied: protocol_amendment_001.md (balanced 3-shot CoT, 4 categories, N=480)
  |
  +-- Branch 2: benchmark_v2 + evaluate.py LOCKED (68c4d64) -> pilot_002 (Colab L4, Qwen2.5-3B, N=64)
  |     Iter 2a: Batch-vs-single KL failed on LLM.int8() padding-outlier variance (kl=0.175)
  |              & max_new_tokens=36 truncated algebra -> Fixed via zero-pad batch=1 logit pass
  |              + length-sorted batch generate (max_new_tokens=160) + init_empty_weights AWQ.
  |     Iter 2b: pilot_002 PASSED GO on NVIDIA L4 (FP16 ans=87.50%, una_rel=78.12%, AWQ='28').
  |
  +-- Branch 3: Primary Multi-Scale / Cross-Family Matrix (N=480 x 4 precisions = 5,760 evals)
  |     +-- Sweep 1 (exp_qwen3b, T4/L4): 1,920 records merged (SHA-256 92e48145...).
  |     |     Also verified cross-GPU FP16 invariance (T4 vs L4, 480 items: 100% ans, 97.5% una).
  |     +-- Sweep 2 (exp_qwen7b, NVIDIA L4): 1,920 records (SHA-256 e76790a7..., 1.36 CUs).
  |     +-- Sweep 3 (exp_llama8b, NVIDIA A100-40GB): 1,920 records (SHA-256 0c1ade10...).
  |
  +-- Branch 4: Prompt Sensitivity Ablation (exp_ablation_qwen7b, NVIDIA L4, N=160, 0.51 CUs)
  |     640 records (SHA-256 61ff7e90...) -> Exposed -16.25 pp NF4 answerable collapse zero-shot.
  |
  +-- Stage 4 & 5: Locked evaluate.py (72 tests, 29 FDR sig) -> ledger audit PASS -> 4 figures -> PAPER.md/main.tex -> Carbon Review.
```
