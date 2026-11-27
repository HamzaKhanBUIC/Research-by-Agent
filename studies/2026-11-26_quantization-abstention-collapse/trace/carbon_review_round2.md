### Round 2 Adversarial Audit Summary

All five Round 1 remediation targets and cross-artifact numeric parity checks pass verification against `MAIN_RESULTS_CSV`, `MV_FP_BY_CATEGORY_CSV`, `KEY_TESTS_CSV`, `CLAIMS`, and `PAPER_MD`:

1. **`una_entropy` Integration (`H1c`)**: Added to Table 1 (`Una. Ent.`), Section 3.3, Abstract, and `C2_EMP_04` with exact numeric and BH-FDR parity (`3B`: `0.535 -> 0.648 -> 0.689`, `AWQ 0.515`; `7B`: `0.354 -> 0.276`, `NF4 0.447`, `AWQ 0.606`; `L8`: `1.269 -> 1.224` on `NF4`, `q = 0.0421`; `7Z`: `0.377 -> 0.454` `NF4` / `0.446` `AWQ`).
2. **Hypothesis Discipline & Subgroup Honesty**:
   - Dual-clause $H_{1a}$ (`>10 pp` unanswerable drop with `<3 pp` answerable shift) is explicitly stated and refuted on `240`-pair aggregates.
   - Category breakdowns (`MISSING_VAR`, `FALSE_PREMISE`) are clearly demarcated as post-hoc exploratory (`n = 60` pairs/category).
   - `3B` `AWQ` vs. `NF4` relaxed abstention (`-6.67 pp`, `q = 0.05256`) is properly reported as non-significant after BH-FDR (`m = 72`, `29` significant at `q < 0.05`).
   - `7B` `AWQ` `FALSE_PREMISE` answerable accuracy collapse (`93.33% -> 55.00%`, `-38.33 pp`) is transparently foregrounded alongside `MISSING_VAR` gains (`68.33% -> 96.67%`).
   - `3B` Spearman trend (`rho = -0.1015`, `q = 0.0178`) is accurately interpreted as an upward margin shift (`-2.211 -> -1.510 -> -1.255`) refuting downward compression.
3. **Model Family & KL Scope**: Scoped accurately to three models across two families (`Qwen2.5`, `Meta-Llama-3.1`), with `INT8 < NF4 < AWQ` KL monotonicity explicitly restricted to unanswerable prompts (`kl_una`) and contrasted against `kl_ans` (`NF4 > AWQ` on `Qwen2.5`).
4. **Unit Accounting (`Pairs` vs. `Items`)**: Consistent throughout (`240` pairs = `480` items × 12 primary cells = `5,760` items, plus `80` pairs = `160` items × 4 zero-shot cells = `6,400` total item evaluations).
5. **CoT Token-0 Scope**: Sections 2.1, 3.3, and Limitation (4) clearly bound `abstain_margin` and $\text{KL}(P_{\text{FP16}} \parallel P_q)$ to pre-scratchpad token-0 distributions.

*(Minor cosmetic note only: the header subtitle shorthand "harmful at 3B" applies to strict formatting `-17.50 pp` and margin `-1.453`, as relaxed `AWQ` vs. `NF4` is `q = 0.05256` as correctly stated in the text.)*

### Scores
- **Originality**: 8/10
- **Quality**: 8/10
- **Soundness**: 9/10
- **Clarity**: 9/10
- **Overall**: 8/10

### Remaining CRITICAL / MAJOR Defects
None

Verdict: PASS