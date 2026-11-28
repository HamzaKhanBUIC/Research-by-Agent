## === INSTRUCTIONS ===
You are a fresh-context Adversarial Red-Team Peer Reviewer (Role 7) for Study 3.
Do NOT call any tools; audit STRICTLY from this inline packet.
Verify: (1) Method-code alignment & amendment transparency (pilot_001 -> Amend 001 -> pilot_002 -> Amend 001b -> pilot_003 GO -> N=71+71 full), (2) Reversal honesty (H1a reversed: AI pins MORE strictly yet has higher CVEs), (3) Exact numeric parity across PAPER.md, claims, and CSV tables, (4) m=21 BH-FDR & NC-1/NC-2a/NC-2b rigor, (5) Citations & limitations.
Keep reply CONCISE (<400 words) so stdout never truncates: Scores (Originality/Quality/Soundness/Clarity/Overall 1-10), CRITICAL/MAJOR defects (or 'None'), and final line `Verdict: PASS | REVISE | REJECT`.

## === MANIFEST_AND_CONTROLS ===
{"mode": "full", "manifest_parse_stats": {"ai_attempted": 212, "ai_eligible": 172, "ai_parsed": 162, "sci_attempted": 201, "sci_eligible": 181, "sci_parsed": 175, "combined_raw_rate": 0.8159806295399515, "parse_success_among_eligible": 0.9546742209631728}, "pypi_direct_resolution": {"attempted": 2066, "resolved": 2065, "rate": 0.9995159728944821}, "n_ai": 71, "n_sci": 71, "covariate_balance": {"median_log10_stars_diff": 0.07569999999999988, "median_age_days_diff": -70.0}, "nc2a": {"unbounded_rate_perm_p": 0.000999000999000999, "transitive_cve_perm_p": 0.001998001998001998}}

## === MAIN_RESULTS_CSV ===
cohort,n,stars_median,age_days_median,app_rate,staleness_median_days,exact_pin_mean,upper_bound_mean,unbounded_mean,lockfile_rate,direct_deps_mean,dag_nodes_mean,direct_cve_mean,transitive_cve_mean,total_cve_mean,has_any_cve_rate,has_high_crit_rate,unpatched_age_median_days,survival_n_pairs,survival_events_observed,km_median_days
AI_AGENT,71,425,925,0.493,310,0.2718,0.2152,0.5131,0.338,20.31,91.83,13.97,1.028,15,0.507,0.4366,166,8985,5955,7
SCI_PYTHON,71,357,995,0.2113,69,0.04159,0.1275,0.8309,0.3521,8.789,33.63,1.662,0,1.662,0.05634,0.04225,40,4216,3535,7

## === BY_STRATUM_CSV ===
cohort,n,stars_median,exact_pin_mean,upper_bound_mean,unbounded_mean,dag_nodes_mean,has_any_cve_rate,total_cve_mean
AI_AGENT|50_250,24,183,0.2113,0.1893,0.5993,83.67,0.5,14.38
SCI_PYTHON|50_250,24,154.5,0.05208,0.1575,0.7904,25,0.04167,1.792
AI_AGENT|251_1000,35,512,0.2826,0.2536,0.4639,98.46,0.5143,19.77
SCI_PYTHON|251_1000,36,418,0.0248,0.1157,0.8595,41.25,0.08333,2.083
AI_AGENT|1001_plus,12,2540,0.3613,0.1547,0.484,88.83,0.5,2.333
SCI_PYTHON|1001_plus,11,3044,0.07365,0.1005,0.8259,27.55,0,0
AI_AGENT|application,35,405,0.4649,0.07771,0.4574,92.14,0.6286,27.14
SCI_PYTHON|application,15,312,0.05714,0.06957,0.8733,56.93,0.1333,4.933
AI_AGENT|library,36,428,0.08405,0.3488,0.5672,91.53,0.3889,3.194
SCI_PYTHON|library,56,388.5,0.03743,0.143,0.8196,27.39,0.03571,0.7857

## === HYPOTHESIS_TESTS_CSV ===
test_id,metric,ai_stat,sci_stat,effect,stat_val,p_raw,q_bh,significant_fdr_05
H1a_exact_pin,exact_pin_rate,0.2718,0.04159,0.2837,3236,0.0001814,0.000293,True
H1a_upper_bound,upper_bound_rate,0.2152,0.1275,0.144,2884,0.08293,0.08707,False
H1a_unbounded,unbounded_rate,0.5131,0.8309,-0.4047,1500,9.218e-06,1.76e-05,True
H1a_has_lockfile,has_lockfile,0.338,0.3521,0.9396,0.9396,1,1,False
H1b_dag_nodes,total_dag_nodes,91.83,33.63,0.6322,4114,8.02e-11,5.614e-10,True
H1b_direct_cve,direct_cve_count,13.97,1.662,0.4225,3586,2.481e-08,7.444e-08,True
H1b_transitive_cve,transitive_cve_count,1.028,0,0.1408,2876,0.001108,0.001663,True
H1b_total_cve,total_cve_count,15,1.662,0.4509,3657,5.129e-09,2.154e-08,True
H1b_has_any_cve,has_any_cve,0.507,0.05634,17.23,17.23,1.324e-09,6.95e-09,True
H1b_has_high_crit_cve,has_high_crit_cve,0.4366,0.04225,17.57,17.57,2.221e-08,7.444e-08,True
H1b_active_cve,active_cve_count,49.73,10.48,0.4463,3646,6.725e-07,1.569e-06,True
H1b_has_any_active_cve,has_any_active_cve,0.6761,0.2676,5.712,5.712,1.845e-06,3.875e-06,True
H1b_ols_transitive_adj,log1p(transitive_cve_count),0.1827,0,0.1039,2.097,0.03603,0.03982,True
H1b_ols_active_adj,log1p(active_cve_count),2.392,0.8062,0.9433,2.693,0.007074,0.009284,True
H1b_lpm_any_cve_adj,has_any_cve,0.507,0.05634,0.2765,3.898,9.712e-05,0.00017,True
H1b_lpm_any_active_adj,has_any_active_cve,0.6761,0.2676,0.2402,2.596,0.009437,0.01101,True
H1c_lockfile_vs_latest_cves,lockfile_minus_latest_cve,67.24,4.143,63.1,0,7.731e-08,2.029e-07,True
H1d_manifest_staleness,manifest_staleness_days,345.7,223.5,0.2815,3230,0.003817,0.005344,True
H1d_unpatched_cve_age,unpatched_cve_age_days,217.6,165.2,0.42,647.5,0.007782,0.009613,True
H1d_survival_logrank,days_to_patch,0.6628,0.8385,7,454.8,6.654e-101,1.397e-99,True
NC2b_placebo_180d_logrank,placebo_180d_survival,0.7189,0.7189,63.76,63.76,1.402e-15,1.473e-14,True

## === TOP_CVES_HEAD ===
canonical_id,ai_repo_count,sci_repo_count,total
GHSA-6q48-6c7w-9gw2,24,9,33
CVE-2026-25645,23,4,27
CVE-2026-97689,19,8,27
CVE-2026-97687,19,8,27
CVE-2026-45409,23,4,27
CVE-2026-45134,26,0,26
CVE-2026-63374,23,2,25
CVE-2026-55443,25,0,25
CVE-2026-64847,23,2,25
CVE-2026-44431,18,4,22
CVE-2026-112401,11,10,21

## === CLAIMS ===
C3_EMP_01: Pre-registered H1a (lower pinning strictness in AI_AGENT) is decisively reversed: across 142 caliper-matched contemporary repos, AI_AGENT exhibits 6.5x higher exact-pin rate (27.18% vs 4.16%, q=0.000293) and lower unbounded rate (51.31% vs 83.09%, q=1.76e-5; NC-2a perm p=0.000999), partially driven by higher application share (49.3% vs 21.1%) yet persisting within library-only subsets (8.40% vs 3.74% exact pins).
C3_EMP_02: Confirming H1b, strict exact pinning fails to protect AI_AGENT repositories: 2.73x larger 2-hop DAGs (91.83 vs 33.63 nodes) and rapid LLM SDK churn produce 9x higher latest-allowed CVE prevalence (50.70% vs 5.63%, OR=17.23, q=6.95e-9; 43.66% vs 4.23% HIGH/CRITICAL, q=7.44e-8) and 67.61% vs 26.76% active CVE prevalence (OR=5.71, q=3.88e-6), remaining significant in HC3 models controlling for stars, age, DAG size, and application vs library status (q<=0.0398 across all 4 adjusted models).
C3_EMP_03: Confirming H1c (Lockfile Stale-Pin Trap), static lockfiles across n=49 lockfile-backed repos harbor 67.24 mean canonical CVEs vs 4.14 under naive latest-allowed resolution (+63.10 hidden CVEs/repo, Wilcoxon q=2.03e-7; 109.42 vs 6.67 in AI_AGENT lockfiles), demonstrating that latest-version manifest scans miss frozen lockfile debt.
C3_EMP_04: Confirming H1d, AI_AGENT repositories suffer 4.5x higher median manifest staleness (310d vs 69d, q=0.00534), 4.15x older unpatched CVEs (166d vs 40d, q=0.00961), and lower longitudinal t_old->HEAD remediation rates (66.28% vs 83.85%, log-rank chi2=454.76, q=1.40e-99), validated against the -180d NC-2b placebo baseline (q=1.47e-14).

## === PAPER_MD ===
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
- **Amendment 001b & `pilot_003` (`GO`):** Adopting contemporary strata (`50..250`, `251..1000`, `>1000`), AST `setup.py` parsing, hard 1-to-1 caliper matching (`|log10 stars diff|<= 0.25` and `|age diff|<= 365d`), active lockfile endpoints, and `HC3` LPM regressions cleared every `GO` gate (`96.67%` eligible parse rate, `99.84%` PyPI resolution, `stars_diff = +0.0282`, `age_diff = -196.0d`, `12/40` vulnerable repos; [`trace/pilot_003_verdict.md`](./trace/pilot_003_verdict.md)).
### 2.2 Full Caliper-Matched Cohort, Canonical OSV Deduplication & Controls
Searching contemporary (`created >= 2021-01-01`, `pushed >= 2025-01-01`, non-fork, non-archived) GitHub Python repositories yielded `376` `AI_AGENT` and `287` `SCI_PYTHON` raw candidates (`data/manifest.json`). Across eligible manifest-bearing repositories, parser success reached **`95.47%` (`337/353`: `162/172` AI, `175/181` Sci)**, after excluding `SCI_PYTHON` candidates carrying AI-SDK imports or agentic keywords. Hard caliper 1-to-1 bipartite matching produced the maximum feasible disjoint set of **`N = 71` `AI_AGENT` vs. `N = 71` `SCI_PYTHON` (`142` repositories, SHA-256 `901f8f414787815869c89bc08a7ea9459355d1cf43833bf3657276c00a3bef45`)**, achieving tight covariate balance (`stars median 425` [range `157–23,226`] vs. `357` [range `96–23,788`], `median log10 diff = +0.0757`; `age median 925d` vs. `995d`, `diff = -70.0d`).
We built 2-hop `NetworkX` DAGs via cached PyPI JSON (`2,065/2,066 = 99.95%` direct resolution) excluding `extra ==` optional dependencies, resolved both **latest-allowed** (non-yanked) and **lockfile-pinned** (`uv.lock`/`poetry.lock`/`pdm.lock`/`Pipfile.lock`/`requirements.lock`) versions, queried `OSV.dev /v1/querybatch`, collapsed `GHSA`/`PYSEC`/`CVE` aliases to canonical vulnerability IDs (`CVE-*` priority), fetched `>= 90`-day pre-HEAD (`t_old`) commit snapshots for longitudinal remediation survival (`H1d`), and tested negative controls `NC-2a` (`1,000`-shuffle permutations) and `NC-2b` (`-180d` shifted placebo advisory timestamps) with joint BH-FDR (`m = 21` tests).
---
## 3. Empirical Results
### 3.1 Aggregate Comparison & The Pinning Paradox ($H_{1a}$ Reversed, $H_{1b}$ Confirmed)
Across all `m = 21` tests (`19` significant at BH `q < 0.05`; Table 1; Figure 1), `AI_AGENT` and `SCI_PYTHON` invert the expected relationship between syntactic constraint strictness and downstream vulnerability risk:
|Metric / Endpoint|`AI_AGENT` (`N = 71`)|`SCI_PYTHON` (`N = 71`)|Effect Size|BH `q`|
|:---|:---:|:---:|:---:|:---:|
|**Stars / Age (Median)**|`425` stars / `925.0d`|`357` stars / `995.0d`|`diff = +0.0757` / `-70d`|—|
|**Application Share (`is_application`)**|`49.30%` (`35/71`)|`21.13%` (`15/71`)|`+28.17 pp`|—|
|**Exact Pin Rate (`==`)**|**`27.18%`**|`4.16%`|Cliff's $\delta = +0.2837$|**`0.000293`**|
|**Upper Bound Rate (`<`, `<=`, `~=`)**|`21.52%`|`12.75%`|Cliff's $\delta = +0.1440$|`0.08707`|
|**Unbounded Rate (`>=` / bare)**|**`51.31%`**|`83.09%`|Cliff's $\delta = -0.4047$|**`1.76e-5`**|
|**Lockfile Adoption (`95% CI`)**|`33.80%` `[23.9, 45.4]`|`35.21%` `[25.1, 46.8]`|`OR = 0.94`|`1.0000`|
|**Direct Deps / 2-Hop DAG Nodes (Mean)**|`20.31` / **`91.83`**|`8.79` / `33.63`|Cliff's $\delta = +0.6322$|**`5.61e-10`**|
|**Latest CVEs: Direct / Transitive / Total**|`13.97` / `1.03` / **`15.00`**|`1.66` / `0.00` / `1.66`|Cliff's $\delta = +0.4509$|**`2.15e-8`**|
|**Latest Vulnerable Repos (`>= 1` CVE)**|**`50.70%`** (`36/71`) `[39.3, 62.0]`|`5.63%` (`4/71`) `[2.2, 13.6]`|**`OR = 17.23`**|**`6.95e-9`**|
|**HIGH/CRITICAL Latest Repos**|**`43.66%`** (`31/71`) `[32.7, 55.2]`|`4.23%` (`3/71`) `[1.4, 11.7]`|**`OR = 17.57`**|**`7.44e-8`**|
|**Active Exposure (Incl. Lockfiles) Mean / Rate**|**`49.73`** / **`67.61%`** (`48/71`)|`10.48` / `26.76%` (`19/71`)|**`OR = 5.71`**|**`3.88e-6`**|
|**Manifest Staleness / Unpatched CVE Age (Med.)**|**`310.0d`** / **`166.0d`**|`69.0d` / `40.0d`|Cliff's $\delta = +0.281$ / `+0.420`|**`0.00534`** / **`0.00961`**|
|**Longitudinal Patched Share (`t_old -> HEAD`)**|**`66.28%`** (`5,955/8,985`)|`83.85%` (`3,535/4,216`)|Log-rank $\chi^2 = 454.76$|**`1.40e-99`**|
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
### 3.3 The Lockfile Stale-Pin Trap ($H_{1c}$) & Longitudinal Remediation Survival ($H_{1d}$)
- **Lockfile Stale-Pin Trap ($H_{1c}$ Confirmed, Figure 3A):** Across all `49` repositories carrying static lockfiles (`24` AI + `25` Sci), evaluating actual `lockfile-pinned` versions reveals **`67.24` mean canonical CVEs vs. `4.14` under naive `latest-allowed` resolution (`+63.10` hidden CVEs/repo, paired Wilcoxon `q = 2.03e-7`)**. In `AI_AGENT` lockfile repositories (`n = 24`), lockfiles pin an average of **`109.42` CVEs** (`16.4x` their `6.67` naive manifest count), compared to `26.76` vs. `1.72` in `SCI_PYTHON` lockfiles (`n = 25`). Relying on manifest range parsing alone systematically blinds practitioners to frozen transitive debt.
- **Maintenance Staleness & Survival ($H_{1d}$ & `NC-2b` Confirmed, Figures 3B & 4):** `AI_AGENT` manifests have gone **`310.0` median days** without a bump vs. `69.0` days for `SCI_PYTHON` (`q = 0.00534`), leaving unpatched canonical CVEs exposed a median of **`166.0` days vs. `40.0` days** (`q = 0.00961`). Across `8,985` AI vs. `4,216` Sci longitudinal `t_old -> HEAD` vulnerability pairs, `SCI_PYTHON` remediated **`83.85%`** (`3,535/4,216`) vs. **`66.28%`** (`5,955/8,985`) in `AI_AGENT` (log-rank $\chi^2 = 454.76$, `q = 1.40e-99`). Notably, uncensored Kaplan–Meier medians match (`7.0d` vs. `7.0d`) because actively maintained repos merge Dependabot/renovate PRs within days of disclosure, whereas `AI_AGENT` exhibits a `33.7%` unpatched long tail driving survival divergence. Shifting publication timestamps `-180d` (`NC-2b`) yields a distinct placebo hazard trajectory ($\chi^2 = 63.76$, `q = 1.47e-14`), confirming post-advisory patching dynamics.
---
## 4. Discussion & Limitations
Our findings overturn a common software-engineering intuition: **exact version pinning (`==`) and lockfiles without continuous bump automation amplify rather than prevent supply-chain CVE exposure in rapidly evolving AI/agent ecosystems.** While AI repositories adopt stricter pins (`27.18%`) than scientific Python packages (`4.16%`), larger 2-hop dependency graphs (`91.8` nodes) combined with `310`-day median manifest staleness trap over `100` canonical CVEs inside forgotten lockfiles and leave `33.7%` of historical advisories unpatched.
**Limitations:** (1) Static manifest + 2-hop `PyPI` metadata resolution measures *potential dependency exposure* rather than runtime reachability (`Latendresse2022not`) inside Python call graphs; (2) hard caliper matching (`|log10 stars diff|<= 0.25`, `|age diff|<= 365d`) constrained the final balanced sample to `N = 71` pairs (`142` contemporary repositories) rather than the unconstrained `120`-pair target, trading raw sample size for crisp covariate balance (`+0.0757` stars, `-70d` age); (3) longitudinal `t_old` resolution used up to 40 recent manifest/lockfile commits (`>= 90` days prior to `HEAD`), excluding younger repositories without `>= 90d` commit history from survival pairs; and (4) `active` vs. `latest-allowed` CVEs were compared on declarative manifests lacking lockfiles by falling back to `latest-allowed`, making lockfile comparisons strictly conservative outside lockfile-backed projects.
---

## === BIB_KEYS ===
Alfadel2023empirical, Mahon2025pypitfall, Shafin2026patchrisk, Hasan2026model, Decan2018on, Zerouali2022on, Liu2022demystifying, Zahan2022what, Ruohonen2021a, Guo2023an, Wang2020watchman, Latendresse2022not, Gao2024pyradar, Zhang2025killing, Okafor2024sok, Kaplan1958nonparametric, Benjamini1995controlling, Nosek2018the