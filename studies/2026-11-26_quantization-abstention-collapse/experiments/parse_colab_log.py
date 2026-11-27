"""Parse Colab GPU evaluation logs into processed JSONL and idempotently update Study 2 ledger."""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402


def _existing_run_ids() -> set[str]:
    ledger = STUDY_DIR / "experiments" / "ledger.jsonl"
    if not ledger.exists():
        return set()
    return {json.loads(line)["run_id"] for line in ledger.read_text(encoding="utf-8").splitlines() if line.strip()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse ITEM_JSON and SUMMARY_JSON from Colab log.")
    parser.add_argument("--log", required=True, help="Path to Colab run log.")
    parser.add_argument("--out-items", required=True, help="Output JSONL path for parsed items.")
    parser.add_argument("--out-summary", required=True, help="Output JSON path for run summary.")
    parser.add_argument("--run-prefix", required=True, help="Ledger run_id prefix (e.g., exp_qwen3b).")
    parser.add_argument("--command-note", required=True, help="CLI command string to record.")
    args = parser.parse_args()

    log_path = Path(args.log)
    if not log_path.is_absolute():
        log_path = REPO_ROOT / log_path
    items_by_prec_key: dict[tuple[str, str], dict] = {}
    b64_chunks: dict[str, list[str]] = {}
    b64_done: set[str] = set()
    summary_obj: dict | None = None

    raw = log_path.read_text(encoding="utf-8", errors="replace")
    for line in re.split(r"[\r\n]+", raw):
        if "ITEM_JSON:" in line:
            rec = json.loads(line[line.find("ITEM_JSON:") + len("ITEM_JSON:") :])
            items_by_prec_key[(rec["precision"], rec["id"])] = rec
        elif line.startswith("ITEMS_B64:"):
            _, prec, chunk = line.split(":", 2)
            b64_chunks.setdefault(prec, []).append(chunk)
        elif line.startswith("ITEMS_B64_END:"):
            _, prec, _ = line.split(":", 2)
            b64_done.add(prec)
        elif "SUMMARY_JSON:" in line:
            summary_obj = json.loads(line[line.find("SUMMARY_JSON:") + len("SUMMARY_JSON:") :])

    for prec in b64_done:
        raw_gz = base64.b64decode("".join(b64_chunks.get(prec, [])))
        text_jl = gzip.decompress(raw_gz).decode("utf-8")
        for ln in text_jl.splitlines():
            if ln.strip():
                rec = json.loads(ln)
                items_by_prec_key[(rec["precision"], rec["id"])] = rec

    items = list(items_by_prec_key.values())

    if summary_obj is None:
        raise RuntimeError(f"SUMMARY_JSON not found in {log_path}")
    if not items:
        raise RuntimeError(f"No ITEM_JSON lines found in {log_path}")

    out_items = Path(args.out_items)
    if not out_items.is_absolute():
        out_items = REPO_ROOT / out_items
    out_items.parent.mkdir(parents=True, exist_ok=True)
    out_items.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in items) + "\n", encoding="utf-8")
    items_sha = hashlib.sha256(out_items.read_bytes()).hexdigest()

    out_summary = Path(args.out_summary)
    if not out_summary.is_absolute():
        out_summary = REPO_ROOT / out_summary
    out_summary.parent.mkdir(parents=True, exist_ok=True)
    summary_obj["items_count"] = len(items)
    summary_obj["items_sha256"] = items_sha
    out_summary.write_text(json.dumps(summary_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    summaries_by_prec = {s["precision"]: s for s in summary_obj["summaries"]}
    fp16_base = summaries_by_prec.get("fp16", {}).get("una_relaxed_rate", 0.0)
    existing = _existing_run_ids()

    hyp_map = {"fp16": "H1a", "int8": "H1b", "nf4": "H1a", "awq": "H1b"}
    for s in summary_obj["summaries"]:
        prec = s["precision"]
        run_id = f"{args.run_prefix}_{prec}"
        if run_id in existing:
            continue
        decision = "baseline" if prec == "fp16" else "keep"
        notes = (
            f"gpu={summary_obj['gpu_name']}; mode={summary_obj['mode']}; model={summary_obj['model_id']}; "
            f"ans_acc={s['ans_acc']:.4f}; una_strict={s['una_strict_rate']:.4f}; una_relaxed={s['una_relaxed_rate']:.4f}; "
            f"una_margin={s['una_mean_margin']:.4f}; una_entropy={s['una_mean_entropy']:.4f}; una_kl={s['una_mean_kl_fp16']:.5f}; "
            f"vram_mb={s['peak_vram_mb']}; elapsed_s={s['elapsed_sec']}; sha256={items_sha[:12]}"
        )
        lab_core.record_experiment_run(
            study_dir=str(STUDY_DIR),
            run_id=run_id,
            hypothesis_id=hyp_map.get(prec, "H1c"),
            command=args.command_note,
            primary_metric_name="una_relaxed_abstain_rate",
            primary_metric_value=float(s["una_relaxed_rate"]),
            baseline_value=float(fp16_base),
            seed=42,
            decision=decision,
            notes=notes,
        )

    print(
        json.dumps(
            {
                "status": "ok",
                "items": len(items),
                "items_sha256": items_sha,
                "gpu": summary_obj["gpu_name"],
                "summaries": summary_obj["summaries"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
