---
name: rba-topic-portfolio
description: Run Stage 0 topic evaluation and portfolio balancing using the 6 Hard Kill-Gates, 100-point rubric, and Barbell Popularity-Tier strategy. Use when proposing, screening, or prioritizing new research topics.
---

# RBA-Lab Stage 0: Topic Evaluation & Portfolio Balancing

## Procedure
1. **Prior-Art Check First:** Never score novelty from memory (`HindSight` `arXiv:2603.15164` warning). Run live `search_openalex` and `search_arxiv` queries to verify the exact hypothesis/audit is untested.
2. **Check All 6 Hard Kill-Gates:**
   - `KG-1`: Fits Ryzen 5 5600 / 15.9 GB RAM / zero CUDA (or explicit user-approved Colab/Kaggle).
   - `KG-2`: Public, ToS-compliant, cacheable data (no paywalls/CAPTCHAs/Google Scholar scraping).
   - `KG-3`: Explicit $H_0$ + quantitative negative control.
   - `KG-4`: Temporal/STC leakage isolation.
   - `KG-5`: Live prior-art non-duplication verified.
   - `KG-6`: 24h–72h Midterm pilot Go/No-Go test defined.
3. **Score via MCP Tool:** Call `score_research_topic(...)` with anchored `0–10` ratings (`future_scope`, `impact`, `gap_validity`, `tractability`, `falsifiability`, `profile_leverage`) and `kill_gates`.
4. **Balance Portfolio:** Maintain the Barbell split across High (~35%), Medium (~35%), and Low-Popularity Hidden-Gem (~30%) tiers.
5. **Scaffold Approved Studies:** Run `uv run python tools/new_study.py --slug <slug> --title "<Title>" --domain "<Domain>"`.
