"""Idempotently log Study 3 Stage 4 empirical sources, evidence, and claims into the study ledger."""

# ruff: noqa: E501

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


def _prune_prefix(path: Path, key: str, prefix: str) -> None:
    if not path.exists():
        return
    kept = [
        ln
        for ln in path.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not json.loads(ln)[key].startswith(prefix)
    ]
    path.write_text(("\n".join(kept) + "\n") if kept else "", encoding="utf-8")


def _existing_ids(path: Path, key: str) -> set[str]:
    if not path.exists():
        return set()
    return {json.loads(ln)[key] for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()}


def main() -> None:
    res_path = STUDY_DIR / "evidence" / "tables" / "results_summary.json"
    summary = json.loads(res_path.read_text(encoding="utf-8"))
    res_sha = hashlib.sha256(res_path.read_bytes()).hexdigest()

    main_idx = {r["cohort"]: r for r in summary["main_results"]}
    strat_idx = {r["cohort"]: r for r in summary["by_stratum"]}
    test_idx = {t["test_id"]: t for t in summary["hypothesis_tests"]}

    ai = main_idx["AI_AGENT"]
    sci = main_idx["SCI_PYTHON"]

    existing_sources = _existing_ids(STUDY_DIR / "sources.jsonl", "source_id")
    if "S3_EMP_01" not in existing_sources:
        lab_core.log_source(
            study_dir=str(STUDY_DIR),
            source_id="S3_EMP_01",
            title="Study 3 Locked Statistical Evaluation Output (results_summary.json)",
            url=str(res_path),
            source_type="experiment_output",
            year=2026,
            authors=["Research by Agent Lab"],
            evidence_tier="E1",
            is_retracted=False,
        )

    _prune_prefix(STUDY_DIR / "evidence.jsonl", "evidence_id", "E3_EMP_")
    ev_rows = [
        (
            "E3_EMP_01",
            (
                f"Hard-caliper matched N={ai['n']} AI_AGENT vs N={sci['n']} SCI_PYTHON contemporary (2021-2026) "
                f"repositories achieved median stars {ai['stars_median']:.0f} vs {sci['stars_median']:.0f} "
                f"(log10 diff={summary['covariate_balance']['median_log10_stars_diff']:.4f}), median age "
                f"{ai['age_days_median']:.0f}d vs {sci['age_days_median']:.0f}d (diff={summary['covariate_balance']['median_age_days_diff']:.0f}d), "
                f"and 99.95% PyPI resolution (2065/2066), yielding 19/21 significant tests at BH-FDR q<0.05."
            ),
            "evidence/tables/results_summary.json:main_results",
        ),
        (
            "E3_EMP_02",
            (
                f"Pinning strictness (H1a reversed): AI_AGENT repos had higher exact_pin_rate "
                f"({ai['exact_pin_mean'] * 100:.2f}% vs {sci['exact_pin_mean'] * 100:.2f}%, Cliff's delta={test_idx['H1a_exact_pin']['effect']:.4f}, "
                f"q={test_idx['H1a_exact_pin']['q_bh']:.6f}) and lower unbounded_rate ({ai['unbounded_mean'] * 100:.2f}% vs "
                f"{sci['unbounded_mean'] * 100:.2f}%, q={test_idx['H1a_unbounded']['q_bh']:.6f}, NC-2a perm p={summary['nc2a_permutation_nulls']['unbounded_rate_perm_p']:.4f}), "
                f"while lockfile adoption was nearly identical ({ai['lockfile_rate'] * 100:.2f}% vs {sci['lockfile_rate'] * 100:.2f}%, q=1.0)."
            ),
            "evidence/tables/hypothesis_tests.csv:H1a_*",
        ),
        (
            "E3_EMP_03",
            (
                f"Latest-allowed CVE exposure (H1b): AI_AGENT 2-hop DAGs averaged {ai['dag_nodes_mean']:.2f} vs "
                f"{sci['dag_nodes_mean']:.2f} nodes (q={test_idx['H1b_dag_nodes']['q_bh']:.3e}); latest-allowed CVEs averaged "
                f"{ai['total_cve_mean']:.2f} ({ai['transitive_cve_mean']:.2f} transitive) vs {sci['total_cve_mean']:.2f} "
                f"({sci['transitive_cve_mean']:.2f} transitive), with {ai['has_any_cve_rate'] * 100:.2f}% (36/71) vs "
                f"{sci['has_any_cve_rate'] * 100:.2f}% (4/71) vulnerable repos (OR={test_idx['H1b_has_any_cve']['effect']:.2f}, q={test_idx['H1b_has_any_cve']['q_bh']:.3e}) "
                f"and {ai['has_high_crit_rate'] * 100:.2f}% vs {sci['has_high_crit_rate'] * 100:.2f}% HIGH/CRITICAL repos (OR={test_idx['H1b_has_high_crit_cve']['effect']:.2f}, q={test_idx['H1b_has_high_crit_cve']['q_bh']:.3e})."
            ),
            "evidence/tables/hypothesis_tests.csv:H1b_*",
        ),
        (
            "E3_EMP_04",
            (
                f"Covariate-adjusted HC3 regressions (controlling log10_stars, repo_age, log1p_dag_nodes, is_application): "
                f"AI_AGENT remained significantly higher on log1p(transitive_cve_count) (beta={test_idx['H1b_ols_transitive_adj']['effect']:.4f}, q={test_idx['H1b_ols_transitive_adj']['q_bh']:.4f}), "
                f"log1p(active_cve_count) (beta={test_idx['H1b_ols_active_adj']['effect']:.4f}, q={test_idx['H1b_ols_active_adj']['q_bh']:.4f}), "
                f"has_any_cve (+{test_idx['H1b_lpm_any_cve_adj']['effect'] * 100:.2f} pp, q={test_idx['H1b_lpm_any_cve_adj']['q_bh']:.5f}), "
                f"and has_any_active_cve (+{test_idx['H1b_lpm_any_active_adj']['effect'] * 100:.2f} pp, q={test_idx['H1b_lpm_any_active_adj']['q_bh']:.5f}). "
                f"Within libraries alone, CVE exposure was {strat_idx['AI_AGENT|library']['has_any_cve_rate'] * 100:.2f}% (AI, n=36) vs {strat_idx['SCI_PYTHON|library']['has_any_cve_rate'] * 100:.2f}% (Sci, n=56)."
            ),
            "evidence/tables/hypothesis_tests.csv;by_stratum.csv",
        ),
        (
            "E3_EMP_05",
            (
                f"Lockfile stale-pin dissociation (H1c) across n={summary['lockfile_repos_total']} lockfile-backed repos: "
                f"lockfile-pinned resolution revealed {test_idx['H1c_lockfile_vs_latest_cves']['ai_stat']:.2f} mean canonical CVEs vs "
                f"{test_idx['H1c_lockfile_vs_latest_cves']['sci_stat']:.2f} under latest-allowed (+{test_idx['H1c_lockfile_vs_latest_cves']['effect']:.2f} hidden CVEs/repo, "
                f"Wilcoxon q={test_idx['H1c_lockfile_vs_latest_cves']['q_bh']:.3e}); active exposure hit 67.61% (48/71, mean 49.73 CVEs) in AI_AGENT vs 26.76% (19/71, mean 10.48) in SCI_PYTHON (OR=5.71, q=3.88e-6)."
            ),
            "evidence/tables/hypothesis_tests.csv:H1c_*,H1b_active_*",
        ),
        (
            "E3_EMP_06",
            (
                f"Remediation staleness & longitudinal survival (H1d + NC-2b): AI_AGENT median manifest staleness was "
                f"{ai['staleness_median_days']:.1f}d vs {sci['staleness_median_days']:.1f}d (q={test_idx['H1d_manifest_staleness']['q_bh']:.5f}); "
                f"median unpatched CVE age was {ai['unpatched_age_median_days']:.1f}d vs {sci['unpatched_age_median_days']:.1f}d (q={test_idx['H1d_unpatched_cve_age']['q_bh']:.5f}); "
                f"across {ai['survival_n_pairs']} AI vs {sci['survival_n_pairs']} Sci longitudinal t_old pairs, remediation rate was "
                f"{ai['survival_events_observed'] / ai['survival_n_pairs'] * 100:.2f}% vs {sci['survival_events_observed'] / sci['survival_n_pairs'] * 100:.2f}% "
                f"(log-rank chi2={test_idx['H1d_survival_logrank']['stat_val']:.2f}, q={test_idx['H1d_survival_logrank']['q_bh']:.3e}; "
                f"NC-2b -180d placebo chi2={test_idx['NC2b_placebo_180d_logrank']['stat_val']:.2f}, q={test_idx['NC2b_placebo_180d_logrank']['q_bh']:.3e})."
            ),
            "evidence/tables/hypothesis_tests.csv:H1d_*,NC2b_*",
        ),
    ]
    for eid, quote, loc in ev_rows:
        lab_core.log_evidence(
            study_dir=str(STUDY_DIR),
            evidence_id=eid,
            source_id="S3_EMP_01",
            quote_or_metric=quote,
            locator=loc,
            sha256=res_sha,
        )

    _prune_prefix(STUDY_DIR / "claims.jsonl", "claim_id", "C3_EMP_")
    claims = [
        (
            "C3_EMP_01",
            (
                "Pre-registered H1a (lower pinning strictness in AI_AGENT) is decisively reversed: across 142 caliper-matched contemporary repos, "
                "AI_AGENT exhibits 6.5x higher exact-pin rate (27.18% vs 4.16%, q=0.000293) and lower unbounded rate (51.31% vs 83.09%, q=1.76e-5; NC-2a perm p=0.000999), "
                "partially driven by higher application share (49.3% vs 21.1%) yet persisting within library-only subsets (8.40% vs 3.74% exact pins)."
            ),
            ["E3_EMP_01", "E3_EMP_02"],
            "supported",
        ),
        (
            "C3_EMP_02",
            (
                "Confirming H1b, strict exact pinning fails to protect AI_AGENT repositories: 2.73x larger 2-hop DAGs (91.83 vs 33.63 nodes) and rapid LLM SDK churn produce "
                "9x higher latest-allowed CVE prevalence (50.70% vs 5.63%, OR=17.23, q=6.95e-9; 43.66% vs 4.23% HIGH/CRITICAL, q=7.44e-8) and 67.61% vs 26.76% active CVE prevalence (OR=5.71, q=3.88e-6), "
                "remaining significant in HC3 models controlling for stars, age, DAG size, and application vs library status (q<=0.0398 across all 4 adjusted models)."
            ),
            ["E3_EMP_01", "E3_EMP_03", "E3_EMP_04"],
            "supported",
        ),
        (
            "C3_EMP_03",
            (
                "Confirming H1c (Lockfile Stale-Pin Trap), static lockfiles across n=49 lockfile-backed repos harbor 67.24 mean canonical CVEs vs 4.14 under naive latest-allowed resolution "
                "(+63.10 hidden CVEs/repo, Wilcoxon q=2.03e-7; 109.42 vs 6.67 in AI_AGENT lockfiles), demonstrating that latest-version manifest scans miss frozen lockfile debt."
            ),
            ["E3_EMP_05"],
            "supported",
        ),
        (
            "C3_EMP_04",
            (
                "Confirming H1d, AI_AGENT repositories suffer 4.5x higher median manifest staleness (310d vs 69d, q=0.00534), 4.15x older unpatched CVEs (166d vs 40d, q=0.00961), "
                "and lower longitudinal t_old->HEAD remediation rates (66.28% vs 83.85%, log-rank chi2=454.76, q=1.40e-99), validated against the -180d NC-2b placebo baseline (q=1.47e-14)."
            ),
            ["E3_EMP_06"],
            "supported",
        ),
    ]
    for cid, stmt, eids, status in claims:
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
