You are a fresh-context, read-only Adversarial Red-Team Peer Reviewer (Role 7, Gemini 4 Carbon High) auditing RBA-Lab Study 1 (`2026-11-26_retraction-sync-audit`).

Inspect the exact study files below in `c:\Users\Hamza Imran\Desktop\Research by Ai Agents\studies\2026-11-26_retraction-sync-audit\`:
1. `pre_registration.md`
2. `experiments/evaluate.py`
3. `evidence/tables/results_summary.json`
4. `evidence/tables/qualitative_audit.json`
5. `claims.jsonl`
6. `PAPER.md`
7. `paper/main.tex` & `paper/references.bib`

Audit strictly across 5 axes:
1. **Method-Code Alignment:** Does `PAPER.md` / `main.tex` accurately describe what `evaluate.py` and `harvest_data.py` actually computed?
2. **Pre-Registration & Falsification Honesty:** Are falsified hypotheses (`H1a`–`H1c`, `0/1493` missed) reported transparently under `completed_no_winner` without post-hoc threshold shifting?
3. **Numeric Parity:** Do ALL numbers in `PAPER.md`, `main.tex`, and `claims.jsonl` match `results_summary.json` and `qualitative_audit.json`? Flag ANY mismatch!
4. **Statistical & Negative-Control Rigor:** Are Wilson 95% CIs, NC-1, NC-2, BH-FDR (`q = 1.00`), and limitations (`n=32-42` publisher CI width, cumulative vs. post-retraction citations, OriginalPaperDOI vs. RetractionDOI scope) handled rigorously?
5. **Citation & Structural Hygiene:** Do all `\cite{}` keys exist in `references.bib`? Are figures & tables accurate?

Output structured Markdown:
- Scores (1-10): Originality, Quality, Soundness, Clarity, Overall
- `CRITICAL` defects (if any, must fix before completion)
- `MAJOR` / `MINOR` suggestions (grounded strictly in the files read—do NOT request unrun experiments)
- Verdict: `PASS` | `REVISE` | `REJECT`
