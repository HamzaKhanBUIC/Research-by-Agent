# Study 3 Midterm Pilot 002 Verdict (`pilot_002`)

- **Verdict:** **`REVISE`** (Triggers targeted Amendment 001b before full sweep; age balance fixed to `2.0 days`, PyPI resolution `99.26%`, CVE signal `10/40` repos, `10/17` BH-FDR sig, but star balance failed because `SCI_PYTHON` had `0` `5001_plus` hits `created:>=2021-01-01`)
- **Pilot Cohort:** `N = 20` `AI_AGENT` vs. `N = 20` `SCI_PYTHON` (`40` repos; `data/processed/repos_pilot_v2.jsonl`, SHA-256 `09c513fb986bde6693730055b0bb9adf2e1734fa318f97696b562d4eeb668cb0`)

## Gate Checks (`pilot_002_results_summary.json`)

| Gate / Criterion | `pilot_001` | `pilot_002` | Target | Status |
| :--- | :---: | :---: | :---: | :---: |
| **Manifest Parse Rate** | `75.00%` | `70.73%` (`58/82`) | `>= 85%` | **FAIL** |
| **PyPI Resolution Rate** | `100.00%` | `99.26%` (`674/679`) | `>= 95%` | PASS |
| **Vulnerable Repos (Latest)** | `13/40` | `10/40` (`50%` AI vs `0%` Sci) | `>= 5` | PASS |
| **Lockfile Repos (`H1c`)** | `11/40` | `18/40` (`45%`, `q = 0.0123`) | `>= 10` | PASS |
| **`median_age_days_diff`** | `-898.0 d` | **`+2.0 d`** | `<= 365 d` | **PASS** |
| **`median_log10_stars_diff`** | `+0.5062` | **`+0.5651`** (`SCI 5001_plus = 0`) | `<= 0.35` | **FAIL** |
| **BH-FDR Significant (`q < 0.05`)** | `9/15` | `10/17` | Exploratory | SIGNAL |

## Root Cause & Amendment 001b Remedy
1. `SCI_PYTHON` `5001_plus` with `created:>=2021-01-01` yielded `0` repositories (`7` in `50_500`, `13` in `501_5000`), forcing all `6` `5001_plus` AI repos (`6.5k–85.9k` stars) to match smaller `501_5000` Sci repos. Amendment 001b shifts strata to `("50_250", "251_1000", "1001_plus")`, broadens contemporary scientific terms (`manim`, `marimo`, `geospatial`, `rdkit`, `networkx`, `matplotlib`), and enforces **hard caliper matching** (`|log10_stars_diff| <= 0.25` and `|age_days_diff| <= 365`).
2. Adding AST `setup.py` `install_requires` extraction and `requirements/base.txt`, `requirements/prod.txt` fallbacks raises parse coverage on eligible manifest repos, while tracking `parse_success_among_eligible`.
3. Adding `active_cve_count` endpoints and `HC3` Linear Probability Models eliminates `Logit` complete-separation convergence warnings.
