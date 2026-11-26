"""Verification tests for RBA-Lab core logic, live APIs, scaffolding, hooks, and dispatcher."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402
from tools.dispatch_worker import dispatch_one  # noqa: E402
from tools.new_study import create_study  # noqa: E402


def test_provenance_ledger_valid_and_catches_orphans(tmp_path: Path) -> None:
    study = tmp_path / "study_valid"
    study.mkdir()

    res_s = lab_core.log_source(
        study_dir=str(study),
        source_id="S1",
        title="Accelerating scientific discovery with Co-Scientist",
        url="https://arxiv.org/abs/2502.18864",
        source_type="preprint",
        year=2025,
        authors=["Gottweis et al."],
        evidence_tier="E2",
    )
    assert res_s["status"] == "logged"

    res_e = lab_core.log_evidence(
        study_dir=str(study),
        evidence_id="E1",
        source_id="S1",
        quote_or_metric="Top-Elo answer achieved 78.4% top-1 accuracy on GPQA Diamond",
        locator="Section 4.1",
    )
    assert res_e["status"] == "logged"

    res_c = lab_core.log_claim(
        study_dir=str(study),
        claim_id="C1",
        statement="Elo-ranked synthesis scales accuracy on GPQA Diamond.",
        evidence_ids=["E1"],
        status="supported",
    )
    assert res_c["status"] == "logged"

    audit_ok = lab_core.audit_study_ledger(str(study))
    assert audit_ok["passed"] is True
    assert audit_ok["counts"] == {"sources": 1, "evidence": 1, "claims": 1}

    # Inject a fabricated claim referencing a non-existent evidence_id
    lab_core.log_claim(
        study_dir=str(study),
        claim_id="C_ORPHAN",
        statement="Fabricated claim without valid evidence.",
        evidence_ids=["E_DOES_NOT_EXIST"],
        status="supported",
    )
    audit_fail = lab_core.audit_study_ledger(str(study))
    assert audit_fail["passed"] is False
    assert len(audit_fail["orphan_claims"]) == 1
    assert audit_fail["orphan_claims"][0]["claim_id"] == "C_ORPHAN"


def test_log_evidence_rejects_unknown_source(tmp_path: Path) -> None:
    study = tmp_path / "study_missing_src"
    study.mkdir()
    with pytest.raises(ValueError, match="Unknown source_id"):
        lab_core.log_evidence(
            study_dir=str(study),
            evidence_id="E1",
            source_id="MISSING_SRC",
            quote_or_metric="42%",
            locator="Table 1",
        )


def test_topic_scoring_rubric_and_kill_gate() -> None:
    approved = lab_core.score_research_topic(
        title="Zombie Citations in AI vs. Biomed",
        domain="Science-of-Science",
        popularity_tier="high",
        future_scope=9.0,
        impact=9.0,
        gap_validity=8.5,
        tractability=9.0,
        falsifiability=9.5,
        profile_leverage=9.0,
        kill_gates={"KG-1": True, "KG-2": True, "KG-3": True, "KG-4": True, "KG-5": True, "KG-6": True},
    )
    assert approved["verdict"] == "APPROVE_PRIORITY"
    assert approved["final_score"] == 90.0

    killed = lab_core.score_research_topic(
        title="Requires 8x H100 Cluster",
        domain="Pretraining",
        popularity_tier="high",
        future_scope=9.0,
        impact=9.0,
        gap_validity=8.0,
        tractability=1.0,
        falsifiability=8.0,
        profile_leverage=8.0,
        kill_gates={"KG-1": False, "KG-2": True, "KG-3": True},
    )
    assert killed["verdict"] == "REJECT_KILL_GATE"
    assert killed["final_score"] == 0.0
    assert killed["failed_kill_gates"] == ["KG-1"]


def test_experiment_ratchet_and_benjamini_hochberg(tmp_path: Path) -> None:
    study = tmp_path / "exp_study"
    study.mkdir()
    res = lab_core.record_experiment_run(
        study_dir=str(study),
        run_id="run_001",
        hypothesis_id="H1",
        command="uv run python experiments/run.py --seed 42",
        primary_metric_name="auroc",
        primary_metric_value=0.842,
        baseline_value=0.750,
        seed=42,
        decision="keep",
        notes="Improved negative control separation",
        git_commit="abc1234",
    )
    assert res["status"] == "recorded"
    assert res["run"]["delta"] == pytest.approx(0.092)
    assert (study / "experiments" / "ledger.jsonl").exists()
    assert (study / "experiments" / "results.tsv").exists()

    q_vals = lab_core.benjamini_hochberg([0.001, 0.04, 0.25, 0.8])
    assert q_vals == [0.004, 0.08, 0.33333333, 0.8]


def test_study_scaffolder_and_dispatcher_dry_run(tmp_path: Path) -> None:
    study_dir = create_study(
        slug="Dark Target Audit",
        title="Dark-Target Assay Variance in ChEMBL 37",
        domain="Computational Biology",
        output_root=tmp_path,
    )
    assert (study_dir / "pre_registration.md").exists()
    assert (study_dir / "program.md").exists()
    assert "Dark-Target Assay Variance in ChEMBL 37" in (study_dir / "pre_registration.md").read_text(encoding="utf-8")

    dry = dispatch_one(prompt="Hello", tier="hydrogen", mode="plan", dry_run=True)
    assert dry["status"] == "dry_run"
    assert dry["model_id"] == "gemini-4-hydrogen-high"


def test_hooks_io_contract() -> None:
    venv_py = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
    hooks_dir = REPO_ROOT / ".agents" / "plugins" / "research-by-agent-lab" / "hooks"

    r1 = subprocess.run(
        [str(venv_py), str(hooks_dir / "session_start.py")],
        input=json.dumps({"conversationId": "pytest-1", "hookEventName": "SessionStart"}),
        text=True,
        capture_output=True,
        timeout=10,
    )
    assert r1.returncode == 0
    payload1 = json.loads(r1.stdout)
    assert "injectSteps" in payload1

    r2 = subprocess.run(
        [str(venv_py), str(hooks_dir / "post_write_audit.py")],
        input=json.dumps(
            {"conversationId": "pytest-1", "toolCall": {"name": "write_file", "args": {"Path": "foo.md"}}}
        ),
        text=True,
        capture_output=True,
        timeout=10,
    )
    assert r2.returncode == 0
    assert json.loads(r2.stdout) == {}


def test_live_scholarly_apis_and_doi_resolution() -> None:
    async def _run() -> None:
        arxiv_res, oa_res, epmc_res, doi_res = await asyncio.gather(
            lab_core.search_arxiv_async("autonomous scientific research agent", max_results=2),
            lab_core.search_openalex_async("AI Co-Scientist", max_results=2),
            lab_core.search_europe_pmc_async("CRISPR", max_results=2),
            lab_core.resolve_doi_async("10.1038/nature12373"),
        )
        assert arxiv_res["count"] >= 1
        assert oa_res["count"] >= 1
        assert epmc_res["source"] in {"europe_pmc", "pubmed_fallback"}
        assert doi_res["doi"] == "10.1038/nature12373"
        assert doi_res["is_retracted"] is False
        assert "@article{" in doi_res["bibtex"] or "@misc{" in doi_res["bibtex"]

    asyncio.run(_run())
