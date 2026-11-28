"""LOCKED Statistical Evaluator for Study 3 (Amendment 001; evaluator != generator).

Computes Wilson 95% CIs, Mann-Whitney U + Cliff's delta, Fisher exact tests,
HC3 covariate-adjusted regressions (controlling for log10_stars, repo_age,
log1p_dag_nodes, and is_application), paired lockfile-vs-latest Wilcoxon tests,
longitudinal Kaplan-Meier survival + log-rank + NC-2a/NC-2b controls, stratum/app
breakdowns, top canonical CVEs, and simultaneous Benjamini-Hochberg FDR (q < 0.05).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import statsmodels.api as sm
from scipy import stats

STUDY_DIR = Path(__file__).resolve().parents[1]
TABLES_DIR = STUDY_DIR / "evidence" / "tables"


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float, float]:
    if n <= 0:
        return 0.0, 0.0, 0.0
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return p, max(0.0, center - half), min(1.0, center + half)


def cliffs_delta(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) == 0 or len(y) == 0:
        return 0.0
    diff = x[:, None] - y[None, :]
    return float((np.sum(diff > 0) - np.sum(diff < 0)) / (len(x) * len(y)))


def logrank_test(d1: np.ndarray, e1: np.ndarray, d2: np.ndarray, e2: np.ndarray) -> tuple[float, float]:
    if len(d1) == 0 or len(d2) == 0 or (np.sum(e1) + np.sum(e2)) == 0:
        return 0.0, 1.0
    times = np.unique(np.concatenate([d1[e1 == 1], d2[e2 == 1]]))
    o1 = e1_exp = var = 0.0
    for t in times:
        n1 = float(np.sum(d1 >= t))
        n2 = float(np.sum(d2 >= t))
        n = n1 + n2
        if n <= 1:
            continue
        m1 = float(np.sum((d1 == t) & (e1 == 1)))
        m2 = float(np.sum((d2 == t) & (e2 == 1)))
        m = m1 + m2
        o1 += m1
        e1_exp += m * (n1 / n)
        var += (n1 * n2 * m * (n - m)) / (n * n * (n - 1.0))
    if var <= 0:
        return 0.0, 1.0
    chi2 = ((o1 - e1_exp) ** 2) / var
    return float(chi2), float(stats.chi2.sf(chi2, df=1))


def km_median(days: np.ndarray, events: np.ndarray) -> float | None:
    if len(days) == 0:
        return None
    surv = 1.0
    for t in np.unique(days):
        n_at_risk = float(np.sum(days >= t))
        m_ev = float(np.sum((days == t) & (events == 1)))
        if n_at_risk > 0 and m_ev > 0:
            surv *= 1.0 - (m_ev / n_at_risk)
            if surv <= 0.5:
                return float(t)
    return None


def permutation_pvalue(x: np.ndarray, y: np.ndarray, n_perm: int = 1000, seed: int = 42) -> float:
    rng = np.random.default_rng(seed)
    obs = abs(float(np.mean(x) - np.mean(y)))
    pooled = np.concatenate([x, y])
    nx_len = len(x)
    hits = 0
    for _ in range(n_perm):
        perm = rng.permutation(pooled)
        diff = abs(float(np.mean(perm[:nx_len]) - np.mean(perm[nx_len:])))
        if diff >= obs - 1e-12:
            hits += 1
    return (hits + 1) / (n_perm + 1)


def _summarize_group(label: str, grp: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(grp)
    lf_k = sum(r["has_lockfile"] for r in grp)
    app_k = sum(r["is_application"] for r in grp)
    cve_k = sum(r["has_any_cve"] for r in grp)
    hc_k = sum(r["has_high_crit_cve"] for r in grp)
    lf_p, lf_lo, lf_hi = wilson_ci(lf_k, n)
    cv_p, cv_lo, cv_hi = wilson_ci(cve_k, n)
    hc_p, hc_lo, hc_hi = wilson_ci(hc_k, n)

    d_surv = np.array([ev["days"] for r in grp for ev in r["survival_events"]], dtype=float)
    e_surv = np.array([ev["event"] for r in grp for ev in r["survival_events"]], dtype=float)
    ages = [r["unpatched_cve_age_days"] for r in grp if r.get("unpatched_cve_age_days") is not None]
    return {
        "cohort": label,
        "n": n,
        "stars_median": float(np.median([r["stars"] for r in grp])) if n else 0.0,
        "age_days_median": float(np.median([r["repo_age_days"] for r in grp])) if n else 0.0,
        "app_rate": app_k / max(1, n),
        "staleness_median_days": float(np.median([r["manifest_staleness_days"] for r in grp])) if n else 0.0,
        "exact_pin_mean": float(np.mean([r["exact_pin_rate"] for r in grp])) if n else 0.0,
        "upper_bound_mean": float(np.mean([r["upper_bound_rate"] for r in grp])) if n else 0.0,
        "unbounded_mean": float(np.mean([r["unbounded_rate"] for r in grp])) if n else 0.0,
        "lockfile_rate": lf_p,
        "lockfile_ci_low": lf_lo,
        "lockfile_ci_high": lf_hi,
        "direct_deps_mean": float(np.mean([r["direct_dep_count"] for r in grp])) if n else 0.0,
        "dag_nodes_mean": float(np.mean([r["total_dag_nodes"] for r in grp])) if n else 0.0,
        "direct_cve_mean": float(np.mean([r["direct_cve_count"] for r in grp])) if n else 0.0,
        "transitive_cve_mean": float(np.mean([r["transitive_cve_count"] for r in grp])) if n else 0.0,
        "total_cve_mean": float(np.mean([r["total_cve_count"] for r in grp])) if n else 0.0,
        "has_any_cve_rate": cv_p,
        "has_any_cve_ci_low": cv_lo,
        "has_any_cve_ci_high": cv_hi,
        "has_high_crit_rate": hc_p,
        "has_high_crit_ci_low": hc_lo,
        "has_high_crit_ci_high": hc_hi,
        "unpatched_age_median_days": float(np.median(ages)) if ages else None,
        "survival_n_pairs": int(len(d_surv)),
        "survival_events_observed": int(np.sum(e_surv)) if len(e_surv) else 0,
        "km_median_days": km_median(d_surv, e_surv),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Locked evaluator for Study 3 (Amendment 001).")
    parser.add_argument("--input", type=Path, required=True, help="Path to repos JSONL")
    parser.add_argument(
        "--out-prefix",
        type=str,
        default="final",
        help="Output filename prefix ('final' writes canonical names)",
    )
    args = parser.parse_args()

    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    in_path = args.input if args.input.is_absolute() else (STUDY_DIR / args.input)
    records = [json.loads(ln) for ln in in_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    in_sha = hashlib.sha256(in_path.read_bytes()).hexdigest()

    ai = [r for r in records if r["cohort"] == "AI_AGENT"]
    sci = [r for r in records if r["cohort"] == "SCI_PYTHON"]

    main_rows = [_summarize_group("AI_AGENT", ai), _summarize_group("SCI_PYTHON", sci)]

    by_stratum: list[dict[str, Any]] = []
    for sbin in ("50_500", "501_5000", "5001_plus"):
        for cname, grp in [("AI_AGENT", ai), ("SCI_PYTHON", sci)]:
            sub = [r for r in grp if r["star_bin"] == sbin]
            row = _summarize_group(f"{cname}|{sbin}", sub)
            row["stratum_axis"] = "star_bin"
            row["stratum_value"] = sbin
            row["base_cohort"] = cname
            by_stratum.append(row)
    for app_flag, app_lbl in [(True, "application"), (False, "library")]:
        for cname, grp in [("AI_AGENT", ai), ("SCI_PYTHON", sci)]:
            sub = [r for r in grp if bool(r["is_application"]) == app_flag]
            row = _summarize_group(f"{cname}|{app_lbl}", sub)
            row["stratum_axis"] = "artifact_type"
            row["stratum_value"] = app_lbl
            row["base_cohort"] = cname
            by_stratum.append(row)

    tests: list[dict[str, Any]] = []

    def add_mw(
        tid: str, hyp: str, key: str, grp_a: list[dict[str, Any]] = ai, grp_s: list[dict[str, Any]] = sci
    ) -> None:
        xa = np.array([r[key] for r in grp_a if r.get(key) is not None], dtype=float)
        xs = np.array([r[key] for r in grp_s if r.get(key) is not None], dtype=float)
        if len(xa) == 0 or len(xs) == 0:
            u_stat, pval, delta = 0.0, 1.0, 0.0
        else:
            u_stat, pval = stats.mannwhitneyu(xa, xs, alternative="two-sided")
            delta = cliffs_delta(xa, xs)
        tests.append(
            {
                "test_id": tid,
                "hypothesis": hyp,
                "metric": key,
                "test_type": "mann_whitney_u",
                "ai_stat": float(np.mean(xa)) if len(xa) else 0.0,
                "sci_stat": float(np.mean(xs)) if len(xs) else 0.0,
                "effect": float(delta),
                "effect_label": "cliffs_delta",
                "stat_val": float(u_stat),
                "p_raw": float(pval),
            }
        )

    def add_fisher(tid: str, hyp: str, key: str) -> None:
        a1 = sum(bool(r[key]) for r in ai)
        a0 = len(ai) - a1
        s1 = sum(bool(r[key]) for r in sci)
        s0 = len(sci) - s1
        or_val, pval = stats.fisher_exact([[a1, a0], [s1, s0]], alternative="two-sided")
        tests.append(
            {
                "test_id": tid,
                "hypothesis": hyp,
                "metric": key,
                "test_type": "fisher_exact",
                "ai_stat": a1 / max(1, len(ai)),
                "sci_stat": s1 / max(1, len(sci)),
                "effect": float(or_val),
                "effect_label": "odds_ratio",
                "stat_val": float(or_val),
                "p_raw": float(pval),
            }
        )

    # H1a
    add_mw("H1a_exact_pin", "H1a", "exact_pin_rate")
    add_mw("H1a_upper_bound", "H1a", "upper_bound_rate")
    add_mw("H1a_unbounded", "H1a", "unbounded_rate")
    add_fisher("H1a_has_lockfile", "H1a", "has_lockfile")

    # H1b
    add_mw("H1b_dag_nodes", "H1b", "total_dag_nodes")
    add_mw("H1b_direct_cve", "H1b", "direct_cve_count")
    add_mw("H1b_transitive_cve", "H1b", "transitive_cve_count")
    add_mw("H1b_total_cve", "H1b", "total_cve_count")
    add_fisher("H1b_has_any_cve", "H1b", "has_any_cve")
    add_fisher("H1b_has_high_crit_cve", "H1b", "has_high_crit_cve")

    # H1b covariate-adjusted OLS (HC3) & Logit (including is_application)
    is_ai = np.array([1.0 if r["cohort"] == "AI_AGENT" else 0.0 for r in records])
    log_stars = np.array([r["log10_stars"] for r in records], dtype=float)
    age_yrs = np.array([r["repo_age_days"] / 365.25 for r in records], dtype=float)
    log_dag = np.log1p(np.array([r["total_dag_nodes"] for r in records], dtype=float))
    is_app = np.array([1.0 if r["is_application"] else 0.0 for r in records], dtype=float)
    x_mat = sm.add_constant(np.column_stack([is_ai, log_stars, age_yrs, log_dag, is_app]))
    y_tr = np.log1p(np.array([r["transitive_cve_count"] for r in records], dtype=float))
    ols_tr = sm.OLS(y_tr, x_mat).fit(cov_type="HC3")
    tests.append(
        {
            "test_id": "H1b_ols_transitive_adj",
            "hypothesis": "H1b",
            "metric": "log1p(transitive_cve_count)",
            "test_type": "ols_hc3_adjusted",
            "ai_stat": float(np.mean(y_tr[is_ai == 1.0])),
            "sci_stat": float(np.mean(y_tr[is_ai == 0.0])),
            "effect": float(ols_tr.params[1]),
            "effect_label": "beta_ai_adj",
            "stat_val": float(ols_tr.tvalues[1]),
            "p_raw": float(ols_tr.pvalues[1]),
        }
    )

    y_bin = np.array([1.0 if r["has_any_cve"] else 0.0 for r in records])
    if 0 < np.sum(y_bin) < len(y_bin):
        try:
            logit_fit = sm.Logit(y_bin, x_mat).fit(disp=False)
            l_beta, l_z, l_p = float(logit_fit.params[1]), float(logit_fit.tvalues[1]), float(logit_fit.pvalues[1])
        except Exception:
            l_beta, l_z, l_p = 0.0, 0.0, 1.0
    else:
        l_beta, l_z, l_p = 0.0, 0.0, 1.0
    tests.append(
        {
            "test_id": "H1b_logit_any_cve_adj",
            "hypothesis": "H1b",
            "metric": "has_any_cve",
            "test_type": "logit_adjusted",
            "ai_stat": float(np.mean(y_bin[is_ai == 1.0])),
            "sci_stat": float(np.mean(y_bin[is_ai == 0.0])),
            "effect": l_beta,
            "effect_label": "log_odds_ai_adj",
            "stat_val": l_z,
            "p_raw": l_p,
        }
    )

    # H1c paired lockfile vs latest-allowed
    lock_recs = [r for r in records if r["has_lockfile"]]
    if len(lock_recs) >= 5:
        diffs = np.array([r["lockfile_total_cve_count"] - r["total_cve_count"] for r in lock_recs], dtype=float)
        if np.any(diffs != 0):
            w_stat, w_p = stats.wilcoxon(diffs, alternative="two-sided")
        else:
            w_stat, w_p = 0.0, 1.0
        tests.append(
            {
                "test_id": "H1c_lockfile_vs_latest_cves",
                "hypothesis": "H1c",
                "metric": "lockfile_minus_latest_cve",
                "test_type": "wilcoxon_paired",
                "ai_stat": float(np.mean([r["lockfile_total_cve_count"] for r in lock_recs])),
                "sci_stat": float(np.mean([r["total_cve_count"] for r in lock_recs])),
                "effect": float(np.mean(diffs)),
                "effect_label": "mean_cve_delta",
                "stat_val": float(w_stat),
                "p_raw": float(w_p),
            }
        )

    # H1d staleness, unpatched CVE age, & longitudinal survival logrank + NC-2b placebo
    add_mw("H1d_manifest_staleness", "H1d", "manifest_staleness_days")
    add_mw("H1d_unpatched_cve_age", "H1d", "unpatched_cve_age_days")

    d_ai = np.array([ev["days"] for r in ai for ev in r["survival_events"]], dtype=float)
    e_ai = np.array([ev["event"] for r in ai for ev in r["survival_events"]], dtype=float)
    d_sc = np.array([ev["days"] for r in sci for ev in r["survival_events"]], dtype=float)
    e_sc = np.array([ev["event"] for r in sci for ev in r["survival_events"]], dtype=float)
    lr_chi2, lr_p = logrank_test(d_ai, e_ai, d_sc, e_sc)
    tests.append(
        {
            "test_id": "H1d_survival_logrank",
            "hypothesis": "H1d",
            "metric": "days_to_patch",
            "test_type": "logrank_chi2",
            "ai_stat": float(np.mean(e_ai)) if len(e_ai) else 0.0,
            "sci_stat": float(np.mean(e_sc)) if len(e_sc) else 0.0,
            "effect": (km_median(d_ai, e_ai) or -1.0),
            "effect_label": "ai_km_median_days",
            "stat_val": lr_chi2,
            "p_raw": lr_p,
        }
    )

    d_obs = np.concatenate([d_ai, d_sc]) if (len(d_ai) + len(d_sc)) else np.array([], dtype=float)
    e_obs = np.concatenate([e_ai, e_sc]) if (len(e_ai) + len(e_sc)) else np.array([], dtype=float)
    d_plc = np.array([ev["days"] for r in records for ev in r["placebo_events"]], dtype=float)
    e_plc = np.array([ev["event"] for r in records for ev in r["placebo_events"]], dtype=float)
    plc_chi2, plc_p = logrank_test(d_obs, e_obs, d_plc, e_plc)
    tests.append(
        {
            "test_id": "NC2b_placebo_180d_logrank",
            "hypothesis": "NC-2b",
            "metric": "placebo_180d_survival",
            "test_type": "logrank_chi2",
            "ai_stat": float(np.mean(e_obs)) if len(e_obs) else 0.0,
            "sci_stat": float(np.mean(e_plc)) if len(e_plc) else 0.0,
            "effect": plc_chi2,
            "effect_label": "logrank_chi2_vs_placebo",
            "stat_val": plc_chi2,
            "p_raw": plc_p,
        }
    )

    pvals = np.array([t["p_raw"] for t in tests], dtype=float)
    qvals = stats.false_discovery_control(pvals, method="bh")
    for t, q in zip(tests, qvals, strict=True):
        t["q_bh"] = float(q)
        t["significant_fdr_05"] = bool(q < 0.05)

    nc2a = {
        "unbounded_rate_perm_p": permutation_pvalue(
            np.array([r["unbounded_rate"] for r in ai]),
            np.array([r["unbounded_rate"] for r in sci]),
        ),
        "transitive_cve_perm_p": permutation_pvalue(
            np.array([r["transitive_cve_count"] for r in ai]),
            np.array([r["transitive_cve_count"] for r in sci]),
        ),
    }

    bal = {
        "median_log10_stars_diff": float(
            np.median([r["log10_stars"] for r in ai]) - np.median([r["log10_stars"] for r in sci])
        ),
        "median_age_days_diff": float(
            np.median([r["repo_age_days"] for r in ai]) - np.median([r["repo_age_days"] for r in sci])
        ),
    }

    # Top recurring canonical CVEs across cohorts
    ai_cnt = Counter(cid for r in ai for cid in (r["lockfile_cves"] if r["has_lockfile"] else r["latest_cves"]))
    sci_cnt = Counter(cid for r in sci for cid in (r["lockfile_cves"] if r["has_lockfile"] else r["latest_cves"]))
    top_cids = sorted(set(ai_cnt) | set(sci_cnt), key=lambda c: ai_cnt[c] + sci_cnt[c], reverse=True)[:25]
    top_cve_rows = [
        {
            "canonical_id": cid,
            "ai_repo_count": ai_cnt[cid],
            "sci_repo_count": sci_cnt[cid],
            "total": ai_cnt[cid] + sci_cnt[cid],
        }
        for cid in top_cids
    ]

    summary = {
        "input_file": str(in_path),
        "input_sha256": in_sha,
        "total_repos": len(records),
        "vulnerable_repos_total": sum(bool(r["has_any_cve"]) for r in records),
        "lockfile_repos_total": len(lock_recs),
        "covariate_balance": bal,
        "nc2a_permutation_nulls": nc2a,
        "total_tests_m": len(tests),
        "significant_fdr_05_count": sum(t["significant_fdr_05"] for t in tests),
        "main_results": main_rows,
        "by_stratum": by_stratum,
        "hypothesis_tests": tests,
        "top_cves": top_cve_rows,
    }

    pfx = "" if args.out_prefix == "final" else f"{args.out_prefix}_"
    (TABLES_DIR / f"{pfx}results_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    for fname, rows in [
        (f"{pfx}main_results.csv", main_rows),
        (f"{pfx}by_stratum.csv", by_stratum),
        (f"{pfx}hypothesis_tests.csv", tests),
        (f"{pfx}top_cves.csv", top_cve_rows),
    ]:
        if rows:
            with (TABLES_DIR / fname).open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)

    print(
        json.dumps(
            {
                "total_repos": len(records),
                "vulnerable_repos_total": summary["vulnerable_repos_total"],
                "lockfile_repos_total": summary["lockfile_repos_total"],
                "covariate_balance": bal,
                "total_tests_m": len(tests),
                "significant_fdr_05_count": summary["significant_fdr_05_count"],
                "nc2a": nc2a,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
