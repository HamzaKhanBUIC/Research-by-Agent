# Study Pre-Registration (`pre_registration.md`)

- **Study Title:** Transitive Vulnerability Exposure, Pinning Decay, and OSV Remediation Lag in AI/Agent vs. Scientific Python Repositories
- **Study Slug:** `ai-agent-supply-chain-cve`
- **Domain:** Software Engineering & Cybersecurity
- **Pre-Registered At (UTC):** `2026-11-28T20:15:00Z`
- **Status:** `LOCKED_BEFORE_EXECUTION` (committed to Git prior to pilot and full runs)

---

## 1. Bit-Flip-Spark & Hypotheses

- **Conventional Assumption:** Popular AI-agent and LLM orchestration Python repositories on GitHub maintain dependency hygiene comparable to established scientific Python packages of similar star counts and adoption.
- **Bit-Flip-Spark:** Rapid LLM API/SDK churn (`langchain`, `openai`, `mcp`, `llama-index`, `autogen`, `crewai`, `pydantic-ai`, `transformers`) encourages unpinned or open upper-bound constraints (`>=`) and deep 2-hop dependency graphs, amplifying transitive `OSV.dev` CVE exposure even when direct dependencies appear clean. Conversely, repositories carrying static lockfiles (`uv.lock`, `poetry.lock`, `pdm.lock`, `Pipfile.lock`) may harbor *stale pinned* vulnerable transitive versions hidden from naive latest-version manifest scans.
- **Hypotheses ($H_1$):**
  - **$H_{1a}$ (Pinning Decay):** `AI_AGENT` repositories exhibit significantly lower `exact_pin_rate` and `upper_bound_rate` (higher `unbounded_rate`) on direct dependencies than matched `SCI_PYTHON` repositories (`q < 0.05`).
  - **$H_{1b}$ (Transitive CVE Exposure):** `AI_AGENT` repositories accumulate significantly higher transitive `OSV.dev` CVE counts (`transitive_cve_count`, `has_any_cve`, `has_high_crit_cve`) under latest-allowed version resolution, persisting after controlling for `log10(stars)`, `repo_age_days`, and 2-hop `total_dag_nodes` (`q < 0.05`).
  - **$H_{1c}$ (Lockfile Stale-Pin vs. Floating-Range Dissociation):** Within lockfile-backed repositories, OSV CVE counts resolved under actual `lockfile-pinned` versions differ significantly from naive `latest-allowed` manifest resolution (paired Wilcoxon signed-rank `q < 0.05`).
  - **$H_{1d}$ (Remediation Survival Lag):** Time from post-creation OSV advisory publication to observed remediation (`days_to_patch`, right-censored at snapshot UTC for still-vulnerable dependencies) differs significantly between `AI_AGENT` and `SCI_PYTHON` (Kaplan–Meier + log-rank `q < 0.05`), and separates sharply from the `-180`-day placebo advisory baseline (`NC-2b`).
- **Null Hypothesis ($H_0$):** `AI_AGENT` and matched `SCI_PYTHON` repositories show no statistically significant differences in pinning strictness, covariate-adjusted transitive CVE exposure, lockfile-vs-latest vulnerability delta, or remediation survival curves after Benjamini–Hochberg FDR correction (`q < 0.05`).

---

## 2. Primary Endpoints & Statistical Plan

- **Cohort Definition & Matching:**
  - **`AI_AGENT` Cohort:** Public, non-fork, non-archived GitHub Python repositories (`stars >= 50`, `pushed >= 2025-01-01`, parseable `pyproject.toml` or `requirements.txt` with `>= 1` direct PyPI dependency) matching AI/agent/LLM queries and verified against AI/agent dependency/topic/description signals (`N = 20` pilot; `N = 120` target full sweep).
  - **`SCI_PYTHON` Control (`NC-1`):** Public, non-fork, non-archived scientific/numerical Python repositories (`stars >= 50`, `pushed >= 2025-01-01`, parseable manifest) explicitly excluding AI/agent keywords and LLM/agent SDK dependencies, paired 1-to-1 to `AI_AGENT` within the same star stratum and minimizing `|log10(stars_a) - log10(stars_b)| + 0.25 * |year_a - year_b|`.
- **Exact Metrics:**
  - Manifest pinning: `exact_pin_rate` (`==`), `upper_bound_rate` (`<`, `<=`, `~=`), `unbounded_rate` (bare name or `>=`/`>`/`!=` with no upper cap), `has_lockfile`.
  - Topology (NetworkX): `direct_dep_count`, 2-hop `total_dag_nodes`, `total_dag_edges`, `max_dep_depth`.
  - Vulnerability exposure (`OSV.dev` PyPI): `direct_cve_count`, `transitive_cve_count`, `total_cve_count`, `has_any_cve`, `has_high_crit_cve`, `transitive_vuln_share` under **latest-allowed** resolution AND (when `has_lockfile`) **lockfile-pinned** resolution.
  - Remediation survival (`(repo, advisory)` pairs where `advisory.published_at >= repo.created_at` and advisory package appears in the repo's 2-hop DAG): right-censored (`event = 0`, `days = (snapshot_utc - published_at).days`) if current resolved version remains affected; remediated (`event = 1`, `days = (first_manifest_or_lock_commit_after_pub - published_at).days`) if current resolved version is safe and a manifest/lockfile commit followed `published_at`.
- **Statistical Tests & Multiple-Testing Control:**
  - Wilson 95% score CIs for proportions; Mann–Whitney U + Cliff's $\delta$ for continuous/count endpoints; Fisher exact tests for binary exposure rates; OLS (`HC3` SE) + logistic / negative-binomial regressions adjusting for `cohort`, `log10(stars)`, `repo_age_days`, and `total_dag_nodes`; paired Wilcoxon signed-rank (`H1c`); Kaplan–Meier survival + log-rank test (`H1d`).
  - Simultaneous **Benjamini–Hochberg FDR (`q < 0.05`)** across all $m$ pre-registered hypothesis tests exported by locked `experiments/evaluate.py`.

---

## 3. Mandatory Negative Controls

- **`NC-1` (Matched Non-AI Control Cohort):** Star-stratum- and creation-year-matched `SCI_PYTHON` repositories processed through the identical PyPI/NetworkX/OSV pipeline.
- **`NC-2a` (Permutation Null):** `1,000`-iteration random cohort-label permutation checking empirical two-sided permutation $p$-values for key Mann–Whitney differences (`unbounded_rate`, `transitive_cve_count`).
- **`NC-2b` (Placebo Advisory Date Control):** Shifting all advisory publication timestamps by `-180` days to confirm observed remediation survival reflects post-advisory patching rather than background commit cadence.

---

## 4. Compute Budget & Midterm Go/No-Go Exam

- **Hardware & API Budget:** Tier A CPU (Ryzen 5 5600, Python 3.12, DuckDB, NetworkX, Statsmodels, local `data/raw/` caching); GitHub CLI (`gh`) within 5,000 core / 30 search-per-min rate limits; `OSV.dev` `/v1/querybatch` + PyPI JSON APIs.
- **Midterm Exam (`N = 20` `AI_AGENT` vs. `N = 20` `SCI_PYTHON` Pilot):**
  1. `>= 85%` (`>= 34/40`) manifest extraction & parse success across discovered candidate pools.
  2. `>= 95%` PyPI metadata / OSV resolution rate on extracted normalized dependencies.
  3. `>= 5` total repositories exhibiting `>= 1` OSV vulnerability across cohorts (statistical variance check).
  4. Covariate balance (`|median log10(stars) diff| <= 0.35`, `|median age diff| <= 365` days) and lockfile prevalence (`has_lockfile`) audited before scaling to `N = 120` vs. `N = 120`.
