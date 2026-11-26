# Gemini Instructions — Research by Agent (RBA-Lab)

Follow all invariants in `AGENTS.md` and `docs/04_INSTITUTIONAL_RESEARCH_PROTOCOLS.md`.
- Always use `uv run --python 3.12 ...` (or `.venv\Scripts\python.exe`), never bare `python`.
- Leverage official Antigravity Science plugins (`scientific-literature`, `chemistry`, `genomics`, `structural-biology`) alongside `rba-lab-mcp` without duplicating database wrappers.
- Scaffold new studies with `uv run python tools/new_study.py` and dispatch model-pinned workers via `uv run python tools/dispatch_worker.py`.
