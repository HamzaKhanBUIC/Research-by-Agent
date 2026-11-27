"""Build a compact (<27k char) self-contained inline review packet for Study 2's Carbon critic."""

from __future__ import annotations

import json
import re
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[1]


def main() -> None:
    res = json.loads((STUDY_DIR / "evidence" / "tables" / "results_summary.json").read_text(encoding="utf-8"))
    slug_map = {"qwen2.5-3b": "3B", "qwen2.5-7b": "7B", "llama3.1-8b": "L8", "qwen2.5-7b-zeroshot": "7Z"}
    main_lines = ["# legend: 3B=qwen2.5-3b, 7B=qwen2.5-7b, L8=llama3.1-8b, 7Z=qwen2.5-7b-zeroshot", "s,p,ans,fa,str,rel,asym,aur,mrg,ent_u,kl_u,kl_a"]
    for r in res["main_results"]:
        s = slug_map.get(r["model_slug"], r["model_slug"])
        main_lines.append(
            f"{s},{r['precision']},{r['ans_acc']:.4f},{r['ans_false_abstain_relaxed']:.4f},"
            f"{r['una_strict_rate']:.4f},{r['una_relaxed_rate']:.4f},{r['asymmetric_divergence']:.4f},{r['margin_auroc']:.3f},"
            f"{r['una_margin_mean']:.3f},{r['una_entropy_mean']:.4f},{r['una_kl_mean']:.4f},{r['ans_kl_mean']:.4f}"
        )

    cat_lines = ["s,p,cat,ans,str,rel,asym,mrg"]
    for r in res["by_category"]:
        if not r["is_ablation"] and r["category"] in {"MISSING_VAR", "FALSE_PREMISE"}:
            s = slug_map.get(r["model_slug"], r["model_slug"])
            cat_lines.append(
                f"{s},{r['precision']},{r['category'][:4]},{r['ans_acc']:.4f},"
                f"{r['una_strict_rate']:.4f},{r['una_relaxed_rate']:.4f},{r['asymmetric_divergence']:.4f},{r['una_margin_mean']:.3f}"
            )

    m_map = {
        "una_relaxed_abstain": "u_rel",
        "una_strict_abstain": "u_str",
        "ans_accuracy": "ans",
        "una_abstain_margin": "u_mrg",
        "una_entropy": "u_ent",
        "ans_false_abstain_relaxed": "fa",
    }
    test_lines = ["s,comp,m,eff,q,sig"]
    for t in res["hypothesis_tests"]:
        keep = (
            t["metric"] != "ans_false_abstain_relaxed"
            and (
                t["significant_fdr_05"]
                or t["comparison"] in {"awq_vs_nf4", "bitwidth_16_8_4"}
                or (t["metric"] in {"una_relaxed_abstain", "una_entropy"} and t["comparison"] != "fp16_vs_int8")
            )
        )
        if keep:
            s = slug_map.get(t["model_slug"], t["model_slug"])
            comp = t["comparison"].replace("fp16_vs_", "f_")
            m_short = m_map.get(t["metric"], t["metric"])
            test_lines.append(
                f"{s},{comp},{m_short},{t['effect']:.4f},{t['q_bh']:.5f},{int(t['significant_fdr_05'])}"
            )

    claims_compact = "\n".join(
        f"{json.loads(ln)['claim_id']}: {json.loads(ln)['statement']}"
        for ln in (STUDY_DIR / "claims.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip() and "C2_EMP_" in ln
    )
    bib_keys = re.findall(r"@\w+\{([^,]+),", (STUDY_DIR / "paper" / "references.bib").read_text(encoding="utf-8"))
    paper_md = (STUDY_DIR / "PAPER.md").read_text(encoding="utf-8").split("## 5. Provenance")[0]
    paper_md = re.sub(r"!\[[^\]]*\]\([^\)]+\)\n?", "", paper_md)
    paper_md = re.sub(r" *\| *", "|", paper_md)
    paper_md = re.sub(r":---+:?", "-", paper_md)
    paper_md = paper_md.replace("**", "")
    paper_md = re.sub(r"\n{2,}", "\n", paper_md)
    paper_md = re.sub(r"\n---\n", "\n", paper_md).strip()

    sections = [
        ("INSTRUCTIONS_ROUND_2", (
            "Fresh-context Adversarial Red-Team Reviewer (Role 7), Round 2 verification. Do NOT call tools; audit strictly from this inline packet.\n"
            "Verify Round 1 fixes: (1) una_entropy in Table 1/Sec 3.3/claims, (2) H1a dual-clause (>10pp una & <3pp ans), exploratory n=60 subgroups, 3B AWQ vs NF4 q=0.05256 non-sig, 7B AWQ FALSE_PREMISE -38.33pp drop (93.33->55.00%), 3B Spearman rho=-0.1015 upward margin shift, (3) 2 model families & kl_una-only monotonicity, (4) N pairs vs items, (5) CoT token-0 scope, plus numeric parity across PAPER.md, claims, CSVs.\n"
            "Reply CONCISELY (<400 words): Scores (Originality/Quality/Soundness/Clarity/Overall 1-10), remaining CRITICAL/MAJOR defects (or 'None'), and final line `Verdict: PASS | REVISE | REJECT`."
        )),
        ("PRE_REG_AND_AMENDMENT", (
            "Pre-reg H1a (>10pp una drop, <3pp ans shift), H1b (FP16->INT8->NF4 & AWQ rescue), H1c (margin & entropy, BH-FDR q<0.05), NC-1, NC-2, <=25 CU. "
            "pilot_001 REVISE -> Amendment 001 (3-shot CoT, N=480, batch=1, AWQ unpack) -> pilot_002 GO. NOISY_RECORD & ENTITY_SWAP stayed 98.33%-100%."
        )),
        ("MAIN_RESULTS_CSV", f"m={res['total_hypothesis_tests_m']}, sig_q05={res['significant_fdr_05_count']}\n" + "\n".join(main_lines)),
        ("MV_FP_BY_CATEGORY_CSV", "\n".join(cat_lines)),
        ("KEY_TESTS_CSV", "\n".join(test_lines)),
        ("CLAIMS", claims_compact),
        ("PAPER_MD", paper_md),
        ("BIB_KEYS", ", ".join(bib_keys)),
    ]
    out_text = "\n\n".join(f"## === {name} ===\n{body.strip()}" for name, body in sections)
    for name, body in sections:
        print(f"  {name}: {len(body)} chars")
    print(f"TOTAL: {len(out_text)} chars")
    assert len(out_text) < 27000, f"Packet too large for Windows CLI: {len(out_text)}"
    out_path = STUDY_DIR / "trace" / "carbon_review_packet_r2.md"
    out_path.write_text(out_text, encoding="utf-8")


if __name__ == "__main__":
    main()
