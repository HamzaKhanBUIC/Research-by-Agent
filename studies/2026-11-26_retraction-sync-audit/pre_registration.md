# Study Pre-Registration (`pre_registration.md`)

- **Study Title:** Post-Fix Retraction Sync Lag, Publisher Heterogeneity, and Shadow Preprint Exposure Between Crossref Retraction Watch and OpenAlex (2024–2026)
- **Study Slug:** `retraction-sync-audit`
- **Study Directory:** `studies/2026-11-26_retraction-sync-audit`
- **Domain:** Science-of-Science & Bibliometrics
- **Pre-Registered At (UTC):** `2026-11-26T19:26:00+00:00`
- **Status:** `LOCKED_BEFORE_EXECUTION`

## 1. Bit-Flip-Spark & Hypotheses
- **Conventional Assumption:** Following OpenAlex's early-2024 retraction consolidation fix (documented by Hauschke & Nazarovets, `arXiv:2403.13339`), OpenAlex's `is_retracted` flag reliably mirrors Crossref Retraction Watch so downstream bibliometric evaluations and autonomous AI research agents are protected from citing retracted literature.
- **Bit-Flip-Spark:** Retraction metadata synchronization across heterogeneous publisher pipelines and preprint servers degrades systematically by retraction recency, publisher ingestion workflows, and unlinked arXiv preprint mirrors—creating silent "retraction blind spots" even years after the 2024 consolidation fix.
- **Primary Hypotheses ($H_1$) vs. Null Hypotheses ($H_0$):**
  - **$H_{1a}$ (Sync Discrepancy vs. Negative Control & 5% Threshold):** Among stratified 2024–2026 Retraction Watch journal retractions indexed in OpenAlex (`N = 1,500` target: `500/year` across `2024`, `2025`, `2026`, `seed=42`), the OpenAlex false-negative rate (`is_retracted == False` despite active Retraction Watch record) significantly exceeds the matched non-retracted Crossref negative-control false-positive rate (`N = 500`, two-sided Fisher exact test) AND exceeds a `5.0%` operational reliability threshold (one-sided exact binomial test). *Null $H_{0a}$:* Sync miss rate equals control rate or is $\le 5.0\%$.
  - **$H_{1b}$ (Recency Lag Gradient):** OpenAlex retraction miss rate is monotonically higher for recent `2026` retractions than `2024` retractions (one-sided Mann–Whitney U on `days_since_retraction` comparing missed vs. caught retractions; Spearman $\rho$ across retraction dates; logistic regression). *Null $H_{0b}$:* No association between recency and `is_retracted` miss probability.
  - **$H_{1c}$ (Publisher Heterogeneity):** Sync miss rate varies significantly across major publishers (top publishers with `n >= 30` OpenAlex-indexed retractions in sample; Pearson $\chi^2$ test + Cramér's V + Wilson 95% CIs). *Null $H_{0c}$:* Miss rate is uniform across major publishers.
  - **$H_{1d}$ (Post-Retraction Citation & Shadow Preprint Exposure):** (i) Compare OpenAlex `cited_by_count` between missed (`is_retracted == False`) and flagged (`is_retracted == True`) retractions (two-sided Mann–Whitney U + Cliff's $\delta$); (ii) Among retracted papers with linked or title+author-matched arXiv preprints (`n <= 60` bounded subsample), quantify the exact fraction of matching arXiv preprints whose arXiv `comment`/`summary` lacks any retraction or withdrawal notice, reporting Wilson 95% CI. *Null $H_{0d}$:* Zero difference in citations and $< 5\%$ unflagged arXiv shadow preprints.

## 2. Primary Endpoints & Statistical Plan
- **Primary Metric:** OpenAlex `is_retracted == False` false-negative rate (`miss_rate`) among Crossref Retraction Watch retractions indexed in OpenAlex (`95%` Wilson score confidence intervals).
- **Secondary Metrics:** OpenAlex indexing coverage (`indexed_rate`), `days_since_retraction` quartiles, publisher-level miss rates (`n >= 30`), broad subject-group miss rates, `cited_by_count` distributions (median, IQR, Mann–Whitney U, Cliff's $\delta$), and arXiv shadow-preprint unflagged rate.
- **Multiple-Testing Guardrail:** Apply **Benjamini–Hochberg FDR** (`q < 0.05`) across all $m$ primary hypothesis tests (`H1a_vs_control`, `H1a_gt_5pct`, `H1b_mann_whitney`, `H1b_spearman`, `H1c_publisher_chi2`, `H1d_citation_mw`).
- **Sampling & Seed:** Deterministic stratified sampling (`seed = 42`) from official Crossref Retraction Watch CSV (`RetractionNature == "Retraction"`, valid `OriginalPaperDOI`, `RetractionDate` in `[2024-01-01, 2026-11-26]`).

## 3. Mandatory Negative Controls
- **NC-1 (Matched Non-Retracted Control Cohort):** `N = 500` random Crossref `journal-article` DOIs (`from-pub-date:2024-01-01`), strictly deduplicated against the entire Retraction Watch `OriginalPaperDOI` + `RetractionDOI` set, queried through the identical OpenAlex batch DOI endpoint. Expected `is_retracted == True` false-positive rate $\approx 0\%$.
- **NC-2 (Permutation Control):** `1,000`-iteration label-permutation null test on publisher and recency associations (`H1b` and `H1c`), requiring observed test statistics to exceed the permutation null ($p_{\text{perm}} < 0.01$).

## 4. Compute Budget & Midterm Go/No-Go Exam
- **Compute Tier:** Tier A (local Ryzen 5 5600 CPU + DuckDB/SciPy/Statsmodels; zero CUDA).
- **Max Harvest Runs:** `<= 5` (`pilot_001`, full harvest, and at most 3 recovery/sub-audit runs); locked `evaluate.py` runs deterministically offline from `data/processed/`.
- **Midterm Go/No-Go Exam (`pilot_001`):** Before harvesting `N = 1,500 + 500`, verify the downloaded Crossref Retraction Watch CSV parses cleanly, yields `> 5,000` valid `2024–2026` retractions with non-empty `OriginalPaperDOI`, and a `50`-DOI OpenAlex batch pilot achieves `>= 70%` OpenAlex indexing resolution.
- **Negative-Result Policy (`completed_no_winner`):** If OpenAlex miss rate is `<= 5%` or any sub-hypothesis is falsified ($q \ge 0.05$), report exact empirical truth without altering pre-registered thresholds.
