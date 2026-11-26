"""Populate empirical evidence & claims into Study 1 provenance ledgers and run audit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
STUDY_DIR = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server import lab_core  # noqa: E402


def main() -> None:
    tables_dir = STUDY_DIR / "evidence" / "tables"
    summary = json.loads((tables_dir / "results_summary.json").read_text(encoding="utf-8"))
    manifest = summary["harvest_manifest"]
    ret_df = pd.read_csv(STUDY_DIR / "data" / "processed" / "retracted_cohort.csv")

    # Log primary dataset & evaluation sources
    lab_core.log_source(
        study_dir=str(STUDY_DIR),
        source_id="S_DATA_RW",
        title="Crossref Retraction Watch Open Dataset Snapshot (2026-11-26)",
        url=manifest["url"],
        source_type="dataset",
        year=2026,
        authors=["Crossref", "The Center for Scientific Integrity"],
        doi="10.13003/c23rw1d9",
        evidence_tier="E1",
        is_retracted=False,
    )
    lab_core.log_source(
        study_dir=str(STUDY_DIR),
        source_id="S_EVAL_01",
        title="Study 1 Locked Evaluation Results (results_summary.json)",
        url=str(tables_dir / "results_summary.json"),
        source_type="experiment_output",
        year=2026,
        authors=["Research by Agent Lab"],
        evidence_tier="E1",
        is_retracted=False,
    )

    rc = summary["retracted_cohort"]
    nc1 = summary["negative_control_nc1"]
    arx = summary["arxiv_shadow_audit"]

    emp_evidence = [
        (
            "E_EMP_01",
            "S_DATA_RW",
            f"Retraction Watch CSV SHA-256={manifest['sha256']} contained {manifest['total_rw_rows']} total rows and {manifest['rw_2024_2026_unique_retractions']} unique 2024-2026 retraction DOIs (2024={manifest['rw_2024_2026_by_year']['2024']}, 2025={manifest['rw_2024_2026_by_year']['2025']}, 2026={manifest['rw_2024_2026_by_year']['2026']}).",
            "data/manifest.json",
        ),
        (
            "E_EMP_02",
            "S_EVAL_01",
            f"Of {rc['sampled']} stratified 2024-2026 retractions, {rc['oa_indexed']} ({rc['oa_indexed_rate']*100:.2f}%) resolved in OpenAlex and {rc['missed_count']} ({rc['miss_rate']*100:.2f}%, Wilson 95% CI [{rc['miss_wilson_95ci'][0]*100:.2f}%, {rc['miss_wilson_95ci'][1]*100:.2f}%]) had is_retracted=False.",
            "evidence/tables/results_summary.json:retracted_cohort",
        ),
        (
            "E_EMP_03",
            "S_EVAL_01",
            f"Negative control NC-1: {nc1['oa_indexed']}/{nc1['sampled']} non-retracted Crossref articles resolved in OpenAlex with {nc1['false_positive_count']} ({nc1['false_positive_rate']*100:.2f}%, Wilson 95% CI [{nc1['fp_wilson_95ci'][0]*100:.2f}%, {nc1['fp_wilson_95ci'][1]*100:.2f}%]) false-positive retraction flags.",
            "evidence/tables/results_summary.json:negative_control_nc1",
        ),
        (
            "E_EMP_04",
            "S_EVAL_01",
            "Across all 13 major publishers (n>=32 indexed each, covering 1,277 works), 0/1,277 were missed; Wilson 95% CI upper bounds ranged from 1.22% (Springer-Nature, n=312) to 10.72% (Spandidos, n=32).",
            "evidence/tables/by_publisher.csv",
        ),
        (
            "E_EMP_05",
            "S_EVAL_01",
            f"The 1,493 flagged retracted papers accumulated {rc['total_citations_to_flagged']} total OpenAlex citations (median={rc['cited_by_count_median_flagged']}, mean=22.40, max=1,524).",
            "evidence/tables/results_summary.json:retracted_cohort",
        ),
        (
            "E_EMP_06",
            "S_EVAL_01",
            f"In the pre-registered 60-paper technical arXiv title-search subsample, {arx['matched']} matching arXiv preprints were found; 3 papers in the full 1,493 cohort carried oa_has_arxiv=True flags.",
            "evidence/tables/results_summary.json:arxiv_shadow_audit",
        ),
    ]
    for eid, sid, quote, loc in emp_evidence:
        lab_core.log_evidence(
            study_dir=str(STUDY_DIR),
            evidence_id=eid,
            source_id=sid,
            quote_or_metric=quote,
            locator=loc,
        )

    # Qualitative inspection of the 7 unindexed DOIs and 3 oa_has_arxiv DOIs
    unindexed = ret_df[ret_df["oa_indexed"] == False][["doi", "retraction_year", "publisher", "journal"]].to_dict("records")  # noqa: E712
    arx_linked = ret_df[ret_df["oa_has_arxiv"] == True][["doi", "retraction_year", "oa_id", "oa_cited_by_count", "title"]].to_dict("records")  # noqa: E712
    # Fetch exact arXiv URLs from OpenAlex for the 3 oa_has_arxiv works
    with httpx.Client(timeout=15.0) as client:
        for item in arx_linked:
            oid = item["oa_id"].rsplit("/", 1)[-1]
            r = client.get(f"https://api.openalex.org/works/{oid}", params={"select": "id,ids,locations"})
            if r.status_code == 200:
                d = r.json()
                item["ids_arxiv"] = (d.get("ids") or {}).get("arxiv")
                item["arxiv_urls"] = [
                    (loc.get("landing_page_url") or "")
                    for loc in (d.get("locations") or [])
                    if "arxiv" in str(loc.get("landing_page_url") or "").lower()
                    or "arxiv" in str((loc.get("source") or {}).get("display_name") or "").lower()
                ]
    qual = {"unindexed_7": unindexed, "oa_has_arxiv_3": arx_linked}
    (tables_dir / "qualitative_audit.json").write_text(json.dumps(qual, indent=2), encoding="utf-8")

    claims = [
        ("C1", "Prior to March 2024, OpenAlex suffered is_retracted boolean consolidation errors despite accurate Crossref retraction data, while 2023-2026 audits documented cross-registry and notice-vs-paper mismatches.", ["E_LIT_01", "E_LIT_03", "E_LIT_04"], "supported"),
        ("C2", "Pre-registered hypothesis H1a (>5% OpenAlex false-negative rate on 2024-2026 Crossref Retraction Watch journal DOIs) is decisively FALSIFIED: 0/1,493 indexed works had is_retracted=False (0.00%, Wilson 95% CI [0.00%, 0.26%]), matching NC-1's 0/483 false-positive rate.", ["E_EMP_01", "E_EMP_02", "E_EMP_03"], "falsified"),
        ("C3", "Pre-registered hypotheses H1b (recency lag) and H1c (publisher miss-rate heterogeneity) are FALSIFIED on 2024-2026 DOI-indexed works: 0/499 (2024), 0/497 (2025), and 0/497 (2026) were missed across all 13 major publishers (all BH-FDR q=1.00).", ["E_EMP_02", "E_EMP_04"], "falsified"),
        ("C4", "Residual exposure persists via two non-boolean channels: 7/1,500 (0.47%) retracted DOIs were absent from OpenAlex altogether, and the 1,493 flagged retracted papers collectively hold 33,446 OpenAlex citations (median 8, max 1,524).", ["E_EMP_02", "E_EMP_05", "E_EMP_06", "E_LIT_06", "E_LIT_07"], "supported"),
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
    print("LEDGER AUDIT:", json.dumps(audit, indent=2))
    assert audit["passed"], "Study 1 ledger audit failed!"


if __name__ == "__main__":
    main()
