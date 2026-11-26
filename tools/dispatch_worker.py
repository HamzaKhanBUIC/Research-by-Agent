"""Windows-safe multi-model worker dispatcher for RBA-Lab via Antigravity CLI (`agy`)."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
TELEMETRY_PATH = REPO_ROOT / "logs" / "dispatch_telemetry.jsonl"

TIER_MODELS: dict[str, str] = {
    "hydrogen": "gemini-4-hydrogen-high",
    "hydrogen_xhigh": "gemini-4-hydrogen-xhigh",
    "carbon": "gemini-4-carbon-high",
    "carbon_medium": "gemini-4-carbon-medium",
    "claude_sonnet": "claude-sonnet-5-5-medium",
    "neon": "gemini-4-neon-xhigh",
}

MAX_PARALLEL_WORKERS = 3


def _resolve_agy_exe() -> str:
    found = shutil.which("agy")
    if found:
        return found
    candidate = Path.home() / "AppData" / "Local" / "agy" / "bin" / "agy.exe"
    if candidate.exists():
        return str(candidate)
    return "agy"


def _log_telemetry(record: dict[str, Any]) -> None:
    TELEMETRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with TELEMETRY_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def dispatch_one(
    prompt: str,
    tier: str = "hydrogen",
    mode: str = "plan",
    timeout_sec: int = 180,
    out_file: Path | None = None,
    cwd: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Run a single isolated `agy` worker call and record telemetry."""
    if tier not in TIER_MODELS:
        raise ValueError(f"Invalid tier {tier!r}; expected one of {sorted(TIER_MODELS)}")
    if mode not in {"plan", "accept-edits"}:
        raise ValueError(f"Invalid mode {mode!r}; expected 'plan' or 'accept-edits'")

    model_id = TIER_MODELS[tier]
    agy_exe = _resolve_agy_exe()
    cmd = [
        agy_exe,
        "--model",
        model_id,
        "--mode",
        mode,
        "--disable-slash-commands",
        "--output-format",
        "text",
        "--print-timeout",
        f"{int(timeout_sec)}s",
        "-p",
        prompt,
    ]

    if dry_run:
        return {
            "status": "dry_run",
            "tier": tier,
            "model_id": model_id,
            "mode": mode,
            "timeout_sec": timeout_sec,
            "command_preview": [c if i != len(cmd) - 1 else f"<prompt:{len(prompt)} chars>" for i, c in enumerate(cmd)],
        }

    start = time.monotonic()
    temp_dir: tempfile.TemporaryDirectory[str] | None = None
    if cwd is None:
        temp_dir = tempfile.TemporaryDirectory(prefix="rba_worker_", ignore_cleanup_errors=True)
        run_cwd = Path(temp_dir.name)
    else:
        run_cwd = cwd

    try:
        proc = subprocess.run(
            cmd,
            cwd=str(run_cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec + 30,
            env=os.environ.copy(),
        )
        duration = round(time.monotonic() - start, 3)
        status = "ok" if proc.returncode == 0 else "error"
        output_text = proc.stdout.strip()
        stderr_text = proc.stderr.strip()
    except subprocess.TimeoutExpired as exc:
        duration = round(time.monotonic() - start, 3)
        proc = None
        status = "timeout"
        output_text = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
        stderr_text = f"Process timed out after {timeout_sec + 30}s"
    finally:
        if temp_dir is not None:
            temp_dir.cleanup()

    if out_file is not None:
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(output_text, encoding="utf-8")

    result = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "status": status,
        "tier": tier,
        "model_id": model_id,
        "mode": mode,
        "duration_sec": duration,
        "exit_code": proc.returncode if proc is not None else -1,
        "stdout_chars": len(output_text),
        "out_file": str(out_file) if out_file else None,
        "stdout": output_text,
        "stderr": stderr_text,
    }
    telemetry = {k: v for k, v in result.items() if k not in {"stdout", "stderr"}}
    _log_telemetry(telemetry)
    return result


def dispatch_batch(tasks: list[dict[str, Any]], dry_run: bool = False) -> list[dict[str, Any]]:
    """Execute a batch of worker specs with concurrency capped at MAX_PARALLEL_WORKERS (3)."""
    results: list[dict[str, Any] | None] = [None] * len(tasks)
    with ThreadPoolExecutor(max_workers=MAX_PARALLEL_WORKERS) as pool:
        future_map = {}
        for idx, spec in enumerate(tasks):
            prompt = spec.get("prompt")
            if not prompt and spec.get("brief_file"):
                prompt = Path(spec["brief_file"]).read_text(encoding="utf-8")
            if not prompt:
                raise ValueError(f"Task at index {idx} missing 'prompt' or 'brief_file'")
            fut = pool.submit(
                dispatch_one,
                prompt=prompt,
                tier=spec.get("tier", "hydrogen"),
                mode=spec.get("mode", "plan"),
                timeout_sec=int(spec.get("timeout_sec", 180)),
                out_file=Path(spec["out_file"]) if spec.get("out_file") else None,
                cwd=Path(spec["cwd"]) if spec.get("cwd") else None,
                dry_run=dry_run,
            )
            future_map[fut] = idx

        for fut in as_completed(future_map):
            results[future_map[fut]] = fut.result()

    return [r for r in results if r is not None]


def main() -> None:
    parser = argparse.ArgumentParser(description="Dispatch model-pinned RBA-Lab workers via agy.")
    parser.add_argument("--tier", default="hydrogen", choices=sorted(TIER_MODELS))
    parser.add_argument("--mode", default="plan", choices=["plan", "accept-edits"])
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--brief-file", type=Path, default=None)
    parser.add_argument("--inline", type=str, default=None)
    parser.add_argument("--out-file", type=Path, default=None)
    parser.add_argument("--cwd", type=Path, default=None)
    parser.add_argument("--batch-json", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.batch_json is not None:
        tasks = json.loads(args.batch_json.read_text(encoding="utf-8"))
        out = dispatch_batch(tasks, dry_run=args.dry_run)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return

    prompt = args.inline
    if args.brief_file is not None:
        prompt = args.brief_file.read_text(encoding="utf-8")
    if not prompt:
        parser.error("Provide either --brief-file, --inline, or --batch-json")

    res = dispatch_one(
        prompt=prompt,
        tier=args.tier,
        mode=args.mode,
        timeout_sec=args.timeout,
        out_file=args.out_file,
        cwd=args.cwd,
        dry_run=args.dry_run,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if res["status"] not in {"ok", "dry_run"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
