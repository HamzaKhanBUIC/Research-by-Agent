### Peer Review — Study 3 (`2026-11-28_ai-agent-supply-chain-cve`)

**Scores (1–10):**
- **Originality:** 9/10
- **Quality:** 9/10
- **Soundness:** 8/10
- **Clarity:** 9/10
- **Overall:** 9/10

**CRITICAL / MAJOR Defects:** None

### Adversarial Audit Findings

1. **Method–Code Alignment & Amendment Transparency:** Verified. The progression (`pilot_001` REVISE $\to$ Amend 001 $\to$ `pilot_002` REVISE $\to$ Amend 001b $\to$ `pilot_003` GO $\to$ full `N = 71+71` caliper-matched cohort) is transparently traced with commit hashes, SHA-256 manifest lock, and explicit justification for trading the unconstrained 120-pair target for hard 1-to-1 balance (`median_log10_stars_diff = +0.0757`, `median_age_days_diff = -70.0d`, `99.95%` PyPI resolution across `2,065/2,066` direct dependencies, `95.47%` [`337/353`] eligible parse rate).
2. **Reversal Honesty:** Verified. The paper foregrounds the decisive reversal of pre-registered $H_{1a}$ (`27.18%` vs. `4.16%` exact pins, `q = 0.000293`; `51.31%` vs. `83.09%` unbounded, `q = 1.76e-5`), classifies the overall study as `partially_confirmed`, and tests the primary confounder (`is_application`: `49.30%` vs. `21.13%`) via `HC3` multivariate models (`q <= 0.0398` across all four specifications) and library-only stratification (`8.40%` vs. `3.74%` exact pins; `38.89%` vs. `3.57%` CVE prevalence).
3. **Numeric Parity:** Verified. Every statistic across `PAPER.md`, `C3_EMP_01`–`C3_EMP_04`, `MAIN_RESULTS_CSV`, `BY_STRATUM_CSV`, `HYPOTHESIS_TESTS_CSV`, and `TOP_CVES_HEAD` reconciles exactly—including lockfile subgroup decomposition (`24 * 109.42 + 25 * 26.76` / `49 = 67.24` vs. `4.14` latest-allowed) and median (`MAIN_RESULTS_CSV`) vs. mean (`HYPOTHESIS_TESTS_CSV`) reporting for `H1d`.
4. **Multiple Testing & Negative Controls:** Verified. Step-up BH-FDR `q_bh` values across all `m = 21` tests are mathematically exact (`19/21` at `q < 0.05`), backed by `NC-1` caliper balance, `NC-2a` 1,000-shuffle permutations (`p = 0.000999`, `0.001998`), and `NC-2b` (`-180d` placebo shift).
5. **Citations & Limitations:** Verified. All 18 `BIB_KEYS` resolve cleanly in `PAPER.md` with zero orphan keys; static reachability, caliper sample attrition, `>= 90d` history filtering, and non-lockfile fallback are candidly disclosed.

**Minor Non-Blocking Notes:**
- `H1d_survival_logrank` (`q = 1.40e-99`) treats `13,201` repo–CVE pairs as independent rather than repo-clustered (`N = 142`), though repo-level staleness (`q = 0.00534`) and unpatched age (`q = 0.00961`) independently confirm $H_{1d}$.
- Section 2.2 omits the intermediate `212` AI / `201` Sci attempted counts (`81.60%` raw parse rate) between raw search hits (`376`/`287`) and eligible manifests (`172`/`181`).

Verdict: PASS