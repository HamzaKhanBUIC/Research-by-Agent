"""Deterministic reproducibility test for Study 2 locked evaluator."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[1]


def test_study2_evaluation_reproducibility() -> None:
    eval_path = STUDY_DIR / "experiments" / "evaluate.py"
    summary_path = STUDY_DIR / "evidence" / "tables" / "results_summary.json"
    expected = json.loads(summary_path.read_text(encoding="utf-8"))

    spec = importlib.util.spec_from_file_location("study2_evaluate", eval_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    actual = mod.evaluate_all()

    assert actual["input_sha256"] == expected["input_sha256"]
    assert actual["total_hypothesis_tests_m"] == expected["total_hypothesis_tests_m"] == 72
    assert actual["significant_fdr_05_count"] == expected["significant_fdr_05_count"]
    assert actual["main_results"] == expected["main_results"]
    assert actual["hypothesis_tests"] == expected["hypothesis_tests"]
