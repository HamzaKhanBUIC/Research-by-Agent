"""Research by Agent (RBA-Lab) 12-tool MCP Server (mcp 2.x MCPServer over stdio)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

# Ensure direct script execution (`python mcp_server/rba_lab_mcp.py`) resolves repo root
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402

mcp = MCPServer(
    name="rba-lab-mcp",
    instructions=(
        "Research by Agent (RBA-Lab) institutional research tools: live scholarly search "
        "(arXiv, OpenAlex, Semantic Scholar, Europe PMC/PubMed fallback), Crossref DOI & retraction "
        "resolution, SHA-256 PDF extraction, strict provenance ledger enforcement, topic rubric "
        "scoring, and experiment ratchet logging."
    ),
)


@mcp.tool()
async def search_arxiv(query: str, max_results: int = 10, sort_by: str = "relevance") -> dict[str, Any]:
    """Search arXiv preprints and return canonical IDs, titles, authors, dates, and PDF links."""
    return await lab_core.search_arxiv_async(query=query, max_results=max_results, sort_by=sort_by)


@mcp.tool()
async def search_openalex(
    query: str,
    max_results: int = 10,
    from_year: int | None = None,
    min_citations: int | None = None,
) -> dict[str, Any]:
    """Search OpenAlex works with citation counts, open-access URLs, and retraction flags."""
    return await lab_core.search_openalex_async(
        query=query,
        max_results=max_results,
        from_year=from_year,
        min_citations=min_citations,
    )


@mcp.tool()
async def search_semantic_scholar(
    query: str,
    max_results: int = 10,
    year: str | None = None,
) -> dict[str, Any]:
    """Search Semantic Scholar papers with TLDRs, external IDs, and graceful 429 handling."""
    return await lab_core.search_semantic_scholar_async(query=query, max_results=max_results, year=year)


@mcp.tool()
async def search_europe_pmc(query: str, max_results: int = 10) -> dict[str, Any]:
    """Search Europe PMC (PubMed/PMC/bioRxiv/medRxiv) with automatic PubMed E-utilities fallback."""
    return await lab_core.search_europe_pmc_async(query=query, max_results=max_results)


@mcp.tool()
async def resolve_doi(doi: str) -> dict[str, Any]:
    """Resolve a DOI via Crossref + OpenAlex retraction screening and return canonical BibTeX."""
    return await lab_core.resolve_doi_async(doi=doi)


@mcp.tool()
async def extract_pdf_text(
    pdf_url_or_path: str,
    max_pages: int = 15,
    save_dir: str | None = None,
) -> dict[str, Any]:
    """Download or open a PDF, compute its SHA-256 hash, and extract page-numbered text."""
    return await lab_core.extract_pdf_text_async(
        pdf_url_or_path=pdf_url_or_path,
        max_pages=max_pages,
        save_dir=save_dir,
    )


@mcp.tool()
def log_source(
    study_dir: str,
    source_id: str,
    title: str,
    url: str,
    source_type: str,
    year: int | None = None,
    authors: list[str] | None = None,
    doi: str | None = None,
    evidence_tier: str = "E1",
    is_retracted: bool = False,
) -> dict[str, Any]:
    """Append a deduplicated, evidence-tiered source record to <study_dir>/sources.jsonl."""
    return lab_core.log_source(
        study_dir=study_dir,
        source_id=source_id,
        title=title,
        url=url,
        source_type=source_type,
        year=year,
        authors=authors,
        doi=doi,
        evidence_tier=evidence_tier,
        is_retracted=is_retracted,
    )


@mcp.tool()
def log_evidence(
    study_dir: str,
    evidence_id: str,
    source_id: str,
    quote_or_metric: str,
    locator: str,
    notes: str = "",
    sha256: str | None = None,
) -> dict[str, Any]:
    """Append locator-verified evidence to <study_dir>/evidence.jsonl (requires valid source_id)."""
    return lab_core.log_evidence(
        study_dir=study_dir,
        evidence_id=evidence_id,
        source_id=source_id,
        quote_or_metric=quote_or_metric,
        locator=locator,
        notes=notes,
        sha256=sha256,
    )


@mcp.tool()
def log_claim(
    study_dir: str,
    claim_id: str,
    statement: str,
    evidence_ids: list[str],
    status: str = "supported",
) -> dict[str, Any]:
    """Append a structured scientific claim linked to evidence_ids in <study_dir>/claims.jsonl."""
    return lab_core.log_claim(
        study_dir=study_dir,
        claim_id=claim_id,
        statement=statement,
        evidence_ids=evidence_ids,
        status=status,
    )


@mcp.tool()
def audit_study_ledger(study_dir: str) -> dict[str, Any]:
    """Run a deterministic zero-LLM provenance audit on a study's sources, evidence, and claims."""
    return lab_core.audit_study_ledger(study_dir=study_dir)


@mcp.tool()
def score_research_topic(
    title: str,
    domain: str,
    popularity_tier: str,
    future_scope: float,
    impact: float,
    gap_validity: float,
    tractability: float,
    falsifiability: float,
    profile_leverage: float,
    kill_gates: dict[str, bool],
) -> dict[str, Any]:
    """Compute the 100-point institutional topic score and check all 6 Hard Kill-Gates."""
    return lab_core.score_research_topic(
        title=title,
        domain=domain,
        popularity_tier=popularity_tier,
        future_scope=future_scope,
        impact=impact,
        gap_validity=gap_validity,
        tractability=tractability,
        falsifiability=falsifiability,
        profile_leverage=profile_leverage,
        kill_gates=kill_gates,
    )


@mcp.tool()
def record_experiment_run(
    study_dir: str,
    run_id: str,
    hypothesis_id: str,
    command: str,
    primary_metric_name: str,
    primary_metric_value: float,
    baseline_value: float,
    seed: int,
    decision: str,
    notes: str = "",
    git_commit: str = "",
) -> dict[str, Any]:
    """Log an experiment run (keep/discard/crash/baseline) to ledger.jsonl and results.tsv."""
    return lab_core.record_experiment_run(
        study_dir=study_dir,
        run_id=run_id,
        hypothesis_id=hypothesis_id,
        command=command,
        primary_metric_name=primary_metric_name,
        primary_metric_value=primary_metric_value,
        baseline_value=baseline_value,
        seed=seed,
        decision=decision,
        notes=notes,
        git_commit=git_commit,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
