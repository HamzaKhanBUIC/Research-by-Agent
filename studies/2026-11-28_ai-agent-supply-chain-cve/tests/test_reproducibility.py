"""Deterministic reproducibility and provenance assertions for Study 3."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = STUDY_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402


def test_study3_reproducibility_and_ledger() -> None:
    full_path = STUDY_DIR / "data" / "processed" / "repos_full.jsonl"
    res_path = STUDY_DIR / "evidence" / "tables" / "results_summary.json"
    man_path = STUDY_DIR / "data" / "manifest.json"
    bib_path = STUDY_DIR / "paper" / "references.bib"

    assert full_path.exists() and res_path.exists() and man_path.exists() and bib_path.exists()

    man = json.loads(man_path.read_text(encoding="utf-8"))
    summary = json.loads(res_path.read_text(encoding="utf-8"))
    recs = [json.loads(ln) for ln in full_path.read_text(encoding="utf-8").splitlines() if ln.strip()]

    full_sha = hashlib.sha256(full_path.read_bytes()).hexdigest()
    assert full_sha == man["processed_sha256"]
    assert full_sha == summary["input_sha256"]

    assert len(recs) == 142
    assert sum(r["cohort"] == "AI_AGENT" for r in recs) == 71
    assert sum(r["cohort"] == "SCI_PYTHON" for r in recs) == 71

    # Hard caliper balance invariants
    assert abs(summary["covariate_balance"]["median_log10_stars_diff"]) <= 0.25
    assert abs(summary["covariate_balance"]["median_age_days_diff"]) <= 365.0

    # Zero OSV alias duplication: canonical IDs per repo are unique lists
    for r in recs:
        assert len(r["latest_cves"]) == len(set(r["latest_cves"]))
        assert len(r["lockfile_cves"]) == len(set(r["lockfile_cves"]))
        assert r["total_cve_count"] == len(r["latest_cves"])

    # BH-FDR parity
    assert summary["total_tests_m"] == len(summary["hypothesis_tests"]) == 21
    assert summary["significant_fdr_05_count"] == sum(t["significant_fdr_05"] for t in summary["hypothesis_tests"])

    audit = lab_core.audit_study_ledger(str(STUDY_DIR))
    assert audit["passed"] is True
    assert audit["counts"]["sources"] == 19
    assert audit["counts"]["evidence"] == 10
    assert audit["counts"]["claims"] == 6
    assert audit["retracted_evidence_flags"] == []
