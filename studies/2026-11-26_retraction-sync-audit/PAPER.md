# Post-Fix Retraction Sync Lag, Publisher Heterogeneity, and Residual Exposure Between Crossref Retraction Watch and OpenAlex (2024–2026)

**Study ID:** `2026-11-26_retraction-sync-audit`  
**Outcome Classification:** `completed_no_winner` (Pre-registered sync-failure hypotheses $H_{1a}$–$H_{1c}$ **falsified**; OpenAlex achieved 100% flag concordance on 1,493 indexed 2024–2026 retractions, while residual indexing and arXiv shadow-preprint blind spots remain)  
**Primary Artifacts:** [`pre_registration.md`](./pre_registration.md) · [`program.md`](./program.md) · [`paper/main.tex`](./paper/main.tex) · [`paper/references.bib`](./paper/references.bib) · [`experiments/evaluate.py`](./experiments/evaluate.py) · [`evidence/tables/results_summary.json`](./evidence/tables/results_summary.json)

---

## Abstract

Prior audits uncovered severe retraction-flagging failures in OpenAlex during late 2023 through March 2024 (`arXiv:2403.13339`) and cross-registry disagreement exceeding 48% on historical cohorts. Whether OpenAlex's post-2024 consolidation pipeline reliably propagates new Crossref Retraction Watch notices—or suffers recency lag and publisher heterogeneity—remained unquantified for 2024–2026 retractions. We pre-registered and executed a stratified empirical audit (`N = 1,500` unique Retraction Watch journal retractions sampled equally across 2024, 2025, and 2026 from the 74,131-row official Crossref snapshot, `seed = 42`, paired with `N = 500` matched non-retracted Crossref controls `NC-1`). Contrary to our pre-registered expectations ($H_{1a}$–$H_{1c}$), **all 1,493 OpenAlex-indexed retractions (99.53% of the 1,500 sample) carried `is_retracted = True`**—a **`0.00%` false-negative rate (Wilson 95% CI `[0.00%, 0.26%]`)** across every year (`0/499` in 2024, `0/497` in 2025, `0/497` in 2026) and all 13 major publishers (`0/1,277`, Benjamini–Hochberg `q = 1.00` on evaluable tests, with rank/variance tests mathematically non-estimable under zero misses), alongside **`0/483` (`0.00%`, 95% CI `[0.00%, 0.79%]`)** false positives in `NC-1`. However, our audit exposes two residual blind spots that boolean `is_retracted` checks alone fail to eliminate: **(1)** `7/1,500` (`0.47%`) retracted DOIs—6 of 7 from Elsevier (`10.1016/...`)—were absent from OpenAlex altogether; and **(2)** the 1,493 flagged papers already carry `33,446` OpenAlex citations (`median = 8`, `max = 1,524`), while OpenAlex-linked arXiv preprints of retracted journal articles (`2012.13627v1`, 294 citations; `2502.01469v2`, 7 citations) showed `2/2` (`100.0%`, Wilson 95% CI `[34.24%, 100.00%]`) lacking withdrawal or retraction notices in their arXiv metadata.

---

## 1. Introduction

Automated research agents, meta-analyses, and scientometric pipelines increasingly rely on OpenAlex as a zero-cost replacement for proprietary citation databases (`Culbert2025reference`, `Thelwall2025is`). Yet inadvertent citation of retracted literature remains widespread: survey evidence indicates 89% of authors citing retracted papers were unaware of their retraction status (`Marcus2022how`), post-retraction citations remain overwhelmingly positive (`BarIlan2017post`), and retraction notices frequently lag or fail to propagate across scholarly registries (`Schneider2023assessing`, `Salami2026redacted`, `CandalPedreira2020does`, `Sharma2023a`, `Shepperd2023an`).

In September 2023, Crossref acquired and opened the Retraction Watch database (`Hendricks2023crossref`). Shortly thereafter, `Hauschke2024non` documented a severe regression between 22 December 2023 and 19 March 2024 in which OpenAlex misclassified retracted papers due to single-boolean consolidation of Crossref metadata. More recently, `Singh2026asking` replayed 39 Retraction Watch snapshots on pre-2024 retractions and found 51.5% four-registry agreement alongside 49.3% notice-vs.-paper conflation in OpenAlex. Crucially, these prior audits either pre-dated OpenAlex's 2024 fix or examined pre-2024 retractions. Because autonomous research harnesses now query `is_retracted` programmatically to screen references, we asked whether **contemporary 2024–2026 retractions** still exhibit >5% sync failure, recency lag, publisher-level blind spots, or unflagged arXiv preprint shadows.

---

## 2. Pre-Registered Methodology

Following `Nosek2018the`, we locked [`pre_registration.md`](./pre_registration.md) and [`program.md`](./program.md) in Git (`bd22f3d`) prior to data collection and separated data harvesting (`experiments/harvest_data.py`) from the deterministic statistical evaluator (`experiments/evaluate.py`).

### 2.1 Data Sources & Sampling (`seed = 42`)
- **Primary Retracted Cohort:** We downloaded the official Crossref Retraction Watch snapshot (`retraction_watch.csv`, `68,399,397` bytes, SHA-256 `8fdc4d3474239203222e75f2155b0367f40e0c963997d53aa56f650c1d1ea08b`, `74,131` rows) on `2026-11-26`. Filtering strictly to `RetractionNature == "Retraction"`, valid `OriginalPaperDOI`, and `RetractionDate` in `[2024-01-01, 2026-11-26]` yielded **`15,248`** unique retracted paper DOIs (`6,489` in 2024; `6,017` in 2025; `2,742` in 2026). After passing a 50-DOI Midterm pilot (`50/50` = `100.0%` OpenAlex resolution), we drew a deterministic stratified sample of `500` DOIs per retraction year (`N = 1,500`).
- **Negative Control `NC-1`:** We sampled `N = 500` Crossref `journal-article` DOIs (`2024-01-01` to `2026-11-26`) verified absent from all `74,131` Retraction Watch `OriginalPaperDOI` and `RetractionDOI` entries and free of Crossref retraction `update-to` notices.
- **Shadow Preprint Sub-Audit:** We inspected OpenAlex `ids.arxiv` / `locations` across all `1,493` indexed retractions and also queried `export.arxiv.org` on a `60`-paper technical/quantitative subsample using strict title similarity ($\ge 0.88$) and first-author surname matching.

### 2.2 Statistical Plan & Multiple-Testing Control
We computed 95% Wilson score confidence intervals for all binomial rates, executed six pre-registered tests (`H1a_vs_control` Fisher exact, `H1a_gt_5pct` one-sided binomial vs. 5%, `H1b_mann_whitney`, `H1b_spearman`, `H1c_publisher_chi2` for publishers with `n >= 30`, and `H1d_citation_mw`), verified `H1b`/`H1c` against `1,000`-iteration permutation nulls (`NC-2`), and applied Benjamini–Hochberg FDR correction (`Benjamini1995controlling`, `q < 0.05`) across all `m = 6` tests.

---

## 3. Empirical Results

### 3.1 Falsification of Sync-Lag & Publisher-Gap Hypotheses ($H_{1a}$–$H_{1c}$) & $H_{1d}$ Disposition
Across all `1,500` sampled 2024–2026 retractions, **`1,493` (`99.53%`) resolved in OpenAlex**, and **`0 / 1,493` (`0.00%`, Wilson 95% CI `[0.00%, 0.26%]`) had `is_retracted == False`** (Table 1; Figure 1). Year-stratified concordance was identically `100.0%`: `0/499` missed in 2024 (CI `<= 0.76%`), `0/497` missed in 2025 (CI `<= 0.77%`), and `0/497` missed in 2026 (CI `<= 0.77%`; overall `days_since_retraction` `min = 21`, `Q1 = 275`, `median = 588`, `Q3 = 799`, `max = 1,057` days). Negative control `NC-1` resolved `483/500` (`96.60%`) DOIs in OpenAlex with **`0/483` (`0.00%`, CI `[0.00%, 0.79%]`)** false-positive `is_retracted == True` flags. Consequently, evaluable tests `H1a_vs_control` and `H1a_gt_5pct` yielded `p = 1.00`, `q = 1.00`, decisively falsifying $H_{1a}$–$H_{1c}$ under our `completed_no_winner` protocol; the four comparative rank/dispersion tests (`H1b_mann_whitney`, `H1b_spearman` + logistic regression, `H1c_publisher_chi2`, `H1d_citation_mw`, plus `NC-2` permutations) are **mathematically undefined / non-estimable** because the missed-retraction group was empty (`n_missed = 0`) and are conservatively encoded as `p = 1.00` in the evaluator ledger.

| Cohort / Stratum | Sampled | OpenAlex Indexed | Indexed Rate | Missed / FP (`k`) | Rate (`k/n`) | Wilson 95% CI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Retracted — 2024** | 500 | 499 | 99.80% | 0 missed | 0.00% | [0.00%, 0.76%] |
| **Retracted — 2025** | 500 | 497 | 99.40% | 0 missed | 0.00% | [0.00%, 0.77%] |
| **Retracted — 2026** | 500 | 497 | 99.40% | 0 missed | 0.00% | [0.00%, 0.77%] |
| **All Retracted (2024–2026)** | **1,500** | **1,493** | **99.53%** | **0 missed** | **0.00%** | **[0.00%, 0.26%]** |
| **NC-1 Non-Retracted Control** | 500 | 483 | 96.60% | 0 false pos. | 0.00% | [0.00%, 0.79%] |

![OpenAlex retraction concordance and DOI resolution coverage across 2024-2026 vs. NC-1](./evidence/figures/fig1_concordance_by_year.png)

Across all **13 major publishers** with $n \ge 30$ OpenAlex-indexed retractions (using raw Retraction Watch publisher strings without merging imprints such as `Springer` vs. `Springer - Nature Publishing Group`, totaling **`1,277`** works), zero omissions occurred (`0/312` for Springer Nature, CI `<= 1.22%`; `0/198` for Elsevier, CI `<= 1.90%`; `0/134` for IOS Press, CI `<= 2.79%`; `0/124` for Wiley, CI `<= 3.00%`; `0/78` for Hindawi, CI `<= 4.69%`; up to `0/32` for Spandidos, CI `<= 10.72%`; Figure 2). Similarly, across broad disciplinary buckets (`Biomedicine & Life Sciences`, `n = 817`; `Physical, Earth & Comp. Sciences`, `n = 357`; `Social Sciences, Business & Humanities`, `n = 319`), miss rates were identically `0.00%`.

![Retraction sync precision and Wilson 95% CI upper bounds across 13 major publishers](./evidence/figures/fig2_publisher_heterogeneity.png)

### 3.2 Residual Exposure ($H_{1d}$): Unindexed DOIs, Cumulative Citations & Shadow Preprints
For pre-registered hypothesis $H_{1d}$: part (i) (missed-vs.-flagged citation comparison) was non-evaluable (`n_missed = 0`), and part (ii)'s 60-paper strict title+author arXiv Atom subsample yielded `0/60` matched preprints (`0/0` unflagged rate undefined, rather than `[0.0, 0.0]`). However, full-cohort inspection surfaced three concrete downstream risk channels:
1. **Unindexed DOI Blind Spot (`7/1,500 = 0.47%`):** Seven sampled retractions failed to resolve in OpenAlex altogether (`qualitative_audit.json`). Strikingly, **6 of the 7 (`85.7%`) are Elsevier DOIs (`10.1016/...`)**, including three legacy parenthesized PII-style DOIs (`10.1016/s1053-0770(96)80094-2`, `10.1016/s0006-8993(01)02406-4`, `10.1016/s0090-4295(01)01085-8`), alongside one IOS Press DOI (`10.3233/jifs-212920`). Automated screeners relying solely on OpenAlex returns will silently return "not found" rather than "retracted" for these records.
2. **Large Pre-Existing Citation Footprints (`33,446` Total Citations):** The `1,493` flagged retracted papers collectively hold `33,446` OpenAlex citations (`mean = 22.40`, `median = 8.0`, `IQR = [3.0, 25.0]`, `max = 1,524`; Figure 3), dominated by Biomedicine & Life Sciences (`21,453` citations, `median = 12`).
3. **Unflagged arXiv Shadow Preprints:** Full-cohort OpenAlex `ids.arxiv` linkage surfaced **two retracted journal articles with linked arXiv preprints** (`10.1103/physrevlett.126.117003` $\to$ `2012.13627v1`, `294` citations; `10.1103/qyby-5yvg` $\to$ `2502.01469v2`, `7` citations). Direct inspection via `export.arxiv.org` confirmed **2/2 (`100.0%`, Wilson 95% CI `[34.24%, 100.00%]`) lacked any `"retract"` or `"withdraw"` notice** in their arXiv `comment` or `summary` fields—and `2012.13627v1` carried a different preprint title (*"Superconductivity to 262 kelvin via catalyzed hydrogenation of yttrium"*) than the retracted *PRL* paper.

![Citation tail exposure and disciplinary distribution across 1,493 flagged retracted papers](./evidence/figures/fig3_citation_exposure.png)

---

## 4. Discussion, Limitations & Practical Recommendations

Our findings update `Hauschke2024non` and complement `Singh2026asking`: for **contemporary 2024–2026 journal retractions**, OpenAlex's Crossref/Retraction Watch ingestion has matured to `99.53%` indexing coverage and `100.0%` (`1,493/1,493`) `is_retracted` recall with `0.00%` false positives (`0/483`). Why then do AI research agents still risk citing retracted science? Because **two orthogonal failure channels remain open**:
1. **Unindexed Legacy-Format DOIs:** When an OpenAlex DOI lookup returns empty (`0.47%` overall, concentrated in `10.1016/...` Elsevier records), agents must fall back to Crossref (`update-to`) or the open Retraction Watch CSV rather than treating absence as clearance.
2. **Preprint Shadow Desynchronization:** Even when a journal DOI is properly flagged in OpenAlex (`is_retracted = True`), citing its arXiv identifier (`2012.13627v1`) directly bypasses DOI-keyed checks unless the agent checks linked journal DOIs in OpenAlex `ids` before trusting an arXiv preprint.

**Limitations:** (1) Our `N = 1,500` sample provides tight precision overall (`CI <= 0.26%`), but smaller publishers (`n = 32–42`) retain Wilson upper bounds up to `8.4%–10.7%`; (2) minimum `days_since_retraction` in our random sample was `21` days (`IQR = [275, 799]` days), leaving ultra-recent `< 21`-day sync lag uncensored; (3) OpenAlex matching used DOI-only lookups (`7/1,500` missing DOIs were not re-queried by title/author to separate absent works from unlinked DOI records); (4) `NC-1` sampled articles *published* in 2024–2026 (`96.60%` indexed) whereas retracted papers were stratified by *retraction* year (often published earlier); (5) we audited `OriginalPaperDOI` recall rather than `RetractionDOI` notice-vs.-paper conflation (`Singh2026asking`); and (6) `oa_cited_by_count` reflects cumulative rather than timestamped post-retraction citations.

---

## 5. Provenance & Reproducibility Statement

All pre-registration criteria, raw manifest hashes (`SHA-256`), statistical code (`experiments/evaluate.py`), reproducibility tests (`uv run pytest studies/2026-11-26_retraction-sync-audit/tests`), and claim-to-evidence ledgers (`audit_study_ledger` passed with `16` sources, `16` evidence records, `4` claims, `0` orphans) are archived in this study directory.
