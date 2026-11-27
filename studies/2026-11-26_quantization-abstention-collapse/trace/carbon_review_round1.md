# Cross-Model Adversarial Critique — Round 1 (Gemini 4 Carbon Medium)

- **Reviewer Tier:** `gemini-4-carbon-medium` (`dispatch_worker.py --tier carbon_medium`)
- **Status:** Partial output captured before `print_timeout` at `360s` (`duration=363s`, `2,262` chars returned).
- **Scores:** Originality `8/10` | Quality `7/10` | Soundness `6/10` | Clarity `6/10` | Overall `6/10`

## Verbatim / Captured Critique Summary

1. **Pre-registered $H_{1c}$ entropy shift omitted:** Significant `una_entropy` shifts exist in `hypothesis_tests.csv`, yet predictive entropy is omitted from the main results table and results prose.
2. **$H_{1a}$ dual-clause framing, post-hoc subgroup labeling, `7B AWQ` symmetry, `3B` Spearman direction, and non-significant `3B AWQ vs NF4`:**
   - Must state both clauses of pre-registered $H_{1a}$ (`>10 pp` unanswerable drop AND `<3 pp` answerable shift).
   - Post-hoc `n=60` category subgroups must be explicitly labeled as exploratory.
   - `3B AWQ vs NF4` (`-6.67 pp`, `p = 0.02263`, `q = 0.05256`) is non-significant after BH-FDR and must be stated as such.
   - `Qwen2.5-7B AWQ`'s `-38.33 pp` `FALSE_PREMISE` answerable drop (`93.33% -> 55.00%`) must be reported symmetrically alongside its `MISSING_VAR` rescue (`68.33% -> 96.67%`).
   - `Qwen2.5-3B` negative bit-width Spearman correlation (`rho = -0.1015`, `q = 0.0178`) must explicitly explain that the token-0 `ABSTAIN` logit margin shifted *upward* (`-2.211 -> -1.510 -> -1.255`) at lower bit-width, refuting downward compression.
3. **Model-family count and KL monotonicity scope:**
   - Evaluated three models spanning **two** model families (`Qwen2.5` and `Meta-Llama-3.1`), not `"three model families"`.
   - `INT8 < NF4 < AWQ` KL monotonicity holds strictly on **unanswerable** prompts (`kl_una`), not on `kl_ans` (where `NF4 > AWQ` for Qwen2.5-3B and Qwen2.5-7B) or combined prompts.
4. **Consistent sample-size ($N$) reporting:**
   - Distinguish `240` paired prompts (`480` items: 240 answerable + 240 unanswerable) in primary runs vs `80` paired prompts (`160` items) in the zero-shot ablation without conflating pairs and items.
5. **CoT token-0 logit scope:**
   - Explain explicitly why 3-shot brief-CoT prompts yield negative token-0 `ABSTAIN` logit margins on `MISSING_VAR` and `FALSE_PREMISE`: token-0 logit margin measures *immediate* refusal propensity prior to scratchpad reasoning rather than post-CoT decision boundaries.
