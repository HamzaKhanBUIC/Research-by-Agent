"""Deterministic reproducibility & provenance test for Study 1."""

from __future__ import annotations

import json
import sys
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = STUDY_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(STUDY_DIR / "experiments") not in sys.path:
    sys.path.insert(0, str(STUDY_DIR / "experiments"))

import evaluate  # noqa: E402
from mcp_server import lab_core  # noqa: E402


def test_study1_reproducibility_and_ledger() -> None:
    saved = json.loads((STUDY_DIR / "evidence" / "tables" / "results_summary.json").read_text(encoding="utf-8"))
    recomputed = evaluate.run_evaluation(study_dir=STUDY_DIR, log_run=False)

    assert recomputed["retracted_cohort"] == saved["retracted_cohort"]
    assert recomputed["negative_control_nc1"] == saved["negative_control_nc1"]
    assert recomputed["by_year"] == saved["by_year"]
    assert recomputed["hypothesis_tests"] == saved["hypothesis_tests"]

    audit = lab_core.audit_study_ledger(str(STUDY_DIR))
    assert audit["passed"] is True
    assert audit["orphan_claims"] == []
    assert audit["orphan_evidence"] == []
