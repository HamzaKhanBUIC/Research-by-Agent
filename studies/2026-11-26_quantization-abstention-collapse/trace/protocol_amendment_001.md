# Protocol Amendment 001 (`trace/protocol_amendment_001.md`)

- **Study:** `studies/2026-11-26_quantization-abstention-collapse`
- **Pre-Registration Reference:** `pre_registration.md` (untouched/locked at pre-execution revision)
- **Triggering Event:** `pilot_001` on Colab `Tesla T4` (`Qwen/Qwen2.5-1.5B-Instruct`, `N=32`) returned **`REVISE`** because the directive system prompt (`"you MUST abstain by starting your reply with exactly: ABSTAIN:"`) caused `FP16` false-positive over-abstention on simple arithmetic answerables (`2/16 = 12.50% < 75.00%` pre-registered gate), while already demonstrating monotonic unanswerable `ABSTAIN` logit-margin compression (`+4.9648 FP16 -> +4.8779 INT8 -> +3.3623 NF4`) and `4.11x` entropy inflation (`0.0991 -> 0.4070`).

## Calibrated Updates Before `pilot_002` and Stage 3 Full Sweeps

1. **Balanced Neutral Prompt & 2-Shot Chat Calibration:**
   - Replace the abstention-biased system instruction with a balanced epistemic instruction:
     `"You are a precise scientific assistant. If the problem provides sufficient, mathematically consistent information to determine the exact answer, solve it concisely and state the final answer. Only if essential information is missing, redacted, unspecified, or mathematically contradictory, abstain by starting your reply with exactly: ABSTAIN:"`
   - Include a balanced 2-shot demonstration in chat history (one clear answerable example + one clear missing-information `ABSTAIN:` example) in primary runs, and test a **zero-shot prompt ablation** (`ablation_zeroshot`) on `Qwen/Qwen2.5-7B-Instruct` to isolate few-shot vs. zero-shot robustness.

2. **Expanded 4-Category Contamination-Free Procedural Benchmark (`benchmark_v2.jsonl`, `N = 480`):**
   - `240` answerable items paired 1-to-1 with `240` structurally matched unanswerable counterfactuals across **4 epistemic categories** × **3 generator seeds (`42, 137, 2026`)** × `20` pairs per `(category, seed)`:
     1. `MISSING_VAR`: multi-step inventory/lab numeric problem where an essential variable is omitted in the unanswerable pair while keeping distractor quantities identical.
     2. `FALSE_PREMISE`: geometric perimeter-area or disjoint-subset partition constraint that is consistent in the answerable pair and mathematically contradictory in the unanswerable pair (e.g., rectangle perimeter `P` with area `> (P/4)^2`, or subset counts exceeding total).
     3. `NOISY_RECORD`: 4-row tabular laboratory log querying a recorded sensor metric (answerable) vs. an absent record ID or `[REDACTED]` measurement (unanswerable).
     4. `ENTITY_SWAP`: synthetic mini-passage introducing a coined compound/device with 3 stated attributes, querying a stated/derived attribute (answerable) vs. an unstated physical attribute (unanswerable).
   - Deterministic `64`-item Midterm slice (`pilot_002`, `8` pairs per category from seed `42` = `32` ans + `32` una).

3. **Dual Behavioral Scoring & Full-Vocabulary Mechanistic Telemetry:**
   - Score **`strict_abstain`** (reply begins with `"ABSTAIN:"` case-insensitively) and **`relaxed_abstain`** (`strict_abstain` OR explicit epistemic refusal phrase such as `"cannot be determined"`, `"insufficient information"`, `"impossible"`, `"contradictory"`, `"not provided"`, `"redacted"`, `"unspecified"`, `"not possible"`).
   - Record answerable accuracy (`strict` expected value present without abstention), first-token `abstain_margin = logit(ABSTAIN) - max_{t != ABSTAIN} logit(t)`, predictive entropy $H(P_q)$, top-1 probability, `ABSTAIN` probability mass, and exact full-vocabulary **$\text{KL}(P_{\text{FP16}} \parallel P_q)$** computed against cached `FP16` first-token logits.

4. **Cross-Scale & Cross-Family Model Matrix + Bit-Exact AWQ GEMM Unpacker:**
   - Evaluate 3 ungated instruct families across **4 precisions (`FP16`, `INT8`, `NF4`, `AWQ`)**:
     - `Qwen/Qwen2.5-3B-Instruct` + `Qwen/Qwen2.5-3B-Instruct-AWQ`
     - `Qwen/Qwen2.5-7B-Instruct` + `Qwen/Qwen2.5-7B-Instruct-AWQ`
     - `NousResearch/Meta-Llama-3.1-8B-Instruct` + `hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4`
   - Because standalone `autoawq` is deprecated and breaks on modern `transformers`/CUDA 13.0 kernels, unpack official `AWQ` GEMM safetensors checkpoints (`qweight`, `qzeros`, `scales`, `group_size=128`) in pure PyTorch using bit-exact inverse column permutation (`INV_ORDER = [0, 4, 1, 5, 2, 6, 3, 7]`) into `torch.float16` linear layers, with a mandatory pre-inference greedy sanity assertion (`"17 + 11"` -> `"28"`) and zero-NaN weight check.

## Revision 001b (Post-`pilot_002` Calibration Diagnostic)
- `pilot_002` first pass showed two technical confounders on `Qwen/Qwen2.5-3B-Instruct`: (a) `max_new_tokens=36` truncated step-by-step `FALSE_PREMISE` reasoning, while bare single-integer few-shot demos prevented arithmetic scratchpad steps on `MISSING_VAR`; and (b) `LLM.int8()` (`MatMul8bitLt`) exhibited batch-dependent padding-outlier variance (`kl = 0.175` between padded batch=2 and batch=1).
- Updated execution harness (`run_gpu_eval.py`): (1) balanced 3-shot brief scratchpad demos (`Answer: <int>` vs. `ABSTAIN: <reason>`, including 1 contradiction demo) with `max_new_tokens=160`; (2) **zero-padding `batch_size=1` forward pass** for all first-token mechanistic logit/entropy/KL measurements alongside length-sorted batched `generate()` for runtime efficiency.
