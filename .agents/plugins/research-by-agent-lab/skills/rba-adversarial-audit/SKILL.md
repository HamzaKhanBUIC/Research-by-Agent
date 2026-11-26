---
name: rba-adversarial-audit
description: Run Stage 4 cross-model adversarial review, method-code alignment verification, numeric whitelist check, and deterministic provenance audit. Use before finalizing any study or claiming results.
---

# RBA-Lab Stage 4: Cross-Model Adversarial Audit

## Procedure
1. **Deterministic Ledger Gate:** Call `audit_study_ledger(study_dir)` and verify `passed: true` (0 orphan claims, 0 orphan evidence, 0 unverified claims, 0 unexpected retracted sources).
2. **Test & Lint Gate:** Run `uv run pytest` and `uv run ruff check` on all study scripts and verify deterministic reproduction.
3. **Fresh-Context Cross-Model Critic:** Dispatch `tools/dispatch_worker.py --tier carbon --mode plan` with ONLY `pre_registration.md`, `experiments/ledger.jsonl`, `claims.jsonl`, experiment source code, and the draft manuscript (`Role 7` prompt in `docs/05_PROMPT_LIBRARY.md`).
4. **Verify Critical Axes:**
   - **Method-Code Alignment:** Code executes the exact algorithm/tests stated in text (no silent substitutions).
   - **Numeric Parity (`VerifiedRegistry`):** Every number in prose/tables matches a logged `ledger.jsonl` or `evidence.jsonl` value.
   - **Multiple-Testing & Negative Controls:** BH-FDR applied across all `m` trials; negative controls behave as null.
   - **Negative-Result Honesty:** Falsified hypotheses trigger `completed_no_winner` reporting rather than selective deletion.
5. **Cap Revisions:** Limit writer-critic cycles to at most **2 rounds**; surface any remaining disagreements in `Limitations`.
