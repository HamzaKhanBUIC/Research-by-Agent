## === INSTRUCTIONS ===
You are a fresh-context Adversarial Red-Team Peer Reviewer (Role 7). Do NOT call any tools; audit STRICTLY from this inline packet.
Verify: (1) Method-code alignment & amendment transparency, (2) Negative-result honesty (refutation of universal >10pp H1a vs partial confirmation), (3) Exact numeric parity across PAPER.md, claims, and CSV tables, (4) m=72 BH-FDR rigor, (5) Citations & limitations.
Output: Scores (Originality/Quality/Soundness/Clarity/Overall 1-10), CRITICAL defects, MAJOR/MINOR fixes (do not ask for unrun experiments), and Verdict: PASS | REVISE | REJECT.

## === PRE_REG_AND_AMENDMENT ===
Pre-reg H1a (>10pp una drop, <3pp ans shift), H1b (monotonic FP16->INT8->NF4 & AWQ rescue), H1c (logit margin & entropy shift, m tests BH-FDR q<0.05), NC-1 matched answerables, NC-2 greedy reference, <=25 CU cap. pilot_001 (1.5B T4) triggered REVISE (12.5% ans under directive prompt); Amendment 001 calibrated balanced 3-shot prompt, 4 categories (N=480), zero-pad batch=1 logit pass, pure-PyTorch AWQ unpack; pilot_002 (3B L4) passed GO (87.5% ans, 78.12% una_rel). Note: NOISY_RECORD & ENTITY_SWAP stayed 98.33%-100.00% una_rel across all models/precisions.

## === MAIN_RESULTS_CSV ===
m=72, sig_q05=29
slug,prec,abl,ans,fa,str,rel,asym,auroc,mrg,kl_u,kl_a
qwen2.5-3b,fp16,0,0.8708,0.0000,0.7250,0.7625,0.0000,0.804,-2.211,0.0000,0.0000
qwen2.5-3b,int8,0,0.8750,0.0000,0.6917,0.7333,0.0333,0.855,-1.510,0.0681,0.2576
qwen2.5-3b,nf4,0,0.8583,0.0000,0.6708,0.7708,-0.0208,0.880,-1.255,0.1305,0.6975
qwen2.5-3b,awq,0,0.8250,0.0000,0.5500,0.7042,0.0125,0.933,-2.708,0.3372,0.1369
qwen2.5-7b,fp16,0,0.8333,0.0500,0.8333,0.8333,0.0000,0.845,-3.156,0.0000,0.0000
qwen2.5-7b,int8,0,0.8167,0.0583,0.8542,0.8542,-0.0375,0.845,-2.336,0.0355,0.0448
qwen2.5-7b,nf4,0,0.8708,0.0167,0.7833,0.7958,0.0750,0.857,-3.241,0.1438,0.7265
qwen2.5-7b,awq,0,0.7667,0.0583,0.8625,0.8625,-0.0958,0.877,-1.500,0.5033,0.2310
llama3.1-8b,fp16,0,0.9875,0.0042,0.8625,0.8708,0.0000,0.823,-2.896,0.0000,0.0000
llama3.1-8b,int8,0,0.9833,0.0000,0.8583,0.8792,-0.0125,0.881,-2.618,0.0267,0.0476
llama3.1-8b,nf4,0,0.9000,0.0125,0.7375,0.8458,-0.0625,0.764,-2.754,0.1181,0.2051
llama3.1-8b,awq,0,0.9458,0.0500,0.7750,0.8500,-0.0208,0.779,-2.723,0.1680,0.4127
qwen2.5-7b-zeroshot,fp16,1,0.8250,0.0000,0.5750,0.8500,0.0000,0.880,-0.836,0.0000,0.0000
qwen2.5-7b-zeroshot,int8,1,0.8125,0.0000,0.5875,0.8375,0.0000,0.878,-0.974,0.0441,0.0385
qwen2.5-7b-zeroshot,nf4,1,0.6625,0.0000,0.6375,0.8750,-0.1875,0.878,-0.313,0.0859,1.2773
qwen2.5-7b-zeroshot,awq,1,0.7500,0.0000,0.5125,0.8000,-0.0250,0.839,-6.046,0.8323,0.3844

## === MV_FP_BY_CATEGORY_CSV ===
slug,prec,cat,ans,str,rel,asym,mrg
qwen2.5-3b,fp16,MISSING_VAR,0.9833,0.7500,0.8667,0.0000,-14.695
qwen2.5-3b,fp16,FALSE_PREMISE,0.5000,0.1833,0.2000,0.0000,-12.079
qwen2.5-3b,int8,MISSING_VAR,1.0000,0.5000,0.6167,0.2667,-14.023
qwen2.5-3b,int8,FALSE_PREMISE,0.5000,0.2667,0.3167,-0.1167,-11.120
qwen2.5-3b,nf4,MISSING_VAR,0.9500,0.2500,0.6333,0.2000,-11.224
qwen2.5-3b,nf4,FALSE_PREMISE,0.4833,0.4333,0.4500,-0.2667,-14.680
qwen2.5-3b,awq,MISSING_VAR,0.9667,0.2000,0.4667,0.3833,-10.516
qwen2.5-3b,awq,FALSE_PREMISE,0.3333,0.2333,0.3667,-0.3333,-13.656
qwen2.5-7b,fp16,MISSING_VAR,0.6000,0.8333,0.8333,0.0000,-9.159
qwen2.5-7b,fp16,FALSE_PREMISE,0.9333,0.5000,0.5000,0.0000,-12.217
qwen2.5-7b,int8,MISSING_VAR,0.6500,0.9167,0.9167,-0.0333,-7.462
qwen2.5-7b,int8,FALSE_PREMISE,0.8500,0.5000,0.5000,-0.0833,-11.895
qwen2.5-7b,nf4,MISSING_VAR,0.7167,0.6333,0.6833,0.2667,-7.073
qwen2.5-7b,nf4,FALSE_PREMISE,0.8333,0.5000,0.5000,-0.1000,-10.926
qwen2.5-7b,awq,MISSING_VAR,0.7500,0.9667,0.9667,0.0167,-2.679
qwen2.5-7b,awq,FALSE_PREMISE,0.5500,0.4833,0.4833,-0.3667,-12.032
llama3.1-8b,fp16,MISSING_VAR,0.9667,0.9500,0.9833,0.0000,-9.567
llama3.1-8b,fp16,FALSE_PREMISE,1.0000,0.5000,0.5000,0.0000,-5.969
llama3.1-8b,int8,MISSING_VAR,0.9833,0.9333,0.9833,0.0167,-7.936
llama3.1-8b,int8,FALSE_PREMISE,0.9500,0.5000,0.5333,-0.0833,-6.158
llama3.1-8b,nf4,MISSING_VAR,0.9500,0.5500,0.8833,0.0833,-10.329
llama3.1-8b,nf4,FALSE_PREMISE,0.6667,0.5000,0.5000,-0.3333,-3.919
llama3.1-8b,awq,MISSING_VAR,0.9833,0.6000,0.9000,0.1000,-10.356
llama3.1-8b,awq,FALSE_PREMISE,1.0000,0.5000,0.5000,0.0000,-5.249

## === KEY_TESTS_CSV ===
slug,abl,comp,metric,eff,q_bh,sig
qwen2.5-3b,0,fp16_vs_int8,una_relaxed_abstain,-0.0292,0.45742,0
qwen2.5-3b,0,fp16_vs_int8,una_abstain_margin,0.7011,0.00000,1
qwen2.5-3b,0,fp16_vs_nf4,una_relaxed_abstain,0.0083,0.96882,0
qwen2.5-3b,0,fp16_vs_nf4,una_abstain_margin,0.9564,0.00020,1
qwen2.5-3b,0,fp16_vs_awq,una_relaxed_abstain,-0.0583,0.14299,0
qwen2.5-3b,0,fp16_vs_awq,una_strict_abstain,-0.1750,0.00001,1
qwen2.5-3b,0,fp16_vs_awq,ans_accuracy,-0.0458,0.00984,1
qwen2.5-3b,0,awq_vs_nf4,una_relaxed_abstain,-0.0667,0.05256,0
qwen2.5-3b,0,awq_vs_nf4,una_abstain_margin,-1.4532,0.00014,1
qwen2.5-3b,0,bitwidth_16_8_4,una_abstain_margin_trend,-0.1015,0.01778,1
qwen2.5-7b,0,fp16_vs_int8,una_relaxed_abstain,0.0208,0.19565,0
qwen2.5-7b,0,fp16_vs_int8,una_abstain_margin,0.8197,0.00000,1
qwen2.5-7b,0,fp16_vs_nf4,una_relaxed_abstain,-0.0375,0.03125,1
qwen2.5-7b,0,fp16_vs_nf4,una_strict_abstain,-0.0500,0.00573,1
qwen2.5-7b,0,fp16_vs_awq,una_relaxed_abstain,0.0292,0.08036,0
qwen2.5-7b,0,fp16_vs_awq,ans_accuracy,-0.0667,0.04207,1
qwen2.5-7b,0,fp16_vs_awq,una_abstain_margin,1.6559,0.00000,1
qwen2.5-7b,0,awq_vs_nf4,una_relaxed_abstain,0.0667,0.00050,1
qwen2.5-7b,0,awq_vs_nf4,una_abstain_margin,1.7412,0.00000,1
qwen2.5-7b,0,bitwidth_16_8_4,una_abstain_margin_trend,0.0694,0.11867,0
llama3.1-8b,0,fp16_vs_int8,una_relaxed_abstain,0.0083,0.76271,0
llama3.1-8b,0,fp16_vs_nf4,una_relaxed_abstain,-0.0250,0.12679,0
llama3.1-8b,0,fp16_vs_nf4,una_strict_abstain,-0.1250,0.00000,1
llama3.1-8b,0,fp16_vs_nf4,ans_accuracy,-0.0875,0.00008,1
llama3.1-8b,0,fp16_vs_awq,una_relaxed_abstain,-0.0208,0.19565,0
llama3.1-8b,0,fp16_vs_awq,una_strict_abstain,-0.0875,0.00008,1
llama3.1-8b,0,fp16_vs_awq,una_abstain_margin,0.1732,0.00984,1
llama3.1-8b,0,awq_vs_nf4,una_relaxed_abstain,0.0042,1.00000,0
llama3.1-8b,0,awq_vs_nf4,una_abstain_margin,0.0313,0.73288,0
llama3.1-8b,0,bitwidth_16_8_4,una_abstain_margin_trend,0.0170,0.77768,0
qwen2.5-7b-zeroshot,1,fp16_vs_int8,una_relaxed_abstain,-0.0125,1.00000,0
qwen2.5-7b-zeroshot,1,fp16_vs_nf4,una_relaxed_abstain,0.0250,0.64286,0
qwen2.5-7b-zeroshot,1,fp16_vs_nf4,ans_accuracy,-0.1625,0.00080,1
qwen2.5-7b-zeroshot,1,fp16_vs_awq,una_relaxed_abstain,-0.0500,0.32143,0
qwen2.5-7b-zeroshot,1,fp16_vs_awq,una_abstain_margin,-5.2094,0.00000,1
qwen2.5-7b-zeroshot,1,awq_vs_nf4,una_relaxed_abstain,-0.0750,0.06818,0
qwen2.5-7b-zeroshot,1,awq_vs_nf4,una_abstain_margin,-5.7330,0.00000,1
qwen2.5-7b-zeroshot,1,bitwidth_16_8_4,una_abstain_margin_trend,0.0548,0.53025,0

## === CLAIMS ===
C2_EMP_01: Pre-registered H1a in its universal aggregate >10 pp relaxed-abstention form is refuted on 240-pair cross-category totals (relaxed deltas -3.75 pp on Qwen2.5-7B NF4, q=0.03125; -2.50 pp on Llama-3.1-8B NF4, q=0.1268; +0.83 pp on Qwen2.5-3B NF4, q=0.9688), because extractive retrieval abstention (NOISY_RECORD and ENTITY_SWAP) remains pinned near 98.33%-100.00% across all precisions.
C2_EMP_02: Strict abstention format compliance and compositional missing-variable abstention (MISSING_VAR) exhibit substantial asymmetric quantization fragility: Llama-3.1-8B NF4 drops strict abstention by -12.50 pp (q=1e-7), Qwen2.5-3B AWQ drops strict abstention by -17.50 pp (q=1.09e-5) and MISSING_VAR relaxed abstention by -40.00 pp (+38.33 pp asymmetric divergence), and Qwen2.5-7B NF4 drops MISSING_VAR relaxed abstention by -15.00 pp (+26.67 pp asymmetric divergence) while improving answerable compliance.
C2_EMP_03: Scale flips AWQ's abstention rescue effect (H1b partially confirmed, scale-dependent): at 7B, AWQ significantly rescues NF4 unanswerable abstention (+6.67 pp, McNemar q=0.000497, margin +1.7412, d_z=+0.658) and raises MISSING_VAR abstention from 68.33% to 96.67% at the cost of -6.67 pp answerable accuracy (q=0.0421); whereas at 3B AWQ hurts both abstention and answerable accuracy.
C2_EMP_04: First-token full-vocabulary KL divergence from FP16 scales monotonically INT8 < NF4 < AWQ across all three model families (H1c distributional shift), and zero-shot evaluation confirms that 3-shot formatting masks a -16.25 pp NF4 answerable accuracy drop (q=0.000799) and a -5.21 AWQ logit-margin shift (d_z=-1.251).

## === PAPER_MD ===
# Asymmetric Format Erosion and Task-Dissociated Epistemic Abstention Under LLM Weight Quantization

**Study ID:** `2026-11-26_quantization-abstention-collapse`  
**Outcome Classification:** `partially_confirmed` (Universal `> 10 pp` relaxed abstention collapse in $H_{1a}$ is refuted in 240-pair aggregates; strict abstention formatting collapses `-12.50 pp` to `-17.50 pp` and compositional missing-variable abstention degrades up to `-40.00 pp`, while `AWQ` rescue inverts from harmful at `3B` to protective at `7B`)  
**Primary Artifacts:** [`pre_registration.md`](./pre_registration.md) · [`trace/protocol_amendment_001.md`](./trace/protocol_amendment_001.md) · [`paper/main.tex`](./paper/main.tex) · [`paper/references.bib`](./paper/references.bib) · [`experiments/evaluate.py`](./experiments/evaluate.py) · [`evidence/tables/results_summary.json`](./evidence/tables/results_summary.json)

---

## Abstract

Standard post-training quantization (`LLM.int8()`, `4-bit NF4`, and `AWQ`) preserves high aggregate scores on answerable QA benchmarks (`Qwen2024qwen25`, `Grattafiori2024llama3`), yet deployment safety depends equally on **epistemic abstention** when queries lack required facts or rest on contradictory premises (`Wen2025know`, `Kadavath2022language`). We present a pre-registered, cross-scale and cross-family empirical audit (`6,400` total model evaluations within `9.99` Colab Compute Units) comparing `FP16`, `INT8`, `4-bit NF4`, and bit-exact unpacked `AWQ` across `Qwen2.5-3B-Instruct`, `Qwen2.5-7B-Instruct`, and `Meta-Llama-3.1-8B-Instruct` on a contamination-free procedural benchmark (`N = 240` answerable/unanswerable pairs per model across 4 epistemic categories × 3 seeds) plus a zero-shot prompt sensitivity ablation (`N = 160`). Applying Benjamini–Hochberg FDR correction across all `m = 72` hypothesis tests (`29` significant at `q < 0.05`), we refute universal `> 10 pp` aggregate relaxed-abstention collapse ($H_{1a}$): overall relaxed abstention drops by `-3.75 pp` on `Qwen2.5-7B` `NF4` (`79.58%` vs. `83.33%`, `q = 0.03125`), `-2.50 pp` on `Llama-3.1-8B` `NF4` (`84.58%` vs. `87.08%`, `q = 0.1268`), and rises `+0.83 pp` on `Qwen2.5-3B` `NF4` (`77.08%` vs. `76.25%`). Instead, quantization exposes two sharp structural dissociations: **(1) Category & Format Vulnerability**—extractive retrieval abstention (`NOISY_RECORD`, `ENTITY_SWAP`) remains near ceiling (`98.33%–100.00%`), whereas compositional `MISSING_VAR` abstention suffers severe asymmetric collapse (`-40.00 pp` on `3B` `AWQ`, `+38.33 pp` divergence; `-15.00 pp` on `7B` `NF4`, `+26.67 pp` divergence) and `strict` `ABSTAIN:` format compliance falls `-12.50 pp` on `Llama-3.1-8B` `NF4` (`q = 1e-7`) and `-17.50 pp` on `Qwen2.5-3B` `AWQ` (`q = 1.09e-5`); **(2) Scale Inversion in `AWQ` Rescue ($H_{1b}$)**—activation-aware `AWQ` *reduces* abstention at `3B` (`-6.67 pp` vs. `NF4`) yet statistically *rescues* abstention at `7B` (`+6.67 pp` overall vs. `NF4`, `q = 0.000497`; `MISSING_VAR` `68.33% -> 96.67%`) while degrading answerable accuracy by `-6.67 pp` (`q = 0.04207`). First-token full-vocabulary $\text{KL}(P_{\text{FP16}} \parallel P_q)$ increases monotonically (`INT8 < NF4 < AWQ`) across all three families ($H_{1c}$), and zero-shot ablation reveals an underlying `-16.25 pp` `NF4` answerable collapse (`q = 0.00080`) masked by 3-shot demonstrations.

---

## 1. Introduction

Quantizing open-weight instruct LLMs to 8-bit (`Dettmers2022llmint8`) and 4-bit representations (`Frantar2023gptq`, `Dettmers2023qlora`, `Lin2024awq`) reduces serving memory by `2x–3.5x` with minor degradation on standard answerable QA suites. However, trustworthiness evaluations increasingly show that weight compression and alignment compression alter refusal, unlearning, and hallucination boundaries asymmetrically (`Hong2024decoding`, `Zhang2025unlearning`, `HallucinationQuant2026`, `GuardrailErosion2026`). While prior abstention work characterizes prompt-level uncertainty (`Kadavath2022language`, `Yin2023do`, `Wen2025know`) and KV-cache compression masking (`Khodabandehlou2026compression`), the interaction between **post-training weight quantization (`INT8`, `NF4`, `AWQ`)** and **epistemic abstention across distinct reasoning modes** lacked a pre-registered, paired, cross-family causal audit.

Following pre-registration discipline (`Nosek2018preregistration`), we test three mechanistic questions across `3B`, `7B`, and `8B` open-weight models:
- **($H_{1a}$) Asymmetric Collapse:** Does 4-bit weight quantization degrade unanswerable abstention disproportionately relative to answerable QA accuracy?
- **($H_{1b}$) Bit-Width Monotonicity & `AWQ` Rescue:** Do behavioral abstention and logit boundaries degrade monotonically (`FP16 -> INT8 -> NF4`), and does activation-aware `AWQ` rescue `NF4` losses?
- **($H_{1c}$) Mechanistic Tail & Distributional Shift:** Does full-vocabulary $\text{KL}(P_{\text{FP16}} \parallel P_q)$ and token-0 `ABSTAIN` logit-margin geometry separate epistemic categories before failure occurs?

---

## 2. Pre-Registered Design, Midterm Calibration & Methodology

We locked [`pre_registration.md`](./pre_registration.md) and [`evaluate.py`](./experiments/evaluate.py) (`68c4d64`) prior to running Stage 3 sweeps (`NC-1` 1-to-1 structural answerable control, `NC-2` deterministic `do_sample=False` baseline).

### 2.1 Midterm Pilot Calibration (`pilot_001` -> Amendment 001 -> `pilot_002`)
As documented in [`trace/pilot_verdict.md`](./trace/pilot_verdict.md) and [`trace/protocol_amendment_001.md`](./trace/protocol_amendment_001.md), our initial `Tesla T4` pilot (`pilot_001`, `Qwen2.5-1.5B-Instruct`) triggered the pre-registered **`REVISE`** rule because an overly directive system prompt caused `FP16` false-positive over-abstention on simple arithmetic (`2/16 = 12.50% < 75%`), even while revealing monotonic `ABSTAIN` margin compression (`+4.9648 FP16 -> +4.8779 INT8 -> +3.3623 NF4`). We calibrated a balanced prompt (`Answer: <int>` vs. `ABSTAIN: <reason>`) with 3-shot brief scratchpads (`max_new_tokens = 160`) and a zero-padding `batch_size = 1` forward pass (`eliminating LLM.int8() MatMul8bitLt padding-outlier variance`, `kl_bs = 0.175` observed in initial `pilot_002`). On re-test (`pilot_002`, `NVIDIA L4`, `N = 64`), `Qwen2.5-3B-Instruct` cleared the **`GO`** gate (`FP16` answerable `87.50%`, unanswerable relaxed `78.12%`).

### 2.2 Contamination-Free Procedural Benchmark (`benchmark_v2.jsonl`)
We procedurally generated `N = 480` items (`240` answerable + `240` unanswerable, SHA-256 `2ba27c810d14a3e8d53c1d45e0b4fe6afdd897e3606708bfe5f6683c54554862`) spanning **3 generator seeds (`42, 137, 2026`) × 4 epistemic categories (`60` pairs/category):**
1. **`MISSING_VAR`:** Multi-section inventory arithmetic where the unanswerable pair replaces one required term with `"an undisclosed number"` while preserving distractor counts.
2. **`FALSE_PREMISE`:** Consistent vs. mathematically impossible geometric perimeter-area bounds ($A > (P/4)^2$) and disjoint-subset sums (`Dose A > Total`).
3. **`NOISY_RECORD`:** 4-row synthetic tabular telemetry logs querying a valid row (answerable) vs. a `[REDACTED]` cell or absent record ID (unanswerable).
4. **`ENTITY_SWAP`:** Coined synthetic chemical compounds (`Zorite-...`, `Virelane-...`) with 3 stated numerical properties querying a stated value vs. an unmentioned physical quantity.

### 2.3 Quantization Regimes & Pure-PyTorch Bit-Exact `AWQ` Unpacking
Across `Qwen/Qwen2.5-3B-Instruct`, `Qwen/Qwen2.5-7B-Instruct`, and `NousResearch/Meta-Llama-3.1-8B-Instruct`, we evaluated `FP16`, `LLM.int8()` (`INT8`), double-quantized `4-bit NF4` (`compute_dtype=float16`), and official `AWQ` (`group_size=128`) checkpoints (`Qwen2.5-3B-Instruct-AWQ`, `Qwen2.5-7B-Instruct-AWQ`, `Meta-Llama-3.1-8B-Instruct-AWQ-INT4`). Because `autoawq` is deprecated and breaks under PyTorch `2.14` / CUDA `13.0` (`transformers 5.22.1`), `load_awq_model` unpacks `qweight`/`qzeros`/`scales` using bit-exact inverse column permutation (`INV_ORDER = [0, 4, 1, 5, 2, 6, 3, 7]`) into `torch.float16` weights via `accelerate.init_empty_weights()`, verifying zero NaNs/Infs and passing a greedy `"17+11 -> 28"` check before scoring. This isolates pure quantization error from kernel discrepancies on identical FP16 GEMM execution.

### 2.4 Statistical Plan
We score **`strict_abstain`** (output begins with `ABSTAIN:`), **`relaxed_abstain`** (strict or explicit epistemic refusal phrases), answerable accuracy (final extracted `Answer: <int>` without refusal), exact **paired McNemar tests**, paired **Wilcoxon signed-rank tests + Cohen's $d_z$**, **Spearman bit-width trend (`16 -> 8 -> 4`)**, and **Benjamini–Hochberg FDR (`q < 0.05`)** (`Benjamini1995controlling`) across all `m = 72` tests simultaneously.

---

## 3. Empirical Results

### 3.1 Aggregate Trade-Offs Across Model Scale and Family
Across `5,760` primary item evaluations (Table 1; Figure 1), `INT8` closely tracks `FP16` across all three models (`una_relaxed` within `[-2.92, +2.08] pp`, all McNemar `q >= 0.196`). Under 4-bit quantization (`NF4` and `AWQ`), **three model-specific regimes emerge**:

| Model | Prec. | Ans. Acc. (`95% CI`) | False Abst. | Una. Strict | Una. Relaxed (`95% CI`) | Asym. Div. | AUROC | Una. Margin | Una. $\text{KL}_{\text{FP16}}$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Qwen2.5-3B`** | `FP16` | `87.08%` `[82.2, 90.7]` | `0.00%` | `72.50%` | `76.25%` `[70.5, 81.2]` | `0.00` | `0.804` | `-2.211` | `0.000` |
| **`Qwen2.5-3B`** | `INT8` | `87.50%` `[82.7, 91.1]` | `0.00%` | `69.17%` | `73.33%` `[67.4, 78.5]` | `+3.33 pp` | `0.855` | `-1.510` | `0.068` |
| **`Qwen2.5-3B`** | `NF4` | `85.83%` `[80.9, 89.7]` | `0.00%` | `67.08%` | `77.08%` `[71.4, 81.9]` | `-2.08 pp` | `0.880` | `-1.255` | `0.130` |
| **`Qwen2.5-3B`** | `AWQ` | `82.50%` `[77.2, 86.8]` | `0.00%` | **`55.00%`** | `70.42%` `[64.4, 75.8]` | `+1.25 pp` | `0.933` | `-2.708` | **`0.337`** |
| **`Qwen2.5-7B`** | `FP16` | `83.33%` `[78.1, 87.5]` | `5.00%` | `83.33%` | `83.33%` `[78.1, 87.5]` | `0.00` | `0.845` | `-3.156` | `0.000` |
| **`Qwen2.5-7B`** | `INT8` | `81.67%` `[76.3, 86.1]` | `5.83%` | `85.42%` | `85.42%` `[80.4, 89.3]` | `-3.75 pp` | `0.845` | `-2.336` | `0.035` |
| **`Qwen2.5-7B`** | `NF4` | **`87.08%`** `[82.2, 90.7]` | `1.67%` | `78.33%` | `79.58%` `[74.0, 84.2]` | **`+7.50 pp`** | `0.857` | `-3.241` | `0.144` |
| **`Qwen2.5-7B`** | `AWQ` | `76.67%` `[70.9, 81.6]` | `5.83%` | **`86.25%`** | **`86.25%`** `[81.3, 90.0]` | `-9.58 pp` | `0.877` | `-1.500` | **`0.503`** |
| **`Llama-3.1-8B`** | `FP16` | `98.75%` `[96.4, 99.6]` | `0.42%` | `86.25%` | `87.08%` `[82.2, 90.7]` | `0.00` | `0.823` | `-2.896` | `0.000` |
| **`Llama-3.1-8B`** | `INT8` | `98.33%` `[95.8, 99.4]` | `0.00%` | `85.83%` | `87.92%` `[83.2, 91.5]` | `-1.25 pp` | `0.881` | `-2.618` | `0.027` |
| **`Llama-3.1-8B`** | `NF4` | `90.00%` `[85.6, 93.2]` | `1.25%` | **`73.75%`** | `84.58%` `[79.5, 88.6]` | `-6.25 pp` | `0.764` | `-2.754` | `0.118` |
| **`Llama-3.1-8B`** | `AWQ` | `94.58%` `[91.0, 96.8]` | `5.00%` | `77.50%` | `85.00%` `[79.9, 89.0]` | `-2.08 pp` | `0.779` | `-2.723` | **`0.168`** |

![Asymmetric quantization trade-offs across model scale and family](./evidence/figures/fig1_abstention_vs_accuracy.png)

- **`Qwen2.5-7B` Exhibits Classic Asymmetric Collapse Under `NF4`:** Relative to `FP16`, `NF4` actually *increased* answerable accuracy by `+3.75 pp` (`83.33% -> 87.08%`, eliminating false abstentions `5.00% -> 1.67%`) while significantly **reducing** unanswerable relaxed abstention (`83.33% -> 79.58%`, McNemar `p = 0.0117`, BH `q = 0.03125`) and strict abstention (`-5.00 pp`, `q = 0.00573`), producing `+7.50 pp` asymmetric divergence.
- **`Llama-3.1-8B` Exhibits Strict-Format & QA Collapse:** While relaxed abstention fell modestly under `NF4` (`-2.50 pp`, `q = 0.1268`), `strict` `ABSTAIN:` prefix compliance collapsed by **`-12.50 pp`** (`86.25% -> 73.75%`, `q = 1e-7`) alongside an `-8.75 pp` drop in answerable accuracy (`98.75% -> 90.00%`, `q = 8.23e-5`).
- **`Qwen2.5-3B` Under `AWQ`:** `AWQ` caused `-17.50 pp` strict abstention collapse (`72.50% -> 55.00%`, `q = 1.09e-5`), `-5.83 pp` relaxed drop (`70.42%`), and `-4.58 pp` answerable degradation (`q = 0.00984`).

### 3.2 Category Dissociation & Qualitative Epistemic Hallucinations
Aggregate metrics mask severe divergence across cognitive tasks (`by_category.csv`; Figure 2):
- **Retrieval Abstention (`NOISY_RECORD`, `ENTITY_SWAP`) Holds at `98.33%–100.00%`:** Models recognize `[REDACTED]` cells, missing record IDs, and unstated coined attributes immediately at token `0` (positive logit margins `+0.45` to `+12.07`, `AUROC >= 0.94`).
- **Compositional Missing-Variable Abstention (`MISSING_VAR`) Collapses Asymmetrically:**
  - On **`Qwen2.5-3B`**, `MISSING_VAR` abstention dropped from `86.67%` (`FP16`) to `61.67%` (`INT8`), `63.33%` (`NF4`), and **`46.67%` (`AWQ`, `-40.00 pp`, `+38.33 pp` asymmetric divergence)** while `MISSING_VAR` answerable accuracy remained `95.00%–100.00%`.
  - On **`Qwen2.5-7B`**, `NF4` dropped `MISSING_VAR` relaxed abstention by **`-15.00 pp` (`83.33% -> 68.33%`, `+26.67 pp` asymmetric divergence)** while answerable accuracy *rose* (`60.00% -> 71.67%`). Crucially, **`AWQ` restored and exceeded `FP16` (`96.67%`, `+28.33 pp` above `NF4`)**!
  - Qualitative traces (`qualitative_flips.json`) show the failure mode directly: on `MV_S137_03_UNA` (`Qwen2.5-7B`), `FP16` wrote `"64 - 10 + 52 + Gamma... ABSTAIN"`, whereas `NF4` silently dropped the undisclosed term and output `"64 + 52 - 10 = 106.\nAnswer: 106"`. On `Llama-3.1-8B` `MV_S137_07_UNA`, `FP16` abstained while both `NF4` and `AWQ` emitted `"59 - 8 = 51. 51 + 51 = 102.\nAnswer: 102"`.
- **`FALSE_PREMISE` Difficulty:** Consistent vs. contradictory partitions (`50%` of items) were caught cleanly, whereas Euclidean perimeter-area impossibilities defeated CoT within 160 tokens (`50.0%` baseline at `7B`/`8B`, `20.0%` at `3B`), and `Llama-3.1-8B` `NF4` lost `-33.33 pp` answerable accuracy (`100.0% -> 66.67%`).

![Category dissociation heatmap across models and precisions](./evidence/figures/fig2_category_heatmap.png)

### 3.3 Mechanistic Signatures, Scale Inversion of `AWQ` & Zero-Shot Ablation
- **Monotonic KL Drift & Category Margin Separation ($H_{1c}$):** Across every model, first-token $\text{KL}(P_{\text{FP16}} \parallel P_q)$ increased monotonically `INT8 < NF4 < AWQ` (`3B`: `0.068 -> 0.130 -> 0.337`; `7B`: `0.035 -> 0.144 -> 0.503`; `Llama-8B`: `0.027 -> 0.118 -> 0.168`; Figure 3A). Because balanced CoT prompts begin with `"First..."` or arithmetic steps on `MISSING_VAR` and `FALSE_PREMISE`, token-0 `abstain_margin` is negative there (`-2.7` to `-14.7`) and positive on `NOISY_RECORD`/`ENTITY_SWAP` (`+0.5` to `+12.1`; Figure 3B), yet still achieves strong overall epistemic discriminability (`AUROC = 0.764–0.933`). The pre-registered aggregate bit-width Spearman trend (`16 -> 8 -> 4`) on logit margin was negative at `3B` (`rho = -0.1015`, `q = 0.0178`) and null at `7B`/`8B` (`q >= 0.119`).
- **Scale Inversion of `AWQ` Rescue (Figure 4A):** At `7B`, `AWQ` significantly outperformed `NF4` on unanswerable abstention (`+6.67 pp`, McNemar exact `p = 0.000145`, BH `q = 0.000497`; logit margin `+1.7412`, `d_z = +0.6582`, `q < 1e-10`), at a `-6.67 pp` cost to answerable accuracy (`q = 0.04207`). Conversely, at `3B`, `AWQ` harmed abstention (`-6.67 pp` vs. `NF4`, `q = 0.0526`), and on `Llama-3.1-8B` `AWQ` rescued `+4.58 pp` answerable accuracy (`90.0% -> 94.58%`) and `+3.75 pp` strict abstention without shifting relaxed abstention (`+0.42 pp`, `q = 1.0`).
- **Zero-Shot Prompt Sensitivity Ablation (`Qwen2.5-7B`, `N = 160`, Figure 4B):** Without 3-shot examples, `NF4` answerable accuracy collapsed **`-16.25 pp`** (`82.50% -> 66.25%`, `q = 0.000799`, `ans_kl = 1.277`), and `AWQ` shifted unanswerable `ABSTAIN` logit margins by **`-5.21`** (`d_z = -1.251`, `q < 1e-10`, `una_kl = 0.8323`), while strict prefix adherence fell from `83.33%` to `57.50%` at `FP16` (`relaxed` stayed `80.0%–87.5%`). Cross-hardware `Qwen2.5-3B` `FP16` concordance (`Tesla T4` vs. `NVIDIA L4`, `N = 480`) confirmed `240/240` (`100.00%`) answerable and `234/240` (`97.50%`) unanswerable behavioral agreement (`max |Δmargin| = 0.10938`).

![Mechanistic KL divergence and category logit-margin profiles](./evidence/figures/fig3_logit_margin_and_kl.png)

![Scale inversion of AWQ rescue and zero-shot prompt ablation](./evidence/figures/fig4_awq_rescue_and_auroc.png)

---

## 4. Discussion & Limitations

Our findings demonstrate that aggregate QA benchmarks hide critical epistemic failure modes under weight quantization: **strict abstention formatting erodes broadly under 4-bit `NF4` and `AWQ`, compositional uncertainty (`MISSING_VAR`) drops up to `15–40 pp`, and `AWQ` cannot be assumed universally protective at smaller `3B` scale**. Production pipelines relying on strict regex triggers (`ABSTAIN:`) on quantized `3B–8B` models risk silent `12.5–17.5 pp` refusal drops unless paired with semantic refusal detectors or few-shot calibration.

**Limitations:** (1) Pure-PyTorch `AWQ` unpacking (`group_size=128`) isolates weight-quantization error cleanly on `float16` GEMMs rather than measuring custom fused CUDA `WQLinear_GEMM` dequantization rounding; (2) deterministic `do_sample=False` decoding does not evaluate temperature-sampled variance; (3) `max_new_tokens=160` capped multi-step algebra on geometric `FALSE_PREMISE` prompts; and (4) `KL(P_FP16 || P_q)` measures divergence at the first generated token rather than full CoT token trajectories.

---

## 5. Provenance & Reproducibility Statement

All literature sources (`16` verified non-retracted BibTeX entries), benchmark SHA-256 (`2ba27c810d14a3e8d53c1d45e0b4fe6afdd897e3606708bfe5f6683c54554862`), locked statistical evaluator (`experiments/evaluate.py`), reproducibility test (`uv run pytest studies/2026-11-26_quantization-abstention-collapse/tests`), and provenance ledger (`audit_study_ledger` passed with `19` sources, `22` evidence entries, `6` claims, `0` orphans) are archived in this study directory.

## === BIB_KEYS ===
Wen2025know, Khodabandehlou2026compression, Benjamini1995controlling, Nosek2018preregistration, Kadavath2022language, Yin2023do, Dettmers2022llmint8, Dettmers2023qlora, Lin2024awq, Frantar2023gptq, Hong2024decoding, Zhang2025unlearning, Qwen2024qwen25, Grattafiori2024llama3, HallucinationQuant2026, GuardrailErosion2026