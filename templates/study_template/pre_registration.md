# Study Pre-Registration (`pre_registration.md`)

- **Study Title:** {{TITLE}}
- **Study Slug:** {{SLUG}}
- **Domain:** {{DOMAIN}}
- **Pre-Registered At (UTC):** {{CREATED_UTC}}
- **Status:** `LOCKED_BEFORE_EXECUTION` (commit to Git prior to Stage 3 runs)

## 1. Bit-Flip-Spark & Hypotheses
- **Conventional Assumption:** <State what existing literature/practice assumes>
- **Bit-Flip-Spark:** <State the core assumption challenged and mechanistic rationale>
- **Primary Hypothesis ($H_1$):** <Falsifiable quantitative prediction>
- **Null Hypothesis ($H_0$):** <Exact statistical null>

## 2. Primary Endpoints & Statistical Plan
- **Primary Metric:** <Exact metric name, formula, and unit>
- **Secondary Metrics:** <Supporting metrics>
- **Statistical Test & Correction:** <e.g., Mann-Whitney U / Cox PH / DiD + Benjamini-Hochberg FDR q < 0.05 over all m trials>
- **Seeds & Sample Size:** <Minimum 3 seeds for stochastic pipelines; cohort size N>

## 3. Mandatory Negative Controls
- **Control Arm 1 (Placebo / Permutation / Matched Null):** <Define exact negative control and expected null behavior>
- **Leakage / Contamination Guard:** <Temporal split, held-out partition, or STC guard>

## 4. Compute Budget & Midterm Go/No-Go Exam
- **Max Runs ($m$):** <e.g., 15 runs> | **Wall-Clock Cap per Run:** <e.g., 10 min>
- **Midterm Exam (5–10% Pilot within 24–72h):** <Exact quantitative check to proceed vs. abort>
