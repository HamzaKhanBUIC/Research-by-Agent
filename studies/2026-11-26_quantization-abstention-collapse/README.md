# Quantization-Induced Epistemic Abstention Collapse in Open-Weight LLMs (FP16 vs. INT8 vs. NF4)

- **Slug:** `quantization-abstention-collapse`
- **Domain:** `AI/ML Safety, Quantization & Calibration`
- **Created (UTC):** `2026-11-26T19:52:28.450724+00:00`
- **Framework:** Research by Agent (`RBA-Lab`) — 4-Layer ARA Study Artifact

## Directory Layout
- `pre_registration.md` — Locked hypotheses, negative controls, and Midterm Go/No-Go gate
- `program.md` — Operational ratchet protocol (`evaluator != generator`)
- `sources.jsonl` — Verified scholarly/API sources (`E1`–`E4`, retraction-screened)
- `evidence.jsonl` — Locator-indexed quotes/metrics + SHA-256 PDF hashes
- `claims.jsonl` — Atomic scientific claims linked to `evidence.jsonl`
- `experiments/ledger.jsonl` & `experiments/results.tsv` — Append-only experiment history (including discards/crashes)
- `evidence/` — Verified figures (`300 DPI` PNG/SVG) & tabular outputs
- `paper/` — Overleaf-ready `main.tex` & `references.bib`
- `trace/` — Exploration tree preserving dead-end branches (`×`)

## Reproduction
```powershell
uv run --python 3.12 pytest
```
