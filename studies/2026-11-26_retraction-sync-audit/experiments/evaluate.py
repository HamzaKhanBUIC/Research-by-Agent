"""LOCKED EVALUATOR (Stage 3): Deterministic statistical audit over data/processed/."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Compute 95% Wilson score confidence interval for a binomial proportion."""
    if n <= 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (round(max(0.0, center - half), 6), round(min(1.0, center + half), 6))


def cliffs_delta(x: np.ndarray, y: np.ndarray) -> float:
    """Compute exact Cliff's delta effect size."""
    if len(x) == 0 or len(y) == 0:
        return 0.0
    diff = x[:, None] - y[None, :]
    return float((np.sum(diff > 0) - np.sum(diff < 0)) / (len(x) * len(y)))


def _broad_subject(raw_subject: str) -> str:
    s = (raw_subject or "").strip()
    if not s:
        return "Other"
    if "(BLS)" in s or "(HSC)" in s:
        return "Biomedicine & Life Sciences"
    if "(PHY)" in s or "(ENV)" in s:
        return "Physical, Earth & Comp. Sciences"
    if "(SOC)" in s or "(B/T)" in s or "(HUM)" in s:
        return "Social Sciences, Business & Humanities"
    return "Other"


def run_evaluation(study_dir: Path = STUDY_DIR, log_run: bool = True) -> dict[str, Any]:
    proc_dir = study_dir / "data" / "processed"
    tables_dir = study_dir / "evidence" / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)

    ret_df = pd.read_csv(proc_dir / "retracted_cohort.csv")
    nc1_df = pd.read_csv(proc_dir / "negative_control_cohort.csv")
    arx_path = proc_dir / "arxiv_shadow_matches.csv"
    arx_df = pd.read_csv(arx_path) if arx_path.exists() and arx_path.stat().st_size > 5 else pd.DataFrame()

    manifest = json.loads((study_dir / "data" / "manifest.json").read_text(encoding="utf-8"))

    ret_idx = ret_df[ret_df["oa_indexed"] == True].copy()  # noqa: E712
    ret_idx["is_missed"] = (~ret_idx["oa_is_retracted"].astype(bool)).astype(int)
    ret_idx["broad_subject"] = ret_idx["subject"].fillna("").apply(_broad_subject)

    nc1_idx = nc1_df[nc1_df["oa_indexed"] == True].copy()  # noqa: E712
    nc1_idx["is_false_pos"] = nc1_idx["oa_is_retracted"].astype(bool).astype(int)

    n_ret_sampled = int(len(ret_df))
    n_ret_indexed = int(len(ret_idx))
    k_missed = int(ret_idx["is_missed"].sum())
    miss_rate = k_missed / n_ret_indexed if n_ret_indexed else 0.0
    miss_ci = wilson_ci(k_missed, n_ret_indexed)

    n_nc1_sampled = int(len(nc1_df))
    n_nc1_indexed = int(len(nc1_idx))
    k_nc1_fp = int(nc1_idx["is_false_pos"].sum())
    nc1_fp_rate = k_nc1_fp / n_nc1_indexed if n_nc1_indexed else 0.0
    nc1_ci = wilson_ci(k_nc1_fp, n_nc1_indexed)

    # Stratified by year
    year_rows = []
    for yr in sorted(ret_df["retraction_year"].unique()):
        sub_all = ret_df[ret_df["retraction_year"] == yr]
        sub_idx = ret_idx[ret_idx["retraction_year"] == yr]
        k = int(sub_idx["is_missed"].sum())
        n = int(len(sub_idx))
        lo, hi = wilson_ci(k, n)
        year_rows.append(
            {
                "retraction_year": int(yr),
                "sampled": int(len(sub_all)),
                "indexed": n,
                "indexed_rate": round(n / len(sub_all), 4) if len(sub_all) else 0.0,
                "missed_count": k,
                "miss_rate": round(k / n, 4) if n else 0.0,
                "wilson_ci_low": round(lo, 4),
                "wilson_ci_high": round(hi, 4),
            }
        )
    by_year_df = pd.DataFrame(year_rows)
    by_year_df.to_csv(tables_dir / "by_year.csv", index=False)

    # Publisher heterogeneity (top publishers with n_indexed >= 30)
    pub_counts = ret_idx["publisher"].fillna("Unknown").value_counts()
    major_pubs = pub_counts[pub_counts >= 30].index.tolist()
    pub_rows = []
    for pub in major_pubs:
        sub = ret_idx[ret_idx["publisher"].fillna("Unknown") == pub]
        k = int(sub["is_missed"].sum())
        n = int(len(sub))
        lo, hi = wilson_ci(k, n)
        pub_rows.append(
            {
                "publisher": pub,
                "indexed": n,
                "missed_count": k,
                "miss_rate": round(k / n, 4),
                "wilson_ci_low": round(lo, 4),
                "wilson_ci_high": round(hi, 4),
            }
        )
    by_pub_df = pd.DataFrame(pub_rows).sort_values("miss_rate", ascending=False) if pub_rows else pd.DataFrame()
    by_pub_df.to_csv(tables_dir / "by_publisher.csv", index=False)

    # Broad subject stratification
    subj_rows = []
    for subj, sub in ret_idx.groupby("broad_subject"):
        k = int(sub["is_missed"].sum())
        n = int(len(sub))
        lo, hi = wilson_ci(k, n)
        subj_rows.append(
            {
                "broad_subject": subj,
                "indexed": n,
                "missed_count": k,
                "miss_rate": round(k / n, 4),
                "wilson_ci_low": round(lo, 4),
                "wilson_ci_high": round(hi, 4),
            }
        )
    by_subj_df = pd.DataFrame(subj_rows).sort_values("indexed", ascending=False)
    by_subj_df.to_csv(tables_dir / "by_subject.csv", index=False)

    # Pre-registered statistical tests
    rng = np.random.default_rng(42)

    # 1. H1a_vs_control (Fisher exact)
    _, p_h1a_ctrl = stats.fisher_exact([[k_missed, n_ret_indexed - k_missed], [k_nc1_fp, n_nc1_indexed - k_nc1_fp]])
    # 2. H1a_gt_5pct (One-sided binomial)
    p_h1a_binom = float(stats.binomtest(k_missed, n_ret_indexed, p=0.05, alternative="greater").pvalue)

    # 3. H1b_mann_whitney (days_since_retraction: missed < flagged)
    days_missed = ret_idx.loc[ret_idx["is_missed"] == 1, "days_since_retraction"].to_numpy(dtype=float)
    days_flagged = ret_idx.loc[ret_idx["is_missed"] == 0, "days_since_retraction"].to_numpy(dtype=float)
    if len(days_missed) > 0 and len(days_flagged) > 0:
        mw_days = stats.mannwhitneyu(days_missed, days_flagged, alternative="less")
        u_days = float(mw_days.statistic)
        p_h1b_mw = float(mw_days.pvalue)
        r_rb_days = 1.0 - (2.0 * u_days) / (len(days_missed) * len(days_flagged))
    else:
        u_days, p_h1b_mw, r_rb_days = 0.0, 1.0, 0.0

    # 4. H1b_spearman + NC-2 permutation
    y_missed = ret_idx["is_missed"].to_numpy()
    days_arr = ret_idx["days_since_retraction"].to_numpy(dtype=float)
    if len(np.unique(y_missed)) < 2:
        rho_recency, p_h1b_sp, p_perm_recency = 0.0, 1.0, 1.0
    else:
        rho_val, p_sp_val = stats.spearmanr(days_arr, y_missed)
        rho_recency = 0.0 if math.isnan(float(rho_val)) else float(rho_val)
        p_h1b_sp = 1.0 if math.isnan(float(p_sp_val)) else float(p_sp_val)
        obs_abs_rho = abs(rho_recency)
        perm_exceed_rho = 0
        for _ in range(1000):
            perm_y = rng.permutation(y_missed)
            pr, _ = stats.spearmanr(days_arr, perm_y)
            if not math.isnan(float(pr)) and abs(float(pr)) >= obs_abs_rho:
                perm_exceed_rho += 1
        p_perm_recency = (perm_exceed_rho + 1) / 1001.0

    # 5. H1c_publisher_chi2 + NC-2 permutation
    if len(major_pubs) >= 2 and len(np.unique(y_missed)) >= 2:
        pub_sub = ret_idx[ret_idx["publisher"].fillna("Unknown").isin(major_pubs)].copy()
        ct = pd.crosstab(pub_sub["publisher"].fillna("Unknown"), pub_sub["is_missed"])
        chi2_pub, p_h1c_chi2, dof_pub, _ = stats.chi2_contingency(ct)
        n_ct = int(ct.to_numpy().sum())
        min_dim = min(ct.shape) - 1
        cramers_v = math.sqrt(float(chi2_pub) / (n_ct * min_dim)) if min_dim > 0 else 0.0

        pub_labels = pub_sub["publisher"].fillna("Unknown").to_numpy()
        pub_y = pub_sub["is_missed"].to_numpy()
        perm_exceed_chi = 0
        for _ in range(1000):
            py = rng.permutation(pub_y)
            pct = pd.crosstab(pub_labels, py)
            c2, _, _, _ = stats.chi2_contingency(pct)
            if float(c2) >= float(chi2_pub):
                perm_exceed_chi += 1
        p_perm_pub = (perm_exceed_chi + 1) / 1001.0
    else:
        chi2_pub, p_h1c_chi2, dof_pub, cramers_v, p_perm_pub = 0.0, 1.0, 0, 0.0, 1.0

    # 6. H1d_citation_mw
    cites_missed = ret_idx.loc[ret_idx["is_missed"] == 1, "oa_cited_by_count"].dropna().to_numpy(dtype=float)
    cites_flagged = ret_idx.loc[ret_idx["is_missed"] == 0, "oa_cited_by_count"].dropna().to_numpy(dtype=float)
    if len(cites_missed) > 0 and len(cites_flagged) > 0:
        mw_cites = stats.mannwhitneyu(cites_missed, cites_flagged, alternative="two-sided")
        p_h1d_mw = float(mw_cites.pvalue)
        delta_cites = cliffs_delta(cites_missed, cites_flagged)
    else:
        p_h1d_mw, delta_cites = 1.0, 0.0

    raw_pvals = [float(p_h1a_ctrl), p_h1a_binom, p_h1b_mw, float(p_h1b_sp), float(p_h1c_chi2), p_h1d_mw]
    q_vals = lab_core.benjamini_hochberg(raw_pvals)

    tests_rows = [
        {
            "test_id": "H1a_vs_control",
            "test_name": "Fisher exact (Retracted miss vs NC-1 FP)",
            "statistic": round(miss_rate - nc1_fp_rate, 6),
            "effect_size": f"diff={miss_rate - nc1_fp_rate:.4f}",
            "p_value": raw_pvals[0],
            "q_value_bh": q_vals[0],
            "significant_q05": q_vals[0] < 0.05,
        },
        {
            "test_id": "H1a_gt_5pct",
            "test_name": "One-sided binomial (miss rate > 5%)",
            "statistic": round(miss_rate, 6),
            "effect_size": f"rate={miss_rate:.4f}",
            "p_value": raw_pvals[1],
            "q_value_bh": q_vals[1],
            "significant_q05": q_vals[1] < 0.05,
        },
        {
            "test_id": "H1b_mann_whitney",
            "test_name": "Mann-Whitney U (days_since_retraction missed < flagged)",
            "statistic": round(u_days, 2),
            "effect_size": f"rank_biserial={r_rb_days:.4f}",
            "p_value": raw_pvals[2],
            "q_value_bh": q_vals[2],
            "significant_q05": q_vals[2] < 0.05,
        },
        {
            "test_id": "H1b_spearman",
            "test_name": "Spearman rho (days_since_retraction vs is_missed)",
            "statistic": round(float(rho_recency), 6),
            "effect_size": f"rho={float(rho_recency):.4f}, perm_p={p_perm_recency:.4f}",
            "p_value": raw_pvals[3],
            "q_value_bh": q_vals[3],
            "significant_q05": q_vals[3] < 0.05,
        },
        {
            "test_id": "H1c_publisher_chi2",
            "test_name": f"Pearson chi2 across publishers (n>=30, k={len(major_pubs)})",
            "statistic": round(float(chi2_pub), 4),
            "effect_size": f"cramers_v={cramers_v:.4f}, perm_p={p_perm_pub:.4f}",
            "p_value": raw_pvals[4],
            "q_value_bh": q_vals[4],
            "significant_q05": q_vals[4] < 0.05,
        },
        {
            "test_id": "H1d_citation_mw",
            "test_name": "Mann-Whitney U (cited_by_count missed vs flagged)",
            "statistic": round(float(mw_cites.statistic) if len(cites_missed) and len(cites_flagged) else 0.0, 2),
            "effect_size": f"cliffs_delta={delta_cites:.4f}",
            "p_value": raw_pvals[5],
            "q_value_bh": q_vals[5],
            "significant_q05": q_vals[5] < 0.05,
        },
    ]
    pd.DataFrame(tests_rows).to_csv(tables_dir / "hypothesis_tests.csv", index=False)

    # arXiv shadow summary
    n_arx_matched = int(len(arx_df))
    k_arx_unflagged = int((~arx_df["has_retraction_notice"].astype(bool)).sum()) if n_arx_matched > 0 else 0
    arx_unflagged_rate = k_arx_unflagged / n_arx_matched if n_arx_matched > 0 else 0.0
    arx_ci = wilson_ci(k_arx_unflagged, n_arx_matched)
    if n_arx_matched > 0:
        arx_df.to_csv(tables_dir / "arxiv_shadow_matches.csv", index=False)

    summary = {
        "harvest_manifest": manifest,
        "retracted_cohort": {
            "sampled": n_ret_sampled,
            "oa_indexed": n_ret_indexed,
            "oa_indexed_rate": round(n_ret_indexed / n_ret_sampled, 4) if n_ret_sampled else 0.0,
            "missed_count": k_missed,
            "miss_rate": round(miss_rate, 4),
            "miss_wilson_95ci": [round(miss_ci[0], 4), round(miss_ci[1], 4)],
            "days_since_retraction_median_missed": float(np.median(days_missed)) if len(days_missed) else None,
            "days_since_retraction_median_flagged": float(np.median(days_flagged)) if len(days_flagged) else None,
            "cited_by_count_median_missed": float(np.median(cites_missed)) if len(cites_missed) else None,
            "cited_by_count_median_flagged": float(np.median(cites_flagged)) if len(cites_flagged) else None,
            "total_citations_to_missed": int(np.sum(cites_missed)) if len(cites_missed) else 0,
            "total_citations_to_flagged": int(np.sum(cites_flagged)) if len(cites_flagged) else 0,
        },
        "negative_control_nc1": {
            "sampled": n_nc1_sampled,
            "oa_indexed": n_nc1_indexed,
            "false_positive_count": k_nc1_fp,
            "false_positive_rate": round(nc1_fp_rate, 4),
            "fp_wilson_95ci": [round(nc1_ci[0], 4), round(nc1_ci[1], 4)],
        },
        "negative_control_nc2_permutations": {
            "recency_perm_p": round(p_perm_recency, 4),
            "publisher_perm_p": round(p_perm_pub, 4),
        },
        "arxiv_shadow_audit": {
            "probed": manifest.get("arxiv_probed_n", 0),
            "matched": n_arx_matched,
            "unflagged_count": k_arx_unflagged,
            "unflagged_rate": round(arx_unflagged_rate, 4),
            "unflagged_wilson_95ci": [round(arx_ci[0], 4), round(arx_ci[1], 4)],
        },
        "by_year": year_rows,
        "by_publisher_top": pub_rows,
        "by_subject": subj_rows,
        "hypothesis_tests": tests_rows,
    }
    (tables_dir / "results_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if log_run:
        lab_core.record_experiment_run(
            study_dir=str(study_dir),
            run_id="eval_001",
            hypothesis_id="H1a_H1d_All",
            command="uv run python experiments/evaluate.py",
            primary_metric_name="openalex_miss_rate",
            primary_metric_value=round(miss_rate, 4),
            baseline_value=round(nc1_fp_rate, 4),
            seed=42,
            decision="keep",
            notes=f"indexed={n_ret_indexed}/{n_ret_sampled}, missed={k_missed}, nc1_fp={k_nc1_fp}/{n_nc1_indexed}",
        )
    return summary


if __name__ == "__main__":
    res = run_evaluation(log_run=True)
    print(json.dumps(res["retracted_cohort"], indent=2))
    print(json.dumps(res["negative_control_nc1"], indent=2))
    print(json.dumps(res["arxiv_shadow_audit"], indent=2))
    print(json.dumps(res["hypothesis_tests"], indent=2))
