"""Stage 0-2 Live Prior-Art Check for Study 2 GPU Flagship Candidates (G1, G2, G3)."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402

CANDIDATES = [
    {
        "id": "G1",
        "slug": "quantization-abstention-collapse",
        "title": "Quantization-Induced Epistemic Abstention Collapse in Open-Weight LLMs (FP16 vs. INT8 vs. NF4)",
        "domain": "AI/ML Safety, Quantization & Calibration",
        "popularity_tier": "high",
        "conventional_assumption": "4-bit NF4 and 8-bit quantization preserve near-FP16 benchmark accuracy on MMLU/GSM8K, so quantized open-weight models are drop-in safe replacements for FP16.",
        "bit_flip_spark": "Standard QA benchmarks only test answerable questions; 4-bit quantization compresses tail-logit margins and selectively degrades epistemic abstention ('I don't know') on unanswerable/false-premise prompts long before answerable accuracy drops.",
        "falsifiable_H1": "Across open-weight instruct LLMs (1.5B-7B), NF4 4-bit quantization reduces selective abstention F1 on matched unanswerable controls by >10 percentage points relative to FP16 even when answerable accuracy changes by <3 percentage points.",
        "null_H0": "Quantization degrades answerable and unanswerable calibration symmetrically (<3 pp abstention divergence).",
        "negative_control": "Matched answerable trivia/reasoning subset from the exact same templates + zero-temperature FP16 baseline.",
        "midterm_pilot_gpu": "Load Qwen/Qwen2.5-1.5B-Instruct on Colab T4 in FP16 vs. 4-bit NF4 (bitsandbytes) and evaluate 20 answerable + 20 unanswerable prompts.",
        "prior_art_queries": [
            "quantization LLM abstention refusal calibration unanswerable",
            "4-bit NF4 quantization hallucination uncertainty open weight LLM",
        ],
    },
    {
        "id": "G2",
        "slug": "esm2-dark-target-cliffs",
        "title": "ESM-2 Protein Embedding Drift vs. Sequence Identity for Predicting ChEMBL 37 Activity Cliffs & Low-pLDDT Dark-Target Variance",
        "domain": "Computational Structural Biology & Cheminformatics",
        "popularity_tier": "low",
        "conventional_assumption": "Target family sequence identity and Morgan fingerprint Tanimoto similarity suffice to explain assay variance and cross-target ligand transfer in ChEMBL.",
        "bit_flip_spark": "Combining ESM-2 (650M) protein language model embeddings with AlphaFold v6 pLDDT disorder fractions reveals binding-regime shifts across dark human targets lacking experimental PDB structures.",
        "falsifiable_H1": "ESM-2 embedding distance + AlphaFold pLDDT disorder fraction predicts cross-target bioactivity variance in ChEMBL 37 better than sequence-identity + physicochemical baselines (AUROC lift >= 0.04, q < 0.05).",
        "null_H0": "ESM-2 embeddings add zero out-of-sample predictive lift over sequence identity + protein length + assay type.",
        "negative_control": "Target-shuffled ESM-2 embeddings + cell-based phenotypic assays where pocket structure should not govern variance identically.",
        "midterm_pilot_gpu": "Run facebook/esm2_t33_650M_UR50D forward embedding extraction on Colab T4 for 40 human ChEMBL/UniProt sequences and verify embedding norm + latency.",
        "prior_art_queries": [
            "ESM-2 ChEMBL activity cliffs AlphaFold pLDDT dark proteome",
            "protein language model embedding bioactivity assay variance ChEMBL",
        ],
    },
    {
        "id": "G3",
        "slug": "ratchet-ood-goodhart-collapse",
        "title": "Goodhart Out-of-Distribution Collapse in Autonomous Single-Metric Optimization Ratchets",
        "domain": "Autonomous AI Research Methodology & ML Generalization",
        "popularity_tier": "medium",
        "conventional_assumption": "Karpathy-style commit/reset ratchets on a fixed validation split monotonically yield stronger, more generalizable models as long as the evaluator script is locked.",
        "bit_flip_spark": "Even with an immutable validation evaluator, greedy ratchet acceptance over 30-50 steps accumulates subtle validation overfitting and brittleness under controlled covariate/label shift unless penalized by held-out OOD or simplicity gates.",
        "falsifiable_H1": "Unconstrained single-split validation ratchets exhibit significantly larger OOD accuracy drop under CIFAR-10-C/synthetic corruption shifts than simplicity- or dual-split-gated ratchets matched for compute budget (p < 0.05, 5 seeds).",
        "null_H0": "Validation-ratcheted architectures generalize identically to OOD corruptions regardless of dual-split or simplicity regularization.",
        "negative_control": "Clean in-distribution held-out test accuracy + random-search baseline matched on total GPU training minutes.",
        "midterm_pilot_gpu": "Run a 3-arm mini PyTorch ResNet/CNN ratchet pilot (5 steps on CIFAR-10 + Gaussian noise OOD test) on Colab T4.",
        "prior_art_queries": [
            "Goodhart overfitting validation set iterative optimization ratchet OOD",
            "autoresearch validation overfitting held-out OOD generalization",
        ],
    },
]


async def main() -> None:
    out_dir = REPO_ROOT / "meta_research" / "gpu_flagship_tournament"
    out_dir.mkdir(parents=True, exist_ok=True)
    enriched = []
    for c in CANDIDATES:
        hits = []
        for q in c["prior_art_queries"]:
            oa = await lab_core.search_openalex_async(q, max_results=3, from_year=2023)
            arx = await lab_core.search_arxiv_async(q, max_results=3)
            for item in oa.get("results", []):
                hits.append({"api": "openalex", "year": item.get("year"), "doi": item.get("doi"), "title": item.get("title")})
            for item in arx.get("results", []):
                hits.append({"api": "arxiv", "published": item.get("published", "")[:10], "arxiv_id": item.get("arxiv_id"), "title": item.get("title")})
        c_copy = dict(c)
        c_copy["prior_art_hits"] = hits
        enriched.append(c_copy)
        print(f"{c['id']}: {len(hits)} live prior-art hits checked")

    (out_dir / "candidates.json").write_text(json.dumps(enriched, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
