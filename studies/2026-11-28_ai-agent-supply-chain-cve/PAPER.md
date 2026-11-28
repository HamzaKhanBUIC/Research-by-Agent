# The Pinning Paradox: Strict Direct Constraints Coexist with Amplified Transitive CVE Burden and Lockfile Staleness in AI/Agent Python Repositories

**Study ID:** `2026-11-28_ai-agent-supply-chain-cve`  
**Outcome Classification:** `partially_confirmed` ($H_{1a}$ pinning-decay prediction is **decisively reversed**—AI/agent repositories pin `6.5x` *more* strictly than matched scientific Python repositories—yet $H_{1b}$, $H_{1c}$, and $H_{1d}$ are **confirmed** across `19/21` BH-FDR `q < 0.05` tests: deeper 2-hop DAGs, stale lockfiles trapping `109.4` CVEs/repo, and `4.5x` manifest staleness sustain a `9x` higher latest-allowed CVE prevalence and `4.7x` active CVE burden even after covariate adjustment)  
**Primary Artifacts:** [`pre_registration.md`](./pre_registration.md) · [`trace/protocol_amendment_001.md`](./trace/protocol_amendment_001.md) · [`paper/main.tex`](./paper/main.tex) · [`paper/references.bib`](./paper/references.bib) · [`experiments/evaluate.py`](./experiments/evaluate.py) · [`evidence/tables/results_summary.json`](./evidence/tables/results_summary.json)

---

## Abstract

Open-source Python repositories powering autonomous AI agents depend heavily on fast-moving LLM orchestration SDKs, yet how their dependency hygiene and vulnerability exposure compare to established scientific Python projects remained unquantified under matched controls. We executed a pre-registered, caliper-matched empirical audit of `N = 142` contemporary (`2021–2026`) GitHub Python repositories (`71` `AI_AGENT` paired 1-to-1 with `71` `SCI_PYTHON`, `median_log10_stars_diff = +0.0757`, `median_age_days_diff = -70.0` days; `99.95%` PyPI resolution across `2,065/2,066` direct dependencies) evaluated against canonical alias-deduplicated `OSV.dev` advisories, 2-hop `NetworkX` DAGs, lockfiles (`uv.lock`/`poetry.lock`), and historical (`>= 90`-day pre-HEAD) snapshots. Controlling Benjamini–Hochberg FDR across all `m = 21` hypothesis tests (`19` significant at `q < 0.05`), we uncover a sharp **Pinning Paradox**: contrary to pre-registered $H_{1a}$, `AI_AGENT` repositories use **`6.5x` higher exact pinning (`27.18%` vs. `4.16%`, Cliff's $\delta = +0.284$, `q = 0.000293`)** and lower unbounded constraints (`51.31%` vs. `83.09%`, `q = 1.76e-5`, `1,000`-permutation `NC-2a` `p = 0.000999`). Nevertheless ($H_{1b}$), `2.73x` larger 2-hop DAGs (`91.83` vs. `33.63` nodes, `q = 5.61e-10`) drive **`50.70%` (`36/71`) latest-allowed CVE prevalence (`43.66%` HIGH/CRITICAL) vs. `5.63%` (`4/71`) in `SCI_PYTHON`** (`OR = 17.23`, `q = 6.95e-9`) and **`67.61%` (`48/71`) vs. `26.76%` (`19/71`) active CVE prevalence** (`OR = 5.71`, `q = 3.88e-6`). Crucially, excess risk persists in `HC3` regressions controlling for stars, age, DAG size, and library-vs.-application status (`+27.65 pp` latest `q = 0.00017`, `+24.02 pp` active `q = 0.0110`) and holds within libraries alone (`38.89%` vs. `3.57%`). Across `49` lockfile-backed repositories ($H_{1c}$), static lockfiles trap **`67.24` mean canonical CVEs vs. `4.14` under latest-allowed scans** (`+63.10` hidden CVEs/repo, `q = 2.03e-7`; `109.42` vs. `6.67` in `AI_AGENT`), while `AI_AGENT` manifests sit stale `4.5x` longer (`310.0d` vs. `69.0d`, `q = 0.00534`) with lower longitudinal `t_old -> HEAD` remediation (`66.28%` vs. `83.85%`, log-rank $\chi^2 = 454.76$, `q = 1.40e-99`, separated from `-180d` placebo `NC-2b` `q = 1.47e-14`; $H_{1d}$).

---

## 1. Introduction

Python package ecosystems power modern machine learning and scientific computing through dense, deeply nested dependency graphs (`Alfadel2023empirical`, `Ruohonen2021a`). Prior empirical studies of `PyPI` and `npm` documented how permissive version ranges permit vulnerable releases to propagate silently across transitive dependency trees (`Decan2018on`, `Zerouali2022on`, `Liu2022demystifying`, `Mahon2025pypitfall`), while release-resolution conflicts (`Wang2020watchman`), malicious package lifecycles (`Guo2023an`, `Zhang2025killing`), maintainer weak links (`Zahan2022what`), runtime-vs-dev mismatches (`Latendresse2022not`), source-metadata gaps (`Gao2024pyradar`), and formal supply-chain security properties (`Okafor2024sok`, `Shafin2026patchrisk`) compound ecosystem risk. Most recently, `Hasan2026model` audited `1,899` open-source MCP servers and identified pervasive security and maintainability deficits in nascent agentic infrastructure.

Yet an essential empirical question remained untested under matched baseline controls: **Do AI/agent Python repositories actually suffer higher vulnerability exposure because of looser version pinning than comparable scientific Python projects—or do stricter pinning practices and lockfiles interact with larger SDK dependency graphs and maintenance staleness in a counter-intuitive way?** Following pre-registration standards (`Nosek2018the`) and survival methodology (`Kaplan1958nonparametric`), we test four causal/distributional hypotheses ($H_{1a}$–$H_{1d}$) alongside matched (`NC-1`), permutation (`NC-2a`), and placebo-timing (`NC-2b`) negative controls under joint Benjamini–Hochberg FDR control (`Benjamini1995controlling`).

---

## 2. Pre-Registered Design, Midterm Calibration & Pipeline

We locked [`pre_registration.md`](./pre_registration.md), [`program.md`](./program.md), and our deterministic evaluator [`experiments/evaluate.py`](./experiments/evaluate.py) (`0c62e95` / Amendment 001b `30820e2`) prior to running full sweeps.

### 2.1 Iterative Pilot Gates (`pilot_001` & `pilot_002` `REVISE` -> `pilot_003` `GO`)
- **`pilot_001` (`N = 20+20`, `REVISE`):** Surfacing `9/15` BH-significant effects, `pilot_001` failed cohort balance (`median_log10_stars_diff = +0.506`, `median_age_days_diff = -898d`), parse rate (`75.0%`), and suffered OSV `GHSA`/`PYSEC` alias double-counting ([`trace/pilot_001_verdict.md`](./trace/pilot_001_verdict.md)).
- **`pilot_002` (`N = 20+20`, `REVISE`):** Restricting queries to `created >= 2021-01-01` and deduplicating OSV aliases fixed age balance (`+2.0d`) and PyPI resolution (`99.26%`), but `0` `SCI_PYTHON` hits in `stars > 5000` still skewed stars (`+0.565`, parse `70.73%`) and caused complete-separation warnings in `Logit` ([`trace/pilot_002_verdict.md`](./trace/pilot_002_verdict.md)).
- **Amendment 001b & `pilot_003` (`GO`):** Adopting contemporary strata (`50..250`, `251..1000`, `>1000`), AST `setup.py` parsing, hard 1-to-1 caliper matching (`|log10 stars diff| <= 0.25` and `|age diff| <= 365d`), active lockfile endpoints, and `HC3` LPM regressions cleared every `GO` gate (`96.67%` eligible parse rate, `99.84%` PyPI resolution, `stars_diff = +0.0282`, `age_diff = -196.0d`, `12/40` vulnerable repos; [`trace/pilot_003_verdict.md`](./trace/pilot_003_verdict.md)).

### 2.2 Full Caliper-Matched Cohort, Canonical OSV Deduplication & Controls
Searching contemporary (`created >= 2021-01-01`, `pushed >= 2025-01-01`, non-fork, non-archived) GitHub Python repositories yielded `376` `AI_AGENT` and `287` `SCI_PYTHON` raw candidates (`data/manifest.json`), of which stratified inspection evaluated `212` `AI_AGENT` and `201` `SCI_PYTHON` repositories (`172` and `181` eligible with manifest files). Across eligible repositories, parser success reached **`95.47%` (`337/353`: `162/172` AI, `175/181` Sci; `81.60%` raw across `413` inspected)**, after excluding `SCI_PYTHON` candidates carrying AI-SDK imports or agentic keywords. Hard caliper 1-to-1 bipartite matching produced the maximum feasible disjoint set of **`N = 71` `AI_AGENT` vs. `N = 71` `SCI_PYTHON` (`142` repositories, SHA-256 `901f8f414787815869c89bc08a7ea9459355d1cf43833bf3657276c00a3bef45`)**, achieving tight covariate balance (`stars median 425` [range `157–23,226`] vs. `357` [range `96–23,788`], `median log10 diff = +0.0757`; `age median 925d` vs. `995d`, `diff = -70.0d`).

We built 2-hop `NetworkX` DAGs via cached PyPI JSON (`2,065/2,066 = 99.95%` direct resolution) excluding `extra ==` optional dependencies, resolved both **latest-allowed** (non-yanked) and **lockfile-pinned** (`uv.lock`/`poetry.lock`/`pdm.lock`/`Pipfile.lock`/`requirements.lock`) versions, queried `OSV.dev /v1/querybatch`, collapsed `GHSA`/`PYSEC`/`CVE` aliases to canonical vulnerability IDs (`CVE-*` priority), fetched `>= 90`-day pre-HEAD (`t_old`) commit snapshots for longitudinal remediation survival (`H1d`), and tested negative controls `NC-2a` (`1,000`-shuffle permutations) and `NC-2b` (`-180d` shifted placebo advisory timestamps) with joint BH-FDR (`m = 21` tests).

---

## 3. Empirical Results

### 3.1 Aggregate Comparison & The Pinning Paradox ($H_{1a}$ Reversed, $H_{1b}$ Confirmed)

Across all `m = 21` tests (`19` significant at BH `q < 0.05`; Table 1; Figure 1), `AI_AGENT` and `SCI_PYTHON` invert the expected relationship between syntactic constraint strictness and downstream vulnerability risk:

| Metric / Endpoint | `AI_AGENT` (`N = 71`) | `SCI_PYTHON` (`N = 71`) | Effect Size | BH `q` |
| :--- | :---: | :---: | :---: | :---: |
| **Stars / Age (Median)** | `425` stars / `925.0d` | `357` stars / `995.0d` | `diff = +0.0757` / `-70d` | — |
| **Application Share (`is_application`)** | `49.30%` (`35/71`) | `21.13%` (`15/71`) | `+28.17 pp` | — |
| **Exact Pin Rate (`==`)** | **`27.18%`** | `4.16%` | Cliff's $\delta = +0.2837$ | **`0.000293`** |
| **Upper Bound Rate (`<`, `<=`, `~=`)** | `21.52%` | `12.75%` | Cliff's $\delta = +0.1440$ | `0.08707` |
| **Unbounded Rate (`>=` / bare)** | **`51.31%`** | `83.09%` | Cliff's $\delta = -0.4047$ | **`1.76e-5`** |
| **Lockfile Adoption (`95% CI`)** | `33.80%` `[23.9, 45.4]` | `35.21%` `[25.1, 46.8]` | `OR = 0.94` | `1.0000` |
| **Direct Deps / 2-Hop DAG Nodes (Mean)** | `20.31` / **`91.83`** | `8.79` / `33.63` | Cliff's $\delta = +0.6322$ | **`5.61e-10`** |
| **Latest CVEs: Direct / Transitive / Total** | `13.97` / `1.03` / **`15.00`** | `1.66` / `0.00` / `1.66` | Cliff's $\delta = +0.4509$ | **`2.15e-8`** |
| **Latest Vulnerable Repos (`>= 1` CVE)** | **`50.70%`** (`36/71`) `[39.3, 62.0]` | `5.63%` (`4/71`) `[2.2, 13.6]` | **`OR = 17.23`** | **`6.95e-9`** |
| **HIGH/CRITICAL Latest Repos** | **`43.66%`** (`31/71`) `[32.7, 55.2]` | `4.23%` (`3/71`) `[1.4, 11.7]` | **`OR = 17.57`** | **`7.44e-8`** |
| **Active Exposure (Incl. Lockfiles) Mean / Rate** | **`49.73`** / **`67.61%`** (`48/71`) | `10.48` / `26.76%` (`19/71`) | **`OR = 5.71`** | **`3.88e-6`** |
| **Manifest Staleness / Unpatched CVE Age (Med.)** | **`310.0d`** / **`166.0d`** | `69.0d` / `40.0d` | Cliff's $\delta = +0.281$ / `+0.420` | **`0.00534`** / **`0.00961`** |
| **Longitudinal Patched Share (`t_old -> HEAD`)** | **`66.28%`** (`5,955/8,985`) | `83.85%` (`3,535/4,216`) | Log-rank $\chi^2 = 454.76$ | **`1.40e-99`** |

![Pinning strictness vs canonical OSV CVE exposure](./evidence/figures/fig1_pinning_vs_exposure.png)

- **$H_{1a}$ Reversed:** Rather than omitting pins, `AI_AGENT` projects declare exact `==` pins `6.5x` more frequently (`27.18%` vs. `4.16%`) and leave far fewer constraints unbounded (`51.31%` vs. `83.09%`, `NC-2a` permutation `p = 0.000999`). Lockfile adoption (`33.80%` vs. `35.21%`) is virtually identical.
- **$H_{1b}$ Strongly Confirmed:** Despite tighter direct pinning, `AI_AGENT` 2-hop dependency graphs average `91.83` nodes vs. `33.63` (`2.73x`, `q = 5.61e-10`), producing **`9.0x` higher latest-allowed CVE prevalence (`50.70%` vs. `5.63%`)**, **`10.3x` higher HIGH/CRITICAL exposure (`43.66%` vs. `4.23%`)**, and significantly more transitive (`1.03` vs. `0.00`, `q = 0.00166`, `NC-2a` perm `p = 0.001998`) and active CVEs (`67.61%` vs. `26.76%`, `49.73` vs. `10.48` mean CVEs).

### 3.2 Covariate-Adjusted Regressions & Stratification by Library vs. Application

A crucial alternative explanation is confounding by project type: deployable applications (`49.30%` AI vs. `21.13%` Sci) naturally pin harder and carry wider stacks than installable libraries (`[build-system]` present). Stratified breakdowns (`by_stratum.csv`; Figure 2) and `HC3` multivariate models prove this structural gap is **NOT merely an app-vs-library artifact**:
- **Controlling Simultaneously for `log10(stars)`, `repo_age`, `log1p(total_dag_nodes)`, and `is_application`:** `AI_AGENT` remains positively and significantly associated across all four `HC3` regressions:
  - `log1p(transitive_cve_count)`: $\beta_{\text{AI}} = +0.1039$, `t = 2.097`, `q = 0.03982`.
  - `log1p(active_cve_count)`: $\beta_{\text{AI}} = +0.9433$, `t = 2.693`, `q = 0.00928`.
  - `has_any_cve` (LPM): $\beta_{\text{AI}} = +27.65\text{ pp}$, `t = 3.898`, `q = 0.000170`.
  - `has_any_active_cve` (LPM): $\beta_{\text{AI}} = +24.02\text{ pp}$, `t = 2.596`, `q = 0.01101`.
- **Within Libraries (`n = 36` AI vs. `n = 56` Sci):** Pure AI/agent Python libraries still pin exact `==` twice as often (`8.40%` vs. `3.74%`) and `upper_bound` `2.4x` more (`34.88%` vs. `14.30%`), yet suffer **`10.9x` higher latest-allowed CVE prevalence (`38.89%` vs. `3.57%`)** over `3.34x` larger DAGs (`91.53` vs. `27.39` nodes). Within applications (`n = 35` AI vs. `n = 15` Sci), prevalence is `62.86%` vs. `13.33%`, and across star bins `AI_AGENT` sits uniformly at `50.0%–51.4%` vs. `0.0%–8.3%` in `SCI_PYTHON`.
- **Top Canonical Advisories (`top_cves.csv`):** Recurring vulnerabilities concentrate in shared web/HTTP/serialization plumbing (`GHSA-6q48-6c7w-9gw2`: `24 AI, 9 Sci`; `CVE-2026-25645`: `23 AI, 4 Sci`; `CVE-2026-45409`: `23 AI, 4 Sci`) alongside AI-stack-specific advisories (`CVE-2026-45134`: `26 AI, 0 Sci`; `CVE-2026-55443`: `25 AI, 0 Sci`).

![DAG footprint and library/app/star-bin stratification](./evidence/figures/fig2_dag_and_stratum_breakdown.png)

### 3.3 The Lockfile Stale-Pin Trap ($H_{1c}$) & Longitudinal Remediation Survival ($H_{1d}$)

- **Lockfile Stale-Pin Trap ($H_{1c}$ Confirmed, Figure 3A):** Across all `49` repositories carrying static lockfiles (`24` AI + `25` Sci), evaluating actual `lockfile-pinned` versions reveals **`67.24` mean canonical CVEs vs. `4.14` under naive `latest-allowed` resolution (`+63.10` hidden CVEs/repo, paired Wilcoxon `q = 2.03e-7`)**. In `AI_AGENT` lockfile repositories (`n = 24`), lockfiles pin an average of **`109.42` CVEs** (`16.4x` their `6.67` naive manifest count), compared to `26.76` vs. `1.72` in `SCI_PYTHON` lockfiles (`n = 25`). Relying on manifest range parsing alone systematically blinds practitioners to frozen transitive debt.
- **Maintenance Staleness & Survival ($H_{1d}$ & `NC-2b` Confirmed, Figures 3B & 4):** `AI_AGENT` manifests have gone **`310.0` median days** without a bump vs. `69.0` days for `SCI_PYTHON` (`q = 0.00534`), leaving unpatched canonical CVEs exposed a median of **`166.0` days vs. `40.0` days** (`q = 0.00961`). Across `8,985` AI vs. `4,216` Sci longitudinal `t_old -> HEAD` vulnerability pairs, `SCI_PYTHON` remediated **`83.85%`** (`3,535/4,216`) vs. **`66.28%`** (`5,955/8,985`) in `AI_AGENT` (log-rank $\chi^2 = 454.76$, `q = 1.40e-99`). Notably, uncensored Kaplan–Meier medians match (`7.0d` vs. `7.0d`) because actively maintained repos merge Dependabot/renovate PRs within days of disclosure, whereas `AI_AGENT` exhibits a `33.7%` unpatched long tail driving survival divergence. Shifting publication timestamps `-180d` (`NC-2b`) yields a distinct placebo hazard trajectory ($\chi^2 = 63.76$, `q = 1.47e-14`), confirming post-advisory patching dynamics.

![Lockfile stale-pin trap and maintenance staleness](./evidence/figures/fig3_lockfile_stale_pin_trap.png)

![Kaplan-Meier longitudinal remediation survival](./evidence/figures/fig4_longitudinal_remediation_survival.png)

---

## 4. Discussion & Limitations

Our findings overturn a common software-engineering intuition: **exact version pinning (`==`) and lockfiles without continuous bump automation amplify rather than prevent supply-chain CVE exposure in rapidly evolving AI/agent ecosystems.** While AI repositories adopt stricter pins (`27.18%`) than scientific Python packages (`4.16%`), larger 2-hop dependency graphs (`91.8` nodes) combined with `310`-day median manifest staleness trap over `100` canonical CVEs inside forgotten lockfiles and leave `33.7%` of historical advisories unpatched.

**Limitations:** (1) Static manifest + 2-hop `PyPI` metadata resolution measures *potential dependency exposure* rather than runtime reachability (`Latendresse2022not`) inside Python call graphs; (2) hard caliper matching (`|log10 stars diff| <= 0.25`, `|age diff| <= 365d`) constrained the final balanced sample to `N = 71` pairs (`142` contemporary repositories) rather than the unconstrained `120`-pair target, trading raw sample size for crisp covariate balance (`+0.0757` stars, `-70d` age); (3) longitudinal `t_old` survival (`H1d_survival_logrank`) treats `(repo, CVE)` pairs as marginal observations across `N = 142` repositories (unclustered log-rank $\chi^2 = 454.76$), though repo-level Mann–Whitney tests on `manifest_staleness_days` (`q = 0.00534`) and `unpatched_cve_age_days` (`q = 0.00961`) independently confirm $H_{1d}$; and (4) `active` vs. `latest-allowed` CVEs fall back to `latest-allowed` on repos without lockfiles, making lockfile comparisons strictly conservative outside lockfile-backed projects.

---

## 5. Provenance & Reproducibility Statement

All literature citations (`18` verified non-retracted BibTeX entries in [`paper/references.bib`](./paper/references.bib)), processed dataset SHA-256 (`901f8f414787815869c89bc08a7ea9459355d1cf43833bf3657276c00a3bef45`), locked evaluator (`experiments/evaluate.py`), automated reproducibility tests (`uv run pytest studies/2026-11-28_ai-agent-supply-chain-cve/tests -v`), and provenance ledger (`audit_study_ledger` passed with `19` sources, `10` evidence entries, `6` claims, `0` orphans) are archived in this study directory.
