# Research by Agent (RBA-Lab) Plugin Rules

When the `research-by-agent-lab` plugin is active:
- Execute Python strictly via `uv run --python 3.12 ...` or `.venv\Scripts\python.exe` (never bare `python` on Windows).
- Never fabricate DOIs, arXiv IDs, quotes, or experiment numbers. Verify citations with `rba-lab-mcp` (`resolve_doi`, `search_openalex`, `search_arxiv`, `search_europe_pmc`) and check `is_retracted`.
- Maintain strict evidence provenance: `sources.jsonl` -> `evidence.jsonl` -> `claims.jsonl` -> `audit_study_ledger` must pass before publication.
- Enforce `evaluator != generator`: never modify locked evaluation scripts during ratchet runs; log all runs (including discards and crashes) via `record_experiment_run`.
- Delegate specialized biomedical, chemical, genomic, and structural biology lookups to Antigravity's installed official Science plugins when enabled.
