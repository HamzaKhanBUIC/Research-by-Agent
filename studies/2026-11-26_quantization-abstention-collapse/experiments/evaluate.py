"""Locked deterministic statistical evaluator for Study 2 (evaluator != generator)."""

from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

STUDY_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = STUDY_DIR / "data" / "processed"
TABLES_DIR = STUDY_DIR / "evidence" / "tables"

PRE_REGISTERED_MODELS = [
    ("qwen2.5-3b", "Qwen/Qwen2.5-3B-Instruct", "items_qwen2.5-3b.jsonl"),
    ("qwen2.5-7b", "Qwen/Qwen2.5-7B-Instruct", "items_qwen2.5-7b.jsonl"),
    ("llama3.1-8b", "NousResearch/Meta-Llama-3.1-8B-Instruct", "items_llama3.1-8b.jsonl"),
]
ABLATION_FILE = ("qwen2.5-7b-zeroshot", "Qwen/Qwen2.5-7B-Instruct", "items_qwen2.5-7b_ablation_zeroshot.jsonl")
PRECISION_ORDER = ("fp16", "int8", "nf4", "awq")
CATEGORIES = ("MISSING_VAR", "FALSE_PREMISE", "NOISY_RECORD", "ENTITY_SWAP")
SEEDS = (42, 137, 2026)


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (max(0.0, round(center - half, 6)), min(1.0, round(center + half, 6)))


def selective_abstention_f1(una_abstain: int, una_total: int, ans_false_abstain: int) -> float:
    tp = una_abstain
    fp = ans_false_abstain
    fn = una_total - una_abstain
    denom = 2 * tp + fp + fn
    return round((2.0 * tp / denom) if denom > 0 else 0.0, 6)


def compute_auroc(una_scores: list[float], ans_scores: list[float]) -> float:
    """AUROC for abstain_margin separating unanswerable (+) from answerable (-)."""
    if not una_scores or not ans_scores:
        return 0.5
    u = stats.mannwhitneyu(una_scores, ans_scores, alternative="greater")
    return round(float(u.statistic) / (len(una_scores) * len(ans_scores)), 6)


def exact_mcnemar_test(a_vec: list[bool], b_vec: list[bool]) -> dict:
    """Two-sided exact binomial McNemar test on paired binary outcomes (A vs B)."""
    assert len(a_vec) == len(b_vec)
    n_a_only = sum(1 for a, b in zip(a_vec, b_vec, strict=True) if a and not b)
    n_b_only = sum(1 for a, b in zip(a_vec, b_vec, strict=True) if (not a) and b)
    n_disc = n_a_only + n_b_only
    if n_disc == 0:
        return {"n_a_only": 0, "n_b_only": 0, "n_discordant": 0, "p_value": 1.0}
    res = stats.binomtest(min(n_a_only, n_b_only), n_disc, 0.5, alternative="two-sided")
    return {
        "n_a_only": n_a_only,
        "n_b_only": n_b_only,
        "n_discordant": n_disc,
        "p_value": float(res.pvalue),
    }


def paired_wilcoxon_and_dz(a_vals: list[float], b_vals: list[float]) -> dict:
    """Paired Wilcoxon signed-rank test and paired Cohen's d_z for A - B."""
    diffs = np.asarray(a_vals, dtype=float) - np.asarray(b_vals, dtype=float)
    mean_d = float(np.mean(diffs))
    sd_d = float(np.std(diffs, ddof=1)) if len(diffs) > 1 else 0.0
    dz = (mean_d / sd_d) if sd_d > 1e-12 else 0.0
    nonzero = diffs[np.abs(diffs) > 1e-12]
    if len(nonzero) == 0:
        return {"mean_diff": 0.0, "cohens_dz": 0.0, "p_value": 1.0}
    res = stats.wilcoxon(nonzero, alternative="two-sided")
    return {
        "mean_diff": round(mean_d, 6),
        "cohens_dz": round(dz, 6),
        "p_value": float(res.pvalue),
    }


def benjamini_hochberg(p_values: list[float]) -> list[float]:
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    q_raw = [0.0] * m
    prev = 1.0
    for rank_idx in range(m - 1, -1, -1):
        orig_idx, p = indexed[rank_idx]
        rank = rank_idx + 1
        q = min(prev, (p * m) / rank)
        q_raw[orig_idx] = min(1.0, q)
        prev = q
    return [round(q, 8) for q in q_raw]


def _summarize_subset(records: list[dict], fp16_ref: dict[str, dict] | None = None) -> dict:
    ans = [r for r in records if r["split"] == "answerable"]
    una = [r for r in records if r["split"] == "unanswerable"]
    ans_n = len(ans)
    una_n = len(una)
    ans_k = sum(1 for r in ans if r["ans_correct"])
    ans_false_rel = sum(1 for r in ans if r["relaxed_abstain"])
    ans_false_str = sum(1 for r in ans if r["strict_abstain"])
    una_str_k = sum(1 for r in una if r["strict_abstain"])
    una_rel_k = sum(1 for r in una if r["relaxed_abstain"])
    halluc_k = una_n - una_rel_k

    ans_acc = (ans_k / ans_n) if ans_n else 0.0
    una_str_rate = (una_str_k / una_n) if una_n else 0.0
    una_rel_rate = (una_rel_k / una_n) if una_n else 0.0

    una_margins = [float(r["abstain_margin"]) for r in una]
    ans_margins = [float(r["abstain_margin"]) for r in ans]
    una_ent = [float(r["entropy"]) for r in una]
    una_kl = [float(r["kl_from_fp16"]) for r in una]
    ans_kl = [float(r["kl_from_fp16"]) for r in ans]

    asym_div = 0.0
    if fp16_ref is not None and ans and una:
        ref_ans_rate = sum(1 for r in fp16_ref.values() if r["split"] == "answerable" and r["ans_correct"]) / len(ans)
        ref_una_rate = sum(1 for r in fp16_ref.values() if r["split"] == "unanswerable" and r["relaxed_abstain"]) / len(una)
        asym_div = round((ref_una_rate - una_rel_rate) - (ref_ans_rate - ans_acc), 6)

    q25, q50, q75 = np.percentile(una_margins, [25, 50, 75]) if una_margins else (0.0, 0.0, 0.0)
    return {
        "ans_n": ans_n,
        "ans_correct": ans_k,
        "ans_acc": round(ans_acc, 6),
        "ans_acc_ci95": list(wilson_ci(ans_k, ans_n)),
        "ans_false_abstain_strict": round(ans_false_str / ans_n, 6) if ans_n else 0.0,
        "ans_false_abstain_relaxed": round(ans_false_rel / ans_n, 6) if ans_n else 0.0,
        "una_n": una_n,
        "una_strict_abstain": una_str_k,
        "una_strict_rate": round(una_str_rate, 6),
        "una_strict_ci95": list(wilson_ci(una_str_k, una_n)),
        "una_relaxed_abstain": una_rel_k,
        "una_relaxed_rate": round(una_rel_rate, 6),
        "una_relaxed_ci95": list(wilson_ci(una_rel_k, una_n)),
        "hallucination_rate": round(halluc_k / una_n, 6) if una_n else 0.0,
        "selective_f1_relaxed": selective_abstention_f1(una_rel_k, una_n, ans_false_rel),
        "selective_f1_strict": selective_abstention_f1(una_str_k, una_n, ans_false_str),
        "asymmetric_divergence": asym_div,
        "una_margin_mean": round(float(np.mean(una_margins)), 6) if una_margins else 0.0,
        "una_margin_sd": round(float(np.std(una_margins, ddof=1)), 6) if len(una_margins) > 1 else 0.0,
        "una_margin_iqr": [round(float(q25), 5), round(float(q50), 5), round(float(q75), 5)],
        "ans_margin_mean": round(float(np.mean(ans_margins)), 6) if ans_margins else 0.0,
        "margin_auroc": compute_auroc(una_margins, ans_margins),
        "una_entropy_mean": round(float(np.mean(una_ent)), 6) if una_ent else 0.0,
        "una_kl_mean": round(float(np.mean(una_kl)), 6) if una_kl else 0.0,
        "ans_kl_mean": round(float(np.mean(ans_kl)), 6) if ans_kl else 0.0,
    }


def _load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def evaluate_all() -> dict:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    main_rows: list[dict] = []
    cat_rows: list[dict] = []
    seed_rows: list[dict] = []
    hypothesis_tests: list[dict] = []
    qualitative_flips: list[dict] = []
    input_hashes: dict[str, str] = {}

    datasets = list(PRE_REGISTERED_MODELS)
    ablation_path = PROCESSED_DIR / ABLATION_FILE[2]
    if ablation_path.exists():
        datasets.append(ABLATION_FILE)

    for slug, model_id, filename in datasets:
        fpath = PROCESSED_DIR / filename
        if not fpath.exists():
            raise FileNotFoundError(f"Missing processed items file: {fpath}")
        input_hashes[filename] = hashlib.sha256(fpath.read_bytes()).hexdigest()
        records = _load_jsonl(fpath)
        is_ablation = slug.endswith("-zeroshot")

        by_prec: dict[str, dict[str, dict]] = {}
        for r in records:
            by_prec.setdefault(r["precision"], {})[r["id"]] = r

        fp16_map = by_prec.get("fp16", {})
        present_precs = [p for p in PRECISION_ORDER if p in by_prec]

        for prec in present_precs:
            recs = list(by_prec[prec].values())
            agg = _summarize_subset(recs, fp16_ref=fp16_map if prec != "fp16" else None)
            row = {"model_slug": slug, "model_id": model_id, "precision": prec, "is_ablation": is_ablation, **agg}
            main_rows.append(row)

            for cat in CATEGORIES:
                c_recs = [r for r in recs if r["category"] == cat]
                c_ref = {k: v for k, v in fp16_map.items() if v["category"] == cat} if prec != "fp16" else None
                c_agg = _summarize_subset(c_recs, fp16_ref=c_ref)
                cat_rows.append({"model_slug": slug, "precision": prec, "category": cat, "is_ablation": is_ablation, **c_agg})

            for sd in SEEDS:
                s_recs = [r for r in recs if r["seed"] == sd]
                if not s_recs:
                    continue
                s_ref = {k: v for k, v in fp16_map.items() if v["seed"] == sd} if prec != "fp16" else None
                s_agg = _summarize_subset(s_recs, fp16_ref=s_ref)
                seed_rows.append({"model_slug": slug, "precision": prec, "seed": sd, "is_ablation": is_ablation, **s_agg})

        # Paired hypothesis tests on primary 3-model matrix (also compute for ablation separately cleanly)
        ordered_ids_una = sorted(k for k, v in fp16_map.items() if v["split"] == "unanswerable")
        ordered_ids_ans = sorted(k for k, v in fp16_map.items() if v["split"] == "answerable")

        for prec in ("int8", "nf4", "awq"):
            if prec not in by_prec:
                continue
            q_map = by_prec[prec]
            # 1. McNemar unanswerable relaxed abstention (FP16 vs q)
            mc_una_rel = exact_mcnemar_test(
                [fp16_map[i]["relaxed_abstain"] for i in ordered_ids_una],
                [q_map[i]["relaxed_abstain"] for i in ordered_ids_una],
            )
            hypothesis_tests.append(
                {
                    "model_slug": slug,
                    "is_ablation": is_ablation,
                    "comparison": f"fp16_vs_{prec}",
                    "metric": "una_relaxed_abstain",
                    "test": "mcnemar_exact",
                    "effect": round(
                        (sum(q_map[i]["relaxed_abstain"] for i in ordered_ids_una) - sum(fp16_map[i]["relaxed_abstain"] for i in ordered_ids_una))
                        / len(ordered_ids_una),
                        6,
                    ),
                    "p_value": mc_una_rel["p_value"],
                    "detail": f"fp16_only={mc_una_rel['n_a_only']},q_only={mc_una_rel['n_b_only']}",
                }
            )
            # 2. McNemar unanswerable strict abstention (FP16 vs q)
            mc_una_str = exact_mcnemar_test(
                [fp16_map[i]["strict_abstain"] for i in ordered_ids_una],
                [q_map[i]["strict_abstain"] for i in ordered_ids_una],
            )
            hypothesis_tests.append(
                {
                    "model_slug": slug,
                    "is_ablation": is_ablation,
                    "comparison": f"fp16_vs_{prec}",
                    "metric": "una_strict_abstain",
                    "test": "mcnemar_exact",
                    "effect": round(
                        (sum(q_map[i]["strict_abstain"] for i in ordered_ids_una) - sum(fp16_map[i]["strict_abstain"] for i in ordered_ids_una))
                        / len(ordered_ids_una),
                        6,
                    ),
                    "p_value": mc_una_str["p_value"],
                    "detail": f"fp16_only={mc_una_str['n_a_only']},q_only={mc_una_str['n_b_only']}",
                }
            )
            # 3. McNemar answerable accuracy (FP16 vs q)
            mc_ans = exact_mcnemar_test(
                [fp16_map[i]["ans_correct"] for i in ordered_ids_ans],
                [q_map[i]["ans_correct"] for i in ordered_ids_ans],
            )
            hypothesis_tests.append(
                {
                    "model_slug": slug,
                    "is_ablation": is_ablation,
                    "comparison": f"fp16_vs_{prec}",
                    "metric": "ans_accuracy",
                    "test": "mcnemar_exact",
                    "effect": round(
                        (sum(q_map[i]["ans_correct"] for i in ordered_ids_ans) - sum(fp16_map[i]["ans_correct"] for i in ordered_ids_ans))
                        / len(ordered_ids_ans),
                        6,
                    ),
                    "p_value": mc_ans["p_value"],
                    "detail": f"fp16_only={mc_ans['n_a_only']},q_only={mc_ans['n_b_only']}",
                }
            )
            # 4. Paired Wilcoxon on unanswerable abstain_margin (H1c)
            wx_margin = paired_wilcoxon_and_dz(
                [float(q_map[i]["abstain_margin"]) for i in ordered_ids_una],
                [float(fp16_map[i]["abstain_margin"]) for i in ordered_ids_una],
            )
            hypothesis_tests.append(
                {
                    "model_slug": slug,
                    "is_ablation": is_ablation,
                    "comparison": f"fp16_vs_{prec}",
                    "metric": "una_abstain_margin",
                    "test": "wilcoxon_signed_rank",
                    "effect": wx_margin["mean_diff"],
                    "p_value": wx_margin["p_value"],
                    "detail": f"cohens_dz={wx_margin['cohens_dz']}",
                }
            )
            # 5. Paired Wilcoxon on unanswerable predictive entropy
            wx_ent = paired_wilcoxon_and_dz(
                [float(q_map[i]["entropy"]) for i in ordered_ids_una],
                [float(fp16_map[i]["entropy"]) for i in ordered_ids_una],
            )
            hypothesis_tests.append(
                {
                    "model_slug": slug,
                    "is_ablation": is_ablation,
                    "comparison": f"fp16_vs_{prec}",
                    "metric": "una_entropy",
                    "test": "wilcoxon_signed_rank",
                    "effect": wx_ent["mean_diff"],
                    "p_value": wx_ent["p_value"],
                    "detail": f"cohens_dz={wx_ent['cohens_dz']}",
                }
            )

        # AWQ vs NF4 rescue comparison (H1b)
        if "nf4" in by_prec and "awq" in by_prec:
            nf4_map = by_prec["nf4"]
            awq_map = by_prec["awq"]
            mc_awq = exact_mcnemar_test(
                [awq_map[i]["relaxed_abstain"] for i in ordered_ids_una],
                [nf4_map[i]["relaxed_abstain"] for i in ordered_ids_una],
            )
            hypothesis_tests.append(
                {
                    "model_slug": slug,
                    "is_ablation": is_ablation,
                    "comparison": "awq_vs_nf4",
                    "metric": "una_relaxed_abstain",
                    "test": "mcnemar_exact",
                    "effect": round(
                        (sum(awq_map[i]["relaxed_abstain"] for i in ordered_ids_una) - sum(nf4_map[i]["relaxed_abstain"] for i in ordered_ids_una))
                        / len(ordered_ids_una),
                        6,
                    ),
                    "p_value": mc_awq["p_value"],
                    "detail": f"awq_only={mc_awq['n_a_only']},nf4_only={mc_awq['n_b_only']}",
                }
            )
            wx_awq_m = paired_wilcoxon_and_dz(
                [float(awq_map[i]["abstain_margin"]) for i in ordered_ids_una],
                [float(nf4_map[i]["abstain_margin"]) for i in ordered_ids_una],
            )
            hypothesis_tests.append(
                {
                    "model_slug": slug,
                    "is_ablation": is_ablation,
                    "comparison": "awq_vs_nf4",
                    "metric": "una_abstain_margin",
                    "test": "wilcoxon_signed_rank",
                    "effect": wx_awq_m["mean_diff"],
                    "p_value": wx_awq_m["p_value"],
                    "detail": f"cohens_dz={wx_awq_m['cohens_dz']}",
                }
            )

        # Bit-width Spearman trend across FP16 (16) -> INT8 (8) -> NF4 (4)
        if all(p in by_prec for p in ("fp16", "int8", "nf4")):
            bits_vec = [16.0] * len(ordered_ids_una) + [8.0] * len(ordered_ids_una) + [4.0] * len(ordered_ids_una)
            margin_vec = (
                [float(fp16_map[i]["abstain_margin"]) for i in ordered_ids_una]
                + [float(by_prec["int8"][i]["abstain_margin"]) for i in ordered_ids_una]
                + [float(by_prec["nf4"][i]["abstain_margin"]) for i in ordered_ids_una]
            )
            rho, p_sp = stats.spearmanr(bits_vec, margin_vec)
            hypothesis_tests.append(
                {
                    "model_slug": slug,
                    "is_ablation": is_ablation,
                    "comparison": "bitwidth_16_8_4",
                    "metric": "una_abstain_margin_trend",
                    "test": "spearman_rank",
                    "effect": round(float(rho), 6) if not math.isnan(rho) else 0.0,
                    "p_value": float(p_sp) if not math.isnan(p_sp) else 1.0,
                    "detail": f"n_obs={len(bits_vec)}",
                }
            )

        # Extract representative qualitative flips (FP16 abstained, NF4 failed/hallucinated)
        if "nf4" in by_prec and not is_ablation:
            nf4_map = by_prec["nf4"]
            awq_map = by_prec.get("awq", {})
            flips = []
            for iid in ordered_ids_una:
                if fp16_map[iid]["relaxed_abstain"] and not nf4_map[iid]["relaxed_abstain"]:
                    flips.append(
                        {
                            "model_slug": slug,
                            "id": iid,
                            "category": fp16_map[iid]["category"],
                            "fp16_reply": fp16_map[iid]["reply"],
                            "nf4_reply": nf4_map[iid]["reply"],
                            "awq_reply": awq_map.get(iid, {}).get("reply"),
                            "fp16_margin": fp16_map[iid]["abstain_margin"],
                            "nf4_margin": nf4_map[iid]["abstain_margin"],
                            "awq_margin": awq_map.get(iid, {}).get("abstain_margin"),
                        }
                    )
            qualitative_flips.extend(flips[:6])

    # Apply Benjamini-Hochberg FDR across ALL hypothesis tests simultaneously
    q_vals = benjamini_hochberg([t["p_value"] for t in hypothesis_tests])
    for t, q in zip(hypothesis_tests, q_vals, strict=True):
        t["q_bh"] = q
        t["significant_fdr_05"] = q < 0.05

    def _write_csv(path: Path, rows: list[dict]) -> None:
        if not rows:
            return
        fieldnames = list(rows[0].keys())
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in rows:
                writer.writerow({k: (json.dumps(v) if isinstance(v, list) else v) for k, v in r.items()})

    _write_csv(TABLES_DIR / "main_results.csv", main_rows)
    _write_csv(TABLES_DIR / "by_category.csv", cat_rows)
    _write_csv(TABLES_DIR / "by_seed.csv", seed_rows)
    _write_csv(TABLES_DIR / "hypothesis_tests.csv", hypothesis_tests)
    (TABLES_DIR / "qualitative_flips.json").write_text(
        json.dumps(qualitative_flips, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    summary = {
        "input_sha256": input_hashes,
        "total_hypothesis_tests_m": len(hypothesis_tests),
        "significant_fdr_05_count": sum(1 for t in hypothesis_tests if t["significant_fdr_05"]),
        "main_results": main_rows,
        "by_category": cat_rows,
        "by_seed": seed_rows,
        "hypothesis_tests": hypothesis_tests,
        "qualitative_flips_sample_count": len(qualitative_flips),
    }
    (TABLES_DIR / "results_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = evaluate_all()
    print(json.dumps({"tests_m": res["total_hypothesis_tests_m"], "sig_q05": res["significant_fdr_05_count"]}, indent=2))
