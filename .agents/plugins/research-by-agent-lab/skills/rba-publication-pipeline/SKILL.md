---
name: rba-publication-pipeline
description: Run Stage 5 Overleaf-ready LaTeX/BibTeX compilation, 300-DPI matplotlib/SVG visualization, and 4-layer ARA artifact packaging without requiring local pdflatex. Use when turning verified study results into final deliverables.
---

# RBA-Lab Stage 5: Publication & 4-Layer ARA Packaging

## Procedure
1. **Generate Verified Figures:** Plot exact numbers from `experiments/ledger.jsonl` / Parquet tables using `matplotlib`/`seaborn` at 300 DPI with colorblind-safe palettes under `evidence/figures/` (PNG + SVG). Inspect figures for clipped labels or missing legends.
2. **Build `paper/references.bib`:** Populate strictly from `resolve_doi` / `search_openalex` / `search_arxiv` outputs logged in `sources.jsonl`.
3. **Draft Overleaf-Ready `paper/main.tex` & `PAPER.md`:**
   - Populate `booktabs` tables (`\toprule`, `\midrule`, `\bottomrule`) strictly from verified JSONL/CSV values.
   - Keep `\usepackage[capitalize]{cleveref}` (never `cleverref`).
   - Reference every figure in `evidence/figures/` with exact filename and no `"Figure X"` inside `\caption{...}`.
   - Document failed/discarded branches honestly in `trace/exploration_tree.md` and `Limitations`.
4. **Source Audit:** Verify every `\cite{...}` key exists in `paper/references.bib`, every `\includegraphics{...}` file exists, braces/environments balance, zero `TODO`/`FIXME` remain, and `audit_study_ledger` passes.
