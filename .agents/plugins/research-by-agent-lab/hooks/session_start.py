"""SessionStart hook for RBA-Lab plugin: injects concise lab invariants and active study count."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> None:
    try:
        raw = sys.stdin.read()
        _payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        _payload = {}

    repo_root = Path(__file__).resolve().parents[4]
    studies_dir = repo_root / "studies"
    active_studies = []
    if studies_dir.exists():
        active_studies = [
            p.name for p in sorted(studies_dir.iterdir()) if p.is_dir() and not p.name.startswith(".")
        ]

    msg = (
        f"[RBA-Lab Active] Workspace: {repo_root} | Active studies: {len(active_studies)}. "
        "Invariants: use `uv run --python 3.12` (never bare python); verify every DOI/citation via "
        "`rba-lab-mcp` or Science plugins; pre-register before Stage 3; keep ledger.jsonl untracked by git reset."
    )
    out = {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}
    sys.stdout.write(json.dumps(out))


if __name__ == "__main__":
    main()
