"""Core scholarly retrieval, provenance ledger, topic scoring, and experiment ratchet logic."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx
from pypdf import PdfReader

DEFAULT_USER_AGENT = "ResearchByAgentLab/1.0 (https://github.com/HamzaKhanBUIC; mailto:research@rba-lab.local)"
VALID_TIERS = {"E1", "E2", "E3", "E4"}
VALID_CLAIM_STATUSES = {"supported", "contested", "falsified", "unverified"}
VALID_DECISIONS = {"keep", "discard", "crash", "baseline"}
VALID_POPULARITY = {"high", "medium", "low"}


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


def _http_headers(extra: dict[str, str] | None = None) -> dict[str, str]:
    ua = os.environ.get("RBA_USER_AGENT", DEFAULT_USER_AGENT)
    headers = {"User-Agent": ua, "Accept": "application/json"}
    if extra:
        headers.update(extra)
    return headers


def _reconstruct_openalex_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    if not inverted_index:
        return ""
    max_pos = max((pos for positions in inverted_index.values() for pos in positions), default=-1)
    if max_pos < 0:
        return ""
    words = [""] * (max_pos + 1)
    for token, positions in inverted_index.items():
        for pos in positions:
            if 0 <= pos < len(words):
                words[pos] = token
    return " ".join(w for w in words if w).strip()


def normalize_doi(doi: str) -> str:
    cleaned = doi.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "doi:"):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix) :]
            break
    return cleaned.strip()


async def search_arxiv_async(
    query: str,
    max_results: int = 10,
    sort_by: str = "relevance",
    client: httpx.AsyncClient | None = None,
) -> dict[str, Any]:
    """Query the arXiv Atom API and return normalized paper records."""
    max_results = max(1, min(int(max_results), 50))
    valid_sort = {"relevance", "lastUpdatedDate", "submittedDate"}
    sort_param = sort_by if sort_by in valid_sort else "relevance"
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max_results,
        "sortBy": sort_param,
        "sortOrder": "descending",
    }

    owns_client = client is None
    if owns_client:
        client = httpx.AsyncClient(
            timeout=20.0, follow_redirects=True, headers=_http_headers({"Accept": "application/atom+xml"})
        )
    try:
        resp = await client.get("https://export.arxiv.org/api/query", params=params)
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
    finally:
        if owns_client:
            await client.aclose()

    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    results: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", ns):
        id_url = (entry.findtext("atom:id", default="", namespaces=ns) or "").strip()
        arxiv_id = id_url.rsplit("/", 1)[-1] if id_url else ""
        title = re.sub(r"\s+", " ", (entry.findtext("atom:title", default="", namespaces=ns) or "")).strip()
        summary = re.sub(r"\s+", " ", (entry.findtext("atom:summary", default="", namespaces=ns) or "")).strip()
        published = (entry.findtext("atom:published", default="", namespaces=ns) or "").strip()
        updated = (entry.findtext("atom:updated", default="", namespaces=ns) or "").strip()
        authors = [
            (a.findtext("atom:name", default="", namespaces=ns) or "").strip() for a in entry.findall("atom:author", ns)
        ]
        categories = [c.attrib.get("term", "") for c in entry.findall("atom:category", ns) if c.attrib.get("term")]
        pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else ""
        for link in entry.findall("atom:link", ns):
            if link.attrib.get("title") == "pdf" and link.attrib.get("href"):
                pdf_url = link.attrib["href"]
                break
        results.append(
            {
                "arxiv_id": arxiv_id,
                "url": id_url,
                "pdf_url": pdf_url,
                "title": title,
                "authors": [a for a in authors if a],
                "published": published,
                "updated": updated,
                "categories": categories,
                "summary": summary,
            }
        )

    return {"source": "arxiv", "query": query, "count": len(results), "results": results}


async def search_openalex_async(
    query: str,
    max_results: int = 10,
    from_year: int | None = None,
    min_citations: int | None = None,
    client: httpx.AsyncClient | None = None,
) -> dict[str, Any]:
    """Query OpenAlex works with retraction flags and open-access metadata."""
    max_results = max(1, min(int(max_results), 50))
    params: dict[str, Any] = {"search": query, "per-page": max_results}
    filters: list[str] = []
    if from_year is not None:
        filters.append(f"publication_year:>{int(from_year) - 1}")
    if min_citations is not None:
        filters.append(f"cited_by_count:>{int(min_citations) - 1}")
    if filters:
        params["filter"] = ",".join(filters)
    api_key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if api_key:
        params["api_key"] = api_key

    owns_client = client is None
    if owns_client:
        client = httpx.AsyncClient(timeout=20.0, follow_redirects=True, headers=_http_headers())
    try:
        resp = await client.get("https://api.openalex.org/works", params=params)
        resp.raise_for_status()
        payload = resp.json()
    finally:
        if owns_client:
            await client.aclose()

    results: list[dict[str, Any]] = []
    for w in payload.get("results", []):
        primary_loc = w.get("primary_location") or {}
        source_info = primary_loc.get("source") or {}
        oa_info = w.get("open_access") or {}
        authors = [(auth.get("author") or {}).get("display_name", "") for auth in w.get("authorships", [])]
        results.append(
            {
                "openalex_id": w.get("id", ""),
                "doi": normalize_doi(w.get("doi") or "") if w.get("doi") else None,
                "title": w.get("display_name") or w.get("title") or "",
                "year": w.get("publication_year"),
                "cited_by_count": w.get("cited_by_count", 0),
                "venue": source_info.get("display_name"),
                "authors": [a for a in authors if a],
                "open_access_url": oa_info.get("oa_url"),
                "is_retracted": bool(w.get("is_retracted", False)),
                "abstract": _reconstruct_openalex_abstract(w.get("abstract_inverted_index")),
            }
        )

    return {
        "source": "openalex",
        "query": query,
        "total_matches": (payload.get("meta") or {}).get("count"),
        "count": len(results),
        "results": results,
    }


async def search_semantic_scholar_async(
    query: str,
    max_results: int = 10,
    year: str | None = None,
    client: httpx.AsyncClient | None = None,
) -> dict[str, Any]:
    """Query Semantic Scholar Graph API with graceful 429 rate-limit handling."""
    max_results = max(1, min(int(max_results), 50))
    params: dict[str, Any] = {
        "query": query,
        "limit": max_results,
        "fields": "paperId,title,year,venue,citationCount,tldr,externalIds,openAccessPdf,authors",
    }
    if year:
        params["year"] = year
    extra_headers: dict[str, str] = {}
    api_key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    if api_key:
        extra_headers["x-api-key"] = api_key

    owns_client = client is None
    if owns_client:
        client = httpx.AsyncClient(timeout=20.0, follow_redirects=True, headers=_http_headers(extra_headers))
    try:
        resp = await client.get("https://api.semanticscholar.org/graph/v1/paper/search", params=params)
        if resp.status_code == 429:
            retry_after = resp.headers.get("Retry-After", "")
            if retry_after.isdigit() and int(retry_after) <= 3:
                await asyncio.sleep(int(retry_after))
                resp = await client.get("https://api.semanticscholar.org/graph/v1/paper/search", params=params)
        if resp.status_code == 429:
            return {
                "source": "semantic_scholar",
                "status": "rate_limited",
                "http_status": 429,
                "query": query,
                "count": 0,
                "results": [],
                "note": (
                    "Unauthenticated Semantic Scholar pool throttled (HTTP 429). "
                    "Set SEMANTIC_SCHOLAR_API_KEY or use search_openalex/search_arxiv."
                ),
            }
        resp.raise_for_status()
        payload = resp.json()
    finally:
        if owns_client:
            await client.aclose()

    results: list[dict[str, Any]] = []
    for p in payload.get("data", []):
        ext = p.get("externalIds") or {}
        oa_pdf = p.get("openAccessPdf") or {}
        tldr = (p.get("tldr") or {}).get("text")
        authors = [a.get("name", "") for a in p.get("authors", []) if a.get("name")]
        results.append(
            {
                "paperId": p.get("paperId"),
                "title": p.get("title"),
                "year": p.get("year"),
                "venue": p.get("venue"),
                "citationCount": p.get("citationCount"),
                "tldr": tldr,
                "doi": ext.get("DOI"),
                "arxiv_id": ext.get("ArXiv"),
                "openAccessPdf": oa_pdf.get("url"),
                "authors": authors,
            }
        )

    return {"source": "semantic_scholar", "status": "ok", "query": query, "count": len(results), "results": results}


async def _pubmed_fallback_async(query: str, max_results: int, client: httpx.AsyncClient) -> dict[str, Any]:
    """Fallback query to NCBI PubMed E-utilities when Europe PMC is unavailable."""
    search_params: dict[str, Any] = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json",
    }
    ncbi_key = os.environ.get("NCBI_API_KEY", "").strip()
    if ncbi_key:
        search_params["api_key"] = ncbi_key

    s_resp = await client.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi", params=search_params)
    s_resp.raise_for_status()
    id_list = (s_resp.json().get("esearchresult") or {}).get("idlist", [])
    if not id_list:
        return {"source": "pubmed_fallback", "query": query, "count": 0, "results": []}

    sum_params: dict[str, Any] = {"db": "pubmed", "id": ",".join(id_list), "retmode": "json"}
    if ncbi_key:
        sum_params["api_key"] = ncbi_key
    m_resp = await client.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi", params=sum_params)
    m_resp.raise_for_status()
    summary_map = m_resp.json().get("result") or {}

    results: list[dict[str, Any]] = []
    for pmid in id_list:
        rec = summary_map.get(pmid) or {}
        doi = None
        for aid in rec.get("articleids", []):
            if aid.get("idtype") == "doi":
                doi = aid.get("value")
                break
        results.append(
            {
                "pmid": pmid,
                "pmcid": None,
                "doi": doi,
                "title": rec.get("title", ""),
                "pubYear": (rec.get("pubdate") or "")[:4],
                "journalTitle": rec.get("fulljournalname") or rec.get("source"),
                "citedByCount": None,
                "isOpenAccess": None,
                "abstractText": "",
            }
        )
    return {"source": "pubmed_fallback", "query": query, "count": len(results), "results": results}


async def search_europe_pmc_async(
    query: str,
    max_results: int = 10,
    client: httpx.AsyncClient | None = None,
) -> dict[str, Any]:
    """Query Europe PMC REST API with automatic fallback to PubMed E-utilities on timeout/5xx."""
    max_results = max(1, min(int(max_results), 50))
    params = {"query": query, "format": "json", "resultType": "core", "pageSize": max_results}

    owns_client = client is None
    if owns_client:
        client = httpx.AsyncClient(timeout=15.0, follow_redirects=True, headers=_http_headers())
    try:
        try:
            resp = await client.get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", params=params)
            resp.raise_for_status()
            payload = resp.json()
            raw_list = (payload.get("resultList") or {}).get("result", [])
            results = [
                {
                    "pmid": r.get("pmid"),
                    "pmcid": r.get("pmcid"),
                    "doi": r.get("doi"),
                    "title": r.get("title"),
                    "pubYear": r.get("pubYear"),
                    "journalTitle": r.get("journalTitle"),
                    "citedByCount": r.get("citedByCount"),
                    "isOpenAccess": r.get("isOpenAccess") == "Y",
                    "abstractText": r.get("abstractText", ""),
                }
                for r in raw_list
            ]
            return {
                "source": "europe_pmc",
                "fallback_used": None,
                "query": query,
                "count": len(results),
                "results": results,
            }
        except (httpx.TimeoutException, httpx.HTTPStatusError, httpx.RequestError) as exc:
            fb = await _pubmed_fallback_async(query, max_results, client)
            fb["fallback_used"] = f"pubmed_eutils (epmc_error: {type(exc).__name__})"
            return fb
    finally:
        if owns_client:
            await client.aclose()


def _build_bibtex(meta: dict[str, Any]) -> str:
    authors = meta.get("authors") or ["Unknown"]
    first_surname = re.sub(r"[^A-Za-z0-9]", "", authors[0].split()[-1]) or "Unknown"
    year = str(meta.get("year") or "nd")
    title_word = re.sub(r"[^A-Za-z0-9]", "", (meta.get("title") or "work").split()[0]).lower()
    key = f"{first_surname}{year}{title_word}"
    entry_type = "article" if meta.get("venue") else "misc"
    author_str = " and ".join(authors)
    lines = [
        f"@{entry_type}{{{key},",
        f"  title = {{{meta.get('title') or ''}}},",
        f"  author = {{{author_str}}},",
        f"  year = {{{year}}},",
    ]
    if meta.get("venue"):
        lines.append(f"  journal = {{{meta['venue']}}},")
    if meta.get("doi"):
        lines.append(f"  doi = {{{meta['doi']}}},")
    lines.append("}")
    return "\n".join(lines)


async def resolve_doi_async(
    doi: str,
    client: httpx.AsyncClient | None = None,
) -> dict[str, Any]:
    """Resolve a DOI via Crossref + free OpenAlex singleton lookup, checking retraction status."""
    norm = normalize_doi(doi)
    if not norm:
        raise ValueError("DOI cannot be empty")

    owns_client = client is None
    if owns_client:
        client = httpx.AsyncClient(timeout=20.0, follow_redirects=True, headers=_http_headers())
    try:
        cr_resp = await client.get(f"https://api.crossref.org/works/{quote(norm, safe='/')}")
        cr_resp.raise_for_status()
        msg = cr_resp.json().get("message") or {}

        oa_retracted = False
        try:
            oa_resp = await client.get(f"https://api.openalex.org/works/https://doi.org/{quote(norm, safe='/')}")
            if oa_resp.status_code == 200:
                oa_retracted = bool(oa_resp.json().get("is_retracted", False))
        except httpx.HTTPError:
            pass
    finally:
        if owns_client:
            await client.aclose()

    title_list = msg.get("title") or []
    title = title_list[0] if title_list else ""
    authors = [
        f"{a.get('given', '').strip()} {a.get('family', '').strip()}".strip()
        for a in msg.get("author", [])
        if a.get("family") or a.get("given")
    ]
    date_parts = (
        (msg.get("published-print") or {}).get("date-parts")
        or (msg.get("published-online") or {}).get("date-parts")
        or (msg.get("issued") or {}).get("date-parts")
        or [[None]]
    )
    year = date_parts[0][0] if date_parts and date_parts[0] else None
    container = msg.get("container-title") or []
    venue = container[0] if container else None

    updates = msg.get("update-to") or []
    relations = msg.get("relation") or {}
    retraction_notices = [
        u
        for u in updates
        if "retract" in str(u.get("type", "")).lower() or "retract" in str(u.get("label", "")).lower()
    ]
    if "is-retracted-by" in relations:
        retraction_notices.append({"type": "relation:is-retracted-by", "items": relations["is-retracted-by"]})

    is_retracted = bool(retraction_notices or oa_retracted)
    record = {
        "doi": norm,
        "url": f"https://doi.org/{norm}",
        "title": title,
        "authors": authors,
        "year": year,
        "venue": venue,
        "publisher": msg.get("publisher"),
        "type": msg.get("type"),
        "is_retracted": is_retracted,
        "retraction_notices": retraction_notices,
    }
    record["bibtex"] = _build_bibtex(record)
    return record


async def extract_pdf_text_async(
    pdf_url_or_path: str,
    max_pages: int = 15,
    save_dir: str | None = None,
    client: httpx.AsyncClient | None = None,
) -> dict[str, Any]:
    """Download or open a PDF, compute SHA-256, and extract page-indexed text."""
    max_pages = max(1, min(int(max_pages), 100))
    target = pdf_url_or_path.strip()
    is_url = target.lower().startswith(("http://", "https://"))

    if is_url:
        owns_client = client is None
        if owns_client:
            client = httpx.AsyncClient(
                timeout=30.0, follow_redirects=True, headers=_http_headers({"Accept": "application/pdf,*/*"})
            )
        try:
            resp = await client.get(target)
            resp.raise_for_status()
            raw_bytes = resp.content
        finally:
            if owns_client:
                await client.aclose()
        sha256 = hashlib.sha256(raw_bytes).hexdigest()
        dest_dir = Path(save_dir) if save_dir else Path("logs") / "pdf_cache"
        dest_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = dest_dir / f"{sha256[:12]}.pdf"
        pdf_path.write_bytes(raw_bytes)
    else:
        pdf_path = Path(target)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        raw_bytes = pdf_path.read_bytes()
        sha256 = hashlib.sha256(raw_bytes).hexdigest()

    reader = PdfReader(str(pdf_path))
    total_pages = len(reader.pages)
    pages: list[dict[str, Any]] = []
    for idx in range(min(total_pages, max_pages)):
        text = reader.pages[idx].extract_text() or ""
        pages.append({"page": idx + 1, "text": text.strip()})

    return {
        "source": target,
        "saved_path": str(pdf_path),
        "sha256": sha256,
        "total_pages": total_pages,
        "extracted_pages": len(pages),
        "pages": pages,
    }


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped:
                records.append(json.loads(stripped))
    return records


def _append_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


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
    """Append a deduplicated scholarly or dataset source to <study_dir>/sources.jsonl."""
    if evidence_tier not in VALID_TIERS:
        raise ValueError(f"evidence_tier must be one of {sorted(VALID_TIERS)}, got {evidence_tier!r}")
    s_path = Path(study_dir) / "sources.jsonl"
    existing = _read_jsonl(s_path)
    for rec in existing:
        if rec.get("source_id") == source_id:
            return {"status": "already_exists", "source": rec}

    record = {
        "source_id": source_id.strip(),
        "title": title.strip(),
        "url": url.strip(),
        "source_type": source_type.strip(),
        "year": year,
        "authors": authors or [],
        "doi": normalize_doi(doi) if doi else None,
        "evidence_tier": evidence_tier,
        "is_retracted": bool(is_retracted),
        "logged_at": _utc_now(),
    }
    _append_jsonl(s_path, record)
    return {"status": "logged", "source": record}


def log_evidence(
    study_dir: str,
    evidence_id: str,
    source_id: str,
    quote_or_metric: str,
    locator: str,
    notes: str = "",
    sha256: str | None = None,
) -> dict[str, Any]:
    """Append verified evidence linked to an existing source_id in sources.jsonl."""
    study_path = Path(study_dir)
    sources = {r.get("source_id") for r in _read_jsonl(study_path / "sources.jsonl")}
    if source_id not in sources:
        raise ValueError(f"Unknown source_id {source_id!r}: log the source in sources.jsonl first")
    if not locator.strip():
        raise ValueError("locator must be non-empty (e.g., 'page 4, Table 2' or 'ledger.jsonl:run_001')")

    e_path = study_path / "evidence.jsonl"
    for rec in _read_jsonl(e_path):
        if rec.get("evidence_id") == evidence_id:
            return {"status": "already_exists", "evidence": rec}

    record = {
        "evidence_id": evidence_id.strip(),
        "source_id": source_id.strip(),
        "quote_or_metric": quote_or_metric.strip(),
        "locator": locator.strip(),
        "notes": notes.strip(),
        "sha256": sha256,
        "logged_at": _utc_now(),
    }
    _append_jsonl(e_path, record)
    return {"status": "logged", "evidence": record}


def log_claim(
    study_dir: str,
    claim_id: str,
    statement: str,
    evidence_ids: list[str],
    status: str = "supported",
) -> dict[str, Any]:
    """Append a structured scientific claim to <study_dir>/claims.jsonl."""
    if status not in VALID_CLAIM_STATUSES:
        raise ValueError(f"status must be one of {sorted(VALID_CLAIM_STATUSES)}, got {status!r}")
    if status == "supported" and not evidence_ids:
        raise ValueError("A 'supported' claim requires at least one evidence_id")

    c_path = Path(study_dir) / "claims.jsonl"
    for rec in _read_jsonl(c_path):
        if rec.get("claim_id") == claim_id:
            return {"status": "already_exists", "claim": rec}

    record = {
        "claim_id": claim_id.strip(),
        "statement": statement.strip(),
        "evidence_ids": [eid.strip() for eid in evidence_ids if eid.strip()],
        "status": status,
        "logged_at": _utc_now(),
    }
    _append_jsonl(c_path, record)
    return {"status": "logged", "claim": record}


def audit_study_ledger(study_dir: str) -> dict[str, Any]:
    """Deterministic zero-LLM integrity audit over sources.jsonl, evidence.jsonl, and claims.jsonl."""
    study_path = Path(study_dir)
    sources = _read_jsonl(study_path / "sources.jsonl")
    evidence = _read_jsonl(study_path / "evidence.jsonl")
    claims = _read_jsonl(study_path / "claims.jsonl")

    source_map = {s["source_id"]: s for s in sources if "source_id" in s}
    evidence_map = {e["evidence_id"]: e for e in evidence if "evidence_id" in e}

    orphan_evidence: list[dict[str, Any]] = []
    retracted_evidence: list[dict[str, Any]] = []
    for ev in evidence:
        sid = ev.get("source_id")
        if sid not in source_map:
            orphan_evidence.append({"evidence_id": ev.get("evidence_id"), "missing_source_id": sid})
        elif source_map[sid].get("is_retracted"):
            retracted_evidence.append({"evidence_id": ev.get("evidence_id"), "source_id": sid})

    orphan_claims: list[dict[str, Any]] = []
    unverified_claims: list[str] = []
    for cl in claims:
        cid = cl.get("claim_id", "")
        if cl.get("status") == "unverified":
            unverified_claims.append(cid)
        eids = cl.get("evidence_ids") or []
        if cl.get("status") == "supported" and not eids:
            orphan_claims.append({"claim_id": cid, "reason": "supported claim has empty evidence_ids"})
            continue
        missing_eids = [eid for eid in eids if eid not in evidence_map]
        if missing_eids:
            orphan_claims.append({"claim_id": cid, "missing_evidence_ids": missing_eids})

    tier_dist: dict[str, int] = {"E1": 0, "E2": 0, "E3": 0, "E4": 0}
    for s in sources:
        t = s.get("evidence_tier", "")
        if t in tier_dist:
            tier_dist[t] += 1

    passed = (
        len(sources) > 0
        and len(orphan_evidence) == 0
        and len(orphan_claims) == 0
        and len(unverified_claims) == 0
        and len(retracted_evidence) == 0
    )

    return {
        "study_dir": str(study_path),
        "passed": passed,
        "counts": {"sources": len(sources), "evidence": len(evidence), "claims": len(claims)},
        "evidence_tier_distribution": tier_dist,
        "orphan_evidence": orphan_evidence,
        "orphan_claims": orphan_claims,
        "unverified_claims": unverified_claims,
        "retracted_evidence_flags": retracted_evidence,
    }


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
    """Score a candidate research topic with 6 Hard Kill-Gates and the 100-point rubric."""
    tier_norm = popularity_tier.strip().lower()
    if tier_norm not in VALID_POPULARITY:
        raise ValueError(f"popularity_tier must be one of {sorted(VALID_POPULARITY)}, got {popularity_tier!r}")

    axes = {
        "future_scope": float(future_scope),
        "impact": float(impact),
        "gap_validity": float(gap_validity),
        "tractability": float(tractability),
        "falsifiability": float(falsifiability),
        "profile_leverage": float(profile_leverage),
    }
    for k, v in axes.items():
        if not 0.0 <= v <= 10.0:
            raise ValueError(f"Axis {k!r} must be in [0, 10], got {v}")

    failed_gates = [gate for gate, ok in kill_gates.items() if not bool(ok)]
    weighted = round(
        1.5 * axes["future_scope"]
        + 1.5 * axes["impact"]
        + 2.0 * axes["gap_validity"]
        + 2.0 * axes["tractability"]
        + 2.0 * axes["falsifiability"]
        + 1.0 * axes["profile_leverage"],
        2,
    )

    if failed_gates:
        verdict = "REJECT_KILL_GATE"
        final_score = 0.0
    else:
        final_score = weighted
        if final_score >= 80.0:
            verdict = "APPROVE_PRIORITY"
        elif final_score >= 65.0:
            verdict = "APPROVE_BACKLOG"
        elif final_score >= 50.0:
            verdict = "REVISE"
        else:
            verdict = "REJECT"

    return {
        "title": title.strip(),
        "domain": domain.strip(),
        "popularity_tier": tier_norm,
        "raw_weighted_score": weighted,
        "final_score": final_score,
        "verdict": verdict,
        "failed_kill_gates": failed_gates,
        "axes_0_to_10": axes,
    }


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
    """Append an experiment ratchet entry to ledger.jsonl and results.tsv."""
    if decision not in VALID_DECISIONS:
        raise ValueError(f"decision must be one of {sorted(VALID_DECISIONS)}, got {decision!r}")

    exp_dir = Path(study_dir) / "experiments"
    exp_dir.mkdir(parents=True, exist_ok=True)

    delta = round(float(primary_metric_value) - float(baseline_value), 8)
    record = {
        "run_id": run_id.strip(),
        "hypothesis_id": hypothesis_id.strip(),
        "command": command.strip(),
        "primary_metric_name": primary_metric_name.strip(),
        "primary_metric_value": float(primary_metric_value),
        "baseline_value": float(baseline_value),
        "delta": delta,
        "seed": int(seed),
        "decision": decision,
        "notes": notes.strip(),
        "git_commit": git_commit.strip(),
        "timestamp_utc": _utc_now(),
    }
    _append_jsonl(exp_dir / "ledger.jsonl", record)

    tsv_path = exp_dir / "results.tsv"
    if not tsv_path.exists():
        tsv_path.write_text(
            "run_id\thypothesis_id\tcommit\tmetric_name\tmetric_value\tbaseline\tdelta\tseed\tdecision\tdescription\n",
            encoding="utf-8",
        )
    safe_notes = record["notes"].replace("\t", " ").replace("\n", " ")
    with tsv_path.open("a", encoding="utf-8") as fh:
        fh.write(
            f"{record['run_id']}\t{record['hypothesis_id']}\t{record['git_commit'] or 'none'}\t"
            f"{record['primary_metric_name']}\t{record['primary_metric_value']}\t{record['baseline_value']}\t"
            f"{record['delta']}\t{record['seed']}\t{record['decision']}\t{safe_notes}\n"
        )

    return {"status": "recorded", "run": record}


def benjamini_hochberg(p_values: list[float]) -> list[float]:
    """Compute Benjamini-Hochberg FDR-adjusted q-values preserving original order."""
    m = len(p_values)
    if m == 0:
        return []
    for p in p_values:
        if not 0.0 <= p <= 1.0:
            raise ValueError(f"p-value must be in [0, 1], got {p}")
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    q_values = [0.0] * m
    running_min = 1.0
    for rank_idx in range(m - 1, -1, -1):
        orig_idx, p = indexed[rank_idx]
        rank = rank_idx + 1
        candidate = (p * m) / rank
        running_min = min(running_min, candidate)
        q_values[orig_idx] = round(min(1.0, running_min), 8)
    return q_values
