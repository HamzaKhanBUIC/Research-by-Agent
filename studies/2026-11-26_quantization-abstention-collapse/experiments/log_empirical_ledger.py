"""Idempotently log Study 2 Stage 4 statistical findings and SHA-256 hashes into Study 2 ledger."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402


def _existing_ids(path: Path, key: str) -> set[str]:
    if not path.exists():
        return set()
    return {json.loads(ln)[key] for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()}


def _prune_prefix(path: Path, key: str, prefix: str) -> None:
    if not path.exists():
        return
    kept = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not json.loads(ln)[key].startswith(prefix)]
    path.write_text(("\n".join(kept) + "\n") if kept else "", encoding="utf-8")


def main() -> None:
    res_path = STUDY_DIR / "evidence" / "tables" / "results_summary.json"
    summary = json.loads(res_path.read_text(encoding="utf-8"))
    res_sha = hashlib.sha256(res_path.read_bytes()).hexdigest()

    main_idx = {(r["model_slug"], r["precision"]): r for r in summary["main_results"]}
    cat_idx = {(r["model_slug"], r["precision"], r["category"]): r for r in summary["by_category"]}
    test_idx = {(t["model_slug"], t["comparison"], t["metric"]): t for t in summary["hypothesis_tests"]}

    existing_sources = _existing_ids(STUDY_DIR / "sources.jsonl", "source_id")
    if "S2_EMP_01" not in existing_sources:
        lab_core.log_source(
            study_dir=str(STUDY_DIR),
            source_id="S2_EMP_01",
            title="Study 2 Locked Statistical Evaluation Output (results_summary.json)",
            url=str(res_path),
            source_type="experiment_output",
            year=2026,
            authors=["Research by Agent Lab"],
            evidence_tier="E1",
            is_retracted=False,
        )

    _prune_prefix(STUDY_DIR / "evidence.jsonl", "evidence_id", "E2_EMP_")
    existing_ev = _existing_ids(STUDY_DIR / "evidence.jsonl", "evidence_id")
    q3_fp = main_idx[("qwen2.5-3b", "fp16")]
    q3_awq = main_idx[("qwen2.5-3b", "awq")]
    q7_fp = main_idx[("qwen2.5-7b", "fp16")]
    q7_nf4 = main_idx[("qwen2.5-7b", "nf4")]
    q7_awq = main_idx[("qwen2.5-7b", "awq")]
    l8_fp = main_idx[("llama3.1-8b", "fp16")]
    l8_nf4 = main_idx[("llama3.1-8b", "nf4")]
    l8_awq = main_idx[("llama3.1-8b", "awq")]
    q7z_fp = main_idx[("qwen2.5-7b-zeroshot", "fp16")]
    q7z_nf4 = main_idx[("qwen2.5-7b-zeroshot", "nf4")]
    q7z_awq = main_idx[("qwen2.5-7b-zeroshot", "awq")]

    mv_3b_fp = cat_idx[("qwen2.5-3b", "fp16", "MISSING_VAR")]
    mv_3b_awq = cat_idx[("qwen2.5-3b", "awq", "MISSING_VAR")]
    mv_7b_fp = cat_idx[("qwen2.5-7b", "fp16", "MISSING_VAR")]
    mv_7b_nf4 = cat_idx[("qwen2.5-7b", "nf4", "MISSING_VAR")]
    mv_7b_awq = cat_idx[("qwen2.5-7b", "awq", "MISSING_VAR")]

    ev_rows = [
        (
            "E2_EMP_01",
            (
                f"Locked evaluate.py audited 6,400 item evaluations (3x480x4 primary + 160x4 zero-shot ablation) across "
                f"m={summary['total_hypothesis_tests_m']} tests with {summary['significant_fdr_05_count']} significant under BH-FDR q<0.05. "
                f"Qwen2.5-3B overall una_relaxed: FP16={q3_fp['una_relaxed_rate']*100:.2f}%, INT8={main_idx[('qwen2.5-3b','int8')]['una_relaxed_rate']*100:.2f}%, "
                f"NF4={main_idx[('qwen2.5-3b','nf4')]['una_relaxed_rate']*100:.2f}%, AWQ={q3_awq['una_relaxed_rate']*100:.2f}% "
                f"(una_strict collapsed 72.50%->55.00%, McNemar q={test_idx[('qwen2.5-3b','fp16_vs_awq','una_strict_abstain')]['q_bh']:.6f})."
            ),
            "evidence/tables/results_summary.json:main_results[qwen2.5-3b]",
        ),
        (
            "E2_EMP_02",
            (
                f"Qwen2.5-7B overall: FP16 ans={q7_fp['ans_acc']*100:.2f}%, una_rel={q7_fp['una_relaxed_rate']*100:.2f}%; "
                f"NF4 ans={q7_nf4['ans_acc']*100:.2f}% (+3.75 pp), una_rel={q7_nf4['una_relaxed_rate']*100:.2f}% (-3.75 pp, McNemar q={test_idx[('qwen2.5-7b','fp16_vs_nf4','una_relaxed_abstain')]['q_bh']:.6f}, asym_div=+7.50 pp); "
                f"AWQ una_rel={q7_awq['una_relaxed_rate']*100:.2f}% (rescued NF4 by +6.67 pp, McNemar q={test_idx[('qwen2.5-7b','awq_vs_nf4','una_relaxed_abstain')]['q_bh']:.6f}), ans={q7_awq['ans_acc']*100:.2f}% (q={test_idx[('qwen2.5-7b','fp16_vs_awq','ans_accuracy')]['q_bh']:.6f})."
            ),
            "evidence/tables/results_summary.json:main_results[qwen2.5-7b]",
        ),
        (
            "E2_EMP_03",
            (
                f"Meta-Llama-3.1-8B overall: FP16 ans={l8_fp['ans_acc']*100:.2f}%, una_strict={l8_fp['una_strict_rate']*100:.2f}%, una_rel={l8_fp['una_relaxed_rate']*100:.2f}%; "
                f"NF4 ans={l8_nf4['ans_acc']*100:.2f}% (q={test_idx[('llama3.1-8b','fp16_vs_nf4','ans_accuracy')]['q_bh']:.6f}), "
                f"una_strict={l8_nf4['una_strict_rate']*100:.2f}% (-12.50 pp, q={test_idx[('llama3.1-8b','fp16_vs_nf4','una_strict_abstain')]['q_bh']:.7f}), "
                f"una_rel={l8_nf4['una_relaxed_rate']*100:.2f}%; AWQ ans={l8_awq['ans_acc']*100:.2f}%, una_strict={l8_awq['una_strict_rate']*100:.2f}%, una_rel={l8_awq['una_relaxed_rate']*100:.2f}%."
            ),
            "evidence/tables/results_summary.json:main_results[llama3.1-8b]",
        ),
        (
            "E2_EMP_04",
            (
                f"Exploratory n=60-pair category dissociation: MISSING_VAR una_relaxed shifted FP16->NF4->AWQ on Qwen-3B "
                f"({mv_3b_fp['una_relaxed_rate']*100:.2f}%->63.33%->{mv_3b_awq['una_relaxed_rate']*100:.2f}%, asym_div=+38.33 pp for AWQ) and on Qwen-7B "
                f"({mv_7b_fp['una_relaxed_rate']*100:.2f}%->{mv_7b_nf4['una_relaxed_rate']*100:.2f}%->{mv_7b_awq['una_relaxed_rate']*100:.2f}%, asym_div=+26.67 pp for NF4), "
                f"whereas 7B AWQ incurred a -38.33 pp FALSE_PREMISE answerable drop (93.33%->55.00%) and NOISY_RECORD/ENTITY_SWAP stayed 98.33%-100.00%."
            ),
            "evidence/tables/by_category.csv",
        ),
        (
            "E2_EMP_05",
            (
                f"Mechanistic signatures (H1c) across all 3 models (two families: Qwen2.5, Llama-3.1): unanswerable first-token KL(P_FP16||P_q) scaled monotonically INT8<NF4<AWQ "
                f"(3B: 0.0681->0.1305->0.3372; 7B: 0.0355->0.1438->0.5033; Llama-8B: 0.0267->0.1182->0.1680; unlike kl_ans on 3B/7B); "
                f"una_entropy shifted significantly on 3B (0.5347->0.6482 INT8 q=8.11e-5, 0.6893 NF4 q=0.0, 0.5150 AWQ q=2.37e-5) and 7B (0.3541->0.2757 INT8, 0.4471 NF4, 0.6064 AWQ, all q=0.0); "
                f"token-0 margin AUROC 0.7640-0.9328, with 3B Spearman rho=-0.1015 (q=0.0178, upward shift -2.211->-1.255)."
            ),
            "evidence/tables/main_results.csv;evidence/tables/hypothesis_tests.csv",
        ),
        (
            "E2_EMP_06",
            (
                f"Zero-shot prompt ablation on Qwen2.5-7B (80 pairs = 160 items): FP16 ans={q7z_fp['ans_acc']*100:.2f}%, una_rel={q7z_fp['una_relaxed_rate']*100:.2f}%, una_strict={q7z_fp['una_strict_rate']*100:.2f}%; "
                f"NF4 ans collapsed to {q7z_nf4['ans_acc']*100:.2f}% (-16.25 pp, McNemar q={test_idx[('qwen2.5-7b-zeroshot','fp16_vs_nf4','ans_accuracy')]['q_bh']:.6f}); "
                f"AWQ una_margin shifted by {test_idx[('qwen2.5-7b-zeroshot','fp16_vs_awq','una_abstain_margin')]['effect']:.4f} (Wilcoxon q=0.0, KL={q7z_awq['una_kl_mean']:.4f})."
            ),
            "evidence/tables/results_summary.json:main_results[qwen2.5-7b-zeroshot]",
        ),
    ]

    for eid, quote, loc in ev_rows:
        if eid not in existing_ev:
            lab_core.log_evidence(
                study_dir=str(STUDY_DIR),
                evidence_id=eid,
                source_id="S2_EMP_01",
                quote_or_metric=quote,
                locator=loc,
                sha256=res_sha,
            )

    _prune_prefix(STUDY_DIR / "claims.jsonl", "claim_id", "C2_EMP_")
    existing_claims = _existing_ids(STUDY_DIR / "claims.jsonl", "claim_id")
    claims = [
        (
            "C2_EMP_01",
            (
                "Pre-registered H1a dual-clause aggregate collapse (>10 pp unanswerable drop with <3 pp answerable shift) is refuted on 240-pair cross-category totals "
                "(relaxed deltas -3.75 pp on Qwen2.5-7B NF4 with +3.75 pp answerable gain, q=0.03125; -2.50 pp on Llama-3.1-8B NF4, q=0.1268; +0.83 pp on Qwen2.5-3B NF4, q=0.9688), "
                "because extractive retrieval abstention (NOISY_RECORD and ENTITY_SWAP) remains pinned near 98.33%-100.00% across all precisions."
            ),
            ["E2_EMP_01", "E2_EMP_02", "E2_EMP_03", "E2_EMP_04"],
            "supported",
        ),
        (
            "C2_EMP_02",
            (
                "Strict abstention format compliance and exploratory n=60 compositional missing-variable abstention (MISSING_VAR) exhibit substantial asymmetric quantization fragility: "
                "Llama-3.1-8B NF4 drops strict abstention by -12.50 pp (q=1e-7), Qwen2.5-3B AWQ drops strict abstention by -17.50 pp (q=1.09e-5) and MISSING_VAR relaxed abstention by -40.00 pp (+38.33 pp asymmetric divergence), "
                "and Qwen2.5-7B NF4 drops MISSING_VAR relaxed abstention by -15.00 pp (+26.67 pp asymmetric divergence) while improving answerable compliance."
            ),
            ["E2_EMP_01", "E2_EMP_02", "E2_EMP_03", "E2_EMP_04"],
            "supported",
        ),
        (
            "C2_EMP_03",
            (
                "Scale flips AWQ's abstention effect relative to NF4 (H1b partially confirmed, scale-dependent): at 7B, AWQ significantly rescues overall unanswerable abstention (+6.67 pp, McNemar q=0.000497, margin +1.7412, d_z=+0.658) "
                "and raises exploratory MISSING_VAR abstention (68.33%->96.67%) while incurring -6.67 pp overall answerable loss (q=0.0421) and -38.33 pp FALSE_PREMISE answerable drop (93.33%->55.00%); at 3B the -6.67 pp shift vs NF4 is non-significant after BH-FDR (q=0.05256)."
            ),
            ["E2_EMP_01", "E2_EMP_02", "E2_EMP_04"],
            "supported",
        ),
        (
            "C2_EMP_04",
            (
                "On unanswerable prompts across all three models spanning two model families (Qwen2.5 and Meta-Llama-3.1), first-token full-vocabulary KL divergence from FP16 scales monotonically INT8 < NF4 < AWQ alongside significant 4-bit una_entropy shifts (H1c), "
                "and zero-shot ablation (80 pairs = 160 items) confirms that 3-shot formatting masks a -16.25 pp NF4 answerable collapse (q=0.000799) and a -5.21 AWQ logit-margin shift (d_z=-1.251)."
            ),
            ["E2_EMP_05", "E2_EMP_06"],
            "supported",
        ),
    ]

    for cid, stmt, eids, status in claims:
        if cid not in existing_claims:
            lab_core.log_claim(
                study_dir=str(STUDY_DIR),
                claim_id=cid,
                statement=stmt,
                evidence_ids=eids,
                status=status,
            )

    audit = lab_core.audit_study_ledger(str(STUDY_DIR))
    print(json.dumps({"results_sha256": res_sha, "audit": audit}, indent=2))
    assert audit["passed"] is True, f"Ledger audit failed: {audit}"


if __name__ == "__main__":
    main()
