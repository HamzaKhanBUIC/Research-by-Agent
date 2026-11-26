# Study 1 Exploration & Decision Tree (`trace/exploration_tree.md`)

- **Root:** Pre-registered audit of OpenAlex vs. Crossref Retraction Watch sync on 2024–2026 retractions (`bd22f3d`)
  - **`[✓]` Midterm Pilot (`pilot_001`):** `50/50` (`100.0%`) OpenAlex DOI resolution (`>= 70%` threshold passed); `0/50` missed.
  - **`[×]` Pre-Registered Hypothesis $H_{1a}$ (>5% Miss Rate):** **Falsified** (`0/1,493 = 0.00%`, Wilson 95% CI `[0.00%, 0.26%]`, BH-FDR `q = 1.00`; NC-1 `0/483`). Preserved honestly under `completed_no_winner` policy.
  - **`[×]` Pre-Registered Hypotheses $H_{1b}$ & $H_{1c}$ (Recency Lag & Publisher Heterogeneity):** **Falsified** (`0/499` in 2024, `0/497` in 2025, `0/497` in 2026; `0/1,242` across 13 major publishers; `q = 1.00`). Note: `evaluate.py` required a constant-array guard (`len(np.unique(y_missed)) < 2`) after `scipy.stats.spearmanr` emitted `NaN` on zero variance.
  - **`[×]` Strict Title-Search arXiv Subsample (`0/60` matched):** Strict `ti:` Atom title+author query returned `0/60` matches on the random 60-paper technical subsample due to low preprint overlap and preprint-to-journal title renormalization.
  - **`[✓]` Qualitative Audit Discovery:**
    - `7/1,500` (`0.47%`) unindexed DOIs in OpenAlex (`6/7` Elsevier `10.1016/...` DOIs, 3 with legacy parenthesized PIIs).
    - `2/2` OpenAlex `ids.arxiv`-linked preprints (`2012.13627v1`, 294 citations; `2502.01469v2`, 7 citations) lacked withdrawal/retraction notices in arXiv metadata.
