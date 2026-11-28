# Protocol Amendment 001 (`trace/protocol_amendment_001.md`)

- **Study ID:** `2026-11-28_ai-agent-supply-chain-cve`
- **Trigger:** `pilot_001` (`N = 20` vs `20`) triggered the pre-registered Midterm **`REVISE`** rule due to cohort covariate imbalance (`|log10 stars diff| = 0.506`, `|age diff| = 898d`), `75.0%` manifest parse coverage, OSV alias double-counting, and over-inclusive survival pair enumeration.
- **Status:** Locked prior to `pilot_002` and full `N = 120 + 120` sweeps.

## Four Targeted Protocol & Instrumentation Fixes

1. **(A) Contemporary Star-Stratified Matching:**
   - Restrict discovery queries for BOTH `AI_AGENT` and `SCI_PYTHON` to `created:>=2021-01-01` alongside `language:Python archived:false fork:false pushed:>=2025-01-01`.
   - Enrich candidates **proportionally across all three star strata** (`50..500`, `501..5000`, `>5000`) and pair 1-to-1 minimizing `same_bin_penalty + |log10(stars_a) - log10(stars_b)| + 0.35 * |year_a - year_b|`.
2. **(B) Canonical CVE Alias Deduplication:**
   - Persist `aliases` from `/v1/vulns/<id>` (`data/raw/osv/vulns_v2/`) and collapse every advisory ID to its canonical identifier: smallest `CVE-*` across `[id] + aliases`, else smallest `GHSA-*`, else `id`. All direct, transitive, lockfile, and survival counts operate strictly on deduplicated canonical vulnerabilities.
3. **(C) Expanded Manifest Parsing & `is_application` Covariate:**
   - Support `setup.cfg` (`[options] install_requires`) and 1-level monorepo subdirectories (`python/`, `backend/`, `src/`) when root lacks a parseable manifest.
   - Add two locked secondary covariates/endpoints:
     - `is_application` (`False` when `[build-system]` exists in `pyproject.toml` or manifest is `setup.cfg`, `True` otherwise) adjusted in `HC3` OLS and Logit models and reported in `by_stratum.csv`.
     - `manifest_staleness_days` (days from most recent manifest/lockfile commit to `SNAPSHOT_UTC`).
4. **(D) Ground-Truth Longitudinal Remediation (`H1d`):**
   - For each repo with commit history spanning `>= 90` days before `HEAD`, fetch its oldest archived manifest/lockfile snapshot (`t_old`, cached once per repo).
   - Resolve `t_old` dependency versions (using lockfile pins directly when present, or PyPI release upload timestamps `<= t_old` for declarative manifests) and query canonical `OSV.dev` vulnerabilities present at `t_old` (`old_cves`, filtered to `published <= head_date`).
   - For each canonical CVE verified present in `t_old`: if absent at `HEAD` -> `event = 1` (remediated, duration from `max(published, t_old)` to first subsequent manifest/lockfile commit); if still present at `HEAD` -> `event = 0` (right-censored to `SNAPSHOT_UTC`). Compare against `-180`-day placebo shift (`NC-2b`) and also test `unpatched_cve_age_days` across vulnerable repos.

---

## Amendment 001b (Executed Post-`pilot_002` Prior to `pilot_003` & Full `N = 100 + 100` Sweep)

- **Trigger:** `pilot_002` achieved exact age balance (`median_age_days_diff = 2.0 days`) and `99.26%` PyPI resolution, yet failed `median_log10_stars_diff` (`+0.5651 > 0.35`) because `SCI_PYTHON` `created:>=2021-01-01` yielded `0` repositories in `5001_plus`, and hit `70.73%` parse coverage without `setup.py` AST parsing. Also `Logit` emitted `ConvergenceWarning` under complete `latest-allowed` separation (`50%` AI vs `0%` Sci).
- **Targeted Calibrations:**
  1. **Contemporary Star Strata & Hard Caliper Matching:** Switch strata to `50..250`, `251..1000`, and `>1000` stars (`created:>=2021-01-01`), expand `SCI_PYTHON` keywords (`manim`, `marimo`, `geospatial`, `rdkit`, `networkx`, `matplotlib`, etc.), and enforce **hard caliper 1-to-1 matching** requiring BOTH `|log10(stars_a) - log10(stars_b)| <= 0.25` and `|age_days_a - age_days_b| <= 365` (scaling full target to `N = 100` matched pairs = `200` contemporary caliper-matched repos).
  2. **`setup.py` AST & Sub-Manifest Fallbacks:** Parse static literal `install_requires` lists/tuples in `setup.py` via `ast.parse` (`has_build_system = True`) and fallback to `requirements/base.txt` / `requirements/prod.txt`; track `parse_success_among_eligible`.
  3. **Active (`Installed`) Vulnerability Endpoints & Separation-Safe `HC3` LPM:** Add `H1b_active_cve`, `H1b_has_any_active_cve`, and `H1b_ols_active_adj` (`active_cve_count` = lockfile CVEs when lockfile exists, else latest-allowed), and replace `Logit` with `HC3` Linear Probability Models (`H1b_lpm_any_cve_adj`, `H1b_lpm_any_active_adj`) in locked `evaluate.py`.

