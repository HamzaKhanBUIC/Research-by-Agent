# Study 3 Midterm Pilot 003 Verdict (`pilot_003`)

- **Verdict:** **`GO`** (All Midterm gates green under Amendment 001b; authorized full `N = 100` vs `100` sweep)
- **Pilot Cohort:** `N = 20` `AI_AGENT` vs. `N = 20` `SCI_PYTHON` (`40` caliper-matched repos; `data/processed/repos_pilot_v3.jsonl`, SHA-256 `dff6032d48e4f89fb7e0fbdd8079c99380c6d2c705d8f0638d1a31074b3a42a3`)

## Quantitative Gate Verification (`pilot_003_results_summary.json`)

| Gate / Criterion | Observed in `pilot_003` | Target | Status |
| :--- | :--- | :--- | :---: |
| **Matched Sample Size** | `20` `AI_AGENT` vs. `20` `SCI_PYTHON` | `20 vs. 20` | **PASS** |
| **Eligible Manifest Parse Rate** | **`96.67%`** (`87/90`: `33/34` AI, `54/56` Sci) | `>= 85.0%` | **PASS** |
| **PyPI Direct Resolution** | **`99.84%`** (`628/629`) | `>= 95.0%` | **PASS** |
| **Vulnerable Repos (`>= 1` CVE)** | **`12 / 40`** (`55.0%` AI vs. `5.0%` Sci latest; `65%` vs `30%` active) | `>= 5` | **PASS** |
| **Star Balance (`median log10 diff`)** | **`+0.0282`** (`AI 490.5` vs `Sci 413.5` stars) | `<= 0.25` | **PASS** |
| **Age Balance (`median days diff`)** | **`-196.0 d`** (`AI 842.0d` vs `Sci 1038.0d`) | `<= 365 d` | **PASS** |
| **Lockfile Prevalence (`H1c`)** | **`15 / 40`** (`37.5%`, `q = 0.0152`) | Observed | **PASS** |
| **Convergence / API Warnings** | `0` warnings; `4,516` GH core remaining | `0` | **PASS** |
| **BH-FDR Significant (`m = 21`)** | `8 / 21` (`q < 0.05`); `NC-2a` perm `p = 0.0160` | Exploratory | **SIGNAL** |
