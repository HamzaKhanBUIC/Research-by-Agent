"""Stage 3 Data Harvest for Study 1: Crossref Retraction Watch, OpenAlex, NC-1, and arXiv shadow preprints."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import sys
import time
from datetime import UTC, date, datetime
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any
from urllib.parse import quote
import xml.etree.ElementTree as ET

import httpx
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402

RW_CSV_URL = "https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv"
USER_AGENT = "ResearchByAgentLab/1.0 (https://github.com/HamzaKhanBUIC; mailto:hamzaimranstudent@gmail.com)"
HARVEST_SEED = 42


def _parse_rw_date(raw: str) -> date | None:
    s = (raw or "").strip()
    if not s:
        return None
    s_date = s.split()[0]
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(s_date, fmt).date()
        except ValueError:
            continue
    return None


def _valid_doi(raw: str) -> str | None:
    norm = lab_core.normalize_doi(raw or "").lower()
    if not norm or norm in {"unavailable", "na", "n/a", "none"}:
        return None
    if not norm.startswith("10.") or "/" not in norm:
        return None
    if any(ch.isspace() for ch in norm):
        return None
    return norm


def _normalize_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def _download_rw_csv(dest: Path, force: bool = False) -> dict[str, Any]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists() or force:
        with httpx.stream("GET", RW_CSV_URL, follow_redirects=True, timeout=60.0, headers={"User-Agent": USER_AGENT}) as r:
            r.raise_for_status()
            with dest.open("wb") as fh:
                for chunk in r.iter_bytes(chunk_size=1024 * 256):
                    fh.write(chunk)
    raw_bytes = dest.read_bytes()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    return {
        "url": RW_CSV_URL,
        "local_path": str(dest),
        "size_bytes": len(raw_bytes),
        "sha256": sha256,
        "downloaded_utc": datetime.now(UTC).isoformat(),
    }


def _fetch_openalex_batch(client: httpx.Client, dois: list[str]) -> dict[str, dict[str, Any]]:
    """Resolve up to 40 DOIs against OpenAlex works filter."""
    out: dict[str, dict[str, Any]] = {}
    if not dois:
        return out
    filter_val = "doi:" + "|".join(quote(d, safe="/") for d in dois)
    params = {
        "filter": filter_val,
        "per-page": 50,
        "select": "id,doi,title,publication_year,is_retracted,cited_by_count,counts_by_year,primary_topic,primary_location,locations,ids",
    }
    for attempt in range(4):
        resp = client.get("https://api.openalex.org/works", params=params)
        if resp.status_code == 429:
            time.sleep(2.0 * (attempt + 1))
            continue
        resp.raise_for_status()
        for w in resp.json().get("results", []):
            d = _valid_doi(w.get("doi") or "")
            if d:
                out[d] = w
        break
    return out


def _sample_non_retracted_crossref(
    client: httpx.Client,
    target_n: int,
    excluded_dois: set[str],
    seed: int,
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    seen: set[str] = set()
    collected: list[dict[str, Any]] = []
    for _ in range(12):
        if len(collected) >= target_n:
            break
        resp = client.get(
            "https://api.crossref.org/works",
            params={
                "filter": "from-pub-date:2024-01-01,until-pub-date:2026-11-26,type:journal-article",
                "sample": 100,
                "select": "DOI,title,publisher,issued,update-to,relation",
            },
        )
        if resp.status_code == 429:
            time.sleep(2.0)
            continue
        resp.raise_for_status()
        items = resp.json().get("message", {}).get("items", [])
        rng.shuffle(items)
        for it in items:
            d = _valid_doi(it.get("DOI") or "")
            if not d or d in excluded_dois or d in seen:
                continue
            updates = it.get("update-to") or []
            if any("retract" in str(u.get("type", "")).lower() for u in updates):
                continue
            seen.add(d)
            title_list = it.get("title") or [""]
            date_parts = ((it.get("issued") or {}).get("date-parts") or [[None]])[0]
            collected.append(
                {
                    "doi": d,
                    "title": title_list[0] if title_list else "",
                    "publisher": it.get("publisher") or "",
                    "pub_year": date_parts[0] if date_parts else None,
                }
            )
            if len(collected) >= target_n:
                break
        time.sleep(0.35)
    return collected


def _check_arxiv_shadow(
    client: httpx.Client,
    candidates: list[dict[str, Any]],
    max_queries: int = 60,
) -> list[dict[str, Any]]:
    """Query arXiv Atom API on bounded technical subsample to detect unflagged preprint shadows."""
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    matches: list[dict[str, Any]] = []
    for idx, row in enumerate(candidates[:max_queries]):
        title = (row.get("title") or "").strip()
        if len(title) < 20:
            continue
        norm_target = _normalize_title(title)
        first_author = (row.get("author") or "").split(";")[0].strip()
        surname = re.sub(r"[^a-z]", "", first_author.split()[-1].lower()) if first_author else ""
        # Use sanitized phrase words for reliable Atom query
        words = [w for w in norm_target.split() if len(w) > 2][:10]
        if len(words) < 4:
            continue
        q = "ti:" + " AND ti:".join(words)
        try:
            resp = client.get(
                "https://export.arxiv.org/api/query",
                params={"search_query": q, "start": 0, "max_results": 3},
            )
            resp.raise_for_status()
            root = ET.fromstring(resp.text)
            for entry in root.findall("atom:entry", ns):
                arx_title = re.sub(r"\s+", " ", (entry.findtext("atom:title", default="", namespaces=ns) or "")).strip()
                ratio = SequenceMatcher(None, norm_target, _normalize_title(arx_title)).ratio()
                if ratio < 0.88:
                    continue
                arx_authors = [
                    (a.findtext("atom:name", default="", namespaces=ns) or "").lower()
                    for a in entry.findall("atom:author", ns)
                ]
                if surname and not any(surname in au for au in arx_authors):
                    continue
                arx_id = (entry.findtext("atom:id", default="", namespaces=ns) or "").rsplit("/", 1)[-1]
                summary = (entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
                comment = (entry.findtext("arxiv:comment", default="", namespaces=ns) or "").strip()
                combined = f"{arx_title} {comment} {summary}".lower()
                has_notice = any(tok in combined for tok in ("retract", "withdrawn", "withdraw"))
                matches.append(
                    {
                        "doi": row["doi"],
                        "retraction_date": row["retraction_date"],
                        "retraction_year": row["retraction_year"],
                        "publisher": row["publisher"],
                        "oa_is_retracted": row["oa_is_retracted"],
                        "arxiv_id": arx_id,
                        "title_similarity": round(ratio, 4),
                        "arxiv_comment": comment[:200],
                        "has_retraction_notice": has_notice,
                    }
                )
                break
        except Exception as exc:
            print(f"[warn] arXiv probe {idx} failed: {exc}")
        time.sleep(3.1)
    return matches


def main() -> None:
    parser = argparse.ArgumentParser(description="Harvest Study 1 data.")
    parser.add_argument("--force-download", action="store_true")
    parser.add_argument("--per-year", type=int, default=500)
    parser.add_argument("--control-n", type=int, default=500)
    parser.add_argument("--arxiv-cap", type=int, default=60)
    args = parser.parse_args()

    raw_csv = STUDY_DIR / "data" / "raw" / "retraction_watch.csv"
    proc_dir = STUDY_DIR / "data" / "processed"
    proc_dir.mkdir(parents=True, exist_ok=True)

    manifest = _download_rw_csv(raw_csv, force=args.force_download)
    harvest_date = datetime.now(UTC).date()
    manifest["harvest_date_utc"] = harvest_date.isoformat()

    all_rw_dois: set[str] = set()
    seen_target_dois: dict[str, dict[str, Any]] = {}
    total_rows = 0

    with raw_csv.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            total_rows += 1
            d_orig = _valid_doi(row.get("OriginalPaperDOI") or "")
            d_ret = _valid_doi(row.get("RetractionDOI") or "")
            if d_orig:
                all_rw_dois.add(d_orig)
            if d_ret:
                all_rw_dois.add(d_ret)

            if (row.get("RetractionNature") or "").strip().lower() != "retraction":
                continue
            if not d_orig:
                continue
            r_date = _parse_rw_date(row.get("RetractionDate") or "")
            if r_date is None or not (date(2024, 1, 1) <= r_date <= harvest_date):
                continue

            rec = {
                "record_id": (row.get("Record ID") or "").strip(),
                "doi": d_orig,
                "retraction_doi": d_ret or "",
                "title": (row.get("Title") or "").strip(),
                "subject": (row.get("Subject") or "").strip(),
                "journal": (row.get("Journal") or "").strip(),
                "publisher": (row.get("Publisher") or "").strip(),
                "country": (row.get("Country") or "").strip(),
                "author": (row.get("Author") or "").strip(),
                "retraction_date": r_date.isoformat(),
                "retraction_year": r_date.year,
                "original_paper_date": (row.get("OriginalPaperDate") or "").strip(),
                "days_since_retraction": (harvest_date - r_date).days,
                "reason": (row.get("Reason") or "").strip(),
            }
            if d_orig not in seen_target_dois or rec["retraction_date"] < seen_target_dois[d_orig]["retraction_date"]:
                seen_target_dois[d_orig] = rec

    cohort_pool = list(seen_target_dois.values())
    by_yr_counts = {y: sum(1 for r in cohort_pool if r["retraction_year"] == y) for y in (2024, 2025, 2026)}
    print(f"Total RW rows={total_rows}, 2024-2026 unique retraction DOIs={len(cohort_pool)}, counts={by_yr_counts}")
    assert len(cohort_pool) > 5000, f"Midterm check failed: only {len(cohort_pool)} valid 2024-2026 retractions"

    rng = random.Random(HARVEST_SEED)
    # Midterm Pilot: 50 DOIs
    pilot_pool = sorted(cohort_pool, key=lambda r: r["doi"])
    pilot_sample = rng.sample(pilot_pool, 50)

    with httpx.Client(timeout=25.0, follow_redirects=True, headers={"User-Agent": USER_AGENT}) as client:
        pilot_oa = _fetch_openalex_batch(client, [r["doi"] for r in pilot_sample])
        pilot_cov = len(pilot_oa) / len(pilot_sample)
        pilot_missed = sum(1 for r in pilot_sample if r["doi"] in pilot_oa and not pilot_oa[r["doi"]].get("is_retracted"))
        print(f"Midterm pilot coverage={pilot_cov:.3f} ({len(pilot_oa)}/50), pilot_missed={pilot_missed}")
        lab_core.record_experiment_run(
            study_dir=str(STUDY_DIR),
            run_id="pilot_001",
            hypothesis_id="Midterm_Go_NoGo",
            command="uv run python experiments/harvest_data.py (50-DOI pilot)",
            primary_metric_name="openalex_pilot_coverage",
            primary_metric_value=round(pilot_cov, 4),
            baseline_value=0.70,
            seed=HARVEST_SEED,
            decision="keep" if pilot_cov >= 0.70 else "crash",
            notes=f"pilot_indexed={len(pilot_oa)}/50, pilot_missed={pilot_missed}",
        )
        if pilot_cov < 0.70:
            raise RuntimeError(f"Midterm pilot failed: OpenAlex coverage {pilot_cov:.3f} < 0.70")

        # Stratified sample by year
        sampled_retracted: list[dict[str, Any]] = []
        for yr in (2024, 2025, 2026):
            yr_rows = sorted([r for r in cohort_pool if r["retraction_year"] == yr], key=lambda r: r["doi"])
            k = min(args.per_year, len(yr_rows))
            sampled_retracted.extend(rng.sample(yr_rows, k))

        oa_map: dict[str, dict[str, Any]] = {}
        for i in range(0, len(sampled_retracted), 40):
            batch = [r["doi"] for r in sampled_retracted[i : i + 40]]
            oa_map.update(_fetch_openalex_batch(client, batch))
            time.sleep(0.25)

        enriched_retracted: list[dict[str, Any]] = []
        for r in sampled_retracted:
            w = oa_map.get(r["doi"])
            locs = (w or {}).get("locations") or []
            has_arxiv_loc = any("arxiv" in str((loc.get("source") or {}).get("display_name", "")).lower() or "arxiv.org" in str(loc.get("landing_page_url", "")).lower() for loc in locs)
            oa_arxiv_id = ((w or {}).get("ids") or {}).get("arxiv")
            topic = ((w or {}).get("primary_topic") or {}).get("display_name") or ""
            domain = (((w or {}).get("primary_topic") or {}).get("domain") or {}).get("display_name") or ""
            enriched_retracted.append(
                {
                    **r,
                    "oa_indexed": w is not None,
                    "oa_id": (w or {}).get("id") or "",
                    "oa_is_retracted": bool((w or {}).get("is_retracted")) if w is not None else None,
                    "oa_cited_by_count": (w or {}).get("cited_by_count") if w is not None else None,
                    "oa_pub_year": (w or {}).get("publication_year") if w is not None else None,
                    "oa_domain": domain,
                    "oa_topic": topic,
                    "oa_has_arxiv": bool(has_arxiv_loc or oa_arxiv_id),
                }
            )

        # Negative Control NC-1
        nc1_raw = _sample_non_retracted_crossref(client, args.control_n, all_rw_dois, HARVEST_SEED)
        nc1_oa: dict[str, dict[str, Any]] = {}
        for i in range(0, len(nc1_raw), 40):
            batch = [r["doi"] for r in nc1_raw[i : i + 40]]
            nc1_oa.update(_fetch_openalex_batch(client, batch))
            time.sleep(0.25)

        enriched_nc1: list[dict[str, Any]] = []
        for r in nc1_raw:
            w = nc1_oa.get(r["doi"])
            enriched_nc1.append(
                {
                    **r,
                    "oa_indexed": w is not None,
                    "oa_id": (w or {}).get("id") or "",
                    "oa_is_retracted": bool((w or {}).get("is_retracted")) if w is not None else None,
                    "oa_cited_by_count": (w or {}).get("cited_by_count") if w is not None else None,
                }
            )

        # arXiv Shadow Preprint Audit on technical/quant subsample
        tech_keywords = ("computer", "artificial", "mathematics", "physics", "statistics", "engineering", "technology", "bioinformatics")
        tech_candidates = [
            r
            for r in enriched_retracted
            if r["oa_indexed"]
            and (
                r["oa_has_arxiv"]
                or any(kw in r["subject"].lower() or kw in r["oa_topic"].lower() or kw in r["oa_domain"].lower() for kw in tech_keywords)
            )
        ]
        tech_candidates = sorted(tech_candidates, key=lambda r: r["doi"])
        if len(tech_candidates) > args.arxiv_cap:
            tech_candidates = rng.sample(tech_candidates, args.arxiv_cap)
        arxiv_matches = _check_arxiv_shadow(client, tech_candidates, max_queries=args.arxiv_cap)

    pd.DataFrame(enriched_retracted).to_csv(proc_dir / "retracted_cohort.csv", index=False)
    pd.DataFrame(enriched_nc1).to_csv(proc_dir / "negative_control_cohort.csv", index=False)
    pd.DataFrame(arxiv_matches).to_csv(proc_dir / "arxiv_shadow_matches.csv", index=False)

    manifest["total_rw_rows"] = total_rows
    manifest["rw_2024_2026_unique_retractions"] = len(cohort_pool)
    manifest["rw_2024_2026_by_year"] = by_yr_counts
    manifest["sampled_retracted_n"] = len(enriched_retracted)
    manifest["sampled_nc1_n"] = len(enriched_nc1)
    manifest["arxiv_probed_n"] = len(tech_candidates)
    manifest["arxiv_matched_n"] = len(arxiv_matches)
    (STUDY_DIR / "data" / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Harvest complete:", json.dumps({k: manifest[k] for k in ("sampled_retracted_n", "sampled_nc1_n", "arxiv_probed_n", "arxiv_matched_n")}))


if __name__ == "__main__":
    main()
