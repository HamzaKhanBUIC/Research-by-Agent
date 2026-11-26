"""PostToolUse hook for RBA-Lab plugin: logs file writes under studies/ to logs/audit_trail.jsonl."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path


def main() -> None:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        tool_call = payload.get("toolCall") or {}
        args = tool_call.get("args") or {}
        target_path = str(args.get("Path") or args.get("path") or "")
        if target_path and "studies" in target_path.lower():
            repo_root = Path(__file__).resolve().parents[4]
            log_path = repo_root / "logs" / "audit_trail.jsonl"
            log_path.parent.mkdir(parents=True, exist_ok=True)
            entry = {
                "timestamp_utc": datetime.now(UTC).isoformat(),
                "conversation_id": payload.get("conversationId"),
                "tool": tool_call.get("name"),
                "path": target_path,
                "error": payload.get("error"),
            }
            with log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass
    sys.stdout.write("{}")


if __name__ == "__main__":
    main()
