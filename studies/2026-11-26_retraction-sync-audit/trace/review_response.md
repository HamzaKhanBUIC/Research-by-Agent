# Study 1 Adversarial Review Response (`trace/review_response.md`)

**Reviewer:** Fresh-Context Read-Only Critic (`Gemini 4 Carbon Medium`, `trace/carbon_review_round1.md`)  
**Scores:** Originality `7/10`, Quality `7/10`, Soundness `7/10`, Clarity `8/10`, Overall `7/10`  
**CRITICAL Defects:** `0` (`None`)

## Revisions Applied Directly to Manuscript & Figures
1. **Fixed Publisher Total Arithmetic (`1,242` -> `1,277`):** Corrected the sum of the 13 major publishers (`n >= 30`) from `1,242` to the verified sum `1,277` across `PAPER.md`, `paper/main.tex`, `experiments/make_figures.py`, `experiments/log_empirical_ledger.py`, and `evidence.jsonl` (`E_EMP_04`).
2. **Clarified Zero-Event Non-Estimability & Secondary Quartiles:** Explicitly noted in `PAPER.md` and `paper/main.tex` that `H1b` logistic regression, `H1b_mann_whitney`, `H1b_spearman`, `H1c_publisher_chi2`, `H1d_citation_mw`, and `NC-2` permutations are mathematically undefined/non-estimable when `k_missed = 0` (recorded as `p = 1.00` in the locked evaluator `evaluate.py` without modifying locked evaluator code). Added verified `days_since_retraction` quartiles (`min = 21`, `Q1 = 275`, `median = 588`, `Q3 = 799`, `max = 1,057` days).
3. **Clarified $H_{1d}$ Disposition & `2/2` Wilson CI:** Explicitly separated the `0/60` strict-title arXiv subsample (`0/0` undefined) from the `2/2` (`100.0%`, Wilson 95% CI `[34.24%, 100.00%]`) OpenAlex `ids.arxiv` shadow-preprint finding.
4. **Publisher Label Rule & Citations:** Stated explicitly that the 13 publisher strata reflect raw Retraction Watch `Publisher` strings (unmerged imprints), and added `Salami2026redacted` to `PAPER.md` Section 1 so all 14 `references.bib` keys are cited in both `PAPER.md` and `paper/main.tex`.
5. **Expanded Limitations:** Added ultra-recent `< 21`-day lag censoring, DOI-only vs. title-query orphan works, and `NC-1` publication-year vs. retraction-year sampling asymmetry.
