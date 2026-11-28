# Study 3 Midterm Pilot 001 Verdict (`pilot_001`)

- **Verdict:** **`REVISE`** (Triggers pre-registered Protocol Amendment 001 before full `N = 120 + 120` scaling)
- **Pilot Cohort:** `N = 20` `AI_AGENT` vs. `N = 20` `SCI_PYTHON` (`40` repositories total; `data/processed/repos_pilot.jsonl`, SHA-256 `056695ff4e0e7cb2a9db420e83f5d272121310d2e0c0f6e5cae3293f9ce59576`)

## Quantitative Gate Audit (`pilot_001_results_summary.json`)

| Gate / Criterion | Observed in `pilot_001` | Pre-Registered Target | Status |
| :--- | :--- | :--- | :---: |
| **Manifest Parse Rate** | `75.0%` (`69/92`: `29/45` AI, `40/47` Sci) | `>= 85.0%` | **FAIL** |
| **PyPI Direct Resolution** | `100.0%` (`559/559`) | `>= 95.0%` | PASS |
| **Vulnerable Repos (`>= 1` OSV CVE)** | `13 / 40` (`11/20 = 55.0%` AI vs. `2/20 = 10.0%` Sci) | `>= 5` | PASS |
| **Star Balance (`median log10(stars) diff`)** | `+0.5062` (`AI median 357.5` vs. `Sci median 111.5`) | `<= 0.35` | **FAIL** |
| **Age Balance (`median age_days diff`)** | `-898.0 days` (`AI median 870.5d` vs. `Sci median 1,768.5d`) | `<= 365 days` | **FAIL** |
| **BH-FDR Significant Tests (`m = 15`)** | `9 / 15` (`q < 0.05`) | Exploratory pilot check | SIGNAL |

## Key Empirical Signal & 4 Methodological Fixes Needed

Even on `N = 40`, `pilot_001` revealed an intriguing reversal of naive $H_{1a}$ alongside 4 concrete pipeline defects:
1. **Star-Bin Truncation & Age Confounding:** Enriching sequentially from the first bin filled the `AI_AGENT` pilot pool exclusively from `50..500` stars and paired recent 2023–2025 AI repos against older 2016–2020 scientific libraries (`-898` days median age gap). We must filter both cohorts to `created:>=2021-01-01` and stratify equally across all three star bins (`50..500`, `501..5000`, `>5000`).
2. **OSV Alias Double-Counting:** Counting raw OSV advisory strings (`GHSA-*` + `PYSEC-*` pointing to the same `CVE-*`) inflated `lockfile_total_cve` (`mean = 159.2`) and `direct_cve_count`. Must deduplicate via `aliases` to canonical `CVE-*` (falling back to `GHSA-*`).
3. **Manifest Discovery & Application vs. Library Confounding:** `29/45` AI parse rate stemmed from skipping `setup.cfg` and 1-level monorepo manifests (`python/`, `backend/`, `src/`). Moreover, `AI_AGENT` repos include many deployable applications (`requirements.txt` / lockfiles) whereas `SCI_PYTHON` contains more installable libraries (`[build-system]` in `pyproject.toml`) that intentionally leave upper bounds open. We must record `is_application` as a pre-registered regression covariate and stratifier.
4. **Survival (`H1d`) Denominator Inflation:** Scanning all historical package advisories regardless of whether a repo ever pinned a vulnerable release inflated `survival_events` (`3,408` AI / `1,521` Sci pairs). We must replace imputed history with longitudinal `t_old` (>= 90 days pre-HEAD) vs. `HEAD` manifest/lockfile comparison plus direct `unpatched_cve_age_days` and `manifest_staleness_days`.
