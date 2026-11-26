"""Stage 1 Literature Triangulation & BibTeX generation for Study 1."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402


async def run_triangulation() -> None:
    q_oa1 = await lab_core.search_openalex_async("Hauschke Nazarovets OpenAlex retracted", max_results=5)
    q_oa2 = await lab_core.search_openalex_async(
        "post-retraction citations retracted papers", max_results=8, min_citations=20
    )
    q_oa3 = await lab_core.search_openalex_async("Crossref Retraction Watch dataset", max_results=5)
    q_arx1 = await lab_core.search_arxiv_async("2403.13339", max_results=3)
    q_arx2 = await lab_core.search_arxiv_async("Autonomous Research Agents Verification Gap", max_results=3)
    q_arx3 = await lab_core.search_arxiv_async("2502.18427", max_results=3)

    target_dois = [
        "10.1073/pnas.1708274114",  # Nosek et al. 2018 Preregistration
        "10.1038/s41562-016-0021",  # Munafo et al. 2017 Manifesto
        "10.1111/j.2517-6161.1995.tb02031.x",  # Benjamini & Hochberg 1995
        "10.13003/c23rw1d9",  # Crossref Retraction Watch dataset DOI
    ]
    for r in q_oa2.get("results", []) + q_oa3.get("results", []):
        if r.get("doi") and not r.get("is_retracted"):
            target_dois.append(r["doi"])

    resolved: list[dict] = []
    for d in list(dict.fromkeys(target_dois))[:12]:
        try:
            resolved.append(await lab_core.resolve_doi_async(d))
        except Exception as exc:
            resolved.append({"doi": d, "error": str(exc)})

    out = {
        "oa_hauschke": q_oa1.get("results", []),
        "oa_zombie": q_oa2.get("results", []),
        "oa_rw": q_oa3.get("results", []),
        "arxiv_2403": q_arx1.get("results", []),
        "arxiv_verif": q_arx2.get("results", []),
        "arxiv_2502": q_arx3.get("results", []),
        "resolved_dois": resolved,
    }
    log_file = REPO_ROOT / "logs" / "study1_lit_probe.json"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    for k in ("oa_hauschke", "oa_zombie", "oa_rw", "arxiv_2403", "arxiv_verif", "arxiv_2502"):
        print(f"=== {k} ({len(out[k])}) ===")
        for r in out[k]:
            yr = r.get("year") or r.get("published", "")[:4]
            ident = r.get("doi") or r.get("arxiv_id")
            print(f"  {yr} | {ident} | retracted={r.get('is_retracted')} | {(r.get('title') or '')[:80]}")

    print("=== resolved_dois ===")
    for r in resolved:
        print(f"  {r.get('doi')} | retracted={r.get('is_retracted')} | {(r.get('title') or r.get('error'))[:80]}")

    print("=== RW CSV HEADER PREVIEW ===")
    with httpx.stream(
        "GET",
        "https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv",
        follow_redirects=True,
        timeout=20.0,
    ) as resp:
        it = resp.iter_lines()
        for _ in range(3):
            print(" ", next(it)[:240])


if __name__ == "__main__":
    asyncio.run(run_triangulation())
