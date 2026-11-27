"""Resilient Colab GPU sweep runner with session cleanup, CU cap guard, and auto-parsing."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
VENV_PY = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
COLAB_BRIDGE = REPO_ROOT / "tools" / "colab_gpu.py"
RUN_GPU_EVAL = STUDY_DIR / "experiments" / "run_gpu_eval.py"
PARSE_LOG = STUDY_DIR / "experiments" / "parse_colab_log.py"

BASELINE_CUS = 390.16
MAX_STUDY2_CUS = 22.0
TRANSIENT_RE = re.compile(
    r"Service Unavailable|ConnectionError|Network is unreachable|Connection was lost|TimeoutError|RemoteDisconnected",
    re.IGNORECASE,
)


def _check_usage() -> tuple[float, int]:
    proc = subprocess.run([str(VENV_PY), str(COLAB_BRIDGE), "usage"], capture_output=True, text=True, timeout=60)
    txt = proc.stdout + "\n" + proc.stderr
    m_bal = re.search(r"Current balance:\s*([0-9.]+)", txt)
    m_act = re.search(r"Active assignments:\s*(\d+)", txt)
    bal = float(m_bal.group(1)) if m_bal else -1.0
    act = int(m_act.group(1)) if m_act else -1
    return bal, act


def _stop_all_sessions() -> None:
    proc = subprocess.run([str(VENV_PY), str(COLAB_BRIDGE), "sessions"], capture_output=True, text=True, timeout=60)
    for m in re.finditer(r"\[(run-[a-z0-9]+)\]", proc.stdout + "\n" + proc.stderr):
        sid = m.group(1)
        print(f"[launcher] Stopping lingering session {sid}...", flush=True)
        subprocess.run([str(VENV_PY), str(COLAB_BRIDGE), "stop", "--name", sid], capture_output=True, text=True, timeout=60)


def main() -> int:
    parser = argparse.ArgumentParser(description="Resilient GPU sweep launcher for Study 2.")
    parser.add_argument("--run-prefix", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--awq", required=True)
    parser.add_argument("--mode", choices=["pilot", "full", "ablation_zeroshot"], default="full")
    parser.add_argument("--precisions", default="fp16,int8,nf4,awq")
    parser.add_argument("--max-new-tokens", type=int, default=160)
    parser.add_argument("--timeout", type=int, default=1200)
    parser.add_argument("--out-items", required=True)
    parser.add_argument("--out-summary", required=True)
    args = parser.parse_args()

    bal, act = _check_usage()
    spent = BASELINE_CUS - bal if bal > 0 else 0.0
    print(f"[launcher] Pre-check: balance={bal:.2f} CUs, study2_spent={spent:.2f}/{MAX_STUDY2_CUS:.1f}, active={act}", flush=True)
    if bal > 0 and spent >= MAX_STUDY2_CUS:
        print(f"[launcher] ABORT: cumulative Study 2 spend {spent:.2f} >= cap {MAX_STUDY2_CUS:.1f}", flush=True)
        return 2
    if act > 0:
        _stop_all_sessions()

    ladder = [("L4", 8), ("A100", 16), ("L4", 8), ("H100", 16), ("A100", 16)]
    logs_dir = STUDY_DIR / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    for attempt_idx, (gpu, bs) in enumerate(ladder, start=1):
        log_path = logs_dir / f"{args.run_prefix}_{gpu.lower()}_{attempt_idx}.log"
        rel_log = log_path.relative_to(REPO_ROOT)
        cmd_str = (
            f".venv\\Scripts\\python.exe tools/colab_gpu.py run --gpu {gpu} --timeout {args.timeout} "
            f"studies/2026-11-26_quantization-abstention-collapse/experiments/run_gpu_eval.py "
            f"-- --model {args.model} --awq {args.awq} "
            f"--precisions {args.precisions} --mode {args.mode} --batch-size {bs} "
            f"--max-new-tokens {args.max_new_tokens} > {rel_log} 2>&1"
        )
        print(f"[launcher] Attempt {attempt_idx}/{len(ladder)}: GPU={gpu} bs={bs} -> {log_path.name}", flush=True)
        proc = subprocess.run(["cmd", "/c", cmd_str], cwd=str(REPO_ROOT))
        if proc.returncode == 0:
            raw = log_path.read_text(encoding="utf-8", errors="replace")
            if "SUMMARY_JSON:" in raw:
                bal_after, act_after = _check_usage()
                print(f"[launcher] SUCCESS on {gpu}: balance={bal_after:.2f} CUs, active={act_after}", flush=True)
                if act_after > 0:
                    _stop_all_sessions()
                parse_cmd = [
                    str(VENV_PY),
                    str(PARSE_LOG),
                    "--log",
                    str(log_path),
                    "--out-items",
                    args.out_items,
                    "--out-summary",
                    args.out_summary,
                    "--run-prefix",
                    args.run_prefix,
                    "--command-note",
                    f"colab_gpu.py run --gpu {gpu} --timeout {args.timeout} run_gpu_eval.py --model {args.model} --mode {args.mode}",
                ]
                p_res = subprocess.run(parse_cmd, cwd=str(REPO_ROOT))
                return p_res.returncode

        _stop_all_sessions()
        log_txt = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
        if TRANSIENT_RE.search(log_txt):
            print(f"[launcher] Transient error on {gpu} (attempt {attempt_idx}); backing off 15s...", flush=True)
            time.sleep(15)
            continue

        print(f"[launcher] Non-transient error on {gpu}; inspect {log_path}", flush=True)
        return 1

    print("[launcher] All 5 GPU attempts failed with transient errors.", flush=True)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
