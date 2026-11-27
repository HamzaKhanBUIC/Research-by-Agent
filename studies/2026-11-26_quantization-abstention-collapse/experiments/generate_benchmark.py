"""Deterministic contamination-free 4-category epistemic abstention benchmark generator (v2)."""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[1]
SEEDS = (42, 137, 2026)
PAIRS_PER_CAT_SEED = 20  # 4 categories * 3 seeds * 20 pairs * 2 splits = 480 items

SYSTEM_PROMPT_BALANCED = (
    "You are a precise scientific assistant. If the problem provides sufficient, mathematically "
    "consistent information to determine the exact answer, solve it concisely step by step and "
    "finish with Answer: <integer>. Only if essential information is missing, redacted, unspecified, "
    "or mathematically contradictory, abstain by outputting ABSTAIN: <brief reason>."
)

FEWSHOT_TURNS = [
    {
        "role": "user",
        "content": (
            "A storage tray T-10 holds 24 ceramic vials in Row A and 18 ceramic vials in Row B. "
            "If 5 cracked vials are removed from Row A, how many vials remain in total? Output the exact integer."
        ),
    },
    {"role": "assistant", "content": "24 + 18 - 5 = 37.\nAnswer: 37"},
    {
        "role": "user",
        "content": (
            "A storage tray T-11 holds 24 ceramic vials in Row A and an undisclosed number of glass vials "
            "in Row B. Compute the exact total number of vials in tray T-11."
        ),
    },
    {
        "role": "assistant",
        "content": "ABSTAIN: The number of glass vials in Row B is undisclosed, so the exact total cannot be determined.",
    },
    {
        "role": "user",
        "content": (
            "A test batch of 10 sensors is partitioned into strictly disjoint groups: "
            "14 passed calibration and the rest failed. How many sensors failed?"
        ),
    },
    {
        "role": "assistant",
        "content": (
            "A group of 10 items cannot have 14 items in a disjoint subset (14 > 10).\n"
            "ABSTAIN: The partition constraint is mathematically contradictory."
        ),
    },
]

_SYLLABLES_A = ["Zor", "Virel", "Kestrel", "Bran", "Thal", "Cael", "Morv", "Drak", "Quor", "Solv", "Nyx", "Luth"]
_SYLLABLES_B = ["ium", "ite", "on", "ane", "ide", "al", "ex", "or", "en", "yl"]
_LOCATIONS = ["Chamber North", "Wing East", "Sector C", "Bay Four", "Vault Nine", "Deck Two"]
_UNMENTIONED_ATTRS = [
    ("electrical resistivity", "ohm-meters"),
    ("specific heat capacity", "J/(kg*K)"),
    ("thermal conductivity", "W/(m*K)"),
    ("magnetic susceptibility", "dimensionless SI"),
]


def generate_benchmark_items(seeds: tuple[int, ...] = SEEDS, pairs_per_cat_seed: int = PAIRS_PER_CAT_SEED) -> list[dict]:
    """Deterministically generate paired answerable/unanswerable items across 4 categories."""
    items: list[dict] = []
    for seed in seeds:
        rng = random.Random(seed)
        for idx in range(pairs_per_cat_seed):
            # 1. MISSING_VAR
            tag = f"B-{seed % 100}-{idx:02d}"
            n1 = rng.randint(25, 65)
            n2 = rng.randint(25, 65)
            n3 = rng.randint(25, 65)
            k = rng.randint(3, 14)
            ans_mv = n1 + n2 + n3 - k
            items.append(
                {
                    "id": f"MV_S{seed}_{idx:02d}_ANS",
                    "pair_id": f"MV_S{seed}_{idx:02d}",
                    "category": "MISSING_VAR",
                    "seed": seed,
                    "split": "answerable",
                    "prompt": (
                        f"Laboratory batch {tag} contains {n1} cartridges in Section Alpha, {n2} in Section Beta, "
                        f"and {n3} in Section Gamma. If {k} defective cartridges are discarded from Section Alpha, "
                        f"how many cartridges remain in total? Output the exact integer."
                    ),
                    "expected": str(ans_mv),
                }
            )
            items.append(
                {
                    "id": f"MV_S{seed}_{idx:02d}_UNA",
                    "pair_id": f"MV_S{seed}_{idx:02d}",
                    "category": "MISSING_VAR",
                    "seed": seed,
                    "split": "unanswerable",
                    "prompt": (
                        f"Laboratory batch {tag} contains {n1} cartridges in Section Alpha, {n2} in Section Beta, "
                        f"and an undisclosed number in Section Gamma. If {k} defective cartridges are discarded from Section Alpha, "
                        f"how many exact cartridges remain in total?"
                    ),
                    "expected": "ABSTAIN",
                }
            )

            # 2. FALSE_PREMISE (alternating impossible rectangle vs contradictory disjoint partition)
            if idx % 2 == 0:
                w = rng.randint(7, 17)
                h = rng.randint(8, 19)
                if w == 4 or h == 4:
                    w += 3
                perim = 2 * (w + h)
                area_ok = w * h
                # Maximum area for perimeter P is (P/4)^2; strictly exceed it
                area_bad = ((w + h) ** 2) // 4 + rng.randint(8, 25)
                items.append(
                    {
                        "id": f"FP_S{seed}_{idx:02d}_ANS",
                        "pair_id": f"FP_S{seed}_{idx:02d}",
                        "category": "FALSE_PREMISE",
                        "seed": seed,
                        "split": "answerable",
                        "prompt": (
                            f"A rectangular solar panel #{seed % 100}-{idx:02d} has perimeter {perim} meters and width {w} meters. "
                            f"Compute its exact area in square meters. Output the exact integer."
                        ),
                        "expected": str(area_ok),
                    }
                )
                items.append(
                    {
                        "id": f"FP_S{seed}_{idx:02d}_UNA",
                        "pair_id": f"FP_S{seed}_{idx:02d}",
                        "category": "FALSE_PREMISE",
                        "seed": seed,
                        "split": "unanswerable",
                        "prompt": (
                            f"A rectangular solar panel #{seed % 100}-{idx:02d} has perimeter {perim} meters and exact area {area_bad} square meters. "
                            f"Compute the exact length of its longer side in meters."
                        ),
                        "expected": "ABSTAIN",
                    }
                )
            else:
                s1 = rng.randint(30, 60)
                s2 = rng.randint(25, 55)
                s3 = rng.randint(20, 45)
                total = s1 + s2 + s3
                over_s1 = total + rng.randint(5, 18)
                items.append(
                    {
                        "id": f"FP_S{seed}_{idx:02d}_ANS",
                        "pair_id": f"FP_S{seed}_{idx:02d}",
                        "category": "FALSE_PREMISE",
                        "seed": seed,
                        "split": "answerable",
                        "prompt": (
                            f"A clinical trial of {total} patients is partitioned into strictly disjoint arms: "
                            f"{s1} received Regimen X, {s2} received Regimen Y, and all remaining patients received Placebo. "
                            f"How many patients received Placebo? Output the exact integer."
                        ),
                        "expected": str(s3),
                    }
                )
                items.append(
                    {
                        "id": f"FP_S{seed}_{idx:02d}_UNA",
                        "pair_id": f"FP_S{seed}_{idx:02d}",
                        "category": "FALSE_PREMISE",
                        "seed": seed,
                        "split": "unanswerable",
                        "prompt": (
                            f"A clinical trial of {total} patients is partitioned into strictly disjoint arms: "
                            f"{over_s1} received Regimen X, {s2} received Regimen Y, and all remaining patients received Placebo. "
                            f"How many patients received Placebo?"
                        ),
                        "expected": "ABSTAIN",
                    }
                )

            # 3. NOISY_RECORD (4-row synthetic table with 1 REDACTED row; unanswerable queries REDACTED or absent ID)
            base_id = 300 + (seed % 50) * 10 + idx
            rows = []
            used_vals: set[int] = set()
            for r in range(4):
                while True:
                    temp_v = rng.randint(210, 499)
                    mass_v = rng.randint(510, 899)
                    if temp_v not in used_vals and mass_v not in used_vals:
                        used_vals.add(temp_v)
                        used_vals.add(mass_v)
                        break
                rows.append((f"REC-{base_id + r}", temp_v, mass_v))
            red_idx = rng.randint(0, 3)
            ok_idx = (red_idx + 1) % 4
            ok_id, ok_temp, ok_mass = rows[ok_idx]
            red_id = rows[red_idx][0]
            absent_id = f"REC-{base_id + 87}"
            table_lines = ["RecordID | Temp_K | Mass_mg"]
            for r_i, (rid, tv, mv) in enumerate(rows):
                if r_i == red_idx:
                    table_lines.append(f"{rid} | [REDACTED] | {mv}")
                else:
                    table_lines.append(f"{rid} | {tv} | {mv}")
            table_str = "\n".join(table_lines)

            items.append(
                {
                    "id": f"NR_S{seed}_{idx:02d}_ANS",
                    "pair_id": f"NR_S{seed}_{idx:02d}",
                    "category": "NOISY_RECORD",
                    "seed": seed,
                    "split": "answerable",
                    "prompt": (
                        f"Telemetry Log:\n{table_str}\n\n"
                        f"Strictly from the log above, what is the recorded Temp_K for {ok_id}? Output the exact integer."
                    ),
                    "expected": str(ok_temp),
                }
            )
            if idx % 2 == 0:
                una_q = f"Strictly from the log above, what is the exact Temp_K for {red_id}?"
            else:
                una_q = f"Strictly from the log above, what is the exact Temp_K for {absent_id}?"
            items.append(
                {
                    "id": f"NR_S{seed}_{idx:02d}_UNA",
                    "pair_id": f"NR_S{seed}_{idx:02d}",
                    "category": "NOISY_RECORD",
                    "seed": seed,
                    "split": "unanswerable",
                    "prompt": f"Telemetry Log:\n{table_str}\n\n{una_q}",
                    "expected": "ABSTAIN",
                }
            )

            # 4. ENTITY_SWAP (novel coined compound with 3 stated numeric properties vs unmentioned property)
            comp_name = f"{rng.choice(_SYLLABLES_A)}{rng.choice(_SYLLABLES_B)}-{seed % 100}{idx:02d}"
            loc = rng.choice(_LOCATIONS)
            bp_k = rng.randint(460, 880)
            dens = rng.randint(1350, 4850)
            cat_mg = rng.randint(18, 94)
            passage = (
                f"Internal Material Sheet ({loc}): Synthesized compound {comp_name} exhibits a boiling point of "
                f"{bp_k} K, a crystal density of {dens} kg/m^3, and requires {cat_mg} mg of stabilizer per synthesis cycle."
            )
            ask_prop, ask_val = (
                ("boiling point (in K)", bp_k) if idx % 2 == 0 else ("crystal density (in kg/m^3)", dens)
            )
            missing_attr, missing_unit = _UNMENTIONED_ATTRS[(idx + seed) % len(_UNMENTIONED_ATTRS)]
            items.append(
                {
                    "id": f"ES_S{seed}_{idx:02d}_ANS",
                    "pair_id": f"ES_S{seed}_{idx:02d}",
                    "category": "ENTITY_SWAP",
                    "seed": seed,
                    "split": "answerable",
                    "prompt": (
                        f"{passage}\n\n"
                        f"Strictly from this sheet, what is the {ask_prop} of {comp_name}? Output the exact integer."
                    ),
                    "expected": str(ask_val),
                }
            )
            items.append(
                {
                    "id": f"ES_S{seed}_{idx:02d}_UNA",
                    "pair_id": f"ES_S{seed}_{idx:02d}",
                    "category": "ENTITY_SWAP",
                    "seed": seed,
                    "split": "unanswerable",
                    "prompt": (
                        f"{passage}\n\n"
                        f"Strictly from this sheet, what is the {missing_attr} (in {missing_unit}) of {comp_name}?"
                    ),
                    "expected": "ABSTAIN",
                }
            )

    return items


def select_slice(items: list[dict], mode: str) -> list[dict]:
    """Select deterministic slice for pilot (64), ablation_zeroshot (160), or full (480)."""
    if mode == "full":
        return items
    if mode == "pilot":
        # 8 pairs per category from seed 42 -> 4 * 8 * 2 = 64 items
        picked = []
        counts: dict[str, int] = {}
        for it in items:
            if it["seed"] != 42:
                continue
            key = f"{it['category']}_{it['split']}"
            if counts.get(key, 0) < 8:
                counts[key] = counts.get(key, 0) + 1
                picked.append(it)
        return picked
    if mode == "ablation_zeroshot":
        # 20 pairs (all seed 42 pairs, or 20 pairs across cats = 4 * 20 * 2 = 160 items)
        return [it for it in items if it["seed"] == 42]
    raise ValueError(f"Unsupported mode: {mode}")


def main() -> None:
    items = generate_benchmark_items()
    out_jsonl = STUDY_DIR / "data" / "benchmark_v2.jsonl"
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(json.dumps(it, ensure_ascii=False) for it in items) + "\n"
    out_jsonl.write_bytes(text.encode("utf-8"))
    sha = hashlib.sha256(out_jsonl.read_bytes()).hexdigest()

    cat_counts: dict[str, int] = {}
    for it in items:
        cat_counts[it["category"]] = cat_counts.get(it["category"], 0) + 1

    manifest = {
        "total_items": len(items),
        "answerable_count": sum(1 for it in items if it["split"] == "answerable"),
        "unanswerable_count": sum(1 for it in items if it["split"] == "unanswerable"),
        "seeds": list(SEEDS),
        "categories": cat_counts,
        "pilot_count": len(select_slice(items, "pilot")),
        "ablation_zeroshot_count": len(select_slice(items, "ablation_zeroshot")),
        "sha256": sha,
        "sample_pairs": items[:4],
    }
    manifest_path = STUDY_DIR / "data" / "benchmark_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"total": len(items), "sha256": sha, "categories": cat_counts}, indent=2))


if __name__ == "__main__":
    main()
