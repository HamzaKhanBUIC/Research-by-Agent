# Adversarial Red-Team Peer Review (`Role 7`)

**Study Audited:** `2026-11-26_retraction-sync-audit` — *Post-Fix Retraction Sync Lag, Publisher Heterogeneity, and Residual Exposure Between Crossref Retraction Watch and OpenAlex (2024–2026)*

---

## 1. Evaluation Scores

| Criterion | Score (1–10) | Assessment |
| :--- | :---: | :--- |
| **Originality** | **7 / 10** | Timely empirical post-fix audit testing whether early-2024 OpenAlex consolidation bugs (`Hauschke2024non`) and historical registry discrepancies (`Singh2026asking`) persist in contemporary 2024–2026 retractions relevant to AI research agents. |
| **Quality** | **7 / 10** | Clean stratified design (`N = 1,500` + `N = 500` `NC-1`), cryptographic data provenance (`SHA-256`), and helpful qualitative residual-risk analysis, marred by an arithmetic discrepancy (`1,242` vs. `1,277`) and incomplete JSON summary exports. |
| **Soundness** | **7 / 10** | Core empirical conclusion (`0/1,493` false negatives; `0/483` false positives) is unambiguous, but degenerate zero-variance tests ($n_{\text{missed}} = 0$) and a `0/0` subsample ratio are coerced to `p = 1.0` / `[0.0, 0.0]` rather than reported as mathematically undefined (`NaN`). |
| **Clarity** | **8 / 10** | Concise, well-structured, and transparent about null/falsified primary hypotheses, though formal disposition of $H_{1d}$ and publisher-name grouping rules need explicit clarification. |
| **Overall** | **7 / 10** | Strong `completed_no_winner` null-result audit requiring targeted numeric-parity, statistical-reporting, and limitation revisions before acceptance. |

---

## 2. Five-Point Audit Summary

1. **Method–Code Alignment:** Sampling (`500/year` across `2024–2026`, `seed = 42`), filtering (`RetractionNature == "Retraction"`, valid `OriginalPaperDOI`), and `NC-1` deduplication align with `pre_registration.md`. However, `pre_registration.md` specified logistic regression for $H_{1b}$ and `days_since_retraction` quartiles as secondary metrics; both were silently omitted from `results_summary.json` and `PAPER.md` (logistic regression is unestimable under zero events, which should be stated explicitly, and quartiles can be emitted directly from existing data).
2. **Pre-Registration & `completed_no_winner` Honesty:** Exemplary adherence on $H_{1a}$–$H_{1c}$: the authors did not move thresholds or p-hack when `0/1,493` misses falsified their primary hypotheses, prominently labeling the study `completed_no_winner`. However, the formal pre-registered status of **$H_{1d}$** is left ambiguous across `PAPER.md` and `claims.jsonl` ($H_{1d(i)}$ became untestable because $n_{\text{missed}} = 0$, and the pre-registered $n = 60$ arXiv probe in $H_{1d(ii)}$ yielded `0/60` matches, whereas the `2/2` unflagged arXiv finding came from full-cohort `ids.arxiv` inspection without its pre-registered Wilson 95% CI).
3. **Cross-Artifact Numeric Parity:** Almost all counts, hashes (`8fdc4d34...`), rates (`1,493/1,500 = 99.53%`, `483/500 = 96.60%`), citation totals (`33,446`, mean `22.40`, median `8.0`), and Wilson 95% CIs match exactly—**except** for a clear summation error on the 13 major publishers (`1,242` in `PAPER.md` vs. `1,277` in `results_summary.json`) and several prose/claim statistics missing from the inline JSON tables.
4. **Statistical & Negative-Control Rigor:** Binomial (`H1a_gt_5pct`) and Fisher exact (`H1a_vs_control`) tests and non-empty Wilson 95% CIs are exact. However, 4 of 6 tests in `hypothesis_tests` (`H1b_mann_whitney`, `H1b_spearman`, `H1c_publisher_chi2`, `H1d_citation_mw`) and `NC-2` permutations are undefined when `missed_count == 0` and were coerced to `statistic = 0.0, p = 1.0`, while `arxiv_shadow_audit` reports `unflagged_wilson_95ci: [0.0, 0.0]` for `0/0` (`matched = 0`).
5. **Citation & Limitation Completeness:** All 13 keys cited in `PAPER.md` exist in `VERIFIED_BIB_KEYS` (zero hallucinated references); one verified key (`Salami2026redacted`) is uncited in `PAPER.md`. Key limitations around ultra-recent sync lag censoring, DOI-only vs. title-query orphan works, and `NC-1` publication-year asymmetry are currently missing.

---

## 3. CRITICAL Defects

* **None.** There is no evidence of data fabrication, threshold manipulation, or invalidation of the primary empirical finding (`1,493/1,493` OpenAlex `is_retracted` recall on resolved DOIs and `0/483