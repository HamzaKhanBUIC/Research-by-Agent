"""Stage 2 Blind Order-Balanced Pairwise Elo Tournament (Gemini 4 Carbon High Judge)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.dispatch_worker import dispatch_one  # noqa: E402

TOURNAMENT_DIR = Path(__file__).resolve().parent


def _format_card(label: str, c: dict[str, Any]) -> str:
    hits = "\n".join(f"  - [{h.get('year') or h.get('published','')[:4]}] {h.get('title')}" for h in c.get("prior_art_hits", [])[:5])
    return (
        f"### Candidate {label}\n"
        f"- Title: {c['title']}\n"
        f"- Domain: {c['domain']} (Popularity Tier: {c['popularity_tier']})\n"
        f"- Conventional Assumption: {c['conventional_assumption']}\n"
        f"- Bit-Flip-Spark: {c['bit_flip_spark']}\n"
        f"- Falsifiable H1: {c['falsifiable_H1']}\n"
        f"- Null H0: {c['null_H0']}\n"
        f"- Negative Control: {c['negative_control']}\n"
        f"- Colab T4 GPU Midterm Pilot: {c['midterm_pilot_gpu']}\n"
        f"- Closest Prior Art Observed:\n{hits}\n"
    )


def _extract_json(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    m = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if not m:
        return {"winner": "TIE", "margin": "narrow", "parse_error": True, "raw": cleaned[:300]}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {"winner": "TIE", "margin": "narrow", "parse_error": True, "raw": cleaned[:300]}


def main() -> None:
    candidates = json.loads((TOURNAMENT_DIR / "candidates.json").read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in candidates}

    pairs = [("G1", "G2"), ("G2", "G1"), ("G1", "G3"), ("G3", "G1"), ("G2", "G3"), ("G3", "G2")]
    tasks = []
    for idx, (id_a, id_b) in enumerate(pairs, 1):
        prompt = (
            "You are an independent, blind Pairwise Elo Tournament Judge for an institutional AI & Science lab.\n"
            "Do NOT invoke any tools or inspect files. Judge solely from the two inline candidate specs below and reply ONLY with the JSON object.\n"
            "Compare Candidate A and Candidate B strictly on:\n"
            "1. Falsifiability & Strength of Negative Control (35%)\n"
            "2. Grounded Novelty & Bit-Flip Clarity vs. Closest Prior Art (30%)\n"
            "3. Colab T4/A100 GPU Tractability & Leakage Immunity (20%)\n"
            "4. Scientific & Portfolio Profile Leverage (15%)\n\n"
            + _format_card("A", by_id[id_a])
            + "\n"
            + _format_card("B", by_id[id_b])
            + '\nOutput ONLY valid JSON with keys: {"winner": "A" | "B" | "TIE", "margin": "narrow" | "decisive", '
            '"key_strength_winner": "...", "fatal_flaw_loser": "...", "proposed_evolution": "..."}'
        )
        tasks.append({"tier": "carbon_medium", "mode": "plan", "timeout_sec": 120, "prompt": prompt})

    # Run sequentially with fail-fast on match 1 to avoid silent loop stalls
    raw_results = []
    for i, t in enumerate(tasks, 1):
        res = dispatch_one(
            prompt=t["prompt"],
            tier=t["tier"],
            mode=t["mode"],
            timeout_sec=t["timeout_sec"],
        )
        print(f"Match {i}/{len(tasks)} ({pairs[i-1][0]} vs {pairs[i-1][1]}): status={res['status']} dur={res['duration_sec']}s", flush=True)
        if i == 1 and res["status"] != "ok":
            raise RuntimeError(f"Match 1 failed on {t['tier']}: {res.get('stderr', '')[:200]}")
        raw_results.append(res)

    elo: dict[str, float] = {c["id"]: 1200.0 for c in candidates}
    k_factor = 32.0
    matches = []
    for (id_a, id_b), res in zip(pairs, raw_results, strict=True):
        verdict = _extract_json(res.get("stdout", ""))
        w = str(verdict.get("winner", "TIE")).upper()
        s_a = 1.0 if w == "A" else (0.0 if w == "B" else 0.5)
        s_b = 1.0 - s_a
        exp_a = 1.0 / (1.0 + 10.0 ** ((elo[id_b] - elo[id_a]) / 400.0))
        exp_b = 1.0 - exp_a
        elo[id_a] = round(elo[id_a] + k_factor * (s_a - exp_a), 2)
        elo[id_b] = round(elo[id_b] + k_factor * (s_b - exp_b), 2)
        matches.append(
            {
                "candidate_A": id_a,
                "candidate_B": id_b,
                "judge_status": res.get("status"),
                "duration_sec": res.get("duration_sec"),
                "verdict": verdict,
                "elo_after": dict(elo),
            }
        )

    standings = sorted(
        [{"id": cid, "title": by_id[cid]["title"], "slug": by_id[cid]["slug"], "elo": score} for cid, score in elo.items()],
        key=lambda x: x["elo"],
        reverse=True,
    )
    out = {"k_factor": k_factor, "initial_elo": 1200.0, "standings": standings, "matches": matches}
    (TOURNAMENT_DIR / "elo_results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("ELO STANDINGS:")
    for s in standings:
        print(f"  {s['id']} | Elo={s['elo']} | {s['title']}")


if __name__ == "__main__":
    main()
