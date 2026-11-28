# Exploration Tree & Provenance Trail (`2026-11-28_ai-agent-supply-chain-cve`)

1. **Stage 0 (`score_research_topic`):** Approved Priority topic `T05` (`87.25/100`, all 6 Kill-Gates passed; [`rubric_gate.json`](./rubric_gate.json)).
2. **Stage 1 (`experiments/triangulate_lit.py`):** Live-verified `18` non-retracted citations (`15 E1`, `3 E2`) across `rba-lab-mcp`; `audit_study_ledger` passed (`0` orphans/retracted).
3. **Stage 2 Lock (`0c62e95`):** Pre-registered `H1a`–`H1d`, `NC-1`, `NC-2a`/`NC-2b`, locked `evaluate.py`.
4. **Midterm `pilot_001` (`N=20+20` -> `REVISE`):** Surfaced `9/15` significant tests but failed star/age balance (`+0.506`, `-898d`), parse rate (`75%`), and OSV alias double-counting ([`pilot_001_verdict.md`](./pilot_001_verdict.md)).
5. **Protocol Amendment 001 (`148dcd9`) & `pilot_002` (`REVISE`):** Fixed age balance (`+2.0d`) and PyPI resolution (`99.26%`), eliminated OSV alias duplication, yet `SCI_PYTHON` yielded `0` hits `>5000` stars created `>=2021-01-01` ([`pilot_002_verdict.md`](./pilot_002_verdict.md)).
6. **Protocol Amendment 001b (`30820e2`) & `pilot_003` (`GO`):** Contemporary star strata (`50..250`, `251..1000`, `>1000`), hard 1-to-1 caliper matching, AST `setup.py`, active exposure + `HC3` LPM passed all `GO` gates (`stars diff = +0.0282`, `age diff = -196d`, `96.67%` eligible parse rate, `99.84%` PyPI resolution, `12/40` vulnerable repos; [`pilot_003_verdict.md`](./pilot_003_verdict.md)).
7. **Stage 3–4 Full Sweep (`N=71+71=142`):** Achieved maximum hard-caliper feasible cohort (`+0.0757` stars, `-70d` age, `95.47%` eligible parse rate, `99.95%` PyPI resolution), `19/21` BH-FDR `q < 0.05` (`NC-2a` perm `p = 0.000999 & 0.001998`), verified via `log_empirical_ledger.py` and `test_reproducibility.py` (`1 passed`), plus 4 300-DPI PNG/SVG figures.
8. **Stage 5 Publication & Adversarial Audit:** Overleaf/arXiv zip bundle + fresh-context `gemini-4-carbon-medium` peer review.
