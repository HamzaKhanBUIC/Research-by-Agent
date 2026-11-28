"""Build a compact (<26k char) self-contained inline review packet for Study 3's Carbon critic."""

from __future__ import annotations

import json
import re
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[1]


def _compact_table(rows: list[dict[str, object]], cols: list[str]) -> str:
    lines = [",".join(cols)]
    for r in rows:
        vals = []
        for c in cols:
            v = r.get(c)
            if isinstance(v, float):
                vals.append(f"{v:.4g}")
            else:
                vals.append(str(v))
        lines.append(",".join(vals))
    return "\n".join(lines)


def main() -> None:
    res = json.loads((STUDY_DIR / "evidence" / "tables" / "results_summary.json").read_text(encoding="utf-8"))
    man = json.loads((STUDY_DIR / "data" / "manifest.json").read_text(encoding="utf-8"))

    main_cols = [
        "cohort",
        "n",
        "stars_median",
        "age_days_median",
        "app_rate",
        "staleness_median_days",
        "exact_pin_mean",
        "upper_bound_mean",
        "unbounded_mean",
        "lockfile_rate",
        "direct_deps_mean",
        "dag_nodes_mean",
        "direct_cve_mean",
        "transitive_cve_mean",
        "total_cve_mean",
        "has_any_cve_rate",
        "has_high_crit_rate",
        "unpatched_age_median_days",
        "survival_n_pairs",
        "survival_events_observed",
        "km_median_days",
    ]
    main_csv = _compact_table(res["main_results"], main_cols)
    strat_cols = [
        "cohort",
        "n",
        "stars_median",
        "exact_pin_mean",
        "upper_bound_mean",
        "unbounded_mean",
        "dag_nodes_mean",
        "has_any_cve_rate",
        "total_cve_mean",
    ]
    strat_csv = _compact_table(res["by_stratum"], strat_cols)
    test_cols = [
        "test_id",
        "metric",
        "ai_stat",
        "sci_stat",
        "effect",
        "stat_val",
        "p_raw",
        "q_bh",
        "significant_fdr_05",
    ]
    tests_csv = _compact_table(res["hypothesis_tests"], test_cols)
    top_csv = "\n".join(
        (STUDY_DIR / "evidence" / "tables" / "top_cves.csv").read_text(encoding="utf-8").strip().splitlines()[:12]
    )

    claims_compact = "\n".join(
        f"{json.loads(ln)['claim_id']}: {json.loads(ln)['statement']}"
        for ln in (STUDY_DIR / "claims.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip() and "C3_EMP_" in ln
    )
    bib_keys = re.findall(r"@\w+\{([^,]+),", (STUDY_DIR / "paper" / "references.bib").read_text(encoding="utf-8"))
    paper_md = (STUDY_DIR / "PAPER.md").read_text(encoding="utf-8").split("## 5. Provenance")[0]
    paper_md = re.sub(r"!\[[^\]]*\]\([^\)]+\)\n?", "", paper_md)
    paper_md = re.sub(r" *\| *", "|", paper_md)
    paper_md = re.sub(r"\n{2,}", "\n", paper_md).strip()

    sections = [
        (
            "INSTRUCTIONS",
            (
                "You are a fresh-context Adversarial Red-Team Peer Reviewer (Role 7) for Study 3.\n"
                "Do NOT call any tools; audit STRICTLY from this inline packet.\n"
                "Verify: (1) Method-code alignment & amendment transparency (pilot_001 -> Amend 001 -> pilot_002 -> "
                "Amend 001b -> pilot_003 GO -> N=71+71 full), (2) Reversal honesty (H1a reversed: AI pins MORE "
                "strictly yet has higher CVEs), (3) Exact numeric parity across PAPER.md, claims, and CSV tables, "
                "(4) m=21 BH-FDR & NC-1/NC-2a/NC-2b rigor, (5) Citations & limitations.\n"
                "Keep reply CONCISE (<400 words) so stdout never truncates: Scores "
                "(Originality/Quality/Soundness/Clarity/Overall 1-10), CRITICAL/MAJOR defects (or 'None'), "
                "and final line `Verdict: PASS | REVISE | REJECT`."
            ),
        ),
        (
            "MANIFEST_AND_CONTROLS",
            json.dumps(
                {k: man[k] for k in ("mode", "manifest_parse_stats", "pypi_direct_resolution", "n_ai", "n_sci")}
                | {"covariate_balance": res["covariate_balance"], "nc2a": res["nc2a_permutation_nulls"]}
            ),
        ),
        ("MAIN_RESULTS_CSV", main_csv),
        ("BY_STRATUM_CSV", strat_csv),
        ("HYPOTHESIS_TESTS_CSV", tests_csv),
        ("TOP_CVES_HEAD", top_csv),
        ("CLAIMS", claims_compact),
        ("PAPER_MD", paper_md),
        ("BIB_KEYS", ", ".join(bib_keys)),
    ]
    out_text = "\n\n".join(f"## === {name} ===\n{body.strip()}" for name, body in sections)
    for name, body in sections:
        print(f"  {name}: {len(body)} chars")
    print(f"TOTAL: {len(out_text)} chars")
    assert len(out_text) < 27000, f"Packet too large: {len(out_text)}"
    out_path = STUDY_DIR / "trace" / "carbon_review_packet.md"
    out_path.write_text(out_text, encoding="utf-8")


if __name__ == "__main__":
    main()
