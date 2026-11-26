"""Populate Study 2 verified prior-art sources, Elo tournament evidence, and initial claims."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402


def main() -> None:
    cand_path = REPO_ROOT / "meta_research" / "gpu_flagship_tournament" / "candidates.json"
    elo_path = REPO_ROOT / "meta_research" / "gpu_flagship_tournament" / "elo_results.json"

    g1_sources = [
        ("S2_LIT_01", "Know Your Limits: A Survey of Abstention in Large Language Models", "https://doi.org/10.1162/tacl_a_00754", "journal-article", 2025, ["et al."], "10.1162/tacl_a_00754", "E1"),
        ("S2_LIT_02", "Compression-Aware Abstention: Teaching LLMs to Refuse When KV-Compression Masks Remove Answer Evidence", "https://doi.org/10.18653/2026.groundlm-1.42", "conference", 2026, ["et al."], "10.18653/2026.groundlm-1.42", "E1"),
        ("S2_LIT_03", "Guardrail Erosion in Domain Fine-Tuned Large Language Models: A Paired Audit of Knowledge-Centric Abstention in Biomedical LLMs", "https://arxiv.org/abs/2611.08780", "preprint", 2026, ["et al."], "10.48550/arxiv.2611.08780", "E2"),
        ("S2_LIT_04", "Hallucination Is Linearly Decodable from Mid-Layer Hidden States in Quantized LLMs", "https://arxiv.org/abs/2606.02628", "preprint", 2026, ["et al."], "10.48550/arxiv.2606.02628", "E2"),
        ("S2_LIT_05", "AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration", "https://arxiv.org/abs/2306.00978", "preprint", 2023, ["Ji Lin", "et al."], None, "E2"),
        ("S2_ELO_01", "RBA-Lab Blind Pairwise Elo Tournament Results (Gemini 4 Carbon Medium Judge)", str(elo_path), "tournament_log", 2026, ["Research by Agent Lab"], None, "E1"),
    ]
    for sid, title, url, stype, yr, auths, doi, tier in g1_sources:
        lab_core.log_source(
            study_dir=str(STUDY_DIR),
            source_id=sid,
            title=title,
            url=url,
            source_type=stype,
            year=yr,
            authors=auths,
            doi=doi,
            evidence_tier=tier,
            is_retracted=False,
        )

    elo_data = json.loads(elo_path.read_text(encoding="utf-8"))
    standings = elo_data["standings"]
    ev_entries = [
        ("E2_LIT_01", "S2_LIT_01", "TACL 2025 survey defines abstention taxonomies across answerable vs. unanswerable queries.", "DOI 10.1162/tacl_a_00754"),
        ("E2_LIT_02", "S2_LIT_02", "GroundLM 2026 examines KV-compression masking (not weight quantization NF4/INT8).", "DOI 10.18653/2026.groundlm-1.42"),
        ("E2_LIT_03", "S2_LIT_04", "Mid-layer hidden states carry hallucination signals in quantized LLMs, motivating logit-margin probing.", "arXiv:2606.02628"),
        ("E2_ELO_01", "S2_ELO_01", f"Blind 6-match Carbon Elo tournament standings: {standings[0]['id']}={standings[0]['elo']}, {standings[1]['id']}={standings[1]['elo']}, {standings[2]['id']}={standings[2]['elo']}.", "meta_research/gpu_flagship_tournament/elo_results.json"),
    ]
    for eid, sid, quote, loc in ev_entries:
        lab_core.log_evidence(
            study_dir=str(STUDY_DIR),
            evidence_id=eid,
            source_id=sid,
            quote_or_metric=quote,
            locator=loc,
        )

    lab_core.log_claim(
        study_dir=str(STUDY_DIR),
        claim_id="C2_SELECT_01",
        statement="G1 (Quantization-Induced Epistemic Abstention Collapse) won the blind order-balanced Carbon Elo tournament (Elo=1258.41, 4-0 decisive) and addresses a live gap distinct from KV-compression and fine-tuning abstention literature.",
        evidence_ids=["E2_LIT_01", "E2_LIT_02", "E2_LIT_03", "E2_ELO_01"],
        status="supported",
    )
    assert cand_path.exists()
    print("Study 2 initial literature + Elo ledger populated.")


if __name__ == "__main__":
    main()
