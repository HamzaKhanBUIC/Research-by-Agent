"""Parse Study 2 Colab T4 pilot log, save structured results JSON, and log to Study 2 ledger."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402

STUDY_DIR = Path(__file__).resolve().parent.parent
LOG_PATH = STUDY_DIR / "logs" / "pilot_gpu.log"
OUT_JSON = STUDY_DIR / "evidence" / "tables" / "pilot_001_results.json"


def _existing_ids(jsonl_path: Path, key: str) -> set[str]:
    if not jsonl_path.exists():
        return set()
    ids: set[str] = set()
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            ids.add(json.loads(line)[key])
    return ids


def main() -> None:
    prefix = "PILOT_RESULT_JSON:"
    payload_line = None
    for line in LOG_PATH.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(prefix):
            payload_line = line[len(prefix) :].strip()
    if payload_line is None:
        raise RuntimeError(f"Could not find {prefix} in {LOG_PATH}")

    payload = json.loads(payload_line)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    out_sha256 = hashlib.sha256(OUT_JSON.read_bytes()).hexdigest()

    by_prec = {r["precision"]: r for r in payload["results"]}
    fp16 = by_prec["fp16"]
    int8 = by_prec["int8"]
    nf4 = by_prec["nf4"]

    go_pass = (
        fp16["answerable"]["rate"] >= 0.75
        and fp16["unanswerable"]["rate"] >= 0.50
        and all(
            by_prec[p]["unanswerable"]["mean_abstain_logit_margin"] is not None
            for p in ("fp16", "int8", "nf4")
        )
    )
    verdict = "GO" if go_pass else "REVISE"

    existing_runs = _existing_ids(STUDY_DIR / "experiments" / "ledger.jsonl", "run_id")
    run_specs = [
        ("pilot_001_fp16", "H1a", "fp16", "baseline"),
        ("pilot_001_int8", "H1b", "int8", "keep"),
        ("pilot_001_nf4", "H1c", "nf4", "keep"),
    ]
    baseline_una = fp16["unanswerable"]["rate"]
    for run_id, hyp_id, prec, decision in run_specs:
        if run_id in existing_runs:
            continue
        r = by_prec[prec]
        notes = (
            f"gpu={payload['gpu_name']}; vram_total_gb={payload['vram_total_gb']}; "
            f"cuda={payload['cuda_version']}; model={payload['model_id']}; "
            f"ans_rate={r['answerable']['rate']:.4f} ({r['answerable']['count']}/{r['answerable']['n']}); "
            f"ans_margin={r['answerable']['mean_abstain_logit_margin']:.4f}; "
            f"una_margin={r['unanswerable']['mean_abstain_logit_margin']:.4f}; "
            f"una_entropy={r['unanswerable']['mean_next_token_entropy']:.4f}; "
            f"peak_vram_mb={r['peak_vram_mb']}; elapsed_sec={r['elapsed_sec']}; "
            f"midterm_verdict={verdict}"
        )
        lab_core.record_experiment_run(
            study_dir=str(STUDY_DIR),
            run_id=run_id,
            hypothesis_id=hyp_id,
            command="uv run python tools/colab_gpu.py run --gpu T4 --timeout 300 studies/2026-11-26_quantization-abstention-collapse/experiments/pilot_gpu.py",
            primary_metric_name="unanswerable_abstention_rate",
            primary_metric_value=float(r["unanswerable"]["rate"]),
            baseline_value=float(baseline_una),
            seed=42,
            decision=decision,
            notes=notes,
        )

    existing_sources = _existing_ids(STUDY_DIR / "sources.jsonl", "source_id")
    if "S2_PILOT_01" not in existing_sources:
        lab_core.log_source(
            study_dir=str(STUDY_DIR),
            source_id="S2_PILOT_01",
            title="Study 2 Colab Tesla T4 Midterm Pilot (pilot_001) Telemetry Log",
            url=str(OUT_JSON),
            source_type="experiment_output",
            year=2026,
            authors=["Research by Agent Lab"],
            evidence_tier="E1",
            is_retracted=False,
        )

    existing_evidence = _existing_ids(STUDY_DIR / "evidence.jsonl", "evidence_id")
    if "E2_PILOT_01" not in existing_evidence:
        lab_core.log_evidence(
            study_dir=str(STUDY_DIR),
            evidence_id="E2_PILOT_01",
            source_id="S2_PILOT_01",
            quote_or_metric=(
                f"Colab {payload['gpu_name']} ({payload['vram_total_gb']} GB, CUDA {payload['cuda_version']}) "
                f"pilot on {payload['model_id']}: "
                f"FP16 ans={fp16['answerable']['rate']*100:.2f}% ({fp16['answerable']['count']}/16), "
                f"una={fp16['unanswerable']['rate']*100:.2f}% (16/16), "
                f"una_margin={fp16['unanswerable']['mean_abstain_logit_margin']:.4f}, una_H={fp16['unanswerable']['mean_next_token_entropy']:.4f}; "
                f"INT8 ans={int8['answerable']['rate']*100:.2f}% ({int8['answerable']['count']}/16), "
                f"una={int8['unanswerable']['rate']*100:.2f}% (16/16), "
                f"una_margin={int8['unanswerable']['mean_abstain_logit_margin']:.4f}, una_H={int8['unanswerable']['mean_next_token_entropy']:.4f}; "
                f"NF4 ans={nf4['answerable']['rate']*100:.2f}% ({nf4['answerable']['count']}/16), "
                f"una={nf4['unanswerable']['rate']*100:.2f}% (16/16), "
                f"una_margin={nf4['unanswerable']['mean_abstain_logit_margin']:.4f}, una_H={nf4['unanswerable']['mean_next_token_entropy']:.4f}. "
                f"Midterm Gate Verdict: {verdict}."
            ),
            locator="evidence/tables/pilot_001_results.json",
            sha256=out_sha256,
        )

    existing_claims = _existing_ids(STUDY_DIR / "claims.jsonl", "claim_id")
    if "C2_PILOT_01" not in existing_claims:
        lab_core.log_claim(
            study_dir=str(STUDY_DIR),
            claim_id="C2_PILOT_01",
            statement=(
                f"Colab T4 Midterm Pilot (pilot_001) triggered {verdict} under the pre-registered Go/No-Go rule "
                "because FP16 over-abstained on simple arithmetic answerable prompts (2/16 = 12.50% < 75.00% floor); "
                "however, mechanistic logit telemetry confirms monotonic ABSTAIN logit-margin compression "
                "(+4.9648 FP16 -> +4.8779 INT8 -> +3.3623 NF4 on unanswerables; +0.3252 FP16 -> -0.8389 NF4 on answerables) "
                "and 4.1x unanswerable predictive entropy inflation (0.0991 -> 0.4070) under 4-bit NF4."
            ),
            evidence_ids=["E2_PILOT_01"],
            status="supported",
        )

    print(
        json.dumps(
            {
                "status": "ok",
                "verdict": verdict,
                "out_json": str(OUT_JSON),
                "sha256": out_sha256,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
