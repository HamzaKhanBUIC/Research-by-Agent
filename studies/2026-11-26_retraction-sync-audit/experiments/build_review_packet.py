"""Build a compact (<20k char) self-contained inline review packet for Study 1's critic."""

from __future__ import annotations

import json
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[1]


def main() -> None:
    res_obj = json.loads((STUDY_DIR / "evidence" / "tables" / "results_summary.json").read_text(encoding="utf-8"))
    res_obj.get("harvest_manifest", {}).pop("local_path", None)
    res_json = json.dumps(res_obj, separators=(",", ":"))
    qual_json = json.dumps(
        json.loads((STUDY_DIR / "evidence" / "tables" / "qualitative_audit.json").read_text(encoding="utf-8")),
        separators=(",", ":"),
    )
    claims_compact = "\n".join(
        json.dumps({k: v for k, v in json.loads(ln).items() if k != "logged_at"}, separators=(",", ":"))
        for ln in (STUDY_DIR / "claims.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    )
    import re

    bib_text = (STUDY_DIR / "paper" / "references.bib").read_text(encoding="utf-8")
    bib_keys = re.findall(r"@\w+\{([^,]+),", bib_text)
    sections = [
        ("INSTRUCTIONS", (
            "You are a fresh-context, read-only Adversarial Red-Team Peer Reviewer (Role 7).\n"
            "Do NOT call any tools or inspect external files; audit STRICTLY from the complete inline study bundle below.\n"
            "Check: (1) Method-code alignment, (2) Pre-registration & completed_no_winner honesty, "
            "(3) Exact numeric parity across PAPER.md, claims.jsonl, results_summary.json, and qualitative_audit.json, "
            "(4) Statistical & negative-control rigor, and (5) Citation & limitation completeness.\n"
            "Output structured Markdown with: Scores (1-10 for Originality, Quality, Soundness, Clarity, Overall), "
            "CRITICAL defects (if any), MAJOR/MINOR improvements (do not request unrun experiments), and Verdict: PASS | REVISE | REJECT."
        )),
        ("PRE_REGISTRATION", (STUDY_DIR / "pre_registration.md").read_text(encoding="utf-8")),
        ("RESULTS_SUMMARY_JSON", res_json),
        ("QUALITATIVE_AUDIT_JSON", qual_json),
        ("CLAIMS_JSONL", claims_compact),
        ("PAPER_MD", (STUDY_DIR / "PAPER.md").read_text(encoding="utf-8")),
        ("VERIFIED_BIB_KEYS", ", ".join(bib_keys)),
    ]
    out_text = "\n\n".join(f"## === {name} ===\n{body.strip()}" for name, body in sections)
    assert len(out_text) < 28000, f"Packet still too large for Windows CLI: {len(out_text)}"
    out_path = STUDY_DIR / "trace" / "carbon_review_packet.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out_text, encoding="utf-8")
    print(f"Wrote {out_path} ({len(out_text)} chars)")


if __name__ == "__main__":
    main()
