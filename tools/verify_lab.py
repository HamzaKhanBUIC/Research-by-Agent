"""Deterministic single-command lab health and compliance verifier for RBA-Lab."""

from __future__ import annotations

import asyncio
import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server.rba_lab_mcp import mcp  # noqa: E402

REQUIRED_FILES = [
    "AGENTS.md",
    "GEMINI.md",
    "pyproject.toml",
    "docs/00_LAB_CHARTER_AND_ARCHITECTURE.md",
    "docs/01_META_RESEARCH_SYNTHESIS.md",
    "docs/02_CAPABILITY_AUDIT_AND_TOOL_MATRIX.md",
    "docs/03_TOPIC_SELECTION_METRICS_AND_RUBRIC.md",
    "docs/04_INSTITUTIONAL_RESEARCH_PROTOCOLS.md",
    "docs/05_PROMPT_LIBRARY.md",
    "meta_research/sources.jsonl",
    "mcp_server/lab_core.py",
    "mcp_server/rba_lab_mcp.py",
    "tools/new_study.py",
    "tools/dispatch_worker.py",
    "templates/study_template/program.md",
    "templates/study_template/pre_registration.md",
    "templates/study_template/README.md",
    ".agents/plugins/research-by-agent-lab/plugin.json",
    ".agents/plugins/research-by-agent-lab/mcp_config.json",
    ".agents/plugins/research-by-agent-lab/hooks.json",
    ".agents/plugins/research-by-agent-lab/hooks/session_start.py",
    ".agents/plugins/research-by-agent-lab/hooks/post_write_audit.py",
    ".agents/plugins/research-by-agent-lab/rules/AGENTS.md",
    ".agents/plugins/research-by-agent-lab/skills/rba-literature-triangulation/SKILL.md",
    ".agents/plugins/research-by-agent-lab/skills/rba-hypothesis-tournament/SKILL.md",
    ".agents/plugins/research-by-agent-lab/skills/rba-experiment-ratchet/SKILL.md",
    ".agents/plugins/research-by-agent-lab/skills/rba-adversarial-audit/SKILL.md",
    ".agents/plugins/research-by-agent-lab/skills/rba-topic-portfolio/SKILL.md",
    ".agents/plugins/research-by-agent-lab/skills/rba-publication-pipeline/SKILL.md",
]

ALLOWED_PLUGIN_FIELDS = {
    "name",
    "displayName",
    "description",
    "logo",
    "suggestedPrompts",
    "version",
    "author",
    "homepage",
    "repository",
    "disabled",
}

EXPECTED_MCP_TOOLS = {
    "search_arxiv",
    "search_openalex",
    "search_semantic_scholar",
    "search_europe_pmc",
    "resolve_doi",
    "extract_pdf_text",
    "log_source",
    "log_evidence",
    "log_claim",
    "audit_study_ledger",
    "score_research_topic",
    "record_experiment_run",
}

MARKER_RE = re.compile(r"\b(TODO|FIXME|TBD|XXX)\s*:")


def verify_all() -> list[str]:
    errors: list[str] = []

    for rel in REQUIRED_FILES:
        p = REPO_ROOT / rel
        if not p.exists():
            errors.append(f"Missing required file: {rel}")

    # Rule size cap check (<24,000 bytes)
    for rule_rel in (
        "AGENTS.md",
        "GEMINI.md",
        ".agents/plugins/research-by-agent-lab/rules/AGENTS.md",
    ):
        rp = REPO_ROOT / rule_rel
        if rp.exists() and rp.stat().st_size >= 24_000:
            errors.append(f"Rule file exceeds 24,000-byte limit: {rule_rel} ({rp.stat().st_size} bytes)")

    # Unresolved placeholder marker check across docs/skills/templates
    for folder in ("docs", "templates", ".agents/plugins/research-by-agent-lab/skills"):
        base = REPO_ROOT / folder
        if not base.exists():
            continue
        for md in base.rglob("*.md"):
            text = md.read_text(encoding="utf-8")
            m = MARKER_RE.search(text)
            if m:
                errors.append(f"Unresolved marker {m.group(0)!r} in {md.relative_to(REPO_ROOT)}")

    # Plugin JSON validation
    plugin_dir = REPO_ROOT / ".agents/plugins/research-by-agent-lab"
    plugin_json_path = plugin_dir / "plugin.json"
    if plugin_json_path.exists():
        pj = json.loads(plugin_json_path.read_text(encoding="utf-8"))
        unknown = set(pj.keys()) - ALLOWED_PLUGIN_FIELDS
        if unknown:
            errors.append(f"plugin.json has unsupported top-level fields: {sorted(unknown)}")
        if len(pj.get("suggestedPrompts", [])) > 3:
            errors.append("plugin.json suggestedPrompts exceeds max of 3")

    for jf in ("mcp_config.json", "hooks.json"):
        jp = plugin_dir / jf
        if jp.exists():
            json.loads(jp.read_text(encoding="utf-8"))

    # Consolidated meta_research/sources.jsonl validation
    src_jsonl = REPO_ROOT / "meta_research" / "sources.jsonl"
    if src_jsonl.exists():
        lines = [ln for ln in src_jsonl.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if len(lines) < 100:
            errors.append(f"Expected >=100 verified meta-research sources, found {len(lines)}")
        for idx, ln in enumerate(lines, 1):
            rec = json.loads(ln)
            if not rec.get("url") or not rec.get("title"):
                errors.append(f"meta_research/sources.jsonl line {idx} missing url or title")

    # MCP server tool registration check
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    if names != EXPECTED_MCP_TOOLS:
        errors.append(f"MCP tool mismatch: expected {sorted(EXPECTED_MCP_TOOLS)}, got {sorted(names)}")

    # Hook execution smoke test using .venv python
    venv_py = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
    if venv_py.exists():
        s_hook = plugin_dir / "hooks" / "session_start.py"
        res1 = subprocess.run(
            [str(venv_py), str(s_hook)],
            input=json.dumps({"conversationId": "verify-test", "hookEventName": "SessionStart"}),
            text=True,
            capture_output=True,
            timeout=10,
        )
        if res1.returncode != 0 or "injectSteps" not in res1.stdout:
            errors.append(f"session_start.py failed: rc={res1.returncode} out={res1.stdout} err={res1.stderr}")

        p_hook = plugin_dir / "hooks" / "post_write_audit.py"
        res2 = subprocess.run(
            [str(venv_py), str(p_hook)],
            input=json.dumps(
                {"conversationId": "verify-test", "toolCall": {"name": "write_file", "args": {"Path": "README.md"}}}
            ),
            text=True,
            capture_output=True,
            timeout=10,
        )
        if res2.returncode != 0 or res2.stdout.strip() != "{}":
            errors.append(f"post_write_audit.py failed: rc={res2.returncode} out={res2.stdout} err={res2.stderr}")

    return errors


def main() -> None:
    errors = verify_all()
    if errors:
        for err in errors:
            print(f"[FAIL] {err}")
        raise SystemExit(1)
    print("ALL LAB CHECKS PASSED")


if __name__ == "__main__":
    main()
